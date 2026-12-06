# Security

## What is protected, and how

| Asset | Protection |
|---|---|
| Your files at a buddy | Syncthing "untrusted device" encryption with a random 32-byte password per buddy: contents (XChaCha20-Poly1305) and file names (AES-SIV) are encrypted; folder IDs are keyed with a local secret. Folder names are shared only if you allow it (Settings). |
| Transport | Syncthing TLS between devices (device ID = certificate fingerprint), relays only see ciphertext. Pairing shows four words derived from both IDs to rule out a wrong peer. |
| Web UI | Password (scrypt) set on first visit or via `BB_UI_PASSWORD`; signed HttpOnly `SameSite=Strict` session cookie bound to the password (changing it logs out everything; logout revokes the session); throttled login; same-origin check for every state-changing request; host-name allow-list against DNS rebinding; CSP `script-src 'self'`, `frame-ancestors 'none'`, `nosniff`, no-referrer. |
| First start | The first password can be set without a code for 30 minutes after the app starts; later it needs the one-time code from `AppData/buddy-backup/config/setup-code.txt`. The fallback package upload always needs that code. |
| Keys and state | `/config` files are `0600`. The recovery kit is encrypted with your passphrase (scrypt + AES-256-GCM). The Syncthing API listens on 127.0.0.1 inside the container with a random key. |
| Updates | Releases come from GitHub over TLS; the asset size and SHA-256 digest are checked when GitHub provides them. ZIPs are unpacked with limits (size, file count), without symlinks or paths outside the release folder. Syncthing itself is pinned by SHA-256. A crashing release is rolled back automatically. |
| Container | `no-new-privileges`, all capabilities dropped except those needed to read and write your files. |

## What a buddy can and can't do

A paired buddy NAS is treated as untrusted:

- It only ever receives encrypted data. Folders it offers are accepted only as *receive encrypted*, only with IDs derived from its own device ID, at most 50, and never with an ID that another buddy or one of your folders already uses.
- The shared control folder carries exactly two JSON files (ignore patterns); they are read without following symlinks, size-limited, type-checked and clamped. Our own file is written via an exclusive temp file and never through a link.
- Its storage is measured over its whole folder and paused at the limit you set (checked every ~30 seconds; Syncthing additionally keeps 5 % of the disk free).
- Folder directory names on your NAS are fixed once; a buddy can't move or merge them.

## Known limits

- The container mounts `/DATA` read-write (needed for backups and restores) and runs as root inside the container.
- Within one quota check interval a buddy on a fast link can exceed its limit by what it transfers in that time.
- Anyone who can publish releases to the GitHub repository can ship code to every installation that uses GitHub updates. Protect that account (2FA) and use a fine-grained token with read access only.
- The web UI is plain HTTP inside your LAN. Don't expose port 8742 to the internet; use a VPN for remote access.

## Reporting a problem

Open a private security advisory in the GitHub repository.
