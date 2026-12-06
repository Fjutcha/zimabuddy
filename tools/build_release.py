"""Build the release package and the ZimaOS compose file into dist/.

    python tools/build_release.py
"""
import base64
import json
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
FILES = ["manifest.json", "launcher.py", "release.py", "requirements.txt", "setup_page.html"]


def main():
    manifest = json.loads((ROOT / "manifest.json").read_text())
    version = manifest["version"]
    DIST.mkdir(exist_ok=True)
    out = DIST / f"buddy-backup-{version}.zip"
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in FILES:
            zf.write(ROOT / f, f)
        for p in sorted((ROOT / "app").rglob("*")):
            if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc":
                zf.write(p, str(p.relative_to(ROOT)))
    boot = (ROOT / "bootstrap.py").read_text()
    page = (ROOT / "setup_page.html").read_bytes()
    marker = "PAGE = None  # the build inlines setup_page.html here"
    assert marker in boot
    boot = boot.replace(marker, "PAGE = " + repr(page))
    # ZimaOS treats anything in angle brackets as a placeholder, and compose
    # interpolates "$" – so the bootstrap goes in base64-encoded.
    encoded = base64.b64encode(boot.encode()).decode()
    indented = f'        import base64; exec(compile(base64.b64decode("{encoded}"), "bootstrap", "exec"))'
    compose = (ROOT / "tools" / "compose.template.yml").read_text()
    repo = manifest.get("repo", "Fjutcha/zimabuddy")
    compose = compose.replace("__BOOTSTRAP__", indented).replace("__VERSION__", version).replace("__REPO__", repo)
    bad = [c for c in "<>$" if c in compose]
    if bad:
        raise SystemExit(f"docker-compose.yml must not contain {bad} (ZimaOS placeholders / compose interpolation)")
    (DIST / "docker-compose.yml").write_text(compose)
    # the compose file also lives in the repository root, so it can be copied from GitHub
    (ROOT / "docker-compose.yml").write_text(compose)
    (DIST / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False))
    lines = [f"## Buddy Backup {version}", ""]
    for lang, title in (("en", "What's new"), ("de", "Neu")):
        if manifest.get("notes", {}).get(lang):
            lines += [f"### {title}", *[f"- {n}" for n in manifest["notes"][lang]], ""]
    lines += ["### Install / Installation",
              "ZimaOS → App Store → Custom Install → Import `docker-compose.yml`. "
              "The app downloads itself from this release. Existing installs update from Settings → Updates.", ""]
    (DIST / "RELEASE_NOTES.md").write_text("\n".join(lines))
    print(out)
    print(DIST / "docker-compose.yml")


if __name__ == "__main__":
    main()
