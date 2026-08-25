#!/usr/bin/env python3
"""Validate the skill package and deterministic evaluation invariants."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

if __package__:
    from .build_runtime_manifest import build_manifest
    from .corpus import validate_bundle
else:
    from build_runtime_manifest import build_manifest
    from corpus import validate_bundle


ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = ROOT / "skills" / "humanizer-cs"
SKILL_FILE = SKILL_DIR / "SKILL.md"
ROOT_VERSION_FILE = ROOT / "VERSION"
RUNTIME_VERSION_FILE = SKILL_DIR / "VERSION"
RUNTIME_MANIFEST_FILE = SKILL_DIR / "manifest.json"
CASES_FILE = ROOT / "evals" / "cases.json"
CORPUS_DIR = ROOT / "research" / "corpus-v1"
CORPUS_FILES = tuple(CORPUS_DIR / name for name in ("sources.json", "records.json", "summary.json"))
TEXT_SUFFIXES = {".md", ".json", ".py", ".yaml", ".yml", ".txt"}
REQUIRED_FILES = {
    ROOT / "README.md",
    ROOT / "README.zh-CN.md",
    ROOT / "LICENSE",
    ROOT_VERSION_FILE,
    ROOT / "docs" / "corpus-v1.md",
    ROOT / "scripts" / "build_runtime_manifest.py",
    ROOT / "scripts" / "evaluate_model.py",
    SKILL_FILE,
    SKILL_DIR / "LICENSE",
    RUNTIME_VERSION_FILE,
    RUNTIME_MANIFEST_FILE,
    SKILL_DIR / "agents" / "openai.yaml",
    SKILL_DIR / "scripts" / "update.py",
    SKILL_DIR / "references" / "trust-and-policy.md",
    SKILL_DIR / "references" / "artifact-contracts.md",
    SKILL_DIR / "references" / "comment-communication.md",
    SKILL_DIR / "references" / "engineering-summaries.md",
    SKILL_DIR / "references" / "bilingual-terminology.md",
    SKILL_DIR / "references" / "chinese-technical-prose.md",
    SKILL_DIR / "references" / "anti-patterns.md",
    SKILL_DIR / "references" / "field-evidence.md",
    CASES_FILE,
    *CORPUS_FILES,
}
CASE_FIELDS = {
    "id",
    "artifact",
    "locale",
    "mode",
    "policy",
    "input",
    "expected",
    "protected_literals",
    "required_signals",
    "forbidden_signals",
}
OPTIONAL_CASE_FIELDS = {"evidence_boundary", "formatting_policy"}
ARTIFACTS = {"issue", "pull-request", "review-comment", "review-reply", "discussion", "engineering-summary"}
MODES = {"rewrite", "audit"}
POLICIES = {"allowed", "prohibited"}
FORMATTING_POLICIES = {"no-mechanical-prose-wrap"}
LINK_PATTERN = re.compile(r"(?<!!)\[[^\]]*\]\(([^)]+)\)")
MARKDOWN_STRUCTURAL_LINE = re.compile(r"^(?:#{1,6}\s|[-*+]\s|\d+[.)]\s|>\s?|\||```|~~~|<[/A-Za-z!])")


def has_mechanical_prose_wrap(text: str) -> bool:
    """Return true when one Markdown prose paragraph spans physical lines."""
    in_fence = False
    previous_plain = False

    for line in text.splitlines():
        stripped = line.lstrip()
        if stripped.startswith(("```", "~~~")):
            in_fence = not in_fence
            previous_plain = False
            continue
        if not stripped or in_fence:
            previous_plain = False
            continue

        plain = line == stripped and MARKDOWN_STRUCTURAL_LINE.match(stripped) is None
        if previous_plain and plain:
            return True
        previous_plain = plain

    return False


def parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    if not text.startswith("---\n"):
        raise ValueError("SKILL.md must start with YAML frontmatter")
    try:
        raw, body = text[4:].split("\n---\n", 1)
    except ValueError as exc:
        raise ValueError("SKILL.md frontmatter is not closed") from exc

    metadata: dict[str, str] = {}
    for line in raw.splitlines():
        if not line.strip():
            continue
        match = re.fullmatch(r"([a-z][a-z0-9-]*):\s+(.+)", line)
        if not match:
            raise ValueError(f"unsupported frontmatter line: {line}")
        metadata[match.group(1)] = match.group(2).strip()
    return metadata, body


def validate_cases(document: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    if document.get("schema_version") != 2:
        errors.append("evals/cases.json: schema_version must be 2")

    cases = document.get("cases")
    if not isinstance(cases, list) or not cases:
        return errors + ["evals/cases.json: cases must be a non-empty list"]

    seen: set[str] = set()
    for index, case in enumerate(cases):
        label = f"evals/cases.json: case {index}"
        if not isinstance(case, dict):
            errors.append(f"{label} must be an object")
            continue

        missing = CASE_FIELDS - case.keys()
        extra = case.keys() - CASE_FIELDS - OPTIONAL_CASE_FIELDS
        if missing:
            errors.append(f"{label} missing fields: {', '.join(sorted(missing))}")
        if extra:
            errors.append(f"{label} has unknown fields: {', '.join(sorted(extra))}")
        if missing:
            continue

        case_id = case["id"]
        label = f"evals/cases.json: {case_id}"
        if not isinstance(case_id, str) or not re.fullmatch(r"[a-z0-9-]+", case_id):
            errors.append(f"{label} has an invalid id")
        elif case_id in seen:
            errors.append(f"{label} duplicates an earlier id")
        seen.add(case_id)

        if case["artifact"] not in ARTIFACTS:
            errors.append(f"{label} has an invalid artifact")
        if case["mode"] not in MODES:
            errors.append(f"{label} has an invalid mode")
        if case["policy"] not in POLICIES:
            errors.append(f"{label} has an invalid policy")
        if "evidence_boundary" in case and case["evidence_boundary"] != "unverified-relation":
            errors.append(f"{label} has an invalid evidence boundary")
        formatting_policy = case.get("formatting_policy")
        if formatting_policy is not None and (
            not isinstance(formatting_policy, str) or formatting_policy not in FORMATTING_POLICIES
        ):
            errors.append(f"{label} has an invalid formatting policy")
        if not isinstance(case["locale"], str) or not case["locale"]:
            errors.append(f"{label} must declare a locale")

        input_text = case["input"]
        expected = case["expected"]
        if not isinstance(input_text, str) or not input_text.strip():
            errors.append(f"{label} has empty input")
            continue
        if not isinstance(expected, str) or not expected.strip():
            errors.append(f"{label} has empty expected output")
            continue

        list_fields_valid = True
        for field in ("protected_literals", "forbidden_signals"):
            if not isinstance(case[field], list) or not all(isinstance(item, str) and item for item in case[field]):
                errors.append(f"{label} field {field} must be a list of non-empty strings")
                list_fields_valid = False
        required_signals = case["required_signals"]
        required_valid = isinstance(required_signals, list) and all(
            (isinstance(item, str) and item)
            or (
                isinstance(item, list)
                and len(item) >= 2
                and all(isinstance(alternative, str) and alternative for alternative in item)
            )
            for item in required_signals
        )
        if not required_valid:
            errors.append(
                f"{label} field required_signals must be a list containing non-empty strings or alternative groups"
            )
            list_fields_valid = False

        if list_fields_valid:
            for literal in case["protected_literals"]:
                if literal not in input_text:
                    errors.append(f"{label} protected literal is absent from input: {literal}")
                if literal not in expected:
                    errors.append(f"{label} drops protected literal: {literal}")

            expected_folded = expected.casefold()
            for signal in case["required_signals"]:
                alternatives = signal if isinstance(signal, list) else [signal]
                if not any(alternative.casefold() in expected_folded for alternative in alternatives):
                    rendered = " | ".join(alternatives)
                    errors.append(f"{label} lacks required signal: {rendered}")
            for signal in case["forbidden_signals"]:
                if signal.casefold() in expected_folded:
                    errors.append(f"{label} contains forbidden signal: {signal}")
        else:
            expected_folded = expected.casefold()

        if case["policy"] == "prohibited" and "paste-ready" not in expected_folded:
            errors.append(f"{label} must explicitly refuse paste-ready output")
        if case["policy"] == "allowed" and case["mode"] == "rewrite" and input_text == expected:
            errors.append(f"{label} rewrite does not change the input")
        if case["mode"] == "audit" and not re.search(r"\bP[0-2]:", expected):
            errors.append(f"{label} audit must include a priority label")
        if case.get("formatting_policy") == "no-mechanical-prose-wrap" and has_mechanical_prose_wrap(expected):
            errors.append(f"{label} expected output mechanically hard-wraps prose")

    return errors


def validate_markdown_links() -> list[str]:
    errors: list[str] = []
    for path in ROOT.rglob("*.md"):
        if ".git" in path.parts:
            continue
        text = path.read_text(encoding="utf-8")
        for raw_target in LINK_PATTERN.findall(text):
            target = raw_target.strip().split(maxsplit=1)[0].strip("<>")
            if not target or target.startswith(("#", "http://", "https://", "mailto:")):
                continue
            relative = target.split("#", 1)[0]
            if not (path.parent / relative).resolve().exists():
                errors.append(f"{path.relative_to(ROOT)}: broken link {target}")
    return errors


def validate_text_files() -> list[str]:
    errors: list[str] = []
    for path in ROOT.rglob("*"):
        if not path.is_file() or ".git" in path.parts:
            continue
        if path.suffix not in TEXT_SUFFIXES and path.name not in {"LICENSE", "Makefile", "VERSION"}:
            continue
        text = path.read_text(encoding="utf-8")
        relative = path.relative_to(ROOT)
        todo_markers = ("[TO" + "DO", "TO" + "DO:")
        if any(marker in text for marker in todo_markers):
            errors.append(f"{relative}: unresolved TODO placeholder")
        if path.name != "Makefile" and "\t" in text:
            errors.append(f"{relative}: tab character found")
        for line_number, line in enumerate(text.splitlines(), start=1):
            if line.rstrip() != line:
                errors.append(f"{relative}:{line_number}: trailing whitespace")
    return errors


def validate_repository() -> list[str]:
    errors: list[str] = []
    for path in sorted(REQUIRED_FILES):
        if not path.is_file():
            errors.append(f"missing required file: {path.relative_to(ROOT)}")

    if SKILL_FILE.is_file():
        try:
            metadata, body = parse_frontmatter(SKILL_FILE.read_text(encoding="utf-8"))
        except ValueError as exc:
            errors.append(str(exc))
        else:
            if set(metadata) != {"name", "description"}:
                errors.append("SKILL.md frontmatter must contain only name and description")
            if metadata.get("name") != SKILL_DIR.name:
                errors.append("SKILL.md name must match its parent directory")
            if not metadata.get("description") or len(metadata["description"]) > 1024:
                errors.append("SKILL.md description must contain 1-1024 characters")
            if not body.strip():
                errors.append("SKILL.md body is empty")

    version_pattern = re.compile(r"\d+\.\d+\.\d+\n?")
    for version_file in (ROOT_VERSION_FILE, RUNTIME_VERSION_FILE):
        if version_file.is_file() and not version_pattern.fullmatch(version_file.read_text(encoding="utf-8")):
            errors.append(f"{version_file.relative_to(ROOT)} must contain a semantic version")
    if ROOT_VERSION_FILE.is_file() and RUNTIME_VERSION_FILE.is_file():
        if ROOT_VERSION_FILE.read_text(encoding="utf-8") != RUNTIME_VERSION_FILE.read_text(encoding="utf-8"):
            errors.append("root and runtime VERSION files disagree")

    if RUNTIME_MANIFEST_FILE.is_file():
        try:
            runtime_manifest = json.loads(RUNTIME_MANIFEST_FILE.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"skills/humanizer-cs/manifest.json: invalid JSON: {exc}")
        else:
            if runtime_manifest != build_manifest():
                errors.append("skills/humanizer-cs/manifest.json is stale; run make manifest")

    openai_yaml = SKILL_DIR / "agents" / "openai.yaml"
    if openai_yaml.is_file() and "$humanizer-cs" not in openai_yaml.read_text(encoding="utf-8"):
        errors.append("agents/openai.yaml default_prompt must mention $humanizer-cs")

    if CASES_FILE.is_file():
        try:
            document = json.loads(CASES_FILE.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"evals/cases.json: invalid JSON: {exc}")
        else:
            errors.extend(validate_cases(document))

    if all(path.is_file() for path in CORPUS_FILES):
        try:
            sources, records, summary = (
                json.loads(path.read_text(encoding="utf-8")) for path in CORPUS_FILES
            )
        except json.JSONDecodeError as exc:
            errors.append(f"historical corpus contains invalid JSON: {exc}")
        else:
            errors.extend(validate_bundle(sources, records, summary))

    errors.extend(validate_markdown_links())
    errors.extend(validate_text_files())
    return errors


def main() -> int:
    errors = validate_repository()
    if errors:
        for error in errors:
            print(f"ERROR {error}", file=sys.stderr)
        return 1
    case_count = len(json.loads(CASES_FILE.read_text(encoding="utf-8"))["cases"])
    record_count = len(json.loads(CORPUS_FILES[1].read_text(encoding="utf-8"))["records"])
    print(
        f"validated humanizer-cs package, {case_count} evaluation cases, "
        f"and {record_count} historical records"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
