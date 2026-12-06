"""Starts Buddy Backup inside a plain python:3.12-slim container.

1. makes sure the pinned Syncthing binary is present (downloaded from the
   official GitHub release and checked against its SHA-256),
2. makes sure the Python packages from requirements.txt are installed in
   /app/venv,
3. runs the web app and restarts it; exit code 42 means "an update was
   installed", then this launcher re-executes the new release's launcher.
"""
import hashlib
import http.server
import io
import json
import os
import threading
import platform
import signal
import subprocess
import sys
import tarfile
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
APP_ROOT = Path(os.environ.get("BB_APP_ROOT", "/app"))
RESTART_FOR_UPDATE = 42

SYNCTHING_VERSION = "2.0.9"
SYNCTHING_SHA256 = {
    "amd64": "755ac045074cee707fc29915548d42bb9a58a444c61beb95f0d83f249cf9435b",
    "arm64": "41660299ad17f32367391367a7954df35f33017a5ad109a8a3323e15397411ff",
}


def say(msg):
    print(f"[launcher] {msg}", flush=True)


class Setup:
    """While Syncthing and the packages are prepared, answer on the app port with
    a progress page, so the browser shows what's happening instead of an error."""

    def __init__(self):
        self.status = {"step": "syncthing", "pct": 0, "detail": ""}
        self.server = None

    def set(self, step, pct=None, detail=""):
        self.status = {"step": step, "pct": pct, "detail": detail}

    def start(self, port: int):
        setup = self
        page_file = HERE / "setup_page.html"
        page = page_file.read_bytes() if page_file.exists() else b"Buddy Backup is starting..."

        class H(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                if self.path == "/setup-status":
                    body, ctype, code = json.dumps(setup.status).encode(), "application/json", 200
                elif self.path == "/healthz":
                    body, ctype, code = b"starting", "text/plain", 503
                elif self.path.startswith("/api/"):
                    body, ctype, code = b'{"error": "starting"}', "application/json", 503
                else:
                    body, ctype, code = page, "text/html; charset=utf-8", 200
                self.send_response(code)
                self.send_header("Content-Type", ctype)
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *a):
                pass

        for _ in range(20):
            try:
                self.server = http.server.ThreadingHTTPServer(("0.0.0.0", port), H)
                break
            except OSError:
                time.sleep(0.5)  # the previous process may still hold the port
        if self.server:
            threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def stop(self):
        if self.server:
            self.server.shutdown()
            self.server.server_close()
            self.server = None


SETUP = Setup()


def arch() -> str:
    m = platform.machine().lower()
    if m in ("x86_64", "amd64"):
        return "amd64"
    if m in ("aarch64", "arm64"):
        return "arm64"
    raise SystemExit(f"unsupported CPU architecture: {m}")


def ensure_syncthing() -> str:
    if os.environ.get("BB_EXTERNAL_SYNCTHING_URL"):
        return ""
    a = arch()
    target = APP_ROOT / "bin" / f"syncthing-{SYNCTHING_VERSION}"
    if target.exists():
        return str(target)
    name = f"syncthing-linux-{a}-v{SYNCTHING_VERSION}"
    url = f"https://github.com/syncthing/syncthing/releases/download/v{SYNCTHING_VERSION}/{name}.tar.gz"
    say(f"downloading Syncthing {SYNCTHING_VERSION} ({a})")
    for attempt in range(1, 6):
        try:
            with urllib.request.urlopen(url, timeout=120) as r:
                total = int(r.headers.get("Content-Length") or 0)
                buf = io.BytesIO()
                while True:
                    chunk = r.read(256 * 1024)
                    if not chunk:
                        break
                    buf.write(chunk)
                    done = buf.tell()
                    SETUP.set("syncthing", round(100 * done / total) if total else None,
                              f"{done / 1e6:.1f} / {total / 1e6:.1f} MB" if total else f"{done / 1e6:.1f} MB")
                blob = buf.getvalue()
            break
        except OSError as exc:
            say(f"download failed ({exc}), retry {attempt}/5")
            SETUP.set("syncthing", None, f"retry {attempt}/5: {exc}")
            time.sleep(10 * attempt)
    else:
        raise SystemExit("could not download Syncthing")
    digest = hashlib.sha256(blob).hexdigest()
    if digest != SYNCTHING_SHA256[a]:
        raise SystemExit(f"Syncthing checksum mismatch: {digest}")
    with tarfile.open(fileobj=io.BytesIO(blob), mode="r:gz") as tf:
        member = tf.getmember(f"{name}/syncthing")
        data = tf.extractfile(member).read()
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.with_suffix(".tmp")
    tmp.write_bytes(data)
    tmp.chmod(0o755)
    tmp.replace(target)
    for old in target.parent.glob("syncthing-*"):
        if old != target:
            old.unlink(missing_ok=True)
    return str(target)


def ensure_venv() -> str:
    venv = APP_ROOT / "venv"
    py = venv / "bin" / "python"
    req = HERE / "requirements.txt"
    want = hashlib.sha256(req.read_bytes() + sys.version.encode()).hexdigest()
    stamp = venv / ".requirements.sha256"
    if py.exists() and stamp.exists() and stamp.read_text().strip() == want:
        return str(py)
    say("installing Python packages")
    SETUP.set("packages", None, "")
    if not py.exists():
        subprocess.run([sys.executable, "-m", "venv", str(venv)], check=True)
    subprocess.run([str(py), "-m", "pip", "install", "--disable-pip-version-check", "--no-cache-dir",
                    "-q", "-r", str(req)], check=True)
    stamp.write_text(want)
    return str(py)


def kill_stray_syncthing():
    """After a crash or update, make sure no old Syncthing keeps the database locked."""
    me = os.getpid()
    for p in Path("/proc").iterdir():
        if not p.name.isdigit() or int(p.name) == me:
            continue
        try:
            cmd = (p / "cmdline").read_bytes().split(b"\0")
        except OSError:
            continue
        if cmd and Path(cmd[0].decode(errors="ignore")).name.startswith("syncthing") and b"serve" in cmd:
            try:
                os.kill(int(p.name), signal.SIGTERM)
                say(f"stopped leftover syncthing (pid {p.name})")
            except OSError:
                pass
    time.sleep(1)


def roll_back() -> bool:
    """A freshly installed release that keeps crashing is replaced by the previous one."""
    marker = APP_ROOT / "just-updated"
    if not marker.exists():
        return False
    sys.path.insert(0, str(HERE))
    import release  # noqa: E402
    current = release.current_version()
    prev_file = APP_ROOT / "previous"
    prev = prev_file.read_text().strip() if prev_file.exists() else ""
    if not prev or prev == current or not (release.releases_dir() / prev / "launcher.py").exists():
        return False
    say(f"release {current} keeps failing, rolling back to {prev}")
    release.activate(prev)
    marker.unlink(missing_ok=True)
    (APP_ROOT / "rolled-back").write_text(current)
    return True


def main():
    say(f"Buddy Backup release {HERE.name}")
    port = os.environ.get("BB_PORT", "8742")
    SETUP.start(int(port))
    try:
        st_bin = ensure_syncthing()
        py = ensure_venv()
    except (Exception, SystemExit) as exc:
        say(f"setup failed: {exc}")
        SETUP.set("error", None, str(exc))
        time.sleep(120)  # keep the message visible, then let the container restart
        raise SystemExit(1)
    SETUP.set("starting", None, "")
    env = dict(os.environ)
    if st_bin:
        env["BB_SYNCTHING_BIN"] = st_bin
    child = None

    def forward(sig, _frame):
        if child and child.poll() is None:
            child.send_signal(sig)

    signal.signal(signal.SIGTERM, forward)
    signal.signal(signal.SIGINT, forward)

    failures = 0
    while True:
        kill_stray_syncthing()
        SETUP.stop()
        child = subprocess.Popen([py, "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", port,
                                  "--proxy-headers", "--log-level", env.get("BB_UVICORN_LOG", "warning")],
                                 cwd=HERE, env=env)
        started = time.time()
        rc = child.wait()
        if rc == RESTART_FOR_UPDATE:
            new = APP_ROOT / "current" / "launcher.py"
            say("update installed, restarting with the new release")
            os.execv(sys.executable, [sys.executable, str(new)])
        if rc in (0, -signal.SIGTERM, -signal.SIGINT):
            say("stopped")
            return
        failures = failures + 1 if time.time() - started < 60 else 1
        if failures >= 3 and roll_back():
            os.execv(sys.executable, [sys.executable, str(APP_ROOT / "current" / "launcher.py")])
        wait = min(60, 3 * failures)
        say(f"app exited with {rc}, restarting in {wait}s")
        time.sleep(wait)


if __name__ == "__main__":
    main()
