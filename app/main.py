"""Buddy Backup – web app and API."""
import io
import ipaddress
import logging
import os
import secrets
import shutil
import threading
import time
from contextlib import asynccontextmanager
from pathlib import Path

import qrcode
import qrcode.image.svg
from fastapi import Body, FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles

from . import auth, config, kit, updater
import release
from release import ReleaseError
from .engine import Engine, UserError
from .st import Syncthing, SyncthingError, SyncthingProcess, cert_paths
from .state import State

logging.basicConfig(level=os.environ.get("BB_LOG_LEVEL", "INFO"),
                    format="%(asctime)s %(levelname)s %(name)s: %(message)s")
log = logging.getLogger("buddy")
logging.getLogger("httpx").setLevel(logging.WARNING)

STATIC = Path(__file__).parent / "static"


class App:
    def __init__(self):
        self.proc = SyncthingProcess()
        self.state = None
        self.engine = None
        self.stop = threading.Event()
        self.wake = threading.Event()
        self.thread = None
        self.github = None

    def boot(self):
        for d in (config.CONFIG_DIR, config.CTL_DIR, config.STORE_DIR, config.RESTORE_DIR):
            Path(d).mkdir(parents=True, exist_ok=True)
        self.state = State()
        self.proc.start()
        st = Syncthing(self.proc.url, self.proc.api_key)
        st.wait_ready()
        self.engine = Engine(self.state, st)
        auth.start_setup_window()  # the 30-minute window starts with the app, not with the first visitor
        try:
            self.engine.reconcile()
        except Exception:  # the loop retries; a bad input must not keep the app from starting
            log.exception("initial reconcile failed")
        self.thread = threading.Thread(target=self.loop, daemon=True)
        self.thread.start()
        updater.clear_markers_later()
        self.github = updater.GitHubUpdates(self.state, self.shutdown)
        threading.Thread(target=self.github.loop, args=(self.stop,), daemon=True).start()

    def loop(self):
        while not self.stop.is_set():
            self.proc.ensure_running()
            self.engine.tick()
            self.wake.wait(config.LOOP_SECONDS)
            self.wake.clear()

    def poke(self):
        self.wake.set()

    def shutdown(self):
        self.stop.set()
        self.poke()
        self.proc.stop()


core = App()


@asynccontextmanager
async def lifespan(_app):
    core.boot()
    yield
    core.shutdown()


app = FastAPI(title="Buddy Backup", lifespan=lifespan, docs_url=None, redoc_url=None)


PUBLIC = ("/healthz", "/api/auth", "/static/")
CSP = ("default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; "
       "connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'")


def _same_origin(request: Request) -> bool:
    """Reject state-changing requests coming from other websites (CSRF, DNS rebinding)."""
    if request.headers.get("sec-fetch-site") in ("cross-site", "same-site"):
        return False
    origin = request.headers.get("origin")
    if origin:
        host = request.headers.get("host", "")
        return origin.split("://", 1)[-1] == host
    return True


def _host_allowed(request: Request) -> bool:
    """Only answer to names a LAN user actually types: IP addresses, plain host names,
    .local/.lan/.home/.internal and BB_ALLOWED_HOSTS. Blocks DNS-rebinding pages."""
    host = request.headers.get("host", "").strip().lower()
    if host.startswith("["):
        return True  # IPv6 literal
    name = host.rsplit(":", 1)[0]
    if not name:
        return False
    try:
        ipaddress.ip_address(name)
        return True
    except ValueError:
        pass
    if name in config.ALLOWED_HOSTS or "." not in name:
        return True
    return name.endswith((".local", ".lan", ".home", ".internal", ".home.arpa", ".fritz.box"))


@app.middleware("http")
async def security(request: Request, call_next):
    path = request.url.path
    if not _host_allowed(request):
        return JSONResponse({"error": "err_host", "hint": "add this host name to BB_ALLOWED_HOSTS"}, status_code=403)
    if request.method not in ("GET", "HEAD", "OPTIONS") and not _same_origin(request):
        return JSONResponse({"error": "err_forbidden"}, status_code=403)
    public = path == "/" or any(path == p or path.startswith(p) for p in PUBLIC)
    if not public and not auth.valid_session(request.cookies.get(auth.COOKIE, "")):
        return JSONResponse({"error": "err_login"}, status_code=401)
    response = await call_next(request)
    h = response.headers
    h["Content-Security-Policy"] = CSP
    h["X-Content-Type-Options"] = "nosniff"
    h["X-Frame-Options"] = "DENY"
    h["Referrer-Policy"] = "no-referrer"
    h["Cross-Origin-Opener-Policy"] = "same-origin"
    if path.startswith("/api/"):
        h["Cache-Control"] = "no-store"
    return response


def _client(request: Request) -> str:
    return request.client.host if request.client else "?"


def _login_response(body: dict) -> JSONResponse:
    resp = JSONResponse(body)
    resp.set_cookie(auth.COOKIE, auth.make_session(), max_age=auth.SESSION_DAYS * 86400,
                    httponly=True, samesite="strict", path="/")
    return resp


@app.get("/api/auth")
def auth_status(request: Request):
    return {"configured": auth.configured(), "from_env": auth.from_env(),
            "authenticated": auth.valid_session(request.cookies.get(auth.COOKIE, "")),
            "needs_code": not auth.configured() and auth.setup_needs_code(),
            "code_file": "/DATA/AppData/buddy-backup/config/setup-code.txt"}


@app.post("/api/auth/setup")
def auth_setup(request: Request, body: dict = Body(...)):
    if auth.configured():
        return JSONResponse({"error": "err_already_set"}, status_code=409)
    ip = _client(request)
    if auth.throttled(ip):
        return JSONResponse({"error": "err_throttled"}, status_code=429)
    if auth.setup_needs_code():
        ok = secrets.compare_digest(str(body.get("code", "")).strip().upper(), auth.setup_code())
        auth.register_attempt(ip, ok)
        if not ok:
            return JSONResponse({"error": "err_setup_code"}, status_code=403)
    try:
        auth.set_password(str(body.get("password", "")))
    except ValueError as exc:
        raise UserError(str(exc)) from exc
    return _login_response({"ok": True})


@app.post("/api/auth/login")
def auth_login(request: Request, body: dict = Body(...)):
    ip = _client(request)
    wait = auth.throttled(ip)
    if wait:
        return JSONResponse({"error": "err_throttled", "wait": int(wait) + 1}, status_code=429)
    ok = auth.check_password(str(body.get("password", "")))
    auth.register_attempt(ip, ok)
    if not ok:
        return JSONResponse({"error": "err_wrong_password"}, status_code=401)
    return _login_response({"ok": True})


@app.post("/api/auth/logout")
def auth_logout(request: Request):
    auth.revoke(request.cookies.get(auth.COOKIE, ""))
    resp = JSONResponse({"ok": True})
    resp.delete_cookie(auth.COOKIE, path="/")
    return resp


@app.post("/api/password")
def change_password(request: Request, body: dict = Body(...)):
    if auth.from_env():
        raise UserError("err_password_env")
    ip = _client(request)
    if auth.throttled(ip):
        return JSONResponse({"error": "err_throttled"}, status_code=429)
    ok = auth.check_password(str(body.get("current", "")))
    auth.register_attempt(ip, ok)
    if not ok:
        return JSONResponse({"error": "err_wrong_password"}, status_code=401)
    try:
        auth.set_password(str(body.get("new", "")))
    except ValueError as exc:
        raise UserError(str(exc)) from exc
    return _login_response({"ok": True})


@app.exception_handler(UserError)
async def user_error(_req, exc: UserError):
    return JSONResponse({"error": str(exc)}, status_code=400)


@app.exception_handler(ReleaseError)
async def release_error(_req, exc: ReleaseError):
    return JSONResponse({"error": str(exc)}, status_code=400)


@app.exception_handler(SyncthingError)
async def st_error(_req, exc: SyncthingError):
    log.warning("syncthing error: %s", exc)
    return JSONResponse({"error": "err_syncthing", "detail": str(exc)}, status_code=502)


def eng() -> Engine:
    return core.engine


def gb(value, default=0) -> int:
    try:
        return max(0, int(value))
    except (TypeError, ValueError):
        return default


# ---------------------------------------------------------------- status
@app.get("/api/status")
def status():
    return eng().status()


@app.get("/api/me/qr.svg")
def my_qr():
    img = qrcode.make(eng().my_id, image_factory=qrcode.image.svg.SvgPathImage, box_size=10, border=2)
    buf = io.BytesIO()
    img.save(buf)
    return Response(buf.getvalue(), media_type="image/svg+xml")


# --------------------------------------------------------------- buddies
@app.post("/api/buddies")
def add_buddy(body: dict = Body(...)):
    b = eng().add_buddy(body.get("id", ""), body.get("name", ""), gb(body.get("request_gb")),
                        gb(body.get("grant_gb")))
    core.poke()
    return {"ok": True, "id": b["id"]}


@app.patch("/api/buddies/{device_id}")
def update_buddy(device_id: str, body: dict = Body(...)):
    allowed = {k: body.get(k) for k in ("name", "grant_gb", "use_gb", "request_gb", "keep_days",
                                        "wants_backup", "sources") if k in body}
    eng().update_buddy(device_id, **allowed)
    core.poke()
    return {"ok": True}


@app.delete("/api/buddies/{device_id}")
def remove_buddy(device_id: str, delete_data: bool = False):
    eng().remove_buddy(device_id, delete_their_data=delete_data)
    return {"ok": True}


@app.post("/api/buddies/{device_id}/reconnect")
def reconnect(device_id: str):
    eng().reconnect(device_id)
    core.poke()
    return {"ok": True}


@app.post("/api/incoming/{device_id}/accept")
def accept(device_id: str, body: dict = Body(...)):
    eng().accept_request(device_id, gb(body.get("grant_gb")), body.get("name", ""))
    core.poke()
    return {"ok": True}


@app.post("/api/incoming/{device_id}/decline")
def decline(device_id: str):
    eng().decline_request(device_id)
    return {"ok": True}


@app.post("/api/buddies/{device_id}/restore/{source_id}")
def restore(device_id: str, source_id: str):
    r = eng().restore_start(device_id, source_id)
    core.poke()
    return {"ok": True, "target": r["target"]}


@app.post("/api/buddies/{device_id}/restore/{source_id}/finish")
def restore_finish(device_id: str, source_id: str):
    eng().restore_finish(device_id, source_id)
    return {"ok": True}


@app.post("/api/sources/{source_id}/{action}")
def source_action(source_id: str, action: str):
    if action not in ("pause", "resume"):
        raise HTTPException(404)
    eng().set_source_paused(source_id, action == "pause")
    core.poke()
    return {"ok": True}


# ------------------------------------------------------------ file system
@app.get("/api/fs")
def browse(path: str = ""):
    root = Path(config.DATA_DIR).resolve()
    target = (root / path.lstrip("/")).resolve() if path else root
    if target != root and root not in target.parents:
        raise UserError("err_path_outside")
    if not target.is_dir():
        raise UserError("err_path_missing")
    hidden = {Path(config.RESTORE_DIR).resolve(), Path(config.APP_DATA_DIR).resolve(), Path(config.STORE_DIR).resolve()}
    dirs = []
    try:
        for entry in sorted(os.scandir(target), key=lambda e: e.name.lower()):
            if entry.name.startswith(".") or not entry.is_dir(follow_symlinks=False):
                continue
            p = Path(entry.path).resolve()
            if p in hidden:
                continue
            dirs.append({"name": entry.name, "path": str(p), "rel": str(p.relative_to(root)),
                         "size": eng().sizes.get(p)})
    except PermissionError:
        pass
    return {"path": str(target), "rel": "" if target == root else str(target.relative_to(root)), "dirs": dirs}


# --------------------------------------------------------------- settings
@app.post("/api/settings")
def save_settings(body: dict = Body(...)):
    eng().save_settings(**{k: body.get(k) for k in ("name", "upload_limit_kbps", "download_limit_kbps",
                                                    "share_folder_names", "auto_update") if k in body})
    return {"ok": True}


@app.post("/api/kit")
def export_kit(body: dict = Body(...)):
    cert, key = cert_paths()
    if not cert.exists():
        raise UserError("err_kit_external")
    try:
        blob = kit.build(body.get("passphrase", ""), core.state.data, cert.read_bytes(), key.read_bytes())
    except ValueError as exc:
        raise UserError(f"err_{exc}") from exc
    with core.state.lock:
        core.state.settings["kit_downloaded"] = True
        core.state.save()
    name = f"buddy-backup-recovery-{eng().my_id[:7]}-{time.strftime('%Y%m%d')}.bbkit"
    return Response(blob, media_type="application/octet-stream",
                    headers={"Content-Disposition": f'attachment; filename="{name}"'})


@app.post("/api/kit/import")
async def import_kit(passphrase: str = Form(...), file: UploadFile = File(...)):
    if config.EXTERNAL_SYNCTHING_URL:
        raise UserError("err_kit_external")
    blob = await file.read()
    try:
        content = kit.open_kit(passphrase, blob)
    except ValueError as exc:
        raise UserError(f"err_{exc}") from exc
    restored = content.get("state")
    if not isinstance(restored, dict) or not isinstance(restored.get("settings"), dict) \
            or not isinstance(content.get("cert"), str) or not isinstance(content.get("key"), str):
        raise UserError("err_kit_invalid")
    restored["settings"]["safe_mode"] = True
    for src in restored.get("sources", {}).values():
        src["paused"] = True
    for b in restored.get("buddies", {}).values():
        b["restores"] = {}
    core.proc.stop()
    home = Path(config.SYNCTHING_HOME)
    shutil.rmtree(home, ignore_errors=True)
    home.mkdir(parents=True, exist_ok=True)
    cert, key = cert_paths()
    cert.write_text(content["cert"])
    key.write_text(content["key"])
    os.chmod(key, 0o600)
    core.state.replace(restored)
    core.proc.start()
    core.engine.st.wait_ready()
    core.engine._my_id = None
    core.engine.reconcile()
    core.state.log("kit_imported")
    core.poke()
    return {"ok": True, "id": eng().my_id}


# ---------------------------------------------------------------- updates
@app.get("/api/update")
def update_info():
    return {**updater.info(), "github": core.github.info() if core.github else None}


@app.post("/api/update/check")
def update_check():
    return core.github.check()


@app.post("/api/update/github")
def update_from_github():
    if not core.github.enabled():
        raise ReleaseError("err_update_unmanaged")
    core.github.install_in_background()
    return {"ok": True}


@app.post("/api/update")
async def update_upload(file: UploadFile = File(...)):
    blob = await file.read()
    m = updater.install(blob)
    core.state.log("updated", version=m["version"])
    updater.schedule_restart(core.shutdown)
    return {"ok": True, "version": m["version"]}


@app.post("/api/update/switch")
def update_switch(body: dict = Body(...)):
    version = str(body.get("version", ""))
    if not release.VERSION_RE.match(version):
        raise ReleaseError("err_update_unknown_version")
    updater.switch_to(version)
    core.state.log("updated", version=version)
    updater.schedule_restart(core.shutdown)
    return {"ok": True, "version": version}


@app.post("/api/update/dismiss")
def update_dismiss():
    updater.dismiss_rollback()
    return {"ok": True}


# ------------------------------------------------------------------ static
app.mount("/static", StaticFiles(directory=STATIC), name="static")


@app.get("/")
def index():
    return FileResponse(STATIC / "index.html", headers={"Cache-Control": "no-cache"})


@app.get("/healthz")
def healthz():
    return {"ok": core.proc.alive(), "loop": core.engine.loop_ran_at if core.engine else 0}
