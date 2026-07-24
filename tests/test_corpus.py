from __future__ import annotations

import copy
import unittest

from scripts.corpus import CUTOFF, build_summary, classify_text, validate_bundle
from scripts.build_corpus import select_threads


def sample_bundle() -> tuple[dict, dict, dict]:
    sources = {
        "schema_version": 1,
        "observed_at": "2026-07-24T04:00:00Z",
        "cutoff": CUTOFF,
        "sampling_seed": "corpus-v1",
        "selection": "deterministic test fixture",
        "repositories": [
            {
                "name": "example/project",
                "url": "https://github.com/example/project",
                "default_branch": "main",
                "observed_head_sha": "0123456789abcdef0123456789abcdef01234567",
                "archived": False,
                "license": "MIT",
            }
        ],
        "selected_threads": [
            {
                "repository": "example/project",
                "number": 1,
                "url": "https://github.com/example/project/issues/1",
                "outcome": "closed-issue",
                "window": "2025-12-01..2025-12-31",
                "candidate_count": 1,
                "candidate_page_size": 1,
                "record_count": 1,
                "truncated_endpoints": [],
            }
        ],
        "selection_gaps": [],
    }
    record = {
        "id": "0123456789abcdef",
        "repository": "example/project",
        "thread_url": "https://github.com/example/project/issues/1",
        "source_url": "https://github.com/example/project/issues/1#issuecomment-1",
        "artifact": "issue-comment",
        "thread_outcome": "closed-issue",
        "created_at": "2025-12-31T23:59:59Z",
        "author_association": "CONTRIBUTOR",
        "length_bucket": "1-79",
        "features": ["question-mark"],
    }
    records = {"schema_version": 1, "records": [record]}
    return sources, records, build_summary(records["records"])


class CorpusTest(unittest.TestCase):
    def test_selection_records_missing_or_deleted_authors_as_gaps(self) -> None:
        class FakeClient:
            def graphql(self, query: str, variables: dict[str, str]) -> dict:
                del query
                return {
                    f"s{index}": {
                        "issueCount": 1,
                        "nodes": [
                            {
                                "number": index + 1,
                                "url": f"https://github.com/example/project/issues/{index + 1}",
                                "createdAt": "2025-11-01T00:00:00Z",
                                "author": None if index == 0 else {"__typename": "User"},
                            }
                        ],
                    }
                    for index in range(len(variables))
                }

        selected, gaps = select_threads(FakeClient(), "example/project")

        self.assertEqual(11, len(selected))
        self.assertEqual(1, len(gaps))
        self.assertEqual("no-human-authored-result-in-search-page", gaps[0]["reason"])

    def test_classifies_transparent_lexical_features(self) -> None:
        bucket, features = classify_text(
            "Could you run `go test ./...`? It may fail because #42 changed the API."
        )

        self.assertEqual("1-79", bucket)
        self.assertIn("code-anchor", features)
        self.assertIn("validation-marker", features)
        self.assertIn("uncertainty-marker", features)
        self.assertIn("causal-language", features)
        self.assertIn("technical-anchor", features)
        self.assertIn("request-language", features)

    def test_bundle_accepts_deidentified_derived_records(self) -> None:
        sources, records, summary = sample_bundle()

        self.assertEqual([], validate_bundle(sources, records, summary))

    def test_bundle_rejects_raw_text_and_identity(self) -> None:
        sources, records, summary = sample_bundle()
        records = copy.deepcopy(records)
        records["records"][0]["body"] = "raw comment"
        records["records"][0]["username"] = "contributor"

        errors = validate_bundle(sources, records, summary)

        self.assertTrue(any("raw or identifying fields" in error for error in errors))

    def test_bundle_rejects_post_cutoff_records(self) -> None:
        sources, records, summary = sample_bundle()
        records = copy.deepcopy(records)
        records["records"][0]["created_at"] = "2026-01-01T00:00:00Z"
        summary = build_summary(records["records"])

        errors = validate_bundle(sources, records, summary)

        self.assertTrue(any("newer than the corpus cutoff" in error for error in errors))

    def test_bundle_rejects_thread_record_count_drift(self) -> None:
        sources, records, summary = sample_bundle()
        sources = copy.deepcopy(sources)
        sources["selected_threads"][0]["record_count"] = 2

        errors = validate_bundle(sources, records, summary)

        self.assertTrue(any("record_count does not match" in error for error in errors))

    def test_bundle_reports_malformed_derived_fields_without_crashing(self) -> None:
        sources, records, summary = sample_bundle()
        records = copy.deepcopy(records)
        records["records"][0]["source_url"] = ["not", "a", "url"]
        records["records"][0]["features"] = [{"not": "a string"}]

        errors = validate_bundle(sources, records, summary)

        self.assertTrue(any("source_url is not a canonical GitHub URL" in error for error in errors))
        self.assertTrue(any("sorted unique list of strings" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
