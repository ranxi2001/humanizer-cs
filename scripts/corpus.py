#!/usr/bin/env python3
"""Feature extraction and validation for the historical communication corpus."""

from __future__ import annotations

from collections import Counter, defaultdict
from datetime import datetime
import re
from typing import Any, Iterable


SCHEMA_VERSION = 1
CUTOFF = "2025-12-31T23:59:59Z"
ARTIFACTS = {
    "issue-body",
    "issue-comment",
    "pull-request-body",
    "pull-request-comment",
    "review-summary",
    "review-comment",
    "review-reply",
}
THREAD_OUTCOMES = {"closed-issue", "merged-pr", "closed-unmerged-pr"}
AUTHOR_ASSOCIATIONS = {
    "COLLABORATOR",
    "CONTRIBUTOR",
    "FIRST_TIMER",
    "FIRST_TIME_CONTRIBUTOR",
    "MANNEQUIN",
    "MEMBER",
    "NONE",
    "OWNER",
    "UNKNOWN",
}
LENGTH_BUCKETS = {"1-79", "80-239", "240-799", "800+"}
RECORD_FIELDS = {
    "id",
    "repository",
    "thread_url",
    "source_url",
    "artifact",
    "thread_outcome",
    "created_at",
    "author_association",
    "length_bucket",
    "features",
}
SOURCE_FIELDS = {
    "schema_version",
    "observed_at",
    "cutoff",
    "sampling_seed",
    "selection",
    "repositories",
    "selected_threads",
    "selection_gaps",
}
REPOSITORY_FIELDS = {
    "name",
    "url",
    "default_branch",
    "observed_head_sha",
    "archived",
    "license",
}
SELECTED_THREAD_FIELDS = {
    "repository",
    "number",
    "url",
    "outcome",
    "window",
    "candidate_count",
    "candidate_page_size",
    "record_count",
    "truncated_endpoints",
}
SELECTION_GAP_FIELDS = {
    "repository",
    "outcome",
    "window",
    "candidate_count",
    "candidate_page_size",
    "reason",
}
RAW_TEXT_FIELDS = {"author", "body", "content", "login", "text", "title", "username"}
FEATURE_PATTERNS = {
    "automation-command": re.compile(r"(?m)^\s*/[a-z][a-z0-9_-]*(?:\s|$)"),
    "causal-language": re.compile(
        r"\b(?:because|therefore|otherwise|so that|results? in|leads? to|causes?|due to)\b",
        re.IGNORECASE,
    ),
    "courtesy-marker": re.compile(r"\b(?:please|thanks?|thank you|appreciate)\b", re.IGNORECASE),
    "explicit-severity": re.compile(
        r"\b(?:blocking|non[- ]blocking|nit|suggestion|question):", re.IGNORECASE
    ),
    "issue-reference": re.compile(r"(?<![\w#])#[1-9][0-9]*\b"),
    "scope-boundary": re.compile(
        r"\b(?:only|out of scope|follow[- ]?up|separate(?:ly)?|not (?:covered|tested|included)|does not)\b",
        re.IGNORECASE,
    ),
    "uncertainty-marker": re.compile(
        r"\b(?:may|might|could|appears?|seems?|perhaps|possibly|not sure|I think)\b",
        re.IGNORECASE,
    ),
    "validation-marker": re.compile(
        r"\b(?:tests?|tested|testing|CI|benchmark(?:ed|s)?|reproduc(?:e|ed|ible|tion)|verified|validation)\b",
        re.IGNORECASE,
    ),
}
FEATURES = set(FEATURE_PATTERNS) | {
    "code-anchor",
    "leading-acknowledgment",
    "link",
    "question-mark",
    "request-language",
    "technical-anchor",
}


def parse_timestamp(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def length_bucket(text: str) -> str:
    size = len(text)
    if size < 80:
        return "1-79"
    if size < 240:
        return "80-239"
    if size < 800:
        return "240-799"
    return "800+"


def classify_text(text: str) -> tuple[str, list[str]]:
    """Return coarse lexical features without retaining the source text."""
    features = {name for name, pattern in FEATURE_PATTERNS.items() if pattern.search(text)}
    if re.search(r"```|`[^`\n]+`", text):
        features.add("code-anchor")
    if re.search(r"https?://", text):
        features.add("link")
    if "?" in text:
        features.add("question-mark")
    if re.search(
        r"\b(?:please|could you|can you|would you|should|must|need(?:s)? to|consider)\b",
        text,
        re.IGNORECASE,
    ):
        features.add("request-language")
    if re.match(
        r"\s*(?:thanks?|thank you|agreed|right|good point|makes sense)\b",
        text,
        re.IGNORECASE,
    ):
        features.add("leading-acknowledgment")
    if features & {"code-anchor", "issue-reference", "link", "validation-marker"}:
        features.add("technical-anchor")
    return length_bucket(text), sorted(features)


def build_summary(records: Iterable[dict[str, Any]]) -> dict[str, Any]:
    records = list(records)
    repository_counts = Counter(record["repository"] for record in records)
    outcome_counts = Counter(record["thread_outcome"] for record in records)
    artifact_counts = Counter(record["artifact"] for record in records)
    artifact_features: dict[str, Counter[str]] = defaultdict(Counter)
    artifact_lengths: dict[str, Counter[str]] = defaultdict(Counter)
    artifact_associations: dict[str, Counter[str]] = defaultdict(Counter)
    for record in records:
        artifact_features[record["artifact"]].update(record["features"])
        artifact_lengths[record["artifact"]][record["length_bucket"]] += 1
        artifact_associations[record["artifact"]][record["author_association"]] += 1

    artifacts: dict[str, Any] = {}
    for artifact in sorted(artifact_counts):
        artifacts[artifact] = {
            "records": artifact_counts[artifact],
            "feature_counts": dict(sorted(artifact_features[artifact].items())),
            "length_bucket_counts": dict(sorted(artifact_lengths[artifact].items())),
            "author_association_counts": dict(sorted(artifact_associations[artifact].items())),
        }

    return {
        "schema_version": SCHEMA_VERSION,
        "record_count": len(records),
        "repository_counts": dict(sorted(repository_counts.items())),
        "thread_outcome_counts": dict(sorted(outcome_counts.items())),
        "artifacts": artifacts,
    }


def _validate_timestamp(value: Any, label: str, errors: list[str]) -> None:
    if not isinstance(value, str):
        errors.append(f"{label} must be a timestamp string")
        return
    try:
        parsed = parse_timestamp(value)
    except ValueError:
        errors.append(f"{label} is not an ISO-8601 timestamp")
        return
    if parsed.tzinfo is None:
        errors.append(f"{label} must include a timezone")


def validate_bundle(
    sources: dict[str, Any], records_document: dict[str, Any], summary: dict[str, Any]
) -> list[str]:
    errors: list[str] = []
    if not isinstance(sources, dict):
        return ["sources.json: root must be an object"]
    if not isinstance(records_document, dict):
        return ["records.json: root must be an object"]
    if not isinstance(summary, dict):
        return ["summary.json: root must be an object"]
    missing_source_fields = SOURCE_FIELDS - sources.keys()
    extra_source_fields = sources.keys() - SOURCE_FIELDS
    if missing_source_fields:
        errors.append(f"sources.json: missing fields: {', '.join(sorted(missing_source_fields))}")
    if extra_source_fields:
        errors.append(f"sources.json: unknown fields: {', '.join(sorted(extra_source_fields))}")
    if sources.get("schema_version") != SCHEMA_VERSION:
        errors.append("sources.json: unsupported schema_version")
    if sources.get("cutoff") != CUTOFF:
        errors.append(f"sources.json: cutoff must be {CUTOFF}")
    _validate_timestamp(sources.get("observed_at"), "sources.json: observed_at", errors)
    repositories = sources.get("repositories")
    if not isinstance(repositories, list) or not repositories:
        errors.append("sources.json: repositories must be a non-empty list")
        repository_names: set[str] = set()
    else:
        repository_names = set()
        for index, repository in enumerate(repositories):
            label = f"sources.json: repository {index}"
            if not isinstance(repository, dict) or set(repository) != REPOSITORY_FIELDS:
                errors.append(f"{label} has invalid fields")
                continue
            name = repository["name"]
            if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", name):
                errors.append(f"{label} has an invalid name")
                continue
            if name in repository_names:
                errors.append(f"{label} duplicates {name}")
            repository_names.add(name)
            if repository["url"] != f"https://github.com/{name}":
                errors.append(f"{label} has a non-canonical URL")
            if not isinstance(repository["archived"], bool):
                errors.append(f"{label} archived must be boolean")
            if not isinstance(repository["observed_head_sha"], str) or not re.fullmatch(
                r"[a-f0-9]{40}", repository["observed_head_sha"]
            ):
                errors.append(f"{label} has an invalid observed_head_sha")
    selected_threads = sources.get("selected_threads")
    if not isinstance(selected_threads, list) or not selected_threads:
        errors.append("sources.json: selected_threads must be a non-empty list")
        selected_urls: set[str] = set()
    else:
        selected_urls = set()
        selected_strata: set[tuple[str, str, str]] = set()
        for index, thread in enumerate(selected_threads):
            label = f"sources.json: selected thread {index}"
            if not isinstance(thread, dict) or set(thread) != SELECTED_THREAD_FIELDS:
                errors.append(f"{label} has invalid fields")
                continue
            repository = thread["repository"]
            if repository not in repository_names:
                errors.append(f"{label} references an unknown repository")
            if thread["outcome"] not in THREAD_OUTCOMES:
                errors.append(f"{label} has an invalid outcome")
            expected_prefix = f"https://github.com/{repository}/"
            if not isinstance(thread["url"], str) or not thread["url"].startswith(expected_prefix):
                errors.append(f"{label} has a non-canonical URL")
            if thread["url"] in selected_urls:
                errors.append(f"{label} duplicates a thread URL")
            selected_urls.add(thread["url"])
            stratum = (repository, thread["outcome"], thread["window"])
            if stratum in selected_strata:
                errors.append(f"{label} duplicates a sampling stratum")
            selected_strata.add(stratum)
            if not isinstance(thread["candidate_page_size"], int) or not 1 <= thread["candidate_page_size"] <= 100:
                errors.append(f"{label} has an invalid candidate_page_size")
            if not isinstance(thread["record_count"], int) or thread["record_count"] < 0:
                errors.append(f"{label} has an invalid record_count")
            if not isinstance(thread["truncated_endpoints"], list):
                errors.append(f"{label} truncated_endpoints must be a list")

    selection_gaps = sources.get("selection_gaps")
    if not isinstance(selection_gaps, list):
        errors.append("sources.json: selection_gaps must be a list")
    else:
        for index, gap in enumerate(selection_gaps):
            label = f"sources.json: selection gap {index}"
            if not isinstance(gap, dict) or set(gap) != SELECTION_GAP_FIELDS:
                errors.append(f"{label} has invalid fields")
                continue
            if gap["repository"] not in repository_names:
                errors.append(f"{label} references an unknown repository")
            if gap["outcome"] not in THREAD_OUTCOMES:
                errors.append(f"{label} has an invalid outcome")

    if records_document.get("schema_version") != SCHEMA_VERSION:
        errors.append("records.json: unsupported schema_version")
    records = records_document.get("records")
    if not isinstance(records, list) or not records:
        return errors + ["records.json: records must be a non-empty list"]

    seen_ids: set[str] = set()
    seen_urls: set[str] = set()
    cutoff = parse_timestamp(CUTOFF)
    for index, record in enumerate(records):
        label = f"records.json: record {index}"
        if not isinstance(record, dict):
            errors.append(f"{label} must be an object")
            continue
        raw_fields = RAW_TEXT_FIELDS & record.keys()
        if raw_fields:
            errors.append(f"{label} contains raw or identifying fields: {', '.join(sorted(raw_fields))}")
        missing = RECORD_FIELDS - record.keys()
        extra = record.keys() - RECORD_FIELDS
        if missing:
            errors.append(f"{label} missing fields: {', '.join(sorted(missing))}")
        if extra:
            errors.append(f"{label} has unknown fields: {', '.join(sorted(extra))}")
        if missing:
            continue

        record_id = record["id"]
        if not isinstance(record_id, str) or not re.fullmatch(r"[a-f0-9]{16}", record_id):
            errors.append(f"{label} has an invalid id")
        elif record_id in seen_ids:
            errors.append(f"{label} duplicates id {record_id}")
        seen_ids.add(record_id)

        repository = record["repository"]
        if not isinstance(repository, str) or not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repository):
            errors.append(f"{label} has an invalid repository")
            continue
        if repository not in repository_names:
            errors.append(f"{label} references an unknown repository")
        expected_prefix = f"https://github.com/{repository}/"
        for field in ("thread_url", "source_url"):
            value = record[field]
            if not isinstance(value, str) or not value.startswith(expected_prefix):
                errors.append(f"{label} field {field} is not a canonical GitHub URL")
        source_url = record["source_url"]
        if isinstance(source_url, str):
            if source_url in seen_urls:
                errors.append(f"{label} duplicates source_url {source_url}")
            seen_urls.add(source_url)
        thread_url = record["thread_url"]
        if isinstance(thread_url, str) and thread_url not in selected_urls:
            errors.append(f"{label} references an unselected thread")

        if not isinstance(record["artifact"], str) or record["artifact"] not in ARTIFACTS:
            errors.append(f"{label} has an invalid artifact")
        if not isinstance(record["thread_outcome"], str) or record["thread_outcome"] not in THREAD_OUTCOMES:
            errors.append(f"{label} has an invalid thread_outcome")
        if not isinstance(record["author_association"], str) or record["author_association"] not in AUTHOR_ASSOCIATIONS:
            errors.append(f"{label} has an invalid author_association")
        if not isinstance(record["length_bucket"], str) or record["length_bucket"] not in LENGTH_BUCKETS:
            errors.append(f"{label} has an invalid length_bucket")

        _validate_timestamp(record["created_at"], f"{label} created_at", errors)
        try:
            if parse_timestamp(record["created_at"]) > cutoff:
                errors.append(f"{label} is newer than the corpus cutoff")
        except (TypeError, ValueError):
            pass

        features = record["features"]
        if not isinstance(features, list) or not all(isinstance(feature, str) for feature in features):
            errors.append(f"{label} features must be a sorted unique list of strings")
        elif features != sorted(set(features)):
            errors.append(f"{label} features must be a sorted unique list")
        elif not set(features) <= FEATURES:
            errors.append(f"{label} contains unknown features")

    try:
        expected_summary = build_summary(records)
    except (KeyError, TypeError):
        errors.append("summary.json cannot be rebuilt from invalid records.json entries")
    else:
        if summary != expected_summary:
            errors.append("summary.json does not match records.json")
    record_counts = Counter(
        record["thread_url"]
        for record in records
        if isinstance(record, dict) and isinstance(record.get("thread_url"), str)
    )
    if isinstance(selected_threads, list):
        for index, thread in enumerate(selected_threads):
            if not isinstance(thread, dict) or not SELECTED_THREAD_FIELDS <= thread.keys():
                continue
            if thread["record_count"] != record_counts[thread["url"]]:
                errors.append(f"sources.json: selected thread {index} record_count does not match records.json")
    return errors
