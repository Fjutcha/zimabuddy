"""Login for the web UI.

The UI can export the recovery kit (all keys), install updates (code) and
pair devices, so it is protected by a password from the first start on.

- password: scrypt hash in /config/auth.json (or BB_UI_PASSWORD from the compose file)
- session:  HMAC-signed cookie (HttpOnly, SameSite=Strict); changing the password
            logs out every session
- first start: the password can be set without further checks for 30 minutes;
            after that a one-time setup code from /config/setup-code.txt is needed,
            so nobody else in the network can claim an unconfigured app later
- brute force: a few wrong attempts per address lock it for a while
"""
import base64
import hashlib
import hmac
import json
import os
import secrets
import threading
import time
from pathlib import Path

from . import config

AUTH_FILE = config.CONFIG_DIR / "auth.json"
KEY_FILE = config.CONFIG_DIR / "session.key"
CODE_FILE = config.CONFIG_DIR / "setup-code.txt"
COOKIE = "bb_session"
SESSION_DAYS = 30
OPEN_SETUP_SECONDS = 30 * 60
MIN_PASSWORD = 8

_lock = threading.Lock()
_fails = {}  # ip -> [count, locked_until]
FIRST_FILE = config.CONFIG_DIR / ".first-start"


def _write_private(path: Path, data: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as fh:
        fh.write(data)
    os.replace(tmp, path)


def _hash(password: str, salt: bytes) -> bytes:
    return hashlib.scrypt(password.encode("utf-8"), salt=salt, n=2 ** 15, r=8, p=1, maxmem=64 * 1024 * 1024, dklen=32)


def _record() -> dict:
    if config.UI_PASSWORD:
        salt = hashlib.sha256(b"bb-env-salt" + _secret()).digest()[:16]
        return {"salt": base64.b64encode(salt).decode(), "hash": base64.b64encode(_hash(config.UI_PASSWORD, salt)).decode(),
                "env": True}
    try:
        return json.loads(AUTH_FILE.read_text())
    except (OSError, ValueError):
        return {}


def _secret() -> bytes:
    with _lock:
        if KEY_FILE.exists():
            return base64.b64decode(KEY_FILE.read_text().strip())
        key = secrets.token_bytes(32)
        _write_private(KEY_FILE, base64.b64encode(key).decode())
        return key


def configured() -> bool:
    return bool(_record().get("hash"))


def from_env() -> bool:
    return bool(config.UI_PASSWORD)


def setup_code() -> str:
    """One-time code for setting the first password after the open window."""
    if not CODE_FILE.exists():
        _write_private(CODE_FILE, "".join(secrets.choice("ABCDEFGHJKLMNPQRSTUVWXYZ23456789") for _ in range(8)) + "\n")
    return CODE_FILE.read_text().strip()


def _first_start() -> float:
    try:
        return float(FIRST_FILE.read_text().strip())
    except (OSError, ValueError):
        now = time.time()
        _write_private(FIRST_FILE, str(now))
        return now


def start_setup_window():
    _first_start()


def setup_needs_code() -> bool:
    return time.time() - _first_start() > OPEN_SETUP_SECONDS


def set_password(password: str):
    if len(password or "") < MIN_PASSWORD:
        raise ValueError("err_password_short")
    salt = secrets.token_bytes(16)
    _write_private(AUTH_FILE, json.dumps({"salt": base64.b64encode(salt).decode(),
                                          "hash": base64.b64encode(_hash(password, salt)).decode(),
                                          "set_at": time.time()}))
    CODE_FILE.unlink(missing_ok=True)


def check_password(password: str) -> bool:
    rec = _record()
    if not rec.get("hash"):
        return False
    want = base64.b64decode(rec["hash"])
    got = _hash(password or "", base64.b64decode(rec["salt"]))
    return hmac.compare_digest(want, got)


def _fingerprint() -> str:
    # bound to the current password: changing it invalidates every session
    return hashlib.sha256((_record().get("hash") or "").encode()).hexdigest()[:16]


def make_session() -> str:
    expires = int(time.time()) + SESSION_DAYS * 86400
    body = f"{expires}.{_fingerprint()}.{secrets.token_hex(8)}"
    sig = hmac.new(_secret(), body.encode(), hashlib.sha256).hexdigest()
    return f"{body}.{sig}"


REVOKED_FILE = config.CONFIG_DIR / "revoked-sessions.json"


def _revoked() -> dict:
    try:
        data = json.loads(REVOKED_FILE.read_text())
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def revoke(token: str):
    """Logging out ends this session on the server too, not only in the browser."""
    if not valid_session(token):
        return
    expires, _fp, nonce, _sig = token.split(".")
    with _lock:
        data = {n: e for n, e in _revoked().items() if e > time.time()}
        data[nonce] = int(expires)
        _write_private(REVOKED_FILE, json.dumps(data))


def valid_session(token: str) -> bool:
    try:
        expires, fp, nonce, sig = (token or "").split(".")
    except ValueError:
        return False
    body = f"{expires}.{fp}.{nonce}"
    good = hmac.new(_secret(), body.encode(), hashlib.sha256).hexdigest()
    return (hmac.compare_digest(good, sig) and int(expires) > time.time()
            and hmac.compare_digest(fp, _fingerprint()) and nonce not in _revoked())


def throttled(ip: str) -> float:
    """Seconds this address still has to wait, 0 if it may try."""
    with _lock:
        count, until = _fails.get(ip, (0, 0))
        return max(0.0, until - time.time())


def register_attempt(ip: str, ok: bool):
    with _lock:
        if ok:
            _fails.pop(ip, None)
            return
        count, _until = _fails.get(ip, (0, 0))
        count += 1
        lock = 0 if count < 5 else min(900, 30 * 2 ** (count - 5))
        _fails[ip] = (count, time.time() + lock)
        if len(_fails) > 10000:
            # forget only addresses that are not locked right now
            for key in [k for k, (_c, u) in _fails.items() if u < time.time()]:
                del _fails[key]
