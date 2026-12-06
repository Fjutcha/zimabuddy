"""Recovery kit: everything needed to get your backups back if this NAS dies.

It contains the Syncthing identity (certificate + key, i.e. your Buddy ID),
the encryption passwords for your data at each buddy and the app state.
The file is encrypted with a passphrase you choose (scrypt + AES-256-GCM).
"""
import base64
import json
import os
import time

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt

FORMAT = "buddy-backup-kit-1"
MIN_PASSPHRASE = 10


def _key(passphrase: str, salt: bytes) -> bytes:
    return Scrypt(salt=salt, length=32, n=2 ** 15, r=8, p=1).derive(passphrase.encode("utf-8"))


def build(passphrase: str, state: dict, cert_pem: bytes, key_pem: bytes) -> bytes:
    if len(passphrase) < MIN_PASSPHRASE:
        raise ValueError("passphrase_too_short")
    payload = json.dumps({
        "created": time.time(),
        "state": state,
        "cert": cert_pem.decode(),
        "key": key_pem.decode(),
    }).encode()
    salt, nonce = os.urandom(16), os.urandom(12)
    ct = AESGCM(_key(passphrase, salt)).encrypt(nonce, payload, FORMAT.encode())
    return json.dumps({
        "format": FORMAT,
        "kdf": "scrypt-n32768-r8-p1",
        "salt": base64.b64encode(salt).decode(),
        "nonce": base64.b64encode(nonce).decode(),
        "ciphertext": base64.b64encode(ct).decode(),
    }, indent=2).encode()


def open_kit(passphrase: str, blob: bytes) -> dict:
    try:
        outer = json.loads(blob)
        if outer.get("format") != FORMAT:
            raise ValueError
        salt = base64.b64decode(outer["salt"])
        nonce = base64.b64decode(outer["nonce"])
        ct = base64.b64decode(outer["ciphertext"])
    except Exception as exc:
        raise ValueError("kit_invalid") from exc
    try:
        payload = AESGCM(_key(passphrase, salt)).decrypt(nonce, ct, FORMAT.encode())
    except Exception as exc:
        raise ValueError("kit_wrong_passphrase") from exc
    return json.loads(payload)
