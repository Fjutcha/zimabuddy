"""In-app updates: upload a release ZIP, switch to it, restart via the launcher."""
import logging
import os
import sys
import threading
import time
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


# ------------------------------------------------------------ GitHub updates
CHECK_EVERY = float(os.environ.get("BB_UPDATE_CHECK_HOURS", "6")) * 3600


class GitHubUpdates:
    """Looks for new releases on GitHub and installs them on request (or on its own)."""

    def __init__(self, state, stop_services):
        self.state = state
        self.stop_services = stop_services
        self.latest = None
        self.checked_at = 0.0
        self.error = ""
        self.download = None      # {"done": bytes, "total": bytes} while downloading
        self.lock = threading.Lock()

    def enabled(self) -> bool:
        return bool(release.GITHUB_REPO) and managed()

    def info(self) -> dict:
        current = manifest().get("version", "dev")
        latest = self.latest or {}
        return {
            "repo": release.GITHUB_REPO,
            "enabled": self.enabled(),
            "checked_at": self.checked_at,
            "error": self.error,
            "latest": {k: latest.get(k) for k in ("version", "name", "published_at", "html_url", "body", "notes", "size")}
                      if latest else None,
            "available": bool(latest) and release.is_newer(latest["version"], current),
            "auto_install": bool(self.state.settings.get("auto_update", False)),
            "download": self.download,
        }

    def check(self) -> dict:
        try:
            self.latest = release.latest_release()
            self.error = ""
        except (release.ReleaseError, OSError, ValueError) as exc:
            self.error = str(exc) if str(exc).startswith("err_") else "err_update_github_network"
            log.warning("update check failed: %s", exc)
        self.checked_at = time.time()
        return self.info()

    def install_latest(self) -> dict:
        if not self.enabled():
            raise release.ReleaseError("err_update_unmanaged")
        if not self.lock.acquire(blocking=False):
            raise release.ReleaseError("err_update_running")
        try:
            if not self.latest:
                self.check()
            if not self.latest:
                raise release.ReleaseError(self.error or "err_update_github_none")
            rel = self.latest
            self.download = {"done": 0, "total": rel.get("size", 0), "version": rel["version"]}

            def progress(done, total):
                self.download = {"done": done, "total": total or rel.get("size", 0), "version": rel["version"]}

            blob = release.download_release(rel, progress)
            m = release.install_zip(blob)
            release.activate(m["version"])
            self.state.log("updated", version=m["version"])
            schedule_restart(self.stop_services)
            return m
        except Exception:
            self.download = None
            raise
        finally:
            self.lock.release()

    def install_in_background(self):
        def run():
            try:
                self.install_latest()
            except Exception as exc:  # shown in the UI via self.error
                self.error = str(exc) if str(exc).startswith("err_") else "err_update_github_network"
                log.warning("update failed: %s", exc)
        threading.Thread(target=run, daemon=True).start()

    def loop(self, stop_event):
        stop_event.wait(30)  # let the app settle first
        while not stop_event.is_set():
            if self.enabled():
                info = self.check()
                rolled = release.APP_ROOT / "rolled-back"
                skip = rolled.exists() and rolled.read_text().strip() == (info["latest"] or {}).get("version")
                if info["available"] and info["auto_install"] and not self.download and not skip:
                    log.info("installing update %s automatically", info["latest"]["version"])
                    self.install_in_background()
            stop_event.wait(CHECK_EVERY)
