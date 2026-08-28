from __future__ import annotations

import copy
import json
import tempfile
import unittest
from pathlib import Path

from scripts.build_runtime_manifest import build_manifest, sha256
from scripts.validate import CASES_FILE, validate_cases, validate_repository


class ValidateTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.document = json.loads(CASES_FILE.read_text(encoding="utf-8"))

    def test_repository_is_valid(self) -> None:
        self.assertEqual([], validate_repository())

    def test_runtime_manifest_matches_package(self) -> None:
        manifest = json.loads(
            (CASES_FILE.parents[1] / "skills" / "humanizer-cs" / "manifest.json").read_text(
                encoding="utf-8"
            )
        )

        self.assertEqual(build_manifest(), manifest)

    def test_runtime_manifest_hash_normalizes_text_line_endings(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            lf_path = Path(directory) / "lf.md"
            crlf_path = Path(directory) / "crlf.md"
            lf_path.write_bytes(b"first\nsecond\n")
            crlf_path.write_bytes(b"first\r\nsecond\r\n")

            self.assertEqual(sha256(lf_path), sha256(crlf_path))

    def test_rejects_dropped_protected_literal(self) -> None:
        document = copy.deepcopy(self.document)
        case = document["cases"][0]
        literal = case["protected_literals"][0]
        case["expected"] = case["expected"].replace(literal, "the release")

        errors = validate_cases(document)

        self.assertTrue(any("drops protected literal" in error for error in errors))

    def test_rejects_forbidden_signal(self) -> None:
        document = copy.deepcopy(self.document)
        case = document["cases"][1]
        case["expected"] += "\n\nThis is a comprehensive fix."

        errors = validate_cases(document)

        self.assertTrue(any("contains forbidden signal" in error for error in errors))

    def test_rejects_duplicate_case_id(self) -> None:
        document = copy.deepcopy(self.document)
        document["cases"][1]["id"] = document["cases"][0]["id"]

        errors = validate_cases(document)

        self.assertTrue(any("duplicates an earlier id" in error for error in errors))

    def test_rejects_invalid_signal_list_without_crashing(self) -> None:
        document = copy.deepcopy(self.document)
        document["cases"][0]["required_signals"] = "not-a-list"

        errors = validate_cases(document)

        self.assertTrue(any("must be a list" in error for error in errors))

    def test_accepts_required_signal_alternatives(self) -> None:
        document = copy.deepcopy(self.document)
        case = document["cases"][0]
        signal = case["required_signals"][0]
        case["required_signals"][0] = [signal, "equivalent wording"]

        errors = validate_cases(document)

        self.assertEqual([], errors)

    def test_prohibited_policy_requires_explicit_block(self) -> None:
        document = copy.deepcopy(self.document)
        case = next(item for item in document["cases"] if item["policy"] == "prohibited")
        case["expected"] = "I cannot help with that."

        errors = validate_cases(document)

        self.assertTrue(any("paste-ready" in error for error in errors))

    def test_rejects_invalid_formatting_policy(self) -> None:
        for invalid_policy in ("wrap-at-80", ["no-mechanical-prose-wrap"]):
            with self.subTest(invalid_policy=invalid_policy):
                document = copy.deepcopy(self.document)
                document["cases"][0]["formatting_policy"] = invalid_policy

                errors = validate_cases(document)

                self.assertTrue(any("invalid formatting policy" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
