"""Persistent app state (buddies, quotas, encryption passwords).

Stored as JSON in /config/state.json with permissions 0600. This file holds the
encryption passwords for your data at your buddies, so it is also what the
recovery kit protects.
"""
import json
import os
import threading
import time
from copy import deepcopy
from pathlib import Path

from . import config

_lock = threading.RLock()

DEFAULT = {
    "version": 1,
    "settings": {
        "name": "",
        "upload_limit_kbps": 0,
        "download_limit_kbps": 0,
        "safe_mode": False,       # set after a recovery-kit import: own backups stay paused
        "kit_downloaded": False,
        "share_folder_names": True,
        "auto_update": False,        # install new GitHub releases without asking  # buddies see your folder names (e.g. "Photos"); file names stay encrypted
    },
    # deviceID -> buddy record, see new_buddy()
    "buddies": {},
    # folder id -> {"id", "path", "label"}; data on this NAS that is backed up
    "sources": {},
    "events": [],
}


def new_buddy(device_id: str, name: str) -> dict:
    return {
        "id": device_id,
        "name": name,
        "added_at": time.time(),
        "accepted": False,        # I added this device to Syncthing (pairing done from my side)
        "wants_backup": False,    # I want to back up my data at this buddy
        "request_gb": 0,          # storage I asked for
        "use_gb": 0,              # storage I choose to use, within their grant
        "keep_days": config.DEFAULT_KEEP_DAYS,
        "grant_gb": 0,            # storage I give this buddy on my NAS
        "password": "",           # encryption password for MY data stored at this buddy
        "sources": [],            # source folder ids I back up to this buddy
        "last_backup_at": 0,
        "restores": {},           # folder id -> {"target", "started_at", "done"}
        "quota_paused": False,    # their data at my place is paused for being over quota
        "store_folders": {},      # folder id -> {"label"}; their encrypted folders kept here
    }


class State:
    def __init__(self, path: Path = None):
        self.path = Path(path or config.STATE_FILE)
        self.data = deepcopy(DEFAULT)
        self.load()

    def load(self):
        with _lock:
            if self.path.exists():
                with open(self.path, "r", encoding="utf-8") as fh:
                    loaded = json.load(fh)
                merged = deepcopy(DEFAULT)
                merged.update(loaded)
                merged["settings"] = {**DEFAULT["settings"], **loaded.get("settings", {})}
                for bid, b in merged["buddies"].items():
                    merged["buddies"][bid] = {**new_buddy(bid, b.get("name", "")), **b}
                self.data = merged

    def save(self):
        with _lock:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            tmp = self.path.with_suffix(".tmp")
            fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                json.dump(self.data, fh, indent=2)
            os.replace(tmp, self.path)

    def replace(self, data: dict):
        with _lock:
            self.data = data
            self.save()
            self.load()

    @property
    def lock(self):
        return _lock

    @property
    def settings(self) -> dict:
        return self.data["settings"]

    @property
    def buddies(self) -> dict:
        return self.data["buddies"]

    @property
    def sources(self) -> dict:
        return self.data["sources"]

    def log(self, kind: str, **params):
        with _lock:
            self.data["events"].insert(0, {"t": time.time(), "kind": kind, "params": params})
            del self.data["events"][100:]
            self.save()
