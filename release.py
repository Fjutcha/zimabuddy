"""Install and switch app releases. Shared by the first-run bootstrap, the
launcher and the in-app updater, so it only uses the standard library.

Layout below APP_ROOT (default /app, a volume on the NAS):
    releases/<version>/   unpacked release ZIPs (manifest.json, launcher.py, app/, …)
    current -> releases/<version>
    venv/                 Python packages, rebuilt when requirements.txt changes
    bin/                  Syncthing binary
"""
import io
import json
import os
import re
import shutil
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

APP_ROOT = Path(os.environ.get("BB_APP_ROOT", "/app"))
GITHUB_REPO = os.environ.get("BB_GITHUB_REPO", "Fjutcha/zimabuddy").strip()
GITHUB_TOKEN = os.environ.get("BB_GITHUB_TOKEN", "").strip()
GITHUB_API = os.environ.get("BB_GITHUB_API", "https://api.github.com").rstrip("/")  # overridable for tests
ASSET_RE = re.compile(r"^buddy-backup-(\d+\.\d+\.\d+[^/]*)\.zip$")
MAX_ZIP = 60 * 1024 * 1024
MAX_UNPACKED = 300 * 1024 * 1024
MAX_FILES = 5000
KEEP_RELEASES = 3
VERSION_RE = re.compile(r"^\d+\.\d+\.\d+([.-][0-9A-Za-z.-]+)?$")


class ReleaseError(ValueError):
    pass


# ------------------------------------------------------------------ GitHub
class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def gh_get(url: str, accept: str = "application/vnd.github+json", progress=None, timeout: int = 60) -> bytes:
    """GET from GitHub. The token is only sent to api.github.com, never to the
    storage host a download redirects to."""
    headers = {"Accept": accept, "User-Agent": "buddy-backup-updater", "X-GitHub-Api-Version": "2022-11-28"}
    if GITHUB_TOKEN and url.startswith(GITHUB_API + "/"):
        headers["Authorization"] = f"Bearer {GITHUB_TOKEN}"
    opener = urllib.request.build_opener(_NoRedirect)
    try:
        resp = opener.open(urllib.request.Request(url, headers=headers), timeout=timeout)
    except urllib.error.HTTPError as exc:
        if exc.code in (301, 302, 303, 307, 308) and exc.headers.get("Location"):
            resp = urllib.request.urlopen(urllib.request.Request(
                exc.headers["Location"], headers={"User-Agent": "buddy-backup-updater"}), timeout=timeout)
        elif exc.code in (401, 403, 404):
            raise ReleaseError("err_update_github_access") from exc
        else:
            raise ReleaseError(f"err_update_github_http_{exc.code}") from exc
    total = int(resp.headers.get("Content-Length") or 0)
    buf = io.BytesIO()
    while True:
        chunk = resp.read(256 * 1024)
        if not chunk:
            break
        buf.write(chunk)
        if buf.tell() > MAX_ZIP:
            raise ReleaseError("err_update_too_big")
        if progress:
            progress(buf.tell(), total)
    return buf.getvalue()


def latest_release() -> dict:
    """Newest published release with a buddy-backup-x.y.z.zip asset."""
    if not GITHUB_REPO:
        raise ReleaseError("err_update_github_off")
    data = json.loads(gh_get(f"{GITHUB_API}/repos/{GITHUB_REPO}/releases?per_page=10"))
    for rel in data:
        if rel.get("draft") or rel.get("prerelease"):
            continue
        assets = {a["name"]: a for a in rel.get("assets", [])}
        zip_asset = next((a for n, a in assets.items() if ASSET_RE.match(n)), None)
        if not zip_asset:
            continue
        manifest = {}
        if "manifest.json" in assets:
            try:
                manifest = json.loads(gh_get(assets["manifest.json"]["url"], accept="application/octet-stream"))
            except (ReleaseError, ValueError, OSError):
                manifest = {}
        return {
            "version": ASSET_RE.match(zip_asset["name"]).group(1),
            "tag": rel.get("tag_name", ""),
            "name": rel.get("name") or rel.get("tag_name", ""),
            "published_at": rel.get("published_at", ""),
            "html_url": rel.get("html_url", ""),
            "body": rel.get("body") or "",
            "notes": manifest.get("notes", {}),
            "asset_url": zip_asset["url"],
            "size": zip_asset.get("size", 0),
            "digest": zip_asset.get("digest") or "",
        }
    raise ReleaseError("err_update_github_none")


def download_release(rel: dict, progress=None) -> bytes:
    blob = gh_get(rel["asset_url"], accept="application/octet-stream", progress=progress, timeout=120)
    digest = rel.get("digest") or ""
    if digest.startswith("sha256:"):
        import hashlib
        if hashlib.sha256(blob).hexdigest() != digest.split(":", 1)[1].lower():
            raise ReleaseError("err_update_checksum")
    if rel.get("size") and len(blob) != rel["size"]:
        raise ReleaseError("err_update_checksum")
    return blob


def is_newer(candidate: str, current: str) -> bool:
    try:
        return _version_key(candidate) > _version_key(current or "0.0.0")
    except TypeError:
        return candidate != current


# ---------------------------------------------------------------- releases
def releases_dir() -> Path:
    return APP_ROOT / "releases"


def current_dir() -> Path:
    return APP_ROOT / "current"


def read_manifest(path: Path) -> dict:
    try:
        with open(path / "manifest.json", "r", encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return {}


def current_version() -> str:
    return read_manifest(current_dir()).get("version", "")


def _version_key(v: str):
    return [int(x) if x.isdigit() else x for x in re.split(r"[.-]", v)]


def list_releases() -> list:
    out = []
    if releases_dir().is_dir():
        for d in releases_dir().iterdir():
            m = read_manifest(d)
            if m.get("app") == "buddy-backup" and m.get("version") == d.name:
                out.append(m)
    return sorted(out, key=lambda m: _version_key(m["version"]), reverse=True)


def install_zip(blob: bytes) -> dict:
    """Validate and unpack a release ZIP. Returns its manifest. Does not activate it."""
    if len(blob) > MAX_ZIP:
        raise ReleaseError("err_update_too_big")
    try:
        zf = zipfile.ZipFile(io.BytesIO(blob))
    except zipfile.BadZipFile as exc:
        raise ReleaseError("err_update_not_zip") from exc
    names = zf.namelist()
    infos = zf.infolist()
    if len(infos) > MAX_FILES or sum(i.file_size for i in infos) > MAX_UNPACKED:
        raise ReleaseError("err_update_too_big")
    # allow one wrapping folder (e.g. buddy-backup-1.2.0/manifest.json)
    prefix = ""
    if "manifest.json" not in names:
        tops = {n.split("/", 1)[0] for n in names if "/" in n}
        if len(tops) == 1 and f"{next(iter(tops))}/manifest.json" in names:
            prefix = next(iter(tops)) + "/"
    try:
        manifest = json.loads(zf.read(prefix + "manifest.json"))
    except (KeyError, ValueError) as exc:
        raise ReleaseError("err_update_no_manifest") from exc
    version = str(manifest.get("version", ""))
    if manifest.get("app") != "buddy-backup" or not VERSION_RE.match(version):
        raise ReleaseError("err_update_wrong_app")
    for required in ("launcher.py", "release.py", "requirements.txt", "app/main.py"):
        if prefix + required not in names:
            raise ReleaseError("err_update_incomplete")

    releases_dir().mkdir(parents=True, exist_ok=True)
    tmp = releases_dir() / f".tmp-{version}-{int(time.time())}"
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir()
    base = tmp.resolve()
    for info in zf.infolist():
        if not info.filename.startswith(prefix) or info.is_dir():
            continue
        if (info.external_attr >> 16) & 0o170000 == 0o120000:
            shutil.rmtree(tmp, ignore_errors=True)
            raise ReleaseError("err_update_bad_path")
        rel = info.filename[len(prefix):]
        target = (base / rel).resolve()
        if base not in target.parents:
            shutil.rmtree(tmp, ignore_errors=True)
            raise ReleaseError("err_update_bad_path")
        target.parent.mkdir(parents=True, exist_ok=True)
        with zf.open(info) as src, open(target, "wb") as dst:
            shutil.copyfileobj(src, dst)
    final = releases_dir() / version
    if final.exists():
        if final.resolve() == current_dir().resolve():
            # reinstalling the running version: replace in place via a side folder
            old = releases_dir() / f".old-{version}-{int(time.time())}"
            final.rename(old)
            tmp.rename(final)
            shutil.rmtree(old, ignore_errors=True)
        else:
            shutil.rmtree(final)
            tmp.rename(final)
    else:
        tmp.rename(final)
    return manifest


def activate(version: str):
    target = releases_dir() / version
    if not (target / "launcher.py").exists():
        raise ReleaseError("err_update_unknown_version")
    before = current_version()
    if before and before != version:
        (APP_ROOT / "previous").write_text(before)
    link_tmp = APP_ROOT / ".current.tmp"
    if link_tmp.is_symlink() or link_tmp.exists():
        link_tmp.unlink()
    os.symlink(Path("releases") / version, link_tmp)
    os.replace(link_tmp, current_dir())
    marker = APP_ROOT / "just-updated"
    marker.write_text(version)
    prune()


def prune():
    keep = {m["version"] for m in list_releases()[:KEEP_RELEASES]}
    keep.add(current_version())
    prev = APP_ROOT / "previous"
    if prev.exists():
        keep.add(prev.read_text().strip())
    for d in releases_dir().iterdir():
        if d.name.startswith(".tmp-") or d.name.startswith(".old-"):
            if time.time() - d.stat().st_mtime > 3600:
                shutil.rmtree(d, ignore_errors=True)
            continue
        if d.is_dir() and d.name not in keep:
            shutil.rmtree(d, ignore_errors=True)
