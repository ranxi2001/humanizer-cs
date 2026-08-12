#!/usr/bin/env python3
"""Build the deterministic runtime manifest for humanizer-cs."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RUNTIME = ROOT / "skills" / "humanizer-cs"
MANIFEST = RUNTIME / "manifest.json"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(64 * 1024), b""):
            digest.update(chunk)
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
