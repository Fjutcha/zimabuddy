"""A small in-memory imitation of the Syncthing REST API with a simulated network.

Only for tests. Each node lives under /<node>/rest/... . A background tick
simulates pairing (pending devices/folders), connections and transfers,
including "receive encrypted" folders where the receiving side only gets
scrambled names and contents.
"""
import base64
import copy
import hashlib
import json
import os
import random
import re
import shutil
import threading
import time
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse

ALPH = "ABCDEFGHIJKLMNOPQRSTUVWXYZ234567"
ID_RE = re.compile(r"^[A-Z2-7]{7}(-[A-Z2-7]{7}){7}$")


def new_id():
    return "-".join("".join(random.choice(ALPH) for _ in range(7)) for _ in range(8))


def xor(data: bytes, key: str) -> bytes:
    k = hashlib.sha256(key.encode()).digest()
    return bytes(b ^ k[i % len(k)] for i, b in enumerate(data))


def walk_files(root: Path):
    out = {}
    if not root.exists():
        return out
    for dirpath, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if not d.startswith(".st")]
        for f in files:
            if f.startswith(".st") or f.endswith(".tmp"):
                continue
            p = Path(dirpath) / f
            out[str(p.relative_to(root))] = p
    return out


class Node:
    def __init__(self, name):
        self.name = name
        self.id = new_id()
        self.config = {
            "version": 51,
            "folders": [],
            "devices": [{"deviceID": self.id, "name": name, "addresses": ["dynamic"], "paused": False}],
            "options": {"urAccepted": 0, "relaysEnabled": True, "natEnabled": True, "globalAnnounceEnabled": True,
                        "localAnnounceEnabled": True, "crashReportingEnabled": True, "startBrowser": True,
                        "autoUpgradeIntervalH": 12, "maxSendKbps": 0, "maxRecvKbps": 0},
            "remoteIgnoredDevices": [],
            "gui": {}, "ldap": {}, "defaults": {},
        }
        self.pending_devices = {}
        self.pending_folders = {}  # fid -> {"offeredBy": {dev: {...}}}

    def dev(self, did):
        return next((d for d in self.config["devices"] if d["deviceID"] == did), None)

    def folder(self, fid):
        return next((f for f in self.config["folders"] if f["id"] == fid), None)

    def shares(self, f, did):
        return any(d["deviceID"] == did for d in f.get("devices", []))

    def password_for(self, f, did):
        for d in f.get("devices", []):
            if d["deviceID"] == did:
                return d.get("encryptionPassword", "")
        return ""


class Net:
    def __init__(self):
        self.budget = 0
        self.traffic = {}  # (from, to) -> bytes
        self.nodes = {}
        self.lock = threading.RLock()
        self.relay_mode = True

    def add(self, name):
        n = Node(name)
        self.nodes[name] = n
        return n

    def by_id(self, did):
        return next((n for n in self.nodes.values() if n.id == did), None)

    def connected(self, a: Node, b: Node):
        da, db = a.dev(b.id), b.dev(a.id)
        return bool(da and db and not da.get("paused") and not db.get("paused"))

    def tick(self):
        with self.lock:
            self.budget = int(os.environ.get("FAKE_RATE", "0")) or 1 << 60
            nodes = list(self.nodes.values())
            for a in nodes:
                for b in nodes:
                    if a is b:
                        continue
                    # pairing: a knows b, b doesn't know a -> pending on b
                    if a.dev(b.id) and not b.dev(a.id):
                        if not any(x["deviceID"] == a.id for x in b.config["remoteIgnoredDevices"]):
                            b.pending_devices.setdefault(a.id, {"time": time.strftime("%Y-%m-%dT%H:%M:%SZ"),
                                                                "name": a.dev(a.id)["name"],
                                                                "address": "relay://1.2.3.4:22067"})
                    if b.dev(a.id):
                        b.pending_devices.pop(a.id, None)
                    if not self.connected(a, b):
                        continue
                    for f in a.config["folders"]:
                        if not a.shares(f, b.id):
                            continue
                        fb = b.folder(f["id"])
                        if fb is None:
                            b.pending_folders.setdefault(f["id"], {"offeredBy": {}})["offeredBy"][a.id] = {
                                "time": "now", "label": f.get("label", ""),
                                "receiveEncrypted": bool(a.password_for(f, b.id)), "remoteEncrypted": False}
                            continue
                        b.pending_folders.pop(f["id"], None)
                        if not b.shares(fb, a.id):
                            continue
                        self.sync(a, f, b, fb)

    def sync(self, a, fa, b, fb):
        if fa.get("paused") or fb.get("paused"):
            return
        ta, tb = fa["type"], fb["type"]
        pw = a.password_for(fa, b.id)
        if ta in ("sendonly", "sendreceive") and tb == "receiveencrypted" and pw:
            src = Path(fa["path"])
            if not (src / ".stfolder").exists():
                return  # Syncthing refuses to run a folder whose marker is missing
            dst = Path(fb["path"])
            dst.mkdir(parents=True, exist_ok=True)
            want = {}
            for rel, p in walk_files(src).items():
                name = hashlib.sha256((pw + rel).encode()).hexdigest()[:24] + ".enc"
                want[name] = (rel, p)
            for name, (rel, p) in want.items():
                if (dst / name).exists() and self.budget <= 0:
                    continue
                if self.budget <= 0:
                    break
                blob = json.dumps({"n": base64.b64encode(xor(rel.encode(), pw)).decode(),
                                   "d": base64.b64encode(xor(p.read_bytes(), pw)).decode()})
                target = dst / name
                if not target.exists() or target.read_text() != blob:
                    if target.exists() and fb.get("versioning", {}).get("type"):
                        (dst / ".stversions").mkdir(exist_ok=True)
                        shutil.copy2(target, dst / ".stversions" / f"{name}~{int(time.time()*1000)}")
                    target.write_text(blob)
                    self.budget -= p.stat().st_size
                    key = (a.id, b.id)
                    self.traffic[key] = self.traffic.get(key, 0) + p.stat().st_size
            for rel, p in walk_files(dst).items():
                if rel not in want:
                    if fb.get("versioning", {}).get("type"):
                        (dst / ".stversions").mkdir(exist_ok=True)
                        shutil.move(str(p), dst / ".stversions" / f"{rel}~{int(time.time()*1000)}")
                    else:
                        p.unlink()
        elif ta == "receiveencrypted" and tb == "receiveonly":
            pw = b.password_for(fb, a.id)
            src, dst = Path(fa["path"]), Path(fb["path"])
            dst.mkdir(parents=True, exist_ok=True)
            for rel, p in walk_files(src).items():
                obj = json.loads(p.read_text())
                name = xor(base64.b64decode(obj["n"]), pw).decode(errors="replace")
                data = xor(base64.b64decode(obj["d"]), pw)
                out = dst / name
                out.parent.mkdir(parents=True, exist_ok=True)
                if not out.exists() or out.read_bytes() != data:
                    out.write_bytes(data)
        elif ta == "sendreceive" and tb == "sendreceive":
            src, dst = Path(fa["path"]), Path(fb["path"])
            dst.mkdir(parents=True, exist_ok=True)
            for rel, p in walk_files(src).items():
                q = dst / rel
                if not q.exists() or p.stat().st_mtime > q.stat().st_mtime + 0.001:
                    q.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(p, q)

    def completion(self, a: Node, fid: str, did: str):
        b = self.by_id(did)
        fa = a.folder(fid)
        fb = b.folder(fid) if b else None
        if not fa or not fb or not self.connected(a, b):
            return {"completion": 0, "needBytes": 1, "remoteState": "unknown" if not fb else "valid"}
        if fb.get("paused"):
            return {"completion": 0, "needBytes": 1, "remoteState": "paused"}
        pw = a.password_for(fa, did)
        src, dst = walk_files(Path(fa["path"])), walk_files(Path(fb["path"]))
        total = sum(p.stat().st_size for p in src.values()) or 1
        have = 0
        for rel, p in src.items():
            name = hashlib.sha256((pw + rel).encode()).hexdigest()[:24] + ".enc"
            if name in dst:
                have += p.stat().st_size
        pct = 100.0 if have >= total or not src else 100.0 * have / total
        return {"completion": pct, "needBytes": total - have if src else 0, "globalBytes": total if src else 0,
                "needItems": sum(1 for rel in src if hashlib.sha256((pw + rel).encode()).hexdigest()[:24] + ".enc" not in dst),
                "remoteState": "valid"}

    def remote_need(self, a: Node, fid: str, did: str):
        b = self.by_id(did)
        fa, fb = a.folder(fid), (b.folder(fid) if b else None)
        if not fa or not fb:
            return []
        pw = a.password_for(fa, did)
        dst = walk_files(Path(fb["path"]))
        return [{"name": rel, "size": p.stat().st_size} for rel, p in walk_files(Path(fa["path"])).items()
                if hashlib.sha256((pw + rel).encode()).hexdigest()[:24] + ".enc" not in dst]

    def db_status(self, a: Node, fid: str):
        f = a.folder(fid)
        if not f:
            raise HTTPException(404)
        if f["type"] == "receiveonly":
            peers = [d["deviceID"] for d in f["devices"] if d["deviceID"] != a.id]
            b = self.by_id(peers[0]) if peers else None
            fb = b.folder(fid) if b else None
            if not fb:
                return {"globalBytes": 0, "needBytes": 0, "state": "idle"}
            pw = a.password_for(f, b.id)
            total, need = 0, 0
            local = Path(f["path"])
            for rel, p in walk_files(Path(fb["path"])).items():
                obj = json.loads(p.read_text())
                name = xor(base64.b64decode(obj["n"]), pw).decode(errors="replace")
                size = len(base64.b64decode(obj["d"]))
                total += size
                if not (local / name).exists():
                    need += size
            return {"globalBytes": total, "needBytes": need, "state": "idle" if need == 0 else "syncing"}
        size = sum(p.stat().st_size for p in walk_files(Path(f["path"])).values())
        return {"globalBytes": size, "needBytes": 0, "state": "idle"}


NET = Net()
app = FastAPI()
API_KEY = "test-key"


def node(name: str) -> Node:
    n = NET.nodes.get(name)
    if not n:
        raise HTTPException(404, "no node")
    return n


def prepare_folder(n: Node, f: dict):
    f.setdefault("devices", [])
    if not any(d["deviceID"] == n.id for d in f["devices"]):
        f["devices"].append({"deviceID": n.id, "encryptionPassword": ""})
    for d in f["devices"]:
        d.setdefault("encryptionPassword", "")
    if f["type"] in ("sendonly", "sendreceive", "receiveonly"):
        p = Path(f["path"])
        try:
            p.mkdir(parents=True, exist_ok=True)
            (p / ".stfolder").mkdir(exist_ok=True)
        except OSError:
            pass
    return f


@app.middleware("http")
async def auth(request: Request, call_next):
    if request.headers.get("x-api-key") != API_KEY:
        return JSONResponse({"error": "forbidden"}, status_code=403)
    with NET.lock:
        return await call_next(request)


@app.get("/{n}/rest/system/ping")
def ping(n: str):
    node(n)
    return {"ping": "pong"}


@app.get("/{n}/rest/system/status")
def sys_status(n: str):
    nd = node(n)
    return {"myID": nd.id, "discoveryStatus": {"global@v4": {"error": None}},
            "connectionServiceStatus": {"dynamic+https://relays.syncthing.net/endpoint": {"error": None}}}


@app.get("/{n}/rest/system/version")
def sys_version(n: str):
    return {"version": "v2.0.9-fake"}


@app.get("/{n}/rest/system/connections")
def sys_conns(n: str):
    a = node(n)
    out = {}
    for b in NET.nodes.values():
        if b is a or not a.dev(b.id):
            continue
        c = NET.connected(a, b)
        out[b.id] = {"connected": c, "paused": False, "outBytesTotal": NET.traffic.get((a.id, b.id), 0),
                     "inBytesTotal": NET.traffic.get((b.id, a.id), 0), "type": "relay-client" if c and NET.relay_mode else ("tcp-client" if c else ""),
                     "address": "relay://1.2.3.4" if c else ""}
    return {"connections": out}


@app.get("/{n}/rest/svc/deviceid")
def svc_devid(n: str, id: str):
    s = id.strip().upper().replace(" ", "")
    if ID_RE.match(s):
        return {"id": s}
    return {"error": "incorrect length"}


@app.get("/{n}/rest/config")
def cfg_get(n: str):
    return copy.deepcopy(node(n).config)


@app.put("/{n}/rest/config")
async def cfg_put(n: str, request: Request):
    nd = node(n)
    nd.config = await request.json()
    return {}


@app.get("/{n}/rest/config/options")
def opt_get(n: str):
    return node(n).config["options"]


@app.patch("/{n}/rest/config/options")
async def opt_patch(n: str, request: Request):
    node(n).config["options"].update(await request.json())
    return {}


@app.get("/{n}/rest/config/devices")
def devs(n: str):
    return node(n).config["devices"]


@app.get("/{n}/rest/config/devices/{did}")
def dev_get(n: str, did: str):
    d = node(n).dev(did)
    if not d:
        raise HTTPException(404, "No device with given ID")
    return d


@app.put("/{n}/rest/config/devices/{did}")
async def dev_put(n: str, did: str, request: Request):
    nd = node(n)
    body = await request.json()
    nd.config["devices"] = [d for d in nd.config["devices"] if d["deviceID"] != did] + [body]
    nd.pending_devices.pop(did, None)
    return {}


@app.patch("/{n}/rest/config/devices/{did}")
async def dev_patch(n: str, did: str, request: Request):
    d = node(n).dev(did)
    if not d:
        raise HTTPException(404)
    d.update(await request.json())
    return {}


@app.delete("/{n}/rest/config/devices/{did}")
def dev_del(n: str, did: str):
    nd = node(n)
    nd.config["devices"] = [d for d in nd.config["devices"] if d["deviceID"] != did]
    for f in nd.config["folders"]:
        f["devices"] = [d for d in f["devices"] if d["deviceID"] != did]
    return {}


@app.get("/{n}/rest/config/folders")
def folders(n: str):
    return node(n).config["folders"]


@app.get("/{n}/rest/config/folders/{fid}")
def folder_get(n: str, fid: str):
    f = node(n).folder(fid)
    if not f:
        raise HTTPException(404, "No folder with given ID")
    return f


@app.put("/{n}/rest/config/folders/{fid}")
async def folder_put(n: str, fid: str, request: Request):
    nd = node(n)
    body = prepare_folder(nd, await request.json())
    nd.config["folders"] = [f for f in nd.config["folders"] if f["id"] != fid] + [body]
    nd.pending_folders.pop(fid, None)
    return {}


@app.patch("/{n}/rest/config/folders/{fid}")
async def folder_patch(n: str, fid: str, request: Request):
    nd = node(n)
    f = nd.folder(fid)
    if not f:
        raise HTTPException(404)
    f.update(await request.json())
    prepare_folder(nd, f)
    return {}


@app.delete("/{n}/rest/config/folders/{fid}")
def folder_del(n: str, fid: str):
    nd = node(n)
    nd.config["folders"] = [f for f in nd.config["folders"] if f["id"] != fid]
    return {}


@app.get("/{n}/rest/cluster/pending/devices")
def pend_devs(n: str):
    return node(n).pending_devices


@app.delete("/{n}/rest/cluster/pending/devices")
def pend_dev_del(n: str, device: str):
    node(n).pending_devices.pop(device, None)
    return {}


@app.get("/{n}/rest/cluster/pending/folders")
def pend_folders(n: str, device: str):
    nd = node(n)
    return {fid: {"offeredBy": {k: v for k, v in info["offeredBy"].items() if k == device}}
            for fid, info in nd.pending_folders.items() if device in info["offeredBy"]}


@app.get("/{n}/rest/db/completion")
def db_completion(n: str, folder: str, device: str):
    return NET.completion(node(n), folder, device)


@app.get("/{n}/rest/db/status")
def db_status(n: str, folder: str):
    return NET.db_status(node(n), folder)


IGNORES = {}


@app.post("/{n}/rest/db/ignores")
async def db_ignores_set(n: str, folder: str, request: Request):
    IGNORES[(n, folder)] = (await request.json())["ignore"]
    return {"ignore": IGNORES[(n, folder)]}


@app.get("/{n}/rest/db/ignores")
def db_ignores_get(n: str, folder: str):
    return {"ignore": IGNORES.get((n, folder), [])}


@app.get("/{n}/rest/db/remoteneed")
def db_remoteneed(n: str, folder: str, device: str, page: int = 1, perpage: int = 5):
    return {"files": NET.remote_need(node(n), folder, device)[:perpage], "page": page, "perpage": perpage}


@app.get("/{n}/rest/folder/errors")
def folder_errors(n: str, folder: str, page: int = 1, perpage: int = 20):
    return {"folder": folder, "errors": [], "page": page, "perpage": perpage}


@app.get("/{n}/rest/system/discovery")
def discovery(n: str):
    a = node(n)
    return {b.id: {"addresses": ["relay://1.2.3.4:22067"], "when": "now"} for b in NET.nodes.values() if b is not a}


@app.post("/{n}/rest/system/{action}")
def pause_resume(n: str, action: str, device: str = ""):
    d = node(n).dev(device)
    if d and action in ("pause", "resume"):
        d["paused"] = action == "pause"
    return {}


@app.post("/{n}/rest/db/scan")
def db_scan(n: str, folder: str):
    return {}


def run_ticker(interval=0.3):
    def loop():
        while True:
            try:
                NET.tick()
            except Exception as exc:  # keep the simulation running
                print("tick error", exc)
            time.sleep(interval)
    threading.Thread(target=loop, daemon=True).start()


@app.on_event("startup")
def _start():
    for name in os.environ.get("FAKE_NODES", "a,b").split(","):
        NET.add(name)
    run_ticker()


@app.get("/_nodes")
def nodes_info():
    return {k: v.id for k, v in NET.nodes.items()}
