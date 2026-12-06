"""End-to-end test: two Buddy Backup instances against the fake Syncthing network.

Run:  python -m pytest -q tests/test_e2e.py
"""
import os
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path

import json

import httpx
import pytest

ROOT = Path(__file__).resolve().parent.parent
TMP = Path("/tmp/bb-e2e")
FAKE_PORT = 18300
PORTS = {"a": 18301, "b": 18302}
KEY = "test-key"


def wait_for(fn, timeout=25, msg="condition"):
    end = time.time() + timeout
    last = None
    while time.time() < end:
        try:
            last = fn()
            if last:
                return last
        except Exception as exc:  # noqa
            last = exc
        time.sleep(0.4)
    raise AssertionError(f"timeout waiting for {msg}: {last!r}")


@pytest.fixture(scope="module")
def env():
    shutil.rmtree(TMP, ignore_errors=True)
    procs = []
    fake_env = dict(os.environ, FAKE_NODES="a,b,c")
    procs.append(subprocess.Popen([sys.executable, "-m", "uvicorn", "tests.fake_syncthing:app", "--port", str(FAKE_PORT),
                                   "--log-level", "warning"], cwd=ROOT, env=fake_env))
    wait_for(lambda: httpx.get(f"http://127.0.0.1:{FAKE_PORT}/_nodes", headers={"X-API-Key": KEY}).status_code == 200,
             msg="fake syncthing")
    for name, port in PORTS.items():
        base = TMP / name
        for d in ("config", "data/Photos/2024", "data/Documents"):
            (base / d).mkdir(parents=True, exist_ok=True)
        e = dict(os.environ,
                 BB_CONFIG_DIR=str(base / "config"), BB_DATA_DIR=str(base / "data"),
                 BB_EXTERNAL_SYNCTHING_URL=f"http://127.0.0.1:{FAKE_PORT}/{name}", BB_EXTERNAL_SYNCTHING_KEY=KEY,
                 BB_LOOP_SECONDS="0.5", BB_GB_BYTES="1000", BB_SIZE_WALK_SECONDS="0", BB_NAME="Lars-NAS" if name == "a" else "Mia-NAS")
        procs.append(subprocess.Popen([sys.executable, "-m", "uvicorn", "app.main:app", "--port", str(port),
                                       "--log-level", "warning"], cwd=ROOT, env=e))
    for port in PORTS.values():
        wait_for(lambda p=port: httpx.get(f"http://127.0.0.1:{p}/healthz").status_code == 200, msg="app up")
    # sample data on A
    (TMP / "a/data/Photos/2024/holiday-beach.jpg").write_bytes(b"JPEGDATA-secret-beach" * 20)
    (TMP / "a/data/Photos/family.png").write_bytes(b"PNG-family-secret" * 10)
    clients = {name: httpx.Client(base_url=f"http://127.0.0.1:{port}", timeout=20) for name, port in PORTS.items()}
    for c in clients.values():
        r = c.post("/api/auth/setup", json={"password": "correct horse 1"})
        assert r.status_code == 200, r.text
    yield clients
    for p in procs:
        p.send_signal(signal.SIGINT)
    for p in procs:
        try:
            p.wait(timeout=10)
        except subprocess.TimeoutExpired:
            p.kill()


def status(c):
    return c.get("/api/status").json()


def fake(path, method="GET", **kw):
    return httpx.request(method, f"http://127.0.0.1:{FAKE_PORT}{path}", headers={"X-API-Key": KEY}, **kw)


def test_full_flow(env):
    a, b = env["a"], env["b"]
    sa, sb = status(a), status(b)
    id_a, id_b = sa["me"]["id"], sb["me"]["id"]
    assert sa["me"]["online"] is True
    assert a.get("/api/me/qr.svg").headers["content-type"].startswith("image/svg")

    # invalid id / own id
    assert a.post("/api/buddies", json={"id": "nope", "name": "x"}).json()["error"] == "err_invalid_id"
    assert a.post("/api/buddies", json={"id": id_a, "name": "x"}).json()["error"] == "err_own_id"

    # 1. A adds B
    r = a.post("/api/buddies", json={"id": id_b.lower(), "name": "Mia", "request_gb": 1})
    assert r.status_code == 200, r.text
    assert status(a)["buddies"][0]["phase"] == "pending_out"

    # 2. B sees an incoming request with the same verification words
    inc = wait_for(lambda: status(b)["incoming"], msg="incoming request on B")[0]
    assert inc["id"] == id_a and inc["name"] == "Lars-NAS"
    assert inc["words"] == status(a)["buddies"][0]["words"]

    # 3. B accepts and grants 2 "GB" (2000 bytes in the test)
    assert b.post(f"/api/incoming/{id_a}/accept", json={"grant_gb": 2, "name": "Lars"}).status_code == 200
    wait_for(lambda: status(a)["buddies"][0]["phase"] == "active", msg="A sees B active")
    bud_a = wait_for(lambda: (x := status(a)["buddies"][0]) and x["theirs"] and x["theirs"]["grant_gb"] == 2 and x,
                     msg="A sees grant")
    assert bud_a["connection"] == "relay"
    assert status(b)["buddies"][0]["phase"] == "active"
    assert status(b)["incoming"] == []

    # 4. A picks folders; B receives encrypted data only
    r = a.patch(f"/api/buddies/{id_b}", json={"sources": [str(TMP / "a/data/Photos")], "use_gb": 1})
    assert r.status_code == 200, r.text
    store_b = TMP / "b/data/BuddyBackup/Stored for buddies" / f"Lars ({id_a[:7]})"
    wait_for(lambda: len([p for p in store_b.rglob("*.enc")]) == 2, msg="encrypted files at B")
    # readable layout: <buddy name (id)>/<folder name>/..., with a README
    wait_for(lambda: (store_b / "Photos").is_dir() and (store_b / "README.txt").exists(), msg="readable store layout")
    assert "Lars" in (store_b / "README.txt").read_text()
    for p in (store_b / "Photos").rglob("*"):
        assert "beach" not in p.name and "family" not in p.name
        if p.is_file():
            assert b"secret" not in p.read_bytes()
    wait_for(lambda: (x := status(a)["buddies"][0])["mine"]["last_backup_at"] > 0 and x["folders"][0]["completion"] == 100,
             msg="backup done")
    # B reports usage back to A through the control folder
    wait_for(lambda: (status(a)["buddies"][0]["theirs"] or {}).get("usage_bytes", 0) > 0, msg="usage reported")

    # the folder label that travels to B is neutral
    cfg_b = fake("/b/rest/config/folders").json()
    labels = [f["label"] for f in cfg_b]
    assert not any("Photos" in l for l in labels), labels

    # the app's own folder inside DATA is never backed up
    (TMP / "a/data/AppData/buddy-backup").mkdir(parents=True, exist_ok=True)
    a.patch(f"/api/buddies/{id_b}", json={"sources": [str(TMP / "a/data/Photos"), str(TMP / "a/data/AppData")]})
    sid_app = [f["id"] for f in status(a)["buddies"][0]["folders"] if f["path"].endswith("AppData")][0]
    assert "/buddy-backup" in fake(f"/a/rest/db/ignores?folder={sid_app}").json()["ignore"]
    a.patch(f"/api/buddies/{id_b}", json={"sources": [str(TMP / "a/data/Photos")]})

    # 5. Quota: A's own cap is 1 (=1000 bytes); exceed it -> B pauses, A is told
    (TMP / "a/data/Photos/big.raw").write_bytes(os.urandom(3000))
    wait_for(lambda: status(b)["buddies"][0]["mine"]["quota_paused"], msg="B pauses over quota")
    wait_for(lambda: (status(a)["buddies"][0]["theirs"] or {}).get("over_quota"), msg="A sees over quota")
    # raising the cap within the grant is not enough (grant 2 = 2000 bytes) ...
    a.patch(f"/api/buddies/{id_b}", json={"use_gb": 50})
    time.sleep(2)
    assert status(b)["buddies"][0]["mine"]["quota_paused"]
    # ... B grants more -> resumes
    b.patch(f"/api/buddies/{id_a}", json={"grant_gb": 20})
    wait_for(lambda: not status(b)["buddies"][0]["mine"]["quota_paused"], msg="B resumes")
    wait_for(lambda: len(list(store_b.rglob("*.enc"))) >= 3, msg="big file arrives")

    # 6. Restore: A pulls its data back from B and decrypts it
    (TMP / "a/data/Photos/2024/holiday-beach.jpg").unlink()
    time.sleep(1.5)
    sid = status(a)["buddies"][0]["folders"][0]["id"]
    r = a.post(f"/api/buddies/{id_b}/restore/{sid}")
    assert r.status_code == 200, r.text
    target = Path(r.json()["target"])
    f = wait_for(lambda: (x := status(a)["buddies"][0]["folders"][0]).get("restore", {}).get("done") and x,
                 msg="restore done")
    restored = {p.name for p in target.rglob("*") if p.is_file() and not p.name.startswith(".st")}
    assert {"family.png", "big.raw"} <= restored, restored
    # the deleted file is gone at B too (sync), but kept as a version
    assert list((store_b / "Photos" / ".stversions").glob("*")), "deleted file should be versioned at B"
    assert a.post(f"/api/buddies/{id_b}/restore/{sid}/finish").status_code == 200
    assert status(a)["buddies"][0]["folders"][0]["paused"] is True
    assert a.post(f"/api/sources/{sid}/resume").status_code == 200

    # pre-1.3 layout (/buddystore/<ID>/<folder id>) is moved into the readable layout on its own
    legacy = TMP / "b/legacy-store" / id_a[:7] / sid
    legacy.parent.mkdir(parents=True, exist_ok=True)
    fake(f"/b/rest/config/folders/{sid}", "PATCH", json={"paused": True})
    import shutil as _sh
    _sh.move(str(store_b / "Photos"), str(legacy))
    fake(f"/b/rest/config/folders/{sid}", "PATCH", json={"path": str(legacy), "paused": False})
    wait_for(lambda: (store_b / "Photos").is_dir() and not legacy.exists(), msg="legacy store migrated")
    assert len(list((store_b / "Photos").glob("*.enc"))) >= 2

    # renaming a buddy renames their folder on disk (moved, not downloaded again)
    b.patch(f"/api/buddies/{id_a}", json={"name": "Lars G"})
    store_b2 = store_b.parent / f"Lars G ({id_a[:7]})"
    wait_for(lambda: len(list((store_b2 / "Photos").glob("*.enc"))) >= 2 and not store_b.exists(), msg="store folder renamed")
    store_b = store_b2

    # 7. Decline: node C (not running the app) tries to pair with A
    fake("/c/rest/config/devices/" + id_a, "PUT", json={"deviceID": id_a, "name": "A"})
    id_c = fake("/_nodes").json()["c"]
    wait_for(lambda: any(i["id"] == id_c for i in status(a)["incoming"]), msg="C pending on A")
    assert a.post(f"/api/incoming/{id_c}/decline").status_code == 200
    time.sleep(1.5)
    assert not any(i["id"] == id_c for i in status(a)["incoming"])

    # 8. Remove buddy
    assert b.delete(f"/api/buddies/{id_a}?delete_data=true").status_code == 200
    assert not store_b.exists()
    assert status(b)["buddies"] == []

    # file browser stays inside the data dir
    assert a.get("/api/fs", params={"path": "../../"}).json()["error"] == "err_path_outside"
    names = [d["name"] for d in a.get("/api/fs").json()["dirs"]]
    assert "Photos" in names and "BuddyBackup" not in names
    # restores land in the visible app folder
    assert str(target).startswith(str(TMP / "a/data/BuddyBackup/Restored"))


def test_security(env):
    a = env["a"]
    base = str(a.base_url)
    anon = httpx.Client(base_url=base, timeout=10)
    # everything but login/health/static needs a session
    for path in ("/api/status", "/api/update", "/api/me/qr.svg", "/api/fs"):
        assert anon.get(path).status_code == 401, path
    assert anon.post("/api/kit", json={"passphrase": "x" * 12}).status_code == 401
    assert anon.post("/api/update", files={"file": ("x.zip", b"x")}).status_code == 401
    assert anon.get("/healthz").status_code == 200 and anon.get("/").status_code == 200
    # a password can't be set twice
    assert anon.post("/api/auth/setup", json={"password": "attacker-pass"}).status_code == 409
    # cross-site requests are refused even with a valid session
    r = a.post("/api/settings", json={"name": "x"}, headers={"Origin": "http://evil.example"})
    assert r.status_code == 403
    r = a.post("/api/settings", json={"name": "x"}, headers={"Sec-Fetch-Site": "cross-site"})
    assert r.status_code == 403
    # headers
    h = a.get("/api/status").headers
    assert "frame-ancestors 'none'" in h["content-security-policy"] and h["x-frame-options"] == "DENY"
    assert h["cache-control"] == "no-store"
    # cookie flags
    r = anon.post("/api/auth/login", json={"password": "correct horse 1"})
    sc = r.headers["set-cookie"].lower()
    assert r.status_code == 200 and "httponly" in sc and "samesite=strict" in sc
    # forged / tampered session
    bad = httpx.Client(base_url=base, cookies={"bb_session": "9999999999.abc.def.0123"})
    assert bad.get("/api/status").status_code == 401
    # changing the password logs out old sessions
    old = httpx.Client(base_url=base, cookies=dict(a.cookies))
    assert old.get("/api/status").status_code == 200
    r = a.post("/api/password", json={"current": "correct horse 1", "new": "new horse battery"})
    assert r.status_code == 200
    a.cookies.update(r.cookies)
    assert old.get("/api/status").status_code == 401
    assert a.get("/api/status").status_code == 200
    # DNS rebinding: unknown host names are refused
    assert anon.get("/api/auth", headers={"Host": "evil.example.com"}).status_code == 403
    assert anon.get("/api/auth", headers={"Host": "zimaos.local:8742"}).status_code == 200
    # logging out ends the session on the server
    tok = httpx.Client(base_url=base); r = tok.post("/api/auth/login", json={"password": "new horse battery"})
    stolen = dict(tok.cookies)
    tok.post("/api/auth/logout")
    assert httpx.Client(base_url=base, cookies=stolen).get("/api/status").status_code == 401
    # brute force is throttled
    codes = [anon.post("/api/auth/login", json={"password": f"wrong{i}"}).status_code for i in range(7)]
    assert 429 in codes, codes


def test_ctl_untrusted(tmp_path, monkeypatch):
    """A malicious buddy control file can't break quotas or paths."""
    sys.path.insert(0, str(ROOT))
    monkeypatch.setenv("BB_CONFIG_DIR", str(tmp_path / "cfg"))
    import importlib
    from app import config as cfg
    importlib.reload(cfg)
    from app import engine as eng_mod
    importlib.reload(eng_mod)
    class St:
        def pending_folders(self, _bid):
            return {}

        def my_id(self):
            return "AAAAAAA-AAAAAAA-AAAAAAA-AAAAAAA-AAAAAAA-AAAAAAA-AAAAAAA-AAAAAAA"
    from app.state import State
    e = eng_mod.Engine(State(tmp_path / "s.json"), St())
    bid = "BBBBBBB-BBBBBBB-BBBBBBB-BBBBBBB-BBBBBBB-BBBBBBB-BBBBBBB-BBBBBBB"
    d = e.ctl_path(bid); d.mkdir(parents=True)
    (d / f"{bid}.json").write_text(json.dumps({"use_gb": "lots", "keep_days": 99999, "name": "<img src=x>" * 50,
                                               "folders": {"bbdata-x": "../../etc"}, "store_status": "nope"}))
    c = e.read_ctl(bid)
    assert c["use_gb"] == 0 and c["keep_days"] == 365 and len(c["name"]) <= 60 and c["store_status"] == {}
    assert e.safe_name(c["folders"]["bbdata-x"]) == "_.._etc"

    # non-finite numbers don't crash anything
    (d / f"{bid}.json").write_text('{"keep_days": Infinity, "use_gb": 1e999, "grant_gb": NaN}')
    assert e.read_ctl(bid) == {}
    (d / f"{bid}.json").write_text('{"use_gb": 1e999}')
    assert e.read_ctl(bid)["use_gb"] == 0

    # a symlink planted by the buddy is never followed – not for reading ...
    secret = tmp_path / "secret.txt"; secret.write_text('{"name": "leaked"}')
    (d / f"{bid}.json").unlink(); os.symlink(secret, d / f"{bid}.json")
    assert e.read_ctl(bid) == {}
    (d / f"{bid}.json").unlink(); os.symlink("/dev/zero", d / f"{bid}.json")
    assert e.read_ctl(bid) == {}

    # ... nor for writing our own file
    from app.state import new_buddy
    e.state.buddies[bid] = {**new_buddy(bid, "Mallory"), "accepted": True}
    victim = tmp_path / "victim.txt"; victim.write_text("precious")
    os.symlink(victim, d / f"{e.my_id}.json")
    for name in (".AAAAAAA.json.tmp",):
        os.symlink(victim, d / name)
    e._store_status = lambda _bid: {}
    e.write_ctl(bid)
    assert victim.read_text() == "precious"
    assert (d / f"{e.my_id}.json").is_file() and not (d / f"{e.my_id}.json").is_symlink()

    # a buddy can only offer folders named after its own device id, and not reuse ids
    class St2(St):
        def pending_folders(self, _bid):
            off = {"offeredBy": {bid: {"receiveEncrypted": True, "label": "x"}}}
            return {"bbdata-aaaaaaa-0123456789": off, "bbdata-bbbbbbb-0123456789": off}
    e.st = St2()
    e.state.sources["bbdata-bbbbbbb-xxxx"] = {"id": "x", "path": "/x", "label": "x"}
    e.accept_pending_folders()
    assert list(e.state.buddies[bid]["store_folders"]) == ["bbdata-bbbbbbb-0123456789"]

    # store folder names are fixed once: a later label can't move or merge folders
    e.state.buddies[bid]["store_folders"]["bbdata-bbbbbbb-1111111111"] = {"label": "y"}
    (d / f"{bid}.json").unlink()
    (d / f"{bid}.json").write_text(json.dumps({"folders": {"bbdata-bbbbbbb-0123456789": "Photos",
                                                          "bbdata-bbbbbbb-1111111111": "Photos"}}))
    first = {k: v.name for k, v in e.store_paths(bid).items()}
    assert len(set(first.values())) == 2 and "Photos" in first.values()
    (d / f"{bid}.json").write_text(json.dumps({"folders": {"bbdata-bbbbbbb-0123456789": "README.txt",
                                                          "bbdata-bbbbbbb-1111111111": "Other"}}))
    assert {k: v.name for k, v in e.store_paths(bid).items()} == first


def test_kit_roundtrip():
    sys.path.insert(0, str(ROOT))
    from app import kit
    blob = kit.build("correct horse battery", {"x": 1}, b"CERT", b"KEY")
    assert b"CERT" not in blob
    out = kit.open_kit("correct horse battery", blob)
    assert out["state"] == {"x": 1} and out["key"] == "KEY"
    with pytest.raises(ValueError, match="kit_wrong_passphrase"):
        kit.open_kit("wrong passphrase!!", blob)
    with pytest.raises(ValueError, match="passphrase_too_short"):
        kit.build("short", {}, b"", b"")
