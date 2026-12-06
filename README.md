# Buddy Backup

Encrypted backups to a friend's NAS – and theirs to yours. Built for ZimaOS, runs anywhere Docker runs.

- **No port forwarding, no router changes.** Both NAS only connect outbound. Syncthing's global discovery, NAT traversal (UPnP / hole punching) and the public relay pool find a way through.
- **Pair by ID, confirm on the other side.** You enter your buddy's Buddy ID, your buddy confirms the request in their app and compares four security words with you.
- **Quota on both sides.** Your buddy sets a maximum; you choose how much of it to use. If the limit is reached, your buddy's NAS pauses receiving.
- **End-to-end encrypted.** Your buddy stores only encrypted blocks with encrypted file names. The keys stay on your NAS (and in your recovery kit).
- **Versions.** Changed or deleted files are kept as encrypted versions at your buddy for a period you choose (default 30 days).
- **Restore** a folder from any buddy, or set up a dead NAS again with the recovery kit.
- English / German UI, light and dark mode.

## How it works

```
 your NAS                                            buddy's NAS
┌─────────────────────────┐                      ┌─────────────────────────┐
│ Buddy Backup (web UI)   │                      │ Buddy Backup (web UI)   │
│   └ Syncthing (local)   │◄── TLS, outbound ──► │   └ Syncthing (local)   │
│ /DATA/Photos  send-only │  direct or via relay │ /DATA/BuddyBackup/…     │
│   encrypted per buddy   │                      │   "receive encrypted"   │
└─────────────────────────┘                      └─────────────────────────┘
```

Buddy Backup runs Syncthing inside the container and drives it through its local API:

| Piece | How |
|---|---|
| Buddy ID | Syncthing device ID (derived from the device's TLS certificate) |
| Pairing | You add the buddy's device; it shows up as a request on their side; they confirm |
| Security words | 4 words derived from both device IDs (SHA-256), shown on both sides |
| Your data | Each chosen folder is shared *send-only* with a per-buddy encryption password (Syncthing "untrusted device" encryption: XChaCha20-Poly1305 for data, AES-SIV for file names, keys derived with scrypt) |
| Their data | Accepted only as *receive-encrypted* folders – plain folders are refused |
| Quota | Buddy Backup measures what a buddy stores and pauses their folders when it's over the limit (your grant, or less if they chose less) |
| Control channel | A small folder per pair; each side writes one JSON file (name, grant, request, usage) |
| Restore | The folder is re-created as *receive-only* with your password and decrypted into `/DATA/BuddyBackup/Restored/…` |

Folder labels that travel to your buddy are neutral ("Buddy Backup ABC1234 9f3e"), so folder names stay private too.

## Install on ZimaOS (Custom Install)

1. ZimaOS dashboard → **App Store → Custom Install → Import** and paste [`docker-compose.yml`](docker-compose.yml) (also attached to every release).
2. Open `http://<your-zimaos>:8742`. On the first start the container downloads the newest release from GitHub, then Syncthing and the Python packages – a progress page shows each step. Takes a few minutes once.
3. **Settings → Recovery kit:** download it and keep it somewhere safe (not on this NAS).

Private repository? Set `BB_GITHUB_TOKEN` in the compose file (a fine-grained token with read access to *Contents* of this repository). Without access, the setup page falls back to uploading `buddy-backup-<version>.zip` by hand. The app icon in the ZimaOS dashboard is loaded from this repository, so it only shows when the repository is public.

### Updates

The app looks for new GitHub releases every 6 hours (and on **Settings → Updates → Check now**). A new version shows up as a banner with its patch notes; **Install now** downloads it (with progress), the app restarts and shows what's new. Turn on **Install updates automatically** to skip the click.

- The last three versions stay installed; **Switch to …** goes back to one of them.
- If a new version crashes three times in a row right after the update, the launcher switches back to the previous version automatically (and doesn't auto-install that version again).
- A ZIP can still be uploaded by hand under *Manual update*.

### Publishing a release

1. Raise `version` and write the patch notes (`en` / `de`) in `manifest.json`.
2. Commit, then either push a tag (`git tag v1.4.0 && git push origin v1.4.0`) or create a release with tag `v1.4.0` on GitHub.
3. The **Release** GitHub Action runs the tests, builds `buddy-backup-<version>.zip`, `docker-compose.yml` and `manifest.json`, and publishes them as a release. Every NAS sees it at its next check.

### Volumes

| Container | Host (default) | Purpose |
|---|---|---|
| `/app` | `/DATA/AppData/buddy-backup/app` | App releases, Python packages, Syncthing binary |
| `/config` | `/DATA/AppData/buddy-backup/config` | Identity, keys, state, Syncthing database |
| `/data` | `/DATA` | What you can back up – and the visible `BuddyBackup` folder (see below) |

### Where things are stored

```
/DATA/BuddyBackup/
├── Stored for buddies/
│   ├── Mia (JIQH7Y7)/          one folder per buddy: name + start of their Buddy ID
│   │   ├── README.txt          whose data this is
│   │   ├── Photos/             their folders, encrypted (file names too)
│   │   └── Documents/
│   └── Jonas (B2QYXSE)/…
└── Restored/                    your restores
```

Folder names come from your buddy (they can switch this off under Settings; then you see "Folder 1a2b"). `/DATA/BuddyBackup` itself is never backed up. Installs before 1.3 kept this data in `/DATA/AppData/buddy-backup/store`; it is moved here automatically.

Syncthing places a hidden `.stfolder` marker and a `.stignore` file in every folder you back up. The marker protects you: if a disk is missing, the backup of that folder stops instead of deleting the copy at your buddy.

### Environment

| Variable | Default | |
|---|---|---|
| `BB_NAME` | `ZimaOS` | Name your buddies see (also settable in the UI) |
| `BB_UI_PASSWORD` | – | Fixed UI password from the compose file (otherwise you set it on first visit) |
| `BB_EXCLUDE` | `AppData/buddy-backup,BuddyBackup` | Comma-separated paths below `/DATA` that are never backed up |
| `BB_DEFAULT_KEEP_DAYS` | `30` | Default version retention you ask your buddy for |
| `BB_STORE_MIN_FREE_PERCENT` | `5` | Free space Syncthing always leaves on the disk with your buddies' data |
| `BB_PORT` | `8742` | Web UI port inside the container |
| `BB_APP_ROOT` | `/app` | Where releases, packages and the Syncthing binary live |
| `BB_GITHUB_REPO` | `Fjutcha/zimabuddy` | Where updates come from (empty = no GitHub updates) |
| `BB_GITHUB_TOKEN` | – | Only for a private repository: token with read access to its contents |
| `BB_UPDATE_CHECK_HOURS` | `6` | How often to look for updates |
| `BB_ALLOWED_HOSTS` | – | Extra host names for the web UI (IP addresses, plain names and `.local`/`.lan`/`.fritz.box` always work) |

The web UI asks for a password on first visit (see [SECURITY.md](SECURITY.md)). Keep port 8742 inside your LAN; for remote access use a VPN rather than a port forward.

## Usage

1. **Buddies → Add buddy**: send your Buddy ID to your friend (copy or QR), enter theirs, choose how much storage you'd like.
2. Your friend sees the request under **Overview → Buddy requests**, compares the four words with you, sets a maximum and confirms.
3. Open the buddy, **Choose folders**, set your quota and how long versions are kept → **Save**. The first upload starts.
4. Want to store their backup too? Set **Storage you give** on the buddy page.

### Restore

- **Restore** page → pick the folder → files are decrypted into `/DATA/BuddyBackup/Restored/<buddy> - <folder> <date>`.
- **Finish** switches the folder back to backup mode, but keeps it *paused*. Move your files back, then **Resume backup**. (Resuming an empty folder would make the copy at your buddy empty as well – old versions stay there for the retention period.)

### New or dead NAS

Install Buddy Backup, open **Settings → Restore from recovery kit**, upload the kit and enter the passphrase. Your Buddy ID is the same as before, so your buddies reconnect automatically. All backups start *paused*; restore your folders first, then resume.

## Development

```sh
pip install -r requirements.txt pytest
python -m pytest -q tests/
```

The tests run two app instances against `tests/fake_syncthing.py`, an in-memory imitation of the Syncthing REST API that simulates pairing, relayed connections, encrypted transfers, versions and restores.

Project layout:

```
bootstrap.py     first-run setup page (embedded into docker-compose.yml)
launcher.py      downloads Syncthing, installs packages, runs + restarts the app, auto-rollback
release.py       installs / switches release ZIPs
manifest.json    version and patch notes
tools/           compose template and release builder
.github/         release workflow (tag v* → GitHub release)
app/main.py      FastAPI app, API routes, background loop
app/updater.py   in-app updates
app/engine.py    pairing, quotas, folder sync config, restore, status
app/st.py        Syncthing process + REST client
app/kit.py       recovery kit (scrypt + AES-256-GCM)
app/static/      web UI (vanilla JS, EN/DE, light/dark)
```

---

## Kurz auf Deutsch

Buddy Backup sichert deine Ordner verschlüsselt auf das NAS eines Freundes (und umgekehrt) – **ohne Portfreigabe**. Buddy-ID austauschen, der Buddy bestätigt und legt ein Maximum fest, du wählst Ordner und Kontingent. Dein Buddy sieht nur verschlüsselte Daten und verschlüsselte Dateinamen.

**Installation:** In ZimaOS unter *App Store → Custom Install* die `docker-compose.yml` importieren, dann `http://<zimaos>:8742` öffnen und einmalig `buddy-backup-<version>.zip` hochladen. Updates später unter *Einstellungen → Updates* als ZIP hochladen.

**Wichtig:** Unter *Einstellungen → Recovery-Kit* das Kit herunterladen und sicher aufbewahren. Ohne Kit lassen sich die Backups nach einem NAS-Defekt nicht entschlüsseln.
