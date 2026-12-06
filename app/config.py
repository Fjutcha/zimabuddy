"""Runtime settings, read from environment variables."""
import os
from pathlib import Path


def _path(name: str, default: str) -> Path:
    return Path(os.environ.get(name, default))


CONFIG_DIR = _path("BB_CONFIG_DIR", "/config")
DATA_DIR = _path("BB_DATA_DIR", "/data")            # the NAS data you can back up (ZimaOS: /DATA)
# Everything this app writes into your data lives in one visible folder:
#   /DATA/BuddyBackup/Stored for buddies/<Buddy> (<ID>)/<Folder>/   encrypted data you keep for buddies
#   /DATA/BuddyBackup/Restored/                                     your restores
APP_DATA_DIR = _path("BB_APP_DATA_DIR", str(DATA_DIR / "BuddyBackup"))
STORE_DIR = _path("BB_STORE_DIR_V2", str(APP_DATA_DIR / "Stored for buddies"))
RESTORE_DIR = _path("BB_RESTORE_DIR", str(APP_DATA_DIR / "Restored"))
# Before 1.3 buddies' data was kept in a separate volume (BB_STORE_DIR, e.g. /buddystore/<ID>/<folder>);
# it is moved into STORE_DIR automatically.
LEGACY_STORE_DIR = os.environ.get("BB_STORE_DIR", "")

SYNCTHING_HOME = CONFIG_DIR / "syncthing"
CTL_DIR = CONFIG_DIR / "ctl"
STATE_FILE = CONFIG_DIR / "state.json"

SYNCTHING_BIN = os.environ.get("BB_SYNCTHING_BIN", "syncthing")
SYNCTHING_GUI = os.environ.get("BB_SYNCTHING_GUI", "127.0.0.1:8384")

# For tests / advanced setups: talk to an already running Syncthing instead of starting one.
EXTERNAL_SYNCTHING_URL = os.environ.get("BB_EXTERNAL_SYNCTHING_URL", "")
EXTERNAL_SYNCTHING_KEY = os.environ.get("BB_EXTERNAL_SYNCTHING_KEY", "")

# Paths (relative to DATA_DIR) that are never backed up, e.g. this app's own data on ZimaOS.
EXCLUDE = [x.strip().strip("/") for x in os.environ.get("BB_EXCLUDE", "AppData/buddy-backup,BuddyBackup").split(",") if x.strip()]

# Extra host names the web UI answers to (e.g. a MyFRITZ or reverse-proxy name), comma-separated.
ALLOWED_HOSTS = {h.strip().lower() for h in os.environ.get("BB_ALLOWED_HOSTS", "").split(",") if h.strip()}

UI_PASSWORD = os.environ.get("BB_UI_PASSWORD", "")
LOOP_SECONDS = float(os.environ.get("BB_LOOP_SECONDS", "20"))
DEFAULT_KEEP_DAYS = int(os.environ.get("BB_DEFAULT_KEEP_DAYS", "30"))
# Free space Syncthing must leave on the disk that holds your buddies' data.
STORE_MIN_FREE_PERCENT = float(os.environ.get("BB_STORE_MIN_FREE_PERCENT", "5"))

def _version() -> str:
    import json
    try:
        with open(Path(__file__).resolve().parent.parent / "manifest.json", encoding="utf-8") as fh:
            return json.load(fh).get("version", "dev")
    except (OSError, ValueError):
        return "dev"


APP_VERSION = _version()
