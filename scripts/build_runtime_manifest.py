#!/usr/bin/env python3
"""Build the deterministic runtime manifest for humanizer-cs."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RUNTIME = ROOT / "skills" / "humanizer-cs"
MANIFEST = RUNTIME / "manifest.json"
TEXT_FILENAMES = {"LICENSE", "VERSION"}
TEXT_SUFFIXES = {".json", ".md", ".py", ".txt", ".yaml", ".yml"}


def sha256(path: Path) -> str:
    """Hash portable package bytes, independent of Git's text checkout mode."""
    digest = hashlib.sha256()
    payload = path.read_bytes()
    if path.name in TEXT_FILENAMES or path.suffix in TEXT_SUFFIXES:
        payload = payload.replace(b"\r\n", b"\n")
    digest.update(payload)
    return digest.hexdigest()


def build_manifest() -> dict[str, object]:
    version = (RUNTIME / "VERSION").read_text(encoding="utf-8").strip()
    files = {
        path.relative_to(RUNTIME).as_posix(): sha256(path)
        for path in sorted(RUNTIME.rglob("*"))
        if path.is_file()
        and path != MANIFEST
        and "__pycache__" not in path.parts
        and path.suffix != ".pyc"
    }
    return {
        "schema_version": 1,
        "name": "humanizer-cs",
        "version": version,
        "repository": "ranxi2001/humanizer-cs",
        "files": files,
    }


def main() -> int:
    MANIFEST.write_text(
        json.dumps(build_manifest(), indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(f"wrote {MANIFEST.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
