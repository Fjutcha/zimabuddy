"""In-app updates: upload a release ZIP, switch to it, restart via the launcher."""
import logging
import os
import sys
import threading
from pathlib import Path

RELEASE_ROOT = Path(__file__).resolve().parent.parent
if str(RELEASE_ROOT) not in sys.path:
    sys.path.insert(0, str(RELEASE_ROOT))

import release  # noqa: E402

log = logging.getLogger("buddy.update")
RESTART_FOR_UPDATE = 42


def manifest() -> dict:
    return release.read_manifest(RELEASE_ROOT)


def managed() -> bool:
    """True when running from /app/releases/<v> under the launcher (not in a dev checkout)."""
    try:
        return RELEASE_ROOT.parent.resolve() == release.releases_dir().resolve()
    except OSError:
        return False


def info() -> dict:
    m = manifest()
    marker = release.APP_ROOT / "just-updated"
    rolled = release.APP_ROOT / "rolled-back"
    return {
        "version": m.get("version", "dev"),
        "date": m.get("date", ""),
        "notes": m.get("notes", {}),
        "managed": managed(),
        "just_updated": marker.read_text().strip() if marker.exists() else "",
        "rolled_back_from": rolled.read_text().strip() if rolled.exists() else "",
        "releases": [{"version": r["version"], "date": r.get("date", ""), "notes": r.get("notes", {})}
                     for r in release.list_releases()] if managed() else [],
    }


def clear_markers_later(seconds: float = 120):
    def run():
        (release.APP_ROOT / "just-updated").unlink(missing_ok=True)
    t = threading.Timer(seconds, run)
    t.daemon = True
    t.start()


def dismiss_rollback():
    (release.APP_ROOT / "rolled-back").unlink(missing_ok=True)


def schedule_restart(stop_services):
    def run():
        log.info("restarting for update")
        try:
            stop_services()
        finally:
            os._exit(RESTART_FOR_UPDATE)
    threading.Timer(1.0, run).start()


def install(blob: bytes) -> dict:
    if not managed():
        raise release.ReleaseError("err_update_unmanaged")
    m = release.install_zip(blob)
    release.activate(m["version"])
    return m


def switch_to(version: str):
    if not managed():
        raise release.ReleaseError("err_update_unmanaged")
    release.activate(version)
