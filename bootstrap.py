import base64, http.server, io, json, os, sys, tempfile, threading, zipfile
R = os.environ.get("BB_APP_ROOT", "/app")
L = os.path.join(R, "current", "launcher.py")
if os.path.exists(L):
    os.execv(sys.executable, [sys.executable, L])
PW = os.environ.get("BB_UI_PASSWORD", "")
PAGE = None  # the build inlines setup_page.html here
if PAGE is None:
    PAGE = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "setup_page.html"), "rb").read()


class H(http.server.BaseHTTPRequestHandler):
    def ok(self):
        if not PW:
            return True
        a = self.headers.get("Authorization", "")
        try:
            good = a.startswith("Basic ") and base64.b64decode(a[6:]).decode().split(":", 1)[1] == PW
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
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/healthz":
            return self.reply(503, b"installing")
        if self.path == "/setup-status":
            return self.reply(200, b'{"step": "upload", "pct": 0}', "application/json")
        if self.ok():
            self.reply(200, PAGE, "text/html; charset=utf-8")

    def do_POST(self):
        if self.path != "/install" or not self.ok():
            return
        n = int(self.headers.get("Content-Length", "0"))
        if n <= 0 or n > 60 * 1024 * 1024:
            return self.reply(400, b"Missing or too large file")
        blob = self.rfile.read(n)
        try:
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
        except Exception as exc:
            return self.reply(400, ("Not a valid Buddy Backup package: " + str(exc)).encode())
        self.reply(200, m["version"].encode())
        threading.Timer(1.0, lambda: os.execv(sys.executable, [sys.executable, L])).start()

    def log_message(self, *a):
        pass


port = int(os.environ.get("BB_PORT", "8742"))
print("[bootstrap] no app installed yet, waiting for the package upload on port", port, flush=True)
http.server.ThreadingHTTPServer(("0.0.0.0", port), H).serve_forever()
