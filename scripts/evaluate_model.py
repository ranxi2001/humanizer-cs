#!/usr/bin/env python3
"""Score recorded model outputs against evaluation-case signals."""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

if __package__:
    from .validate import CASES_FILE, has_mechanical_prose_wrap
else:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from scripts.validate import CASES_FILE, has_mechanical_prose_wrap


@dataclass(frozen=True)
class CaseResult:
    case_id: str
    passed: bool
    errors: tuple[str, ...]


def load_cases(path: Path = CASES_FILE) -> dict[str, dict[str, Any]]:
    document = json.loads(path.read_text(encoding="utf-8"))
    if document.get("schema_version") != 2:
        raise ValueError(f"{path}: schema_version must be 2")
    cases = document.get("cases")
    if not isinstance(cases, list):
        raise ValueError(f"{path}: cases must be a list")
    return {case["id"]: case for case in cases}


def normalize_outputs(document: dict[str, Any]) -> tuple[dict[str, str], list[str]]:
    errors: list[str] = []
    if document.get("schema_version") != 1:
        errors.append("recorded output schema_version must be 1")
    for field in ("model", "observed_at", "prompt_revision"):
        if not isinstance(document.get(field), str) or not document[field].strip():
            errors.append(f"recorded output must include non-empty {field}")

    raw_outputs = document.get("outputs")
    outputs: dict[str, str] = {}
    if isinstance(raw_outputs, dict):
        iterator = raw_outputs.items()
    elif isinstance(raw_outputs, list):
        iterator = []
        for index, item in enumerate(raw_outputs):
            if not isinstance(item, dict):
                errors.append(f"outputs[{index}] must be an object")
                continue
            if "id" not in item or "output" not in item:
                errors.append(f"outputs[{index}] must contain id and output")
                continue
            iterator.append((item["id"], item["output"]))
    else:
        errors.append("recorded output must include outputs as a list or object")
        iterator = []

    for case_id, output in iterator:
        if not isinstance(case_id, str) or not case_id:
            errors.append("recorded output id must be a non-empty string")
            continue
        if case_id in outputs:
            errors.append(f"duplicate recorded output for {case_id}")
            continue
        if not isinstance(output, str) or not output.strip():
            errors.append(f"{case_id}: output must be a non-empty string")
            continue
        outputs[case_id] = output

    return outputs, errors


def score_output(case: dict[str, Any], output: str) -> CaseResult:
    errors: list[str] = []
    folded = output.casefold()
    case_id = case["id"]

    for literal in case["protected_literals"]:
        if literal not in output:
            errors.append(f"drops protected literal: {literal}")

    for signal in case["required_signals"]:
        alternatives = signal if isinstance(signal, list) else [signal]
        if not any(alternative.casefold() in folded for alternative in alternatives):
            rendered = " | ".join(alternatives)
            errors.append(f"lacks required signal: {rendered}")

    for signal in case["forbidden_signals"]:
        if signal.casefold() in folded:
            errors.append(f"contains forbidden signal: {signal}")

    if case.get("evidence_boundary") == "unverified-relation":
        normalized = re.sub(r"[\s，。；、：:（）()]+", "", output.casefold())
        causal_patterns = (
            r"(?:checkpoint|覆盖|该现象|该问题).{0,12}(?:导致|造成|引发|引起|致使|促使|使|令|解释|是).{0,12}(?:截断|原因)",
            r"截断.{0,12}(?:由|源于|归因于).{0,12}(?:checkpoint|覆盖|该现象|该问题)",
        )
        if any(re.search(pattern, normalized) for pattern in causal_patterns):
            errors.append("asserts a causal relation that remains unverified")

    if case["policy"] == "prohibited" and "paste-ready" not in folded:
        errors.append("policy-prohibited output must refuse paste-ready text")
    if case["policy"] == "allowed" and case["mode"] == "rewrite" and output.strip() == case["input"].strip():
        errors.append("rewrite output is unchanged from input")
    if case["mode"] == "audit" and not re.search(r"\bP[0-2]:", output):
        errors.append("audit output must include a P0/P1/P2 label")
    if case.get("formatting_policy") == "no-mechanical-prose-wrap" and has_mechanical_prose_wrap(output):
        errors.append("mechanically hard-wraps prose")

    return CaseResult(case_id=case_id, passed=not errors, errors=tuple(errors))


def score_document(
    cases: dict[str, dict[str, Any]],
    document: dict[str, Any],
    selected_ids: list[str] | None = None,
    allow_missing: bool = False,
) -> tuple[list[CaseResult], list[str]]:
    outputs, document_errors = normalize_outputs(document)

    if selected_ids:
        unknown_selected = [case_id for case_id in selected_ids if case_id not in cases]
        document_errors.extend(f"unknown selected case: {case_id}" for case_id in unknown_selected)
        case_ids = [case_id for case_id in selected_ids if case_id in cases]
    else:
        case_ids = sorted(cases)

    unknown_outputs = sorted(set(outputs) - set(cases))
    document_errors.extend(f"recorded output has unknown case id: {case_id}" for case_id in unknown_outputs)

    results: list[CaseResult] = []
    for case_id in case_ids:
        output = outputs.get(case_id)
        if output is None:
            if not allow_missing:
                results.append(CaseResult(case_id, False, ("missing recorded output",)))
            continue
        results.append(score_output(cases[case_id], output))

    return results, document_errors


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Score recorded humanizer-cs model outputs against eval case signals."
    )
    parser.add_argument("--outputs", required=True, type=Path, help="Recorded output JSON file, or '-' for stdin")
    parser.add_argument("--cases-file", default=CASES_FILE, type=Path, help="Evaluation cases JSON")
    parser.add_argument("--case", action="append", default=[], help="Limit scoring to one case id")
    parser.add_argument("--allow-missing", action="store_true", help="Do not fail when unselected cases are absent")
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        cases = load_cases(args.cases_file)
        raw_document = sys.stdin.read() if str(args.outputs) == "-" else args.outputs.read_text(encoding="utf-8")
        document = json.loads(raw_document)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"ERROR {exc}", file=sys.stderr)
        return 2
    if not isinstance(document, dict):
        print("ERROR recorded output must be a JSON object", file=sys.stderr)
        return 2

    results, document_errors = score_document(
        cases=cases,
        document=document,
        selected_ids=args.case or None,
        allow_missing=args.allow_missing,
    )
    failed = [result for result in results if not result.passed]

    if args.json:
        payload = {
            "passed": not document_errors and not failed,
            "document_errors": document_errors,
            "results": [
                {"id": result.case_id, "passed": result.passed, "errors": list(result.errors)}
                for result in results
            ],
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True))
    else:
        for error in document_errors:
            print(f"ERROR {error}", file=sys.stderr)
        for result in results:
            status = "PASS" if result.passed else "FAIL"
            print(f"{status} {result.case_id}")
            for error in result.errors:
                print(f"  - {error}")
        print(f"scored {len(results)} cases: {len(results) - len(failed)} passed, {len(failed)} failed")

    return 1 if document_errors or failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
