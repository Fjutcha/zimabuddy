"""Imitation of the GitHub releases API for tests (FAKE_GH_DIR holds buddy-backup-*.zip files)."""
import io
import json
import os
import zipfile
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse, RedirectResponse, Response

app = FastAPI()
DIR = Path(os.environ.get("FAKE_GH_DIR", "/tmp/fake-gh"))
TOKEN = os.environ.get("FAKE_GH_TOKEN", "")
LEAKS = []


def _key(v):
    return [int(x) for x in v.split(".")]


def releases(base: str):
    out = []
    for f in DIR.glob("buddy-backup-*.zip"):
        v = f.name[len("buddy-backup-"):-4]
        out.append({"tag_name": f"v{v}", "name": f"Buddy Backup v{v}", "draft": False, "prerelease": False,
                    "published_at": "2026-12-06T20:00:00Z", "html_url": f"{base}/releases/v{v}", "body": f"- release {v}",
                    "assets": [{"name": f.name, "size": f.stat().st_size, "url": f"{base}/repos/o/r/releases/assets/{f.name}"},
                               {"name": "manifest.json", "size": 100, "url": f"{base}/repos/o/r/releases/assets/manifest-{v}.json"}]})
    return sorted(out, key=lambda r: _key(r["tag_name"][1:]), reverse=True)


def check_auth(request: Request):
    if TOKEN and request.headers.get("authorization") != f"Bearer {TOKEN}":
        raise HTTPException(404, "Not Found")


@app.get("/repos/{owner}/{repo}/releases")
def list_releases(owner: str, repo: str, request: Request):
    check_auth(request)
    return JSONResponse(releases(str(request.base_url).rstrip("/")))


@app.get("/repos/{owner}/{repo}/releases/assets/{name}")
def asset(owner: str, repo: str, name: str, request: Request):
    check_auth(request)
    if request.headers.get("accept") != "application/octet-stream":
        raise HTTPException(415)
    return RedirectResponse(f"{str(request.base_url).rstrip('/')}/dl/{name}", status_code=302)


@app.get("/dl/{name}")
def download(name: str, request: Request):
    if request.headers.get("authorization"):
        LEAKS.append(name)  # the token must never reach the storage host
        raise HTTPException(400, "token leaked to download host")
    if name.startswith("manifest-"):
        v = name[len("manifest-"):-5]
        with zipfile.ZipFile(DIR / f"buddy-backup-{v}.zip") as zf:
            return Response(zf.read("manifest.json"), media_type="application/octet-stream")
    f = DIR / name
    if not f.exists():
        raise HTTPException(404)
    return Response(f.read_bytes(), media_type="application/octet-stream")


@app.get("/_leaks")
def leaks():
    return {"leaks": LEAKS}
