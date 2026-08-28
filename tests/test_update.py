from __future__ import annotations

import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import tarfile
import tempfile
import unittest
from unittest import mock
import urllib.error


ROOT = Path(__file__).resolve().parents[1]
UPDATER_PATH = ROOT / "skills" / "humanizer-cs" / "scripts" / "update.py"
SPEC = importlib.util.spec_from_file_location("humanizer_cs_update", UPDATER_PATH)
assert SPEC and SPEC.loader
update = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(update)


COMMIT_046 = "4" * 40
COMMIT_047 = "7" * 40


class FakeResponse:
    def __init__(self, payload: bytes) -> None:
        self.payload = payload
        self.headers = {"Content-Length": str(len(payload))}

    def __enter__(self) -> "FakeResponse":
        return self

    def __exit__(self, *_args: object) -> None:
        return None

    def read(self, size: int = -1) -> bytes:
        return self.payload if size < 0 else self.payload[:size]


class FakeOpener:
    def __init__(self, routes: dict[str, bytes | Exception]) -> None:
        self.routes = routes
        self.requests: list[tuple[str, float]] = []

    def __call__(self, request: object, timeout: float) -> FakeResponse:
        url = request.full_url  # type: ignore[attr-defined]
        self.requests.append((url, timeout))
        if url not in self.routes:
            raise AssertionError(f"unexpected URL: {url}")
        payload = self.routes[url]
        if isinstance(payload, Exception):
            raise payload
        return FakeResponse(payload)


def encoded(document: object) -> bytes:
    return json.dumps(document).encode("utf-8")


def release(tag: str, release_id: int, **overrides: object) -> dict[str, object]:
    result: dict[str, object] = {
        "tag_name": tag,
        "id": release_id,
        "draft": False,
        "prerelease": False,
        "html_url": f"https://github.com/ranxi2001/humanizer-cs/releases/tag/{tag}",
        "published_at": "2026-08-12T00:00:00Z",
    }
    result.update(overrides)
    return result


def tag_ref(commit: str) -> bytes:
    return encoded({"object": {"type": "commit", "sha": commit}})


def annotated_tag_ref(tag_object: str) -> bytes:
    return encoded({"object": {"type": "tag", "sha": tag_object}})


def runtime_files(version: str, *, marker: str = "runtime") -> dict[str, bytes]:
    return {
        "LICENSE": b"MIT\n",
        "SKILL.md": f"---\nname: humanizer-cs\ndescription: test\n---\n{marker}\n".encode(),
        "VERSION": f"{version}\n".encode(),
        "agents/openai.yaml": b"interface:\n  display_name: test\n",
        "scripts/update.py": f"# updater {version}\n".encode(),
    }


def with_manifest(files: dict[str, bytes], version: str) -> dict[str, bytes]:
    document = {
        "schema_version": 1,
        "name": "humanizer-cs",
        "version": version,
        "repository": "ranxi2001/humanizer-cs",
        "files": {
            name: hashlib.sha256(payload).hexdigest()
            for name, payload in sorted(files.items())
        },
    }
    return {**files, "manifest.json": encoded(document) + b"\n"}


def write_runtime(path: Path, version: str, *, marker: str = "runtime") -> None:
    for name, payload in with_manifest(runtime_files(version, marker=marker), version).items():
        destination = path / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(payload)


def archive_for(version: str, commit: str, *, marker: str = "new") -> bytes:
    payload = io.BytesIO()
    prefix = f"humanizer-cs-{commit}/skills/humanizer-cs"
    files = with_manifest(runtime_files(version, marker=marker), version)
    with tarfile.open(fileobj=payload, mode="w:gz") as bundle:
        for name, content in files.items():
            info = tarfile.TarInfo(f"{prefix}/{name}")
            info.size = len(content)
            bundle.addfile(info, io.BytesIO(content))
    return payload.getvalue()


def standard_routes(tag: str, release_id: int, commit: str, archive: bytes) -> dict[str, bytes]:
    return {
        f"{update.API_ROOT}/releases?per_page=100": encoded([release(tag, release_id)]),
        f"{update.API_ROOT}/git/ref/tags/{tag}": tag_ref(commit),
        f"{update.ARCHIVE_ROOT}/{commit}": archive,
    }


class UpdateTest(unittest.TestCase):
    def test_semver_comparison_is_numeric(self) -> None:
        self.assertGreater(update.parse_version("v0.4.10"), update.parse_version("0.4.9"))
        for invalid in ("latest", "v0.4", "v01.2.3", "v1.0.0-rc1"):
            with self.subTest(invalid=invalid), self.assertRaises(update.UpdateError):
                update.parse_version(invalid)

    def test_latest_release_filters_unstable_and_invalid_entries(self) -> None:
        releases = [
            release("v0.4.9", 1),
            release("v0.4.10", 2),
            release("v9.0.0", 3, draft=True),
            release("v8.0.0", 4, prerelease=True),
            release("latest", 5),
        ]
        opener = FakeOpener({f"{update.API_ROOT}/releases?per_page=100": encoded(releases)})

        stable = update.stable_releases(opener=opener)

        self.assertEqual("v0.4.10", update.latest_release(stable)["tag_name"])

    def test_annotated_tag_resolves_to_commit(self) -> None:
        tag_object = "a" * 40
        opener = FakeOpener(
            {
                f"{update.API_ROOT}/git/ref/tags/v0.4.7": annotated_tag_ref(tag_object),
                f"{update.API_ROOT}/git/tags/{tag_object}": tag_ref(COMMIT_047),
            }
        )

        self.assertEqual(COMMIT_047, update.resolve_tag_commit("v0.4.7", opener=opener))

    def test_check_reports_update_and_uses_cache(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            target = root / "humanizer-cs"
            write_runtime(target, "0.4.6")
            cache = root / "cache.json"
            opener = FakeOpener(
                {
                    f"{update.API_ROOT}/releases?per_page=100": encoded([release("v0.4.7", 47)]),
                    f"{update.API_ROOT}/git/ref/tags/v0.4.7": tag_ref(COMMIT_047),
                }
            )

            first = update.check_for_update(
                target=target,
                cache_path=cache,
                opener=opener,
                now=1000,
            )
            second = update.check_for_update(
                target=target,
                cache_path=cache,
                opener=FakeOpener({}),
                now=1001,
            )

            self.assertEqual("update_available", first["status"])
            self.assertEqual(COMMIT_047, first["commit"])
            self.assertEqual(f"v0.4.7:47:{COMMIT_047}", first["confirmation_key"])
            self.assertTrue(second["cached"])
            self.assertEqual(2, len(opener.requests))

    def test_check_cache_expires_after_one_day(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            target = root / "humanizer-cs"
            write_runtime(target, "0.4.6")
            cache = root / "cache.json"
            routes = {
                f"{update.API_ROOT}/releases?per_page=100": encoded([release("v0.4.6", 46)])
            }
            update.check_for_update(target=target, cache_path=cache, opener=FakeOpener(routes), now=1000)
            opener = FakeOpener(routes)

            result = update.check_for_update(
                target=target,
                cache_path=cache,
                opener=opener,
                now=1000 + update.CACHE_TTL_SECONDS,
            )

            self.assertEqual("up_to_date", result["status"])
            self.assertFalse(result["cached"])
            self.assertEqual(1, len(opener.requests))

    def test_check_network_failure_does_not_raise(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            target = root / "humanizer-cs"
            write_runtime(target, "0.4.6")
            opener = FakeOpener(
                {
                    f"{update.API_ROOT}/releases?per_page=100": urllib.error.URLError("offline")
                }
            )

            result = update.check_for_update(
                target=target,
                cache_path=root / "cache.json",
                opener=opener,
                now=1000,
            )

            self.assertEqual("unavailable", result["status"])
            self.assertIn("offline", result["message"])

    def test_environment_can_disable_check_without_network(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            target = Path(temporary) / "humanizer-cs"
            write_runtime(target, "0.4.6")
            with mock.patch.dict(os.environ, {"HUMANIZER_CS_NO_UPDATE_CHECK": "1"}):
                result = update.check_for_update(target=target, opener=FakeOpener({}))
            self.assertEqual("disabled", result["status"])

    def test_validate_runtime_rejects_local_changes_and_extra_files(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            target = Path(temporary) / "humanizer-cs"
            write_runtime(target, "0.4.6")
            (target / "SKILL.md").write_text("changed\n", encoding="utf-8")
            (target / "local.txt").write_text("extra\n", encoding="utf-8")

            with self.assertRaisesRegex(update.UpdateError, r"extra: local.txt.*changed: SKILL.md"):
                update.validate_runtime(target)

    def test_validate_runtime_rejects_extra_empty_directory(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            target = Path(temporary) / "humanizer-cs"
            write_runtime(target, "0.4.6")
            (target / "local-empty-dir").mkdir()

            with self.assertRaisesRegex(update.UpdateError, "extra directories: local-empty-dir"):
                update.validate_runtime(target)

    def test_confirmation_must_match_exact_tag_before_network(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            target = Path(temporary) / "humanizer-cs"
            write_runtime(target, "0.4.6")

            with self.assertRaisesRegex(update.UpdateError, "confirmation key does not match"):
                update.apply_upgrade(
                    version="v0.4.7",
                    release_id=47,
                    commit=COMMIT_047,
                    confirmation="yes",
                    target=target,
                    opener=FakeOpener({}),
                )

            self.assertEqual("0.4.6", (target / "VERSION").read_text().strip())

    def test_confirmation_key_binds_tag_release_id_and_commit(self) -> None:
        approved = f"v0.4.7:47:{COMMIT_047}"
        self.assertEqual(approved, update.confirmation_key("v0.4.7", 47, COMMIT_047))
        for kwargs in (
            {"tag": "v0.4.8", "release_id": 47, "commit": COMMIT_047},
            {"tag": "v0.4.7", "release_id": 48, "commit": COMMIT_047},
            {"tag": "v0.4.7", "release_id": 47, "commit": "8" * 40},
        ):
            with self.subTest(**kwargs):
                self.assertNotEqual(approved, update.confirmation_key(**kwargs))

    def test_stage_rejects_path_traversal_and_symbolic_links(self) -> None:
        cases: list[tuple[str, tarfile.TarInfo]] = []
        traversal = tarfile.TarInfo("../skills/humanizer-cs/SKILL.md")
        traversal.size = 1
        cases.append(("unsafe path", traversal))
        symlink = tarfile.TarInfo("root/skills/humanizer-cs/link")
        symlink.type = tarfile.SYMTYPE
        symlink.linkname = "/tmp/target"
        cases.append(("non-regular runtime file", symlink))

        for expected, info in cases:
            with self.subTest(expected=expected), tempfile.TemporaryDirectory() as temporary:
                payload = io.BytesIO()
                with tarfile.open(fileobj=payload, mode="w:gz") as bundle:
                    bundle.addfile(info, io.BytesIO(b"x") if info.isfile() else None)
                with self.assertRaisesRegex(update.UpdateError, expected):
                    update.stage_runtime(payload.getvalue(), Path(temporary), expected_version="0.4.7")

    def test_stage_rejects_backslash_paths(self) -> None:
        payload = io.BytesIO()
        info = tarfile.TarInfo(r"root/skills/humanizer-cs/scripts\update.py")
        info.size = 1
        with tarfile.open(fileobj=payload, mode="w:gz") as bundle:
            bundle.addfile(info, io.BytesIO(b"x"))

        with tempfile.TemporaryDirectory() as temporary:
            with self.assertRaisesRegex(update.UpdateError, "unsafe path"):
                update.stage_runtime(payload.getvalue(), Path(temporary), expected_version="0.4.7")

    def test_stage_rejects_version_mismatch(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            with self.assertRaisesRegex(update.UpdateError, "does not match expected"):
                update.stage_runtime(
                    archive_for("0.4.6", COMMIT_046),
                    Path(temporary),
                    expected_version="0.4.7",
                )

    def test_upgrade_replaces_runtime_and_keeps_backup(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            target = root / "humanizer-cs"
            write_runtime(target, "0.4.6", marker="old")
            archive = archive_for("0.4.7", COMMIT_047, marker="new")
            opener = FakeOpener(standard_routes("v0.4.7", 47, COMMIT_047, archive))

            result = update.apply_upgrade(
                version="v0.4.7",
                release_id=47,
                commit=COMMIT_047,
                confirmation=f"v0.4.7:47:{COMMIT_047}",
                target=target,
                cache_path=root / "cache.json",
                opener=opener,
            )

            self.assertEqual("upgraded", result["status"])
            self.assertEqual("0.4.7", (target / "VERSION").read_text().strip())
            self.assertIn("new", (target / "SKILL.md").read_text())
            backup = Path(result["backup"])
            self.assertTrue(backup.is_dir())
            self.assertEqual("0.4.6", (backup / "VERSION").read_text().strip())
            self.assertEqual([], list(root.glob(".humanizer-cs-stage-*")))

    def test_upgrade_rejects_release_commit_drift(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            target = Path(temporary) / "humanizer-cs"
            write_runtime(target, "0.4.6")
            routes = {
                f"{update.API_ROOT}/releases?per_page=100": encoded([release("v0.4.7", 47)]),
                f"{update.API_ROOT}/git/ref/tags/v0.4.7": tag_ref("8" * 40),
            }

            with self.assertRaisesRegex(update.UpdateError, "changed after confirmation"):
                update.apply_upgrade(
                    version="v0.4.7",
                    release_id=47,
                    commit=COMMIT_047,
                    confirmation=f"v0.4.7:47:{COMMIT_047}",
                    target=target,
                    opener=FakeOpener(routes),
                )

            self.assertEqual("0.4.6", (target / "VERSION").read_text().strip())

    def test_upgrade_rechecks_local_files_after_download(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            target = root / "humanizer-cs"
            write_runtime(target, "0.4.6", marker="old")
            archive = archive_for("0.4.7", COMMIT_047, marker="new")
            routes = standard_routes("v0.4.7", 47, COMMIT_047, archive)
            base_opener = FakeOpener(routes)

            def mutate_during_download(request: object, timeout: float) -> FakeResponse:
                if request.full_url == f"{update.ARCHIVE_ROOT}/{COMMIT_047}":  # type: ignore[attr-defined]
                    (target / "SKILL.md").write_text("changed during download\n", encoding="utf-8")
                return base_opener(request, timeout)

            with self.assertRaisesRegex(update.UpdateError, "changed: SKILL.md"):
                update.apply_upgrade(
                    version="v0.4.7",
                    release_id=47,
                    commit=COMMIT_047,
                    confirmation=f"v0.4.7:47:{COMMIT_047}",
                    target=target,
                    opener=mutate_during_download,
                )

            self.assertEqual("0.4.6", (target / "VERSION").read_text().strip())
            self.assertEqual([], list(root.glob(".humanizer-cs-stage-*")))

    def test_upgrade_rolls_back_when_install_rename_fails(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            target = root / "humanizer-cs"
            write_runtime(target, "0.4.6", marker="old")
            archive = archive_for("0.4.7", COMMIT_047, marker="new")
            opener = FakeOpener(standard_routes("v0.4.7", 47, COMMIT_047, archive))
            calls = 0

            def fail_second_replace(source: Path, destination: Path) -> None:
                nonlocal calls
                calls += 1
                if calls == 2:
                    raise OSError("injected rename failure")
                os.replace(source, destination)

            with self.assertRaisesRegex(update.UpdateError, "previous installation was restored"):
                update.apply_upgrade(
                    version="v0.4.7",
                    release_id=47,
                    commit=COMMIT_047,
                    confirmation=f"v0.4.7:47:{COMMIT_047}",
                    target=target,
                    opener=opener,
                    replace=fail_second_replace,
                )

            self.assertEqual("0.4.6", (target / "VERSION").read_text().strip())
            self.assertIn("old", (target / "SKILL.md").read_text())
            self.assertEqual([], list(root.glob(".humanizer-cs-stage-*")))

    def test_upgrade_rolls_back_when_install_is_interrupted(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            target = root / "humanizer-cs"
            write_runtime(target, "0.4.6", marker="old")
            archive = archive_for("0.4.7", COMMIT_047, marker="new")
            opener = FakeOpener(standard_routes("v0.4.7", 47, COMMIT_047, archive))
            calls = 0

            def interrupt_second_replace(source: Path, destination: Path) -> None:
                nonlocal calls
                calls += 1
                if calls == 2:
                    raise KeyboardInterrupt
                os.replace(source, destination)

            with self.assertRaisesRegex(update.UpdateError, "previous installation was restored"):
                update.apply_upgrade(
                    version="v0.4.7",
                    release_id=47,
                    commit=COMMIT_047,
                    confirmation=f"v0.4.7:47:{COMMIT_047}",
                    target=target,
                    opener=opener,
                    replace=interrupt_second_replace,
                )

            self.assertEqual("0.4.6", (target / "VERSION").read_text().strip())
            self.assertIn("old", (target / "SKILL.md").read_text())
            self.assertEqual([], list(root.glob(".humanizer-cs-stage-*")))

    def test_upgrade_reports_backup_when_install_and_rollback_fail(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            target = root / "humanizer-cs"
            write_runtime(target, "0.4.6", marker="old")
            archive = archive_for("0.4.7", COMMIT_047, marker="new")
            opener = FakeOpener(standard_routes("v0.4.7", 47, COMMIT_047, archive))
            calls = 0

            def fail_install_and_rollback(source: Path, destination: Path) -> None:
                nonlocal calls
                calls += 1
                if calls >= 2:
                    raise OSError("injected rename failure")
                os.replace(source, destination)

            with self.assertRaisesRegex(update.UpdateError, "upgrade and rollback both failed") as error:
                update.apply_upgrade(
                    version="v0.4.7",
                    release_id=47,
                    commit=COMMIT_047,
                    confirmation=f"v0.4.7:47:{COMMIT_047}",
                    target=target,
                    opener=opener,
                    replace=fail_install_and_rollback,
                )

            backup = Path(str(error.exception).rsplit(" ", 1)[-1])
            self.assertTrue(backup.is_dir())
            self.assertEqual("0.4.6", (backup / "VERSION").read_text().strip())
            self.assertFalse(target.exists())
            self.assertEqual([], list(root.glob(".humanizer-cs-stage-*")))

    def test_upgrade_refuses_symbolic_link_target(self) -> None:
        if not hasattr(os, "symlink"):
            self.skipTest("symbolic links are unavailable")
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            real = root / "real"
            write_runtime(real, "0.4.6")
            linked = root / "linked"
            try:
                linked.symlink_to(real, target_is_directory=True)
            except OSError as exc:
                if getattr(exc, "winerror", None) == 1314:
                    self.skipTest("Windows account cannot create symbolic links")
                raise

            with self.assertRaisesRegex(update.UpdateError, "symbolic-link installation"):
                update.apply_upgrade(
                    version="v0.4.7",
                    release_id=47,
                    commit=COMMIT_047,
                    confirmation=f"v0.4.7:47:{COMMIT_047}",
                    target=linked,
                    opener=FakeOpener({}),
                )


if __name__ == "__main__":
    unittest.main()
