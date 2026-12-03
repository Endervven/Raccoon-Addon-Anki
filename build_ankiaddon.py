"""Package the raccoon_companion directory into a distributable .ankiaddon archive."""

from __future__ import annotations

from pathlib import Path
import zipfile


ROOT = Path(__file__).resolve().parent
ADDON_DIR = ROOT / "raccoon_companion"
OUTPUT_FILE = ROOT / "raccoon_companion.ankiaddon"
EXCLUDED_PARTS = {"__pycache__", ".pytest_cache", ".git"}
EXCLUDED_SUFFIXES = {".pyc", ".pyo"}


def build_package(addon_dir: Path = ADDON_DIR, output_file: Path = OUTPUT_FILE) -> Path:
    if not addon_dir.is_dir():
        raise FileNotFoundError(f"Add-on directory not found: {addon_dir}")

    with zipfile.ZipFile(output_file, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for path in sorted(addon_dir.rglob("*")):
            if not path.is_file():
                continue
            rel = path.relative_to(addon_dir)
            if any(part in EXCLUDED_PARTS for part in rel.parts):
                continue
            if path.suffix.lower() in EXCLUDED_SUFFIXES:
                continue
            zf.write(path, arcname=rel.as_posix())

    return output_file


if __name__ == "__main__":
    pkg = build_package()
    print(f"Built {pkg}")
