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
    compose = compose.replace("__BOOTSTRAP__", indented).replace("__VERSION__", version)
    bad = [c for c in "<>$" if c in compose]
    if bad:
        raise SystemExit(f"docker-compose.yml must not contain {bad} (ZimaOS placeholders / compose interpolation)")
    (DIST / "docker-compose.yml").write_text(compose)
    print(out)
    print(DIST / "docker-compose.yml")


if __name__ == "__main__":
    main()
