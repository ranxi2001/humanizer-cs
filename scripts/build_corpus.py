#!/usr/bin/env python3
"""Build a de-identified feature corpus from public GitHub collaboration records."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import sys
from typing import Any
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

if __package__:
    from .corpus import CUTOFF, SCHEMA_VERSION, build_summary, classify_text, parse_timestamp
else:
    from corpus import CUTOFF, SCHEMA_VERSION, build_summary, classify_text, parse_timestamp


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = ROOT / "research" / "corpus-v1"
REPOSITORIES = (
    "apache/arrow",
    "django/django",
    "golang/go",
    "kubernetes/kubernetes",
    "microsoft/vscode",
    "numpy/numpy",
    "python/cpython",
    "rust-lang/rust",
)
WINDOWS = (
    "2019-02-01..2019-02-28",
    "2021-05-01..2021-05-31",
    "2023-08-01..2023-08-31",
    "2025-11-01..2025-11-30",
)
STRATA = {
    "closed-issue": "is:issue is:closed",
    "closed-unmerged-pr": "is:pr is:closed -is:merged",
    "merged-pr": "is:pr is:merged",
}
API_ROOT = "https://api.github.com"
GRAPHQL_URL = f"{API_ROOT}/graphql"
USER_AGENT = "humanizer-cs-corpus/1.0"


class GitHubClient:
    def __init__(self, token: str, max_messages: int) -> None:
        self.token = token
        self.max_messages = max_messages

    def _request(self, request: Request) -> Any:
        request.add_header("Authorization", f"Bearer {self.token}")
        request.add_header("Accept", "application/vnd.github+json")
        request.add_header("User-Agent", USER_AGENT)
        request.add_header("X-GitHub-Api-Version", "2022-11-28")
        try:
            with urlopen(request, timeout=30) as response:
                return json.load(response), response.headers
        except HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"GitHub API request failed ({exc.code}): {detail}") from exc

    def graphql(self, query: str, variables: dict[str, str]) -> dict[str, Any]:
        payload = json.dumps({"query": query, "variables": variables}).encode("utf-8")
        data, _ = self._request(Request(GRAPHQL_URL, data=payload, method="POST"))
        if data.get("errors"):
            raise RuntimeError(f"GitHub GraphQL error: {data['errors']}")
        return data["data"]

    def get(self, path: str) -> Any:
        data, _ = self._request(Request(f"{API_ROOT}{path}", method="GET"))
        return data

    def get_paginated(self, path: str) -> tuple[list[dict[str, Any]], bool]:
        items: list[dict[str, Any]] = []
        page = 1
        while len(items) < self.max_messages:
            separator = "&" if "?" in path else "?"
            url = f"{API_ROOT}{path}{separator}{urlencode({'per_page': 100, 'page': page})}"
            batch, _ = self._request(Request(url, method="GET"))
            if not isinstance(batch, list):
                raise RuntimeError(f"expected a list from {path}")
            items.extend(batch)
            if len(batch) < 100:
                return items[: self.max_messages], False
            page += 1
        return items[: self.max_messages], True


def selection_queries(repository: str) -> tuple[str, dict[str, str], list[dict[str, str]]]:
    variables: dict[str, str] = {}
    descriptors: list[dict[str, str]] = []
    fields: list[str] = []
    definitions: list[str] = []
    index = 0
    for window in WINDOWS:
        for outcome, qualifiers in sorted(STRATA.items()):
            alias = f"s{index}"
            variable = f"q{index}"
            variables[variable] = (
                f"repo:{repository} {qualifiers} created:{window} sort:created-asc"
            )
            descriptors.append({"alias": alias, "window": window, "outcome": outcome})
            definitions.append(f"${variable}: String!")
            fields.append(
                f"""
                {alias}: search(query: ${variable}, type: ISSUE, first: 100) {{
                  issueCount
                  nodes {{
                    __typename
                    ... on Issue {{ number url createdAt author {{ __typename }} }}
                    ... on PullRequest {{ number url createdAt mergedAt author {{ __typename }} }}
                  }}
                }}
                """
            )
            index += 1
    query = f"query({', '.join(definitions)}) {{ {''.join(fields)} }}"
    return query, variables, descriptors


def select_threads(
    client: GitHubClient, repository: str
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    query, variables, descriptors = selection_queries(repository)
    results = client.graphql(query, variables)
    selected: list[dict[str, Any]] = []
    gaps: list[dict[str, Any]] = []
    for descriptor in descriptors:
        result = results[descriptor["alias"]]
        candidates = [
            node
            for node in result["nodes"]
            if node and (node.get("author") or {}).get("__typename") == "User"
        ]
        if not candidates:
            gaps.append(
                {
                    "repository": repository,
                    "outcome": descriptor["outcome"],
                    "window": descriptor["window"],
                    "candidate_count": result["issueCount"],
                    "candidate_page_size": 0,
                    "reason": "no-human-authored-result-in-search-page",
                }
            )
            continue
        candidates.sort(key=lambda item: (item["createdAt"], item["number"]))
        key = f"corpus-v1|{repository}|{descriptor['outcome']}|{descriptor['window']}"
        index = int(hashlib.sha256(key.encode("utf-8")).hexdigest(), 16) % len(candidates)
        chosen = candidates[index]
        selected.append(
            {
                "repository": repository,
                "number": chosen["number"],
                "url": chosen["url"],
                "outcome": descriptor["outcome"],
                "window": descriptor["window"],
                "candidate_count": result["issueCount"],
                "candidate_page_size": len(candidates),
            }
        )
    return selected, gaps


def human_message(item: dict[str, Any]) -> bool:
    user = item.get("user") or {}
    return user.get("type") == "User" and isinstance(item.get("body"), str) and bool(item["body"].strip())


def record_from_message(
    item: dict[str, Any],
    *,
    repository: str,
    thread_url: str,
    source_url: str,
    artifact: str,
    outcome: str,
) -> dict[str, Any] | None:
    if not human_message(item):
        return None
    created_at = item.get("created_at")
    if not isinstance(created_at, str) or parse_timestamp(created_at) > parse_timestamp(CUTOFF):
        return None
    body = item["body"].strip()
    bucket, features = classify_text(body)
    record_id = hashlib.sha256(source_url.encode("utf-8")).hexdigest()[:16]
    return {
        "id": record_id,
        "repository": repository,
        "thread_url": thread_url,
        "source_url": source_url,
        "artifact": artifact,
        "thread_outcome": outcome,
        "created_at": created_at,
        "author_association": item.get("author_association") or "UNKNOWN",
        "length_bucket": bucket,
        "features": features,
    }


def collect_thread(
    client: GitHubClient, thread: dict[str, Any]
) -> tuple[list[dict[str, Any]], list[str]]:
    repository = thread["repository"]
    number = thread["number"]
    outcome = thread["outcome"]
    root = client.get(f"/repos/{repository}/issues/{number}")
    thread_url = root["html_url"]
    is_pr = "pull_request" in root
    records: list[dict[str, Any]] = []
    truncated: list[str] = []

    root_record = record_from_message(
        root,
        repository=repository,
        thread_url=thread_url,
        source_url=thread_url,
        artifact="pull-request-body" if is_pr else "issue-body",
        outcome=outcome,
    )
    if root_record:
        records.append(root_record)

    issue_comments, was_truncated = client.get_paginated(
        f"/repos/{repository}/issues/{number}/comments"
    )
    if was_truncated:
        truncated.append("issue-comments")
    for item in issue_comments:
        record = record_from_message(
            item,
            repository=repository,
            thread_url=thread_url,
            source_url=item["html_url"],
            artifact="pull-request-comment" if is_pr else "issue-comment",
            outcome=outcome,
        )
        if record:
            records.append(record)

    if is_pr:
        reviews, was_truncated = client.get_paginated(
            f"/repos/{repository}/pulls/{number}/reviews"
        )
        if was_truncated:
            truncated.append("reviews")
        for item in reviews:
            record = record_from_message(
                item,
                repository=repository,
                thread_url=thread_url,
                source_url=item["html_url"],
                artifact="review-summary",
                outcome=outcome,
            )
            if record:
                records.append(record)

        review_comments, was_truncated = client.get_paginated(
            f"/repos/{repository}/pulls/{number}/comments"
        )
        if was_truncated:
            truncated.append("review-comments")
        for item in review_comments:
            record = record_from_message(
                item,
                repository=repository,
                thread_url=thread_url,
                source_url=item["html_url"],
                artifact="review-reply" if item.get("in_reply_to_id") else "review-comment",
                outcome=outcome,
            )
            if record:
                records.append(record)
    return records, truncated


def repository_metadata(client: GitHubClient, repository: str) -> dict[str, Any]:
    data = client.get(f"/repos/{repository}")
    head = client.get(f"/repos/{repository}/commits/{data['default_branch']}")
    return {
        "name": data["full_name"],
        "url": data["html_url"],
        "default_branch": data["default_branch"],
        "observed_head_sha": head["sha"],
        "archived": data["archived"],
        "license": (data.get("license") or {}).get("spdx_id") or "NOASSERTION",
    }


def write_json(path: Path, document: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(document, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def build(client: GitHubClient, observed_at: str) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    repositories = [repository_metadata(client, repository) for repository in REPOSITORIES]
    threads: list[dict[str, Any]] = []
    selection_gaps: list[dict[str, Any]] = []
    for repository in REPOSITORIES:
        selected, gaps = select_threads(client, repository)
        threads.extend(selected)
        selection_gaps.extend(gaps)

    records: list[dict[str, Any]] = []
    for index, thread in enumerate(threads, start=1):
        print(f"collecting {index}/{len(threads)} {thread['url']}", file=sys.stderr)
        thread_records, truncated = collect_thread(client, thread)
        thread["record_count"] = len(thread_records)
        thread["truncated_endpoints"] = truncated
        records.extend(thread_records)

    unique_records = {record["source_url"]: record for record in records}
    records = sorted(
        unique_records.values(),
        key=lambda item: (item["repository"], item["created_at"], item["source_url"]),
    )
    sources = {
        "schema_version": SCHEMA_VERSION,
        "observed_at": observed_at,
        "cutoff": CUTOFF,
        "sampling_seed": "corpus-v1",
        "selection": (
            "One deterministic human-authored result from the first 100 results sorted by creation "
            "time for each repository, time window, and outcome stratum."
        ),
        "repositories": repositories,
        "selected_threads": threads,
        "selection_gaps": selection_gaps,
    }
    records_document = {"schema_version": SCHEMA_VERSION, "records": records}
    return sources, records_document, build_summary(records)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--observed-at")
    parser.add_argument("--max-messages-per-endpoint", type=int, default=300)
    args = parser.parse_args()
    if args.max_messages_per_endpoint < 100:
        parser.error("--max-messages-per-endpoint must be at least 100")

    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if not token:
        parser.error("GITHUB_TOKEN or GH_TOKEN is required")
    observed_at = args.observed_at or (
        datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    )
    try:
        parse_timestamp(observed_at)
    except ValueError:
        parser.error("--observed-at must be an ISO-8601 timestamp")

    client = GitHubClient(token, args.max_messages_per_endpoint)
    sources, records, summary = build(client, observed_at)
    write_json(args.output / "sources.json", sources)
    write_json(args.output / "records.json", records)
    write_json(args.output / "summary.json", summary)
    print(
        f"wrote {summary['record_count']} de-identified records from "
        f"{len(sources['selected_threads'])} threads to {args.output}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
