"""Core logic: turns the app state into Syncthing configuration and back.

Terms
  me       this NAS
  buddy    a paired NAS (identified by its Syncthing device ID)
  source   a folder on this NAS that is backed up (shared "send only",
           encrypted with a per-buddy password)
  store    a buddy's encrypted data kept on this NAS ("receive encrypted";
           this NAS never sees the plaintext or the file names)
  ctl      a tiny plain control folder per pair; each side writes one JSON
           file with its name, quota grant/request and usage
"""
import hashlib
import hmac
import json
import logging
import math
import os
import secrets
import shutil
import stat
import threading
import time
from pathlib import Path

from . import config
from .st import Syncthing, SyncthingError
from .state import State, new_buddy
from .words import pair_id, pair_words

log = logging.getLogger("buddy.engine")

GB = int(os.environ.get("BB_GB_BYTES", "1000000000"))  # tests shrink this
CTL_PREFIX = "bbctl-"
MAX_FOLDERS_PER_BUDDY = 50
SIZE_WALK_SECONDS = float(os.environ.get("BB_SIZE_WALK_SECONDS", "30"))  # how often a buddy folder is measured
DATA_PREFIX = "bbdata-"


class UserError(ValueError):
    """An error whose message is an i18n key shown to the user."""


def short(device_id: str) -> str:
    return device_id[:7]


def dir_size(path: Path) -> int:
    total = 0
    for root, _dirs, files in os.walk(path):
        for name in files:
            try:
                total += os.lstat(os.path.join(root, name)).st_size
            except OSError:
                pass
    return total


class SizeCache:
    """Folder sizes are computed in a background thread; walking big trees is slow."""

    def __init__(self, max_age: float = 600):
        self.max_age = max_age
        self.values = {}
        self.pending = set()
        self.lock = threading.Lock()

    def get(self, path: Path, refresh: bool = False):
        key = str(path)
        with self.lock:
            hit = self.values.get(key)
            stale = hit is None or refresh or time.time() - hit[1] > self.max_age
            if stale and key not in self.pending:
                self.pending.add(key)
                threading.Thread(target=self._compute, args=(key,), daemon=True).start()
        return hit[0] if hit else None

    def _compute(self, key: str):
        size = dir_size(Path(key))
        with self.lock:
            self.values[key] = (size, time.time())
            self.pending.discard(key)

    def set_now(self, path: Path) -> int:
        size = dir_size(path)
        with self.lock:
            self.values[str(path)] = (size, time.time())
        return size


class Engine:
    def __init__(self, state: State, st: Syncthing):
        self.state = state
        self.st = st
        self._my_id = None
        self.sizes = SizeCache()
        self.store_usage = {}        # buddy id -> bytes of their data stored here
        self.last_error = ""
        self.loop_ran_at = 0.0
        self._ctl_written = {}
        self._ignores_set = {}
        self._walked = {}
        self._rates = {}             # device -> (outBytesTotal, inBytesTotal, time, out_rate, in_rate)

    # ------------------------------------------------------------------ ids
    @property
    def my_id(self) -> str:
        if not self._my_id:
            self._my_id = self.st.my_id()
        return self._my_id

    def ctl_id(self, buddy_id: str) -> str:
        return CTL_PREFIX + pair_id(self.my_id, buddy_id)

    def ctl_path(self, buddy_id: str) -> Path:
        return config.CTL_DIR / self.ctl_id(buddy_id)

    def source_id(self, path: str) -> str:
        # keep the id of a folder that is already backed up
        for sid, src in self.state.sources.items():
            if src.get("path") == path:
                return sid
        # keyed with a local secret, so a buddy can't confirm folder names by guessing ids
        secret = self.state.settings.get("id_secret")
        if not secret:
            secret = self.state.settings["id_secret"] = secrets.token_hex(16)
        rel = os.path.relpath(path, config.DATA_DIR)
        digest = hmac.new(secret.encode(), rel.encode(), hashlib.sha256).hexdigest()[:10]
        return f"{DATA_PREFIX}{short(self.my_id).lower()}-{digest}"

    @staticmethod
    def safe_name(name: str) -> str:
        out = "".join(c if (c.isalnum() or c in " -_.()&+,'") else "_" for c in (name or "").strip())
        return out.strip(" .")[:80] or "_"

    def store_root(self, buddy_id: str) -> Path:
        b = self.state.buddies.get(buddy_id) or {}
        return config.STORE_DIR / self.safe_name(f"{b.get('name') or 'Buddy'} ({short(buddy_id)})")

    def store_paths(self, buddy_id: str) -> dict:
        """folder id -> readable path, e.g. ".../Mia (JIQH7Y7)/Photos".

        The directory name is chosen once per folder and stored. The buddy's label
        can only turn a placeholder name ("Folder 1a2b") into a real one, once, and
        only into a name that is free – so a buddy can't move or merge folders here."""
        b = self.state.buddies.get(buddy_id) or {}
        names = (self.read_ctl(buddy_id).get("folders") or {})
        folders = b.get("store_folders", {})
        root = self.store_root(buddy_id)
        on_disk = {p.name.lower() for p in root.iterdir()} if root.is_dir() else set()
        taken = {m["dir"].lower() for m in folders.values() if m.get("dir")} | {"readme.txt"} | on_disk
        out = {}
        for fid, meta in sorted(folders.items()):
            label = names.get(fid)
            if not meta.get("dir") or (not meta.get("dir_final") and label):
                if meta.get("dir"):
                    taken.discard(meta["dir"].lower())
                name = self.safe_name(label or f"Folder {fid[-4:]}")
                if name.lower() in taken:
                    name = self.safe_name(f"{name} {fid[-4:]}")
                if name.lower() in taken:
                    name = f"Folder {fid[-8:]}"
                meta["dir"], meta["dir_final"] = name, bool(label)
                taken.add(name.lower())
            out[fid] = self.store_root(buddy_id) / meta["dir"]
        return out

    def write_store_readme(self, buddy_id: str):
        root = self.store_root(buddy_id)
        if not root.exists():
            return
        b = self.state.buddies[buddy_id]
        text = (f"Buddy Backup – encrypted data of {b['name']}\n"
                f"Buddy ID: {buddy_id}\n\n"
                f"These folders hold {b['name']}'s backup. Contents and file names are encrypted;\n"
                f"only {b['name']} can read them. Please don't change or delete files here –\n"
                f"manage the storage in the Buddy Backup app instead.\n\n"
                f"Verschlüsselte Daten von {b['name']}. Inhalte und Dateinamen sind verschlüsselt,\n"
                f"nur {b['name']} kann sie lesen. Bitte hier nichts ändern oder löschen –\n"
                f"der Speicher wird in der Buddy-Backup-App verwaltet.\n")
        f = root / "README.txt"
        try:
            if not f.exists() or f.read_text(encoding="utf-8") != text:
                f.write_text(text, encoding="utf-8")
        except OSError:
            pass

    def my_name(self) -> str:
        return self.state.settings.get("name") or os.environ.get("BB_NAME") or "ZimaOS"

    # ---------------------------------------------------------------- ctl
    def read_ctl(self, buddy_id: str) -> dict:
        """The buddy's control file. It is written by the other NAS, so every
        field is treated as untrusted: size-limited, type-checked, clamped."""
        f = self.ctl_path(buddy_id) / f"{buddy_id}.json"
        try:
            # O_NOFOLLOW: the buddy controls this folder and could plant a symlink
            fd = os.open(f, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
            try:
                st = os.fstat(fd)
                if not stat.S_ISREG(st.st_mode) or st.st_size > 256 * 1024:
                    return {}
                raw = os.read(fd, 256 * 1024 + 1)
            finally:
                os.close(fd)
            if len(raw) > 256 * 1024:
                return {}

            def no_constants(name):
                raise ValueError(f"non-finite number {name}")
            data = json.loads(raw.decode("utf-8"), parse_constant=no_constants)
        except (OSError, ValueError, UnicodeDecodeError, RecursionError):
            return {}
        if not isinstance(data, dict):
            return {}

        def num(key, lo=0, hi=10 ** 7):
            try:
                value = data.get(key) or 0
                if isinstance(value, float) and not math.isfinite(value):
                    return 0
                return min(hi, max(lo, int(value)))
            except (TypeError, ValueError, OverflowError):
                return 0

        def text(value, n=200):
            return str(value)[:n] if isinstance(value, (str, int, float)) else ""

        folders = data.get("folders") if isinstance(data.get("folders"), dict) else {}
        store_status = data.get("store_status") if isinstance(data.get("store_status"), dict) else {}
        clean_status = {}
        for fid, st in list(store_status.items())[:200]:
            if isinstance(st, dict):
                errs = st.get("errors") if isinstance(st.get("errors"), list) else []
                clean_status[text(fid, 80)] = {"state": text(st.get("state"), 40), "error": text(st.get("error")),
                                               "errors": [text(e) for e in errs[:3]],
                                               "error_count": min(10 ** 6, max(0, st["error_count"]))
                                               if isinstance(st.get("error_count"), int) else 0}
        return {
            "app": text(data.get("app"), 40), "version": text(data.get("version"), 40), "name": text(data.get("name"), 60),
            "grant_gb": num("grant_gb"), "request_gb": num("request_gb"), "use_gb": num("use_gb"),
            "keep_days": num("keep_days", 0, 365), "usage_bytes": num("usage_bytes", 0, 10 ** 16),
            "wants_backup": data.get("wants_backup") is True, "over_quota": data.get("over_quota") is True,
            "paused_no_grant": data.get("paused_no_grant") is True,
            "folders": {text(k, 80): text(v, 80) for k, v in list(folders.items())[:200]},
            "store_status": clean_status,
            "updated_at": num("updated_at", 0, 10 ** 11),
        }

    def write_ctl(self, buddy_id: str):
        b = self.state.buddies[buddy_id]
        body = {
            "app": "buddy-backup",
            "version": config.APP_VERSION,
            "name": self.my_name(),
            "grant_gb": b["grant_gb"],
            "wants_backup": b["wants_backup"],
            "request_gb": b["request_gb"],
            "use_gb": b["use_gb"],
            "keep_days": b["keep_days"],
            "usage_bytes": self.store_usage.get(buddy_id, 0),
            "over_quota": b["quota_paused"] and b["grant_gb"] > 0,
            "paused_no_grant": b["grant_gb"] == 0,
            # readable folder names for the buddy's storage folders (file names stay encrypted)
            "folders": {sid: self.state.sources[sid]["label"] for sid in b["sources"] if sid in self.state.sources}
                       if self.state.settings.get("share_folder_names", True) else {},
            "store_status": self._store_status(buddy_id),
        }
        fingerprint = json.dumps(body, sort_keys=True)
        own = self.ctl_path(buddy_id) / f"{self.my_id}.json"
        if self._ctl_written.get(buddy_id) == fingerprint and own.is_file() and not own.is_symlink():
            return
        body["updated_at"] = time.time()
        d = self.ctl_path(buddy_id)
        d.mkdir(parents=True, exist_ok=True)
        # fresh random temp name, created exclusively and never through a symlink;
        # os.replace then swaps the directory entry (it doesn't follow a link either)
        tmp = d / f".bbtmp-{secrets.token_hex(8)}"
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o644)
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(body, fh, indent=2)
        os.replace(tmp, d / f"{self.my_id}.json")
        self._ctl_written[buddy_id] = fingerprint

    def _store_status(self, buddy_id: str) -> dict:
        """State of a buddy's encrypted folders on this NAS, reported back to them.
        Paths here are encrypted, so only the error texts are passed on."""
        out = {}
        for fid in self.state.buddies[buddy_id].get("store_folders", {}):
            try:
                fs = self.st.folder_status(fid)
                errs = self.st.folder_errors(fid)
            except SyncthingError:
                continue
            msgs = []
            for e in errs:
                msg = str(e.get("error", ""))
                if msg and msg not in msgs:
                    msgs.append(msg[:200])
            out[fid] = {"state": fs.get("state", ""), "error": (fs.get("error") or "")[:200],
                        "errors": msgs[:3], "error_count": len(errs)}
        return out

    def reconnect(self, device_id: str):
        if device_id not in self.state.buddies:
            raise UserError("err_unknown_buddy")
        self.st.reconnect(device_id)

    # ------------------------------------------------------------ actions
    def validate_id(self, device_id: str) -> str:
        device_id = "".join((device_id or "").split()).upper()
        try:
            device_id = self.st.validate_id(device_id)
        except (ValueError, SyncthingError) as exc:
            raise UserError("err_invalid_id") from exc
        if device_id == self.my_id:
            raise UserError("err_own_id")
        return device_id

    def add_buddy(self, device_id: str, name: str, request_gb: int, grant_gb: int = 0) -> dict:
        device_id = self.validate_id(device_id)
        name = (name or "").strip()[:60] or short(device_id)
        with self.state.lock:
            b = self.state.buddies.get(device_id) or new_buddy(device_id, name)
            b.update({
                "name": name,
                "accepted": True,
                "wants_backup": True,
                "request_gb": max(0, int(request_gb)),
                "use_gb": max(0, int(request_gb)),
                "grant_gb": max(b.get("grant_gb", 0), int(grant_gb or 0)),
            })
            if not b["password"]:
                b["password"] = secrets.token_urlsafe(32)
            self.state.buddies[device_id] = b
            self.state.save()
        self.state.log("buddy_added", name=name)
        self.reconcile()
        return b

    def accept_request(self, device_id: str, grant_gb: int, name: str = "") -> dict:
        device_id = self.validate_id(device_id)
        pending = self.st.pending_devices().get(device_id, {})
        name = (name or pending.get("name") or short(device_id)).strip()[:60]
        with self.state.lock:
            b = self.state.buddies.get(device_id) or new_buddy(device_id, name)
            b["accepted"] = True
            b["grant_gb"] = max(0, int(grant_gb))
            if not b["name"]:
                b["name"] = name
            if not b["password"]:
                b["password"] = secrets.token_urlsafe(32)
            self.state.buddies[device_id] = b
            self.state.save()
        self.state.log("request_accepted", name=b["name"], gb=b["grant_gb"])
        self.reconcile()
        return b

    def decline_request(self, device_id: str):
        device_id = self.validate_id(device_id)
        pending = self.st.pending_devices().get(device_id, {})
        try:
            cfg = self.st.full_config()
            ignored = cfg.get("remoteIgnoredDevices") or []
            if not any(d.get("deviceID") == device_id for d in ignored):
                ignored.append({"deviceID": device_id, "name": pending.get("name", ""),
                                "address": pending.get("address", ""),
                                "time": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())})
                cfg["remoteIgnoredDevices"] = ignored
                self.st.put_full_config(cfg)
        finally:
            try:
                self.st.delete_pending_device(device_id)
            except SyncthingError:
                pass
        self.state.log("request_declined", name=pending.get("name", short(device_id)))

    def update_buddy(self, device_id: str, **fields) -> dict:
        with self.state.lock:
            b = self.state.buddies.get(device_id)
            if not b:
                raise UserError("err_unknown_buddy")
            if "name" in fields and fields["name"]:
                b["name"] = str(fields["name"]).strip()[:60]
            for key in ("grant_gb", "use_gb", "request_gb"):
                if key in fields and fields[key] is not None:
                    b[key] = max(0, int(fields[key]))
            if fields.get("keep_days") is not None:
                b["keep_days"] = min(365, max(1, int(fields["keep_days"])))
            if fields.get("wants_backup") is not None:
                b["wants_backup"] = bool(fields["wants_backup"])
                if b["wants_backup"] and not b["password"]:
                    b["password"] = secrets.token_urlsafe(32)
            if fields.get("sources") is not None:
                b["sources"] = self._register_sources(fields["sources"])
                if b["sources"]:
                    b["wants_backup"] = True
            self.state.save()
        self.reconcile()
        return b

    def _register_sources(self, paths: list) -> list:
        ids = []
        root = Path(config.DATA_DIR).resolve()
        for p in paths:
            real = Path(p).resolve()
            if real != root and root not in real.parents:
                raise UserError("err_path_outside")
            if not real.is_dir():
                raise UserError("err_path_missing")
            app_dir = Path(config.APP_DATA_DIR).resolve()
            if app_dir in [real, *real.parents] or Path(config.RESTORE_DIR).resolve() in [real, *real.parents]:
                raise UserError("err_path_restore")
            sid = self.source_id(str(real))
            src = self.state.sources.get(sid) or {"id": sid, "path": str(real),
                                                  "label": real.name or "DATA", "paused": False}
            self.state.sources[sid] = src
            ids.append(sid)
        return ids

    def remove_buddy(self, device_id: str, delete_their_data: bool = False):
        root = self.store_root(device_id)
        with self.state.lock:
            b = self.state.buddies.pop(device_id, None)
            self.state.save()
        self.reconcile()
        if delete_their_data:
            base = Path(config.STORE_DIR).resolve()
            target = root.resolve()
            if base in target.parents:  # never delete anything outside the buddy store
                shutil.rmtree(target, ignore_errors=True)
        shutil.rmtree(self.ctl_path(device_id), ignore_errors=True)
        if b:
            self.state.log("buddy_removed", name=b["name"])

    def set_source_paused(self, source_id: str, paused: bool):
        with self.state.lock:
            src = self.state.sources.get(source_id)
            if not src:
                raise UserError("err_unknown_folder")
            src["paused"] = bool(paused)
            if not paused and not any(s.get("paused") for s in self.state.sources.values()):
                self.state.settings["safe_mode"] = False
            self.state.save()
        self.reconcile()

    def restore_start(self, device_id: str, source_id: str) -> dict:
        with self.state.lock:
            b = self.state.buddies.get(device_id)
            src = self.state.sources.get(source_id)
            if not b or not src or source_id not in b["sources"]:
                raise UserError("err_unknown_folder")
            for other in self.state.buddies.values():
                if source_id in other["restores"]:
                    raise UserError("err_restore_running")
            safe = "".join(c if c.isalnum() or c in "-_ " else "_" for c in f"{b['name']} - {src['label']}")
            target = Path(config.RESTORE_DIR) / f"{safe} {time.strftime('%Y-%m-%d %H%M')}"
            target.mkdir(parents=True, exist_ok=True)
            b["restores"][source_id] = {"target": str(target), "started_at": time.time()}
            self.state.save()
        self.state.log("restore_started", name=b["name"], folder=src["label"])
        self.reconcile()
        return b["restores"][source_id]

    def restore_finish(self, device_id: str, source_id: str):
        with self.state.lock:
            b = self.state.buddies.get(device_id)
            if not b or source_id not in b["restores"]:
                raise UserError("err_unknown_folder")
            del b["restores"][source_id]
            # Stay paused until the user checked the source folder; resuming a
            # backup of an emptied folder would replace the copy at the buddy.
            self.state.sources[source_id]["paused"] = True
            self.state.save()
        self.reconcile()

    def save_settings(self, **fields):
        with self.state.lock:
            s = self.state.settings
            if fields.get("name") is not None:
                s["name"] = str(fields["name"]).strip()[:60]
            for key in ("upload_limit_kbps", "download_limit_kbps"):
                if fields.get(key) is not None:
                    s[key] = max(0, int(fields[key]))
            if fields.get("share_folder_names") is not None:
                s["share_folder_names"] = bool(fields["share_folder_names"])
            if fields.get("auto_update") is not None:
                s["auto_update"] = bool(fields["auto_update"])
            self.state.save()
        self.reconcile()

    # ---------------------------------------------------------- reconcile
    def _folder_base(self) -> dict:
        return {"rescanIntervalS": 3600, "fsWatcherEnabled": True, "ignorePerms": True,
                "versioning": {"type": "", "params": {}}}

    def desired_folders(self) -> dict:
        me = self.my_id
        want = {}
        buddies = self.state.buddies
        for bid, b in buddies.items():
            if not b["accepted"]:
                continue
            want[self.ctl_id(bid)] = {
                **self._folder_base(), "id": self.ctl_id(bid), "label": f"Buddy Backup · {b['name']}",
                "path": str(self.ctl_path(bid)), "type": "sendreceive",
                "devices": [{"deviceID": bid}], "rescanIntervalS": 60, "fsWatcherDelayS": 2, "paused": False,
                "minDiskFree": {"value": config.STORE_MIN_FREE_PERCENT, "unit": "%"},
            }
            their = self.read_ctl(bid)
            keep = min(365, max(1, int(their.get("keep_days") or config.DEFAULT_KEEP_DAYS)))
            paths = self.store_paths(bid)
            for fid, meta in b.get("store_folders", {}).items():
                want[fid] = {
                    **self._folder_base(), "id": fid, "label": f"{b['name']} · {meta.get('label', fid)}",
                    "path": str(paths[fid]), "type": "receiveencrypted",
                    "devices": [{"deviceID": bid}], "paused": bool(b["quota_paused"]),
                    "minDiskFree": {"value": config.STORE_MIN_FREE_PERCENT, "unit": "%"},
                    "versioning": {"type": "staggered", "cleanupIntervalS": 3600,
                                   "params": {"maxAge": str(keep * 86400), "cleanInterval": "3600"}},
                }
        for sid, src in self.state.sources.items():
            restoring = [(bid, b) for bid, b in buddies.items() if sid in b["restores"]]
            if restoring:
                bid, b = restoring[0]
                want[sid] = {
                    **self._folder_base(), "id": sid, "label": f"Restore · {src['label']}",
                    "path": b["restores"][sid]["target"], "type": "receiveonly", "paused": False,
                    "devices": [{"deviceID": bid, "encryptionPassword": b["password"]}],
                }
                continue
            devices = [{"deviceID": bid, "encryptionPassword": b["password"]}
                       for bid, b in buddies.items()
                       if b["accepted"] and b["wants_backup"] and sid in b["sources"] and b["password"]]
            if not devices:
                continue
            want[sid] = {
                **self._folder_base(), "id": sid,
                # Labels travel to the buddy in plain text, so keep them neutral.
                "label": f"Buddy Backup {short(me)} {sid[-4:]}",
                "path": src["path"], "type": "sendonly", "devices": devices,
                "paused": bool(src.get("paused") or self.state.settings.get("safe_mode")),
            }
        return want

    @staticmethod
    def _differs(have: dict, want: dict) -> bool:
        for key, val in want.items():
            if key == "devices":
                h = sorted((d.get("deviceID"), d.get("encryptionPassword", "")) for d in have.get("devices", []))
                w = sorted((d.get("deviceID"), d.get("encryptionPassword", "")) for d in val)
                # Syncthing lists the local device too
                h = [x for x in h if x[0] != have.get("_me")]
                if h != w:
                    return True
            elif key == "versioning":
                hv = have.get("versioning") or {}
                if hv.get("type", "") != val.get("type", "") or (hv.get("params") or {}) != val.get("params", {}):
                    return True
            elif key == "minDiskFree":
                hv = have.get("minDiskFree") or {}
                if float(hv.get("value", -1)) != float(val["value"]) or hv.get("unit") != val["unit"]:
                    return True
            elif have.get(key) != val:
                return True
        return False

    def reconcile(self):
        with self.state.lock:
            me = self.my_id
            st = self.st
            # options: connectivity without port forwarding, no telemetry
            opts = st.options()
            want_opts = {"urAccepted": -1, "crashReportingEnabled": False, "startBrowser": False,
                         "relaysEnabled": True, "natEnabled": True, "globalAnnounceEnabled": True,
                         "localAnnounceEnabled": True, "autoUpgradeIntervalH": 0,
                         "maxSendKbps": self.state.settings.get("upload_limit_kbps", 0),
                         "maxRecvKbps": self.state.settings.get("download_limit_kbps", 0)}
            diff = {k: v for k, v in want_opts.items() if opts.get(k) != v}
            if diff:
                st.patch_options(diff)
            own = st.device(me)
            if own and own.get("name") != self.my_name():
                st.patch_device(me, {"name": self.my_name()})

            # devices
            have_devices = {d["deviceID"]: d for d in st.devices()}
            want_ids = {bid for bid, b in self.state.buddies.items() if b["accepted"]}
            for bid in want_ids:
                b = self.state.buddies[bid]
                d = have_devices.get(bid)
                if d is None:
                    st.put_device({"deviceID": bid, "name": b["name"], "addresses": ["dynamic"],
                                   "compression": "metadata", "autoAcceptFolders": False, "paused": False})
                elif d.get("name") != b["name"] or d.get("paused"):
                    st.patch_device(bid, {"name": b["name"], "paused": False})
            for did in have_devices:
                if did != me and did not in want_ids:
                    st.delete_device(did)

            # folders
            want = self.desired_folders()
            have = {f["id"]: f for f in st.folders()}
            for fid, w in want.items():
                h = have.get(fid)
                if h is None:
                    self._mkdir(w)
                    st.put_folder(w)
                    self._ignores_set.pop(fid, None)
                    continue
                h = {**h, "_me": me}
                if h.get("type") == w["type"] == "receiveencrypted" and h.get("path") != w["path"]:
                    # a buddy's folder moved (renamed buddy/folder, or the pre-1.3 layout):
                    # move the encrypted files along instead of downloading them again
                    st.delete_folder(fid)
                    self._move_store(Path(h["path"]), Path(w["path"]))
                    st.put_folder(w)
                elif h.get("type") != w["type"] or h.get("path") != w["path"]:
                    # path/type change: drop the folder (and its index) and recreate
                    st.delete_folder(fid)
                    self._ignores_set.pop(fid, None)
                    self._mkdir(w)
                    st.put_folder(w)
                elif self._differs(h, w):
                    patch = dict(w)
                    patch["devices"] = w["devices"] + [{"deviceID": me}]
                    st.patch_folder(fid, patch)
            for fid in have:
                if (fid.startswith(CTL_PREFIX) or fid.startswith(DATA_PREFIX)) and fid not in want:
                    st.delete_folder(fid)
                    self._ignores_set.pop(fid, None)
            self.apply_ignores(want)

            # forget sources nobody uses
            used = {sid for b in self.state.buddies.values() for sid in b["sources"]}
            for sid in list(self.state.sources):
                if sid not in used:
                    del self.state.sources[sid]
            self.state.save()

    @staticmethod
    def _move_store(old: Path, new: Path):
        new.parent.mkdir(parents=True, exist_ok=True)
        if old.exists() and not new.exists():
            log.info("moving %s -> %s", old, new)
            shutil.move(str(old), str(new))
            # remove now-empty parents of the old location (old buddy folder, old layout)
            for parent in list(old.parents)[:2]:
                try:
                    leftovers = [p for p in parent.iterdir() if p.name != "README.txt"]
                    if not leftovers:
                        (parent / "README.txt").unlink(missing_ok=True)
                        parent.rmdir()
                except OSError:
                    break
        new.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def ignore_lines(path: str) -> list:
        root = Path(path).resolve()
        lines = ["(?d).DS_Store", "(?d)Thumbs.db", "(?d)@eaDir", "(?d).Trash-*"]
        excluded = [Path(config.DATA_DIR).resolve() / x for x in config.EXCLUDE]
        excluded += [Path(config.APP_DATA_DIR).resolve(), Path(config.RESTORE_DIR).resolve(),
                     Path(config.STORE_DIR).resolve(), Path(config.CONFIG_DIR).resolve()]
        for ex in excluded:
            if root in ex.parents:
                lines.append("/" + str(ex.relative_to(root)))
        return lines

    def apply_ignores(self, want: dict):
        for fid, w in want.items():
            if w["type"] == "sendreceive" and fid.startswith(CTL_PREFIX):
                # the control folder carries exactly two small JSON files – nothing else
                # (no symlinks, no extra files a buddy could use to fill the disk)
                bid = next(d["deviceID"] for d in w["devices"])
                lines = [f"!/{self.my_id}.json", f"!/{bid}.json", "*"]
            elif w["type"] == "sendonly":
                lines = self.ignore_lines(w["path"])
            else:
                continue
            if self._ignores_set.get(fid) != lines:
                self.st.set_ignores(fid, lines)
                self._ignores_set[fid] = lines

    @staticmethod
    def _mkdir(folder: dict):
        if folder["type"] in ("receiveencrypted", "receiveonly", "sendreceive"):
            Path(folder["path"]).mkdir(parents=True, exist_ok=True)

    # --------------------------------------------------------------- loop
    def accept_pending_folders(self):
        changed = False
        for bid, b in self.state.buddies.items():
            if not b["accepted"]:
                continue
            try:
                pending = self.st.pending_folders(bid)
            except SyncthingError:
                continue
            own_prefix = f"{DATA_PREFIX}{short(bid).lower()}-"
            for fid, info in pending.items():
                offer = (info.get("offeredBy") or {}).get(bid)
                if not offer or not fid.startswith(own_prefix) or len(fid) > 64:
                    continue  # a buddy may only offer folders named after its own device
                if fid in self.state.sources or any(fid in o.get("store_folders", {})
                                                    for oid, o in self.state.buddies.items() if oid != bid):
                    log.warning("refusing folder %s from %s: id already in use", fid, bid)
                    continue
                if len(b.get("store_folders", {})) >= MAX_FOLDERS_PER_BUDDY:
                    log.warning("refusing folder %s from %s: too many folders", fid, bid)
                    continue
                if not offer.get("receiveEncrypted"):
                    # Never store a buddy's data unencrypted.
                    log.warning("refusing unencrypted folder %s from %s", fid, bid)
                    continue
                with self.state.lock:
                    b.setdefault("store_folders", {})[fid] = {"label": offer.get("label") or fid,
                                                              "added_at": time.time()}
                    changed = True
        if changed:
            self.state.save()
        return changed

    def enforce_quotas(self):
        changed = False
        for bid, b in self.state.buddies.items():
            self.store_paths(bid)  # settles folder names before measuring
            root = self.store_root(bid)
            last = self._walked.get(bid, 0)
            if bid not in self.store_usage or time.time() - last > SIZE_WALK_SECONDS:
                # the whole buddy folder counts, leftovers included (only README.txt is ours)
                used = self.sizes.set_now(root) if root.exists() else 0
                readme = root / "README.txt"
                if readme.is_file() and not readme.is_symlink():
                    used = max(0, used - readme.stat().st_size)
                self._walked[bid] = time.time()
            else:
                used = self.store_usage[bid]
            self.store_usage[bid] = used
            if not b.get("store_folders"):
                continue
            their = self.read_ctl(bid)
            cap_gb = b["grant_gb"]
            if their.get("use_gb"):
                cap_gb = min(cap_gb, their["use_gb"])
            cap = cap_gb * GB
            paused = b["quota_paused"]
            if cap <= 0 or used > cap:
                new = True
            elif paused and used < cap * 0.97:
                new = False
            else:
                new = paused
            if new != paused:
                b["quota_paused"] = new
                changed = True
                self.state.log("quota_paused" if new else "quota_resumed", name=b["name"])
        if changed:
            self.state.save()
        return changed

    def track_backups(self):
        for bid, b in self.state.buddies.items():
            if not (b["accepted"] and b["wants_backup"] and b["sources"]):
                continue
            complete = True
            for sid in b["sources"]:
                if sid in b["restores"] or self.state.sources.get(sid, {}).get("paused"):
                    complete = False
                    continue
                try:
                    c = self.st.completion(sid, bid)
                except SyncthingError:
                    complete = False
                    continue
                if c.get("remoteState") not in ("valid", None) or c.get("completion", 0) < 100 or c.get("needBytes", 1) > 0:
                    complete = False
            if complete:
                if time.time() - b["last_backup_at"] > 3600:
                    self.state.log("backup_done", name=b["name"])
                b["last_backup_at"] = time.time()
        self.state.save()

    def tick(self):
        try:
            self.accept_pending_folders()
            self.enforce_quotas()
            self.reconcile()
            for bid, b in list(self.state.buddies.items()):
                if b["accepted"] and self.ctl_path(bid).exists():
                    self.write_ctl(bid)
                if b.get("store_folders"):
                    self.write_store_readme(bid)
            self.track_backups()
            self.last_error = ""
        except SyncthingError as exc:
            self.last_error = str(exc)
            log.warning("tick failed: %s", exc)
        except Exception:  # never let one bad input stop backups and quota checks
            self.last_error = "internal"
            log.exception("tick failed")
        self.loop_ran_at = time.time()

    # ------------------------------------------------------------- status
    def status(self) -> dict:
        me = self.my_id
        try:
            conns = self.st.connections()
        except SyncthingError:
            conns = {}
        try:
            pending_devices = self.st.pending_devices()
        except SyncthingError:
            pending_devices = {}
        try:
            online = self.st.discovery_ok()
        except SyncthingError:
            online = False
        try:
            disco = self.st.discovery()
        except SyncthingError:
            disco = {}
        now = time.time()
        for did, c in conns.items():
            out_b, in_b = c.get("outBytesTotal", 0) or 0, c.get("inBytesTotal", 0) or 0
            prev = self._rates.get(did)
            if prev and now - prev[2] >= 1:
                dt = now - prev[2]
                rate = (max(0, out_b - prev[0]) / dt, max(0, in_b - prev[1]) / dt)
                self._rates[did] = (out_b, in_b, now, *rate)
            elif not prev:
                self._rates[did] = (out_b, in_b, now, 0.0, 0.0)

        buddies = []
        for bid, b in self.state.buddies.items():
            their = self.read_ctl(bid)
            c = conns.get(bid, {})
            ctype = (c.get("type") or "")
            folders = []
            for sid in b["sources"]:
                src = self.state.sources.get(sid)
                if not src:
                    continue
                entry = {"id": sid, "label": src["label"], "path": src["path"],
                         "paused": bool(src.get("paused")), "size": self.sizes.get(Path(src["path"]))}
                if sid in b["restores"]:
                    r = b["restores"][sid]
                    try:
                        fs = self.st.folder_status(sid)
                        entry["restore"] = {**r, "globalBytes": fs.get("globalBytes", 0),
                                            "needBytes": fs.get("needBytes", 0), "state": fs.get("state", ""),
                                            "done": fs.get("globalBytes", 0) > 0 and fs.get("needBytes", 1) == 0
                                            and fs.get("state") == "idle"}
                    except SyncthingError:
                        entry["restore"] = {**r, "done": False}
                else:
                    try:
                        comp = self.st.completion(sid, bid)
                        entry["completion"] = comp.get("completion", 0)
                        entry["needBytes"] = comp.get("needBytes", 0)
                        entry["globalBytes"] = comp.get("globalBytes", 0)
                        entry["needItems"] = comp.get("needItems", 0)
                        entry["remoteState"] = comp.get("remoteState", "")
                        if entry["needBytes"] or entry["needItems"]:
                            entry["pending_files"] = [
                                {"name": f.get("name", ""), "size": f.get("size", 0)}
                                for f in self.st.remote_need(sid, bid, perpage=5)]
                    except SyncthingError:
                        entry["completion"] = None
                    try:
                        fs = self.st.folder_status(sid)
                        entry["state"] = fs.get("state", "")
                        entry["error"] = fs.get("error", "")
                    except SyncthingError:
                        pass
                    rs = ((their or {}).get("store_status") or {}).get(sid)
                    if rs:
                        entry["remote"] = rs
                folders.append(entry)
            if not b["accepted"]:
                phase = "pending_in"
            elif their:
                phase = "active"
            else:
                phase = "pending_out"
            total = sum(f.get("globalBytes") or 0 for f in folders)
            need = sum(f.get("needBytes") or 0 for f in folders)
            rate = self._rates.get(bid)
            d = disco.get(bid) or {}
            buddies.append({
                "id": bid, "short": short(bid), "name": b["name"], "phase": phase,
                "progress": {"total": total, "need": need,
                             "pct": (100.0 * (total - need) / total) if total else (100.0 if folders else 0.0),
                             "rate_out": rate[3] if rate else 0, "rate_in": rate[4] if rate else 0},
                "discovered": len(d.get("addresses") or []),
                "connected": bool(c.get("connected")),
                "connection": "relay" if "relay" in ctype else ("direct" if ctype else ""),
                "words": pair_words(me, bid),
                "mine": {k: b[k] for k in ("wants_backup", "request_gb", "use_gb", "keep_days", "grant_gb",
                                            "last_backup_at", "quota_paused")},
                "theirs": {k: their.get(k) for k in ("name", "grant_gb", "wants_backup", "request_gb", "use_gb",
                                                       "keep_days", "usage_bytes", "over_quota", "updated_at")} if their else None,
                "store_used": self.store_usage.get(bid, 0),
                "store_path": str(self.store_root(bid)),
                "store_detail": [{"label": p.name, "path": str(p), "size": self.sizes.get(p),
                                  "paused": bool(b["quota_paused"])} for p in self.store_paths(bid).values()],
                "store_folders": len(b.get("store_folders", {})),
                "folders": folders,
            })
        incoming = []
        for did, info in pending_devices.items():
            if did in self.state.buddies and self.state.buddies[did]["accepted"]:
                continue
            incoming.append({"id": did, "short": short(did), "name": info.get("name") or short(did),
                             "address": info.get("address", ""), "time": info.get("time", ""),
                             "words": pair_words(me, did)})
        return {
            "me": {"id": me, "short": short(me), "name": self.my_name(), "online": online,
                   "version": config.APP_VERSION},
            "update": {"rolled_back_from": (Path(os.environ.get("BB_APP_ROOT", "/app")) / "rolled-back").read_text().strip()
                       if (Path(os.environ.get("BB_APP_ROOT", "/app")) / "rolled-back").exists() else ""},
            "settings": self.state.settings,
            "buddies": buddies,
            "incoming": incoming,
            "events": self.state.data["events"][:20],
            "error": self.last_error,
            "data_dir": str(Path(config.DATA_DIR).resolve()),
            "free_store_bytes": shutil.disk_usage(config.STORE_DIR).free if Path(config.STORE_DIR).exists() else None,
            "paths": {"store": str(config.STORE_DIR), "restore": str(config.RESTORE_DIR), "app": str(config.APP_DATA_DIR)},
        }
