from __future__ import annotations

import copy
import unittest

from scripts.evaluate_model import load_cases, score_document, score_output
from scripts.validate import CASES_FILE


class ModelEvaluatorTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.cases = load_cases(CASES_FILE)
        cls.first_case = next(iter(cls.cases.values()))

    def test_accepts_expected_fixture_output(self) -> None:
        result = score_output(self.first_case, self.first_case["expected"])

        self.assertTrue(result.passed)

    def test_rejects_missing_required_signal(self) -> None:
        case = copy.deepcopy(self.first_case)
        signal = case["required_signals"][0]
        output = case["expected"].replace(signal, "less specific wording")

        result = score_output(case, output)

        self.assertFalse(result.passed)
        self.assertTrue(any("lacks required signal" in error for error in result.errors))

    def test_accepts_any_required_signal_alternative(self) -> None:
        case = copy.deepcopy(self.first_case)
        signal = case["required_signals"][0]
        case["required_signals"][0] = [signal, "equivalent wording"]
        output = case["expected"].replace(signal, "equivalent wording")

        result = score_output(case, output)

        self.assertTrue(result.passed)

    def test_rejects_asserted_cause_for_unverified_relation(self) -> None:
        case = copy.deepcopy(self.cases["issue-zh-unknown-cause-boundary"])
        outputs = (
            "checkpoint 相互覆盖是前文截断现象的原因。原因尚未查明，关系尚未验证。对照组为随机选取的 32 个问题。",
            "checkpoint 相互覆盖可能与前文截断有关，并导致了前文的截断。原因未查明。对照组为随机选取的 32 个问题。",
            "该问题解释了前文的截断现象。原因尚未查明，尚无证据。对照组为随机选取的 32 个问题。",
            "checkpoint 相互覆盖使前文发生截断。原因尚未查明，关系尚未验证。对照组为随机选取的 32 个问题。",
        )

        for output in outputs:
            with self.subTest(output=output):
                result = score_output(case, output)
                self.assertFalse(result.passed)
                self.assertTrue(any("causal relation" in error for error in result.errors))

    def test_summary_report_cases_accept_expected_outputs(self) -> None:
        case_ids = (
            "summary-zh-groups-outcomes-and-layers-evidence",
            "summary-zh-separates-learning-question-and-plan",
            "summary-zh-replaces-technical-contract-wording",
            "summary-en-preserves-detailed-report-evidence",
        )

        for case_id in case_ids:
            with self.subTest(case_id=case_id):
                case = self.cases[case_id]
                self.assertTrue(score_output(case, case["expected"]).passed)

    def test_detailed_report_case_rejects_evidence_deletion(self) -> None:
        case = self.cases["summary-en-preserves-detailed-report-evidence"]
        output = "- Retry failures observed.\n- Root cause pending.\n- Follow up next week."

        result = score_output(case, output)

        self.assertFalse(result.passed)
        self.assertTrue(any("drops protected literal" in error for error in result.errors))

    def test_prose_formatting_gate_rejects_mechanical_hard_wrap(self) -> None:
        case = self.cases["pr-en-removes-mechanical-prose-wrap"]
        self.assertTrue(score_output(case, case["expected"]).passed)
        output = case["expected"].replace(
            "after `syncTarget` returns `ErrTransient`",
            "after `syncTarget` returns\n`ErrTransient`",
        )

        result = score_output(case, output)

        self.assertFalse(result.passed)
        self.assertTrue(any("mechanically hard-wraps prose" in error for error in result.errors))

    def test_session_residue_cases_enforce_omission_and_preservation(self) -> None:
        omit_case = self.cases["pr-en-omits-discarded-session-proposal"]
        preserve_case = self.cases["pr-en-preserves-real-api-removal"]
        self.assertTrue(score_output(omit_case, omit_case["expected"]).passed)
        self.assertTrue(score_output(preserve_case, preserve_case["expected"]).passed)

        leaked_output = omit_case["expected"] + "\n\nRedis was the rejected alternative."
        leaked_result = score_output(omit_case, leaked_output)
        self.assertFalse(leaked_result.passed)
        self.assertTrue(any("contains forbidden signal" in error for error in leaked_result.errors))

        hidden_removal = (
            "# Migrate clients to v2\n\nClients now use `/v2/jobs`.\n\n"
            "## Testing\n\n`go test ./pkg/api/...` (pass)"
        )
        hidden_result = score_output(preserve_case, hidden_removal)
        self.assertFalse(hidden_result.passed)
        self.assertTrue(any("drops protected literal" in error for error in hidden_result.errors))

    def test_contextual_addressing_cases_enforce_anchor_and_restraint(self) -> None:
        address_case = self.cases["discussion-en-addresses-quoted-point"]
        inline_case = self.cases["reply-en-does-not-repeat-inline-anchor"]
        self.assertTrue(score_output(address_case, address_case["expected"]).passed)
        self.assertTrue(score_output(inline_case, inline_case["expected"]).passed)

        unaddressed_output = (
            "Not in this PR. Keeping both paths would leave two retry contracts. "
            "The compatibility change is already tracked in #184."
        )
        unaddressed_result = score_output(address_case, unaddressed_output)
        self.assertFalse(unaddressed_result.passed)
        self.assertTrue(any("drops protected literal" in error for error in unaddressed_result.errors))

        repeated_anchor = (
            "> Please cover the timeout path.\n\n"
            "@reviewer-name, fixed in `abc1234`: `TestRetryOnTimeout` now covers the timeout path. "
            "`go test ./pkg/controller/...` passes."
        )
        repeated_result = score_output(inline_case, repeated_anchor)
        self.assertFalse(repeated_result.passed)
        self.assertTrue(any("contains forbidden signal" in error for error in repeated_result.errors))

    def test_scores_recorded_document(self) -> None:
        case_id = self.first_case["id"]
        document = {
            "schema_version": 1,
            "model": "recorded-test-model",
            "observed_at": "2026-07-28T00:00:00Z",
            "prompt_revision": "humanizer-cs@0.3.0-test",
            "outputs": {case_id: self.first_case["expected"]},
        }

        results, document_errors = score_document(
            self.cases,
            document,
            selected_ids=[case_id],
        )

        self.assertEqual([], document_errors)
        self.assertEqual(1, len(results))
        self.assertTrue(results[0].passed)

    def test_reports_missing_recorded_output(self) -> None:
        document = {
            "schema_version": 1,
            "model": "recorded-test-model",
            "observed_at": "2026-07-28T00:00:00Z",
            "prompt_revision": "humanizer-cs@0.3.0-test",
            "outputs": {},
        }

        results, document_errors = score_document(
            self.cases,
            document,
            selected_ids=[self.first_case["id"]],
        )

        self.assertEqual([], document_errors)
        self.assertEqual(("missing recorded output",), results[0].errors)

    def test_recorded_document_requires_metadata(self) -> None:
        document = {"outputs": {}}

        _results, document_errors = score_document(self.cases, document, allow_missing=True)

        self.assertTrue(any("schema_version" in error for error in document_errors))
        self.assertTrue(any("model" in error for error in document_errors))


if __name__ == "__main__":
    unittest.main()
