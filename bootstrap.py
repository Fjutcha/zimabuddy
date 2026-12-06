import base64, http.server, io, json, os, sys, tempfile, threading, time, urllib.error, urllib.request, zipfile
R = os.environ.get("BB_APP_ROOT", "/app")
L = os.path.join(R, "current", "launcher.py")
if os.path.exists(L):
    os.execv(sys.executable, [sys.executable, L])
PW = os.environ.get("BB_UI_PASSWORD", "")
REPO = os.environ.get("BB_GITHUB_REPO", "Fjutcha/zimabuddy").strip()
TOKEN = os.environ.get("BB_GITHUB_TOKEN", "").strip()
API = os.environ.get("BB_GITHUB_API", "https://api.github.com").rstrip("/")
PAGE = None  # the build inlines setup_page.html here
if PAGE is None:
    PAGE = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "setup_page.html"), "rb").read()
STATUS = {"step": "download", "pct": None, "detail": ""}
CFG = os.environ.get("BB_CONFIG_DIR", "/config")
CODE_FILE = os.path.join(CFG, "setup-code.txt")


def setup_code():
    # Uploading a package runs code, so the fallback upload needs a code only the
    # NAS owner can read (ZimaOS Files: AppData/buddy-backup/config/setup-code.txt).
    if not os.path.exists(CODE_FILE):
        import secrets
        os.makedirs(CFG, exist_ok=True)
        fd = os.open(CODE_FILE, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w") as fh:
            fh.write("".join(secrets.choice("ABCDEFGHJKLMNPQRSTUVWXYZ23456789") for _ in range(8)) + "\n")
    with open(CODE_FILE) as fh:
        return fh.read().strip()


def install(blob):
    zf = zipfile.ZipFile(io.BytesIO(blob))
    names = zf.namelist()
    pre = "" if "release.py" in names else names[0].split("/", 1)[0] + "/"
    tmp = tempfile.mkdtemp()
    with open(os.path.join(tmp, "release.py"), "wb") as fh:
        fh.write(zf.read(pre + "release.py"))
    sys.path.insert(0, tmp)
    import release
    m = release.install_zip(blob)
    release.activate(m["version"])
    return m["version"]


def start_app():
    threading.Timer(1.0, lambda: os.execv(sys.executable, [sys.executable, L])).start()


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


def gh(url, accept):
    h = {"Accept": accept, "User-Agent": "buddy-backup-setup"}
    if TOKEN and url.startswith(API + "/"):
        h["Authorization"] = "Bearer " + TOKEN
    try:
        return urllib.request.build_opener(NoRedirect).open(urllib.request.Request(url, headers=h), timeout=60)
    except urllib.error.HTTPError as e:
        if e.code in (301, 302, 303, 307, 308):
            return urllib.request.urlopen(urllib.request.Request(e.headers["Location"], headers={"User-Agent": "buddy-backup-setup"}), timeout=120)
        raise


def auto_install():
    """Fetch the newest release from GitHub; fall back to the upload form."""
    try:
        if not REPO:
            raise RuntimeError("no repository configured")
        rels = json.loads(gh(API + "/repos/" + REPO + "/releases?per_page=10", "application/vnd.github+json").read())
        asset = None
        for rel in rels:
            if rel.get("draft") or rel.get("prerelease"):
                continue
            asset = next((a for a in rel.get("assets", []) if a["name"].startswith("buddy-backup-") and a["name"].endswith(".zip")), None)
            if asset:
                break
        if not asset:
            raise RuntimeError("no release on GitHub yet")
        r = gh(asset["url"], "application/octet-stream")
        total = int(r.headers.get("Content-Length") or asset.get("size") or 0)
        buf = io.BytesIO()
        while True:
            chunk = r.read(262144)
            if not chunk:
                break
            buf.write(chunk)
            STATUS.update(pct=round(100 * buf.tell() / total) if total else None,
                          detail="%.1f / %.1f MB" % (buf.tell() / 1e6, total / 1e6) if total else "")
        v = install(buf.getvalue())
        print("[bootstrap] installed", v, "from GitHub", flush=True)
        STATUS.update(step="syncthing", pct=0, detail="")
        start_app()
    except Exception as exc:
        reason = str(exc)
        if isinstance(exc, urllib.error.HTTPError) and exc.code in (401, 403, 404):
            reason = "GitHub repository not accessible (private? set BB_GITHUB_TOKEN)"
        print("[bootstrap] automatic download failed:", reason, flush=True)
        setup_code()
        STATUS.update(step="upload", pct=0, detail=reason)


class H(http.server.BaseHTTPRequestHandler):
    def ok(self):
        if not PW:
            return True
        a = self.headers.get("Authorization", "")
        try:
            import hmac
            good = a.startswith("Basic ") and hmac.compare_digest(base64.b64decode(a[6:]).decode().split(":", 1)[1], PW)
        except Exception:
            good = False
        if not good:
            self.send_response(401)
            self.send_header("WWW-Authenticate", 'Basic realm="Buddy Backup"')
            self.end_headers()
        return good

    def reply(self, code, body, ctype="text/plain; charset=utf-8"):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/healthz":
            return self.reply(503, b"installing")
        if self.path == "/setup-status":
            return self.reply(200, json.dumps(STATUS).encode(), "application/json")
        if self.ok():
            self.reply(200, PAGE, "text/html; charset=utf-8")

    def do_POST(self):
        if self.path != "/install" or not self.ok():
            return
        if STATUS["step"] != "upload":
            return self.reply(409, b"Installation is already running")
        import hmac
        if not hmac.compare_digest(self.headers.get("X-Setup-Code", "").strip().upper(), setup_code()):
            time.sleep(2)
            return self.reply(403, b"Wrong setup code - see AppData/buddy-backup/config/setup-code.txt")
        n = int(self.headers.get("Content-Length", "0"))
        if n <= 0 or n > 60 * 1024 * 1024:
            return self.reply(400, b"Missing or too large file")
        try:
            v = install(self.rfile.read(n))
        except Exception as exc:
            return self.reply(400, ("Not a valid Buddy Backup package: " + str(exc)).encode())
        STATUS.update(step="syncthing", pct=0, detail="")
        self.reply(200, v.encode())
        start_app()

    def log_message(self, *a):
        pass


port = int(os.environ.get("BB_PORT", "8742"))
print("[bootstrap] no app installed yet, fetching it from GitHub (" + REPO + ")", flush=True)
threading.Thread(target=auto_install, daemon=True).start()
http.server.ThreadingHTTPServer(("0.0.0.0", port), H).serve_forever()
