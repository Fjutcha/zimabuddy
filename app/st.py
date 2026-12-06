"""Syncthing process management and a small REST client.

Syncthing does the transport: device IDs, TLS between devices, global
discovery, NAT traversal and the public relay pool. Its GUI/API only listens on
localhost inside the container.
"""
import logging
import os
import secrets
import subprocess
import time
from pathlib import Path

import httpx

from . import config

log = logging.getLogger("buddy.st")


class SyncthingError(RuntimeError):
    pass


class SyncthingProcess:
    def __init__(self):
        self.proc = None
        self.api_key = None
        self.url = None

    def _api_key(self) -> str:
        key_file = config.CONFIG_DIR / "syncthing.apikey"
        if key_file.exists():
            return key_file.read_text().strip()
        key = secrets.token_urlsafe(32)
        key_file.parent.mkdir(parents=True, exist_ok=True)
        fd = os.open(key_file, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w") as fh:
            fh.write(key)
        return key

    def start(self):
        if config.EXTERNAL_SYNCTHING_URL:
            self.url = config.EXTERNAL_SYNCTHING_URL.rstrip("/")
            self.api_key = config.EXTERNAL_SYNCTHING_KEY
            return
        self.api_key = self._api_key()
        self.url = f"http://{config.SYNCTHING_GUI}"
        config.SYNCTHING_HOME.mkdir(parents=True, exist_ok=True)
        env = dict(os.environ, STNOUPGRADE="1", STNODEFAULTFOLDER="1")
        cmd = [
            config.SYNCTHING_BIN, "serve",
            "--home", str(config.SYNCTHING_HOME),
            "--no-browser", "--no-upgrade", "--no-restart",
            "--gui-address", self.url,
            "--gui-apikey", self.api_key,
            "--log-file", str(config.SYNCTHING_HOME / "syncthing.log"),
        ]
        log.info("starting syncthing")
        self.proc = subprocess.Popen(cmd, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)

    def alive(self) -> bool:
        return self.proc is None or self.proc.poll() is None

    def ensure_running(self):
        if self.proc is not None and self.proc.poll() is not None:
            log.warning("syncthing exited with %s, restarting", self.proc.returncode)
            self.start()

    def stop(self):
        if self.proc and self.proc.poll() is None:
            self.proc.terminate()
            try:
                self.proc.wait(timeout=20)
            except subprocess.TimeoutExpired:
                self.proc.kill()
        self.proc = None


class Syncthing:
    def __init__(self, url: str, api_key: str):
        self.client = httpx.Client(base_url=url, headers={"X-API-Key": api_key}, timeout=30)

    def _req(self, method: str, path: str, **kw):
        try:
            r = self.client.request(method, path, **kw)
        except httpx.HTTPError as exc:
            raise SyncthingError(f"{method} {path}: {exc}") from exc
        if r.status_code >= 400:
            raise SyncthingError(f"{method} {path}: {r.status_code} {r.text.strip()}")
        if r.headers.get("content-type", "").startswith("application/json") and r.content:
            return r.json()
        return r.text

    def get(self, path, **params):
        return self._req("GET", path, params=params or None)

    def wait_ready(self, timeout: float = 90):
        end = time.time() + timeout
        while time.time() < end:
            try:
                self.get("/rest/system/ping")
                return
            except SyncthingError:
                time.sleep(1)
        raise SyncthingError("Syncthing did not start in time")

    # --- info -------------------------------------------------------------
    def my_id(self) -> str:
        return self.get("/rest/system/status")["myID"]

    def version(self) -> str:
        return self.get("/rest/system/version").get("version", "")

    def connections(self) -> dict:
        return self.get("/rest/system/connections").get("connections", {})

    def discovery_ok(self) -> bool:
        st = self.get("/rest/system/status")
        disc = st.get("discoveryStatus") or {}
        relays = st.get("connectionServiceStatus") or {}
        ok_disc = any(not v.get("error") for v in disc.values()) if disc else False
        ok_rel = any(k.startswith("dynamic+") and not v.get("error") for k, v in relays.items())
        return ok_disc or ok_rel

    # --- config -----------------------------------------------------------
    def devices(self) -> list:
        return self.get("/rest/config/devices")

    def device(self, device_id: str):
        try:
            return self.get(f"/rest/config/devices/{device_id}")
        except SyncthingError:
            return None

    def put_device(self, dev: dict):
        self._req("PUT", f"/rest/config/devices/{dev['deviceID']}", json=dev)

    def patch_device(self, device_id: str, patch: dict):
        self._req("PATCH", f"/rest/config/devices/{device_id}", json=patch)

    def delete_device(self, device_id: str):
        self._req("DELETE", f"/rest/config/devices/{device_id}")

    def folders(self) -> list:
        return self.get("/rest/config/folders")

    def folder(self, folder_id: str):
        try:
            return self.get(f"/rest/config/folders/{folder_id}")
        except SyncthingError:
            return None

    def put_folder(self, folder: dict):
        self._req("PUT", f"/rest/config/folders/{folder['id']}", json=folder)

    def patch_folder(self, folder_id: str, patch: dict):
        self._req("PATCH", f"/rest/config/folders/{folder_id}", json=patch)

    def delete_folder(self, folder_id: str):
        self._req("DELETE", f"/rest/config/folders/{folder_id}")

    def options(self) -> dict:
        return self.get("/rest/config/options")

    def patch_options(self, patch: dict):
        self._req("PATCH", "/rest/config/options", json=patch)

    def full_config(self) -> dict:
        return self.get("/rest/config")

    def put_full_config(self, cfg: dict):
        self._req("PUT", "/rest/config", json=cfg)

    # --- pending ----------------------------------------------------------
    def pending_devices(self) -> dict:
        return self.get("/rest/cluster/pending/devices") or {}

    def delete_pending_device(self, device_id: str):
        self._req("DELETE", "/rest/cluster/pending/devices", params={"device": device_id})

    def pending_folders(self, device_id: str) -> dict:
        return self.get("/rest/cluster/pending/folders", device=device_id) or {}

    # --- status -----------------------------------------------------------
    def folder_status(self, folder_id: str) -> dict:
        return self.get("/rest/db/status", folder=folder_id)

    def completion(self, folder_id: str, device_id: str) -> dict:
        return self.get("/rest/db/completion", folder=folder_id, device=device_id)

    def set_ignores(self, folder_id: str, lines: list):
        self._req("POST", "/rest/db/ignores", params={"folder": folder_id}, json={"ignore": lines})

    def remote_need(self, folder_id: str, device_id: str, perpage: int = 5) -> list:
        res = self.get("/rest/db/remoteneed", folder=folder_id, device=device_id, page=1, perpage=perpage)
        return res.get("files") or [] if isinstance(res, dict) else []

    def folder_errors(self, folder_id: str) -> list:
        res = self.get("/rest/folder/errors", folder=folder_id, page=1, perpage=20)
        return res.get("errors") or [] if isinstance(res, dict) else []

    def discovery(self) -> dict:
        return self.get("/rest/system/discovery") or {}

    def reconnect(self, device_id: str):
        self._req("POST", "/rest/system/pause", params={"device": device_id})
        time.sleep(1)
        self._req("POST", "/rest/system/resume", params={"device": device_id})

    def scan(self, folder_id: str):
        self._req("POST", "/rest/db/scan", params={"folder": folder_id})

    def validate_id(self, device_id: str) -> str:
        res = self.get("/rest/svc/deviceid", id=device_id)
        if "error" in res:
            raise ValueError(res["error"])
        return res["id"]


def cert_paths() -> tuple:
    home = Path(config.SYNCTHING_HOME)
    return home / "cert.pem", home / "key.pem"
