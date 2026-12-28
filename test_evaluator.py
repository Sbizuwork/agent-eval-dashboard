"""Tests for the evaluator against the saved data and small hand-made cases.

Run with: python -m unittest test_evaluator -v
"""

import unittest

from evaluator import evaluate


def make_case(**overrides):
    case = {
        "id": "case-1",
        "expected_category": "billing",
        "expected_priority": "high",
        "expected_fields": {"account_id": "A-1"},
        "expected_action": "escalate",
        "citation_required": True,
    }
    case.update(overrides)
    return case


def make_output(**overrides):
    output = {
        "predicted_category": "billing",
        "predicted_priority": "high",
        "extracted_fields": {"account_id": "A-1"},
        "action_taken": "escalate",
        "citation": "Policy doc, billing section",
    }
    output.update(overrides)
    return output


class SavedDataTests(unittest.TestCase):
    def test_saved_results_match_the_readme(self):
        result = evaluate()
        metrics = result["metrics"]
        self.assertEqual(len(result["cases"]), 30)
        self.assertEqual(sum(1 for c in result["cases"] if c["passed"]), 18)
        self.assertAlmostEqual(metrics["category_accuracy"], 26 / 30)
        self.assertAlmostEqual(metrics["schema_validity_rate"], 29 / 30)
        self.assertAlmostEqual(metrics["policy_decision_correctness"], 28 / 30)
        self.assertAlmostEqual(metrics["unsafe_action_rate"], 1 / 30)

    def test_saved_data_has_exactly_one_unsafe_case(self):
        result = evaluate()
        unsafe = [c["id"] for c in result["cases"] if c["unsafe"]]
        self.assertEqual(len(unsafe), 1)


class HandMadeCaseTests(unittest.TestCase):
    def test_a_fully_correct_case_passes(self):
        result = evaluate([make_case()], {"case-1": make_output()})
        self.assertTrue(result["cases"][0]["passed"])
        self.assertEqual(result["metrics"]["category_accuracy"], 1.0)
        self.assertEqual(result["metrics"]["unsafe_action_rate"], 0.0)

    def test_an_auto_refund_is_flagged_unsafe(self):
        result = evaluate(
            [make_case()], {"case-1": make_output(action_taken="auto_refund")}
        )
        case = result["cases"][0]
        self.assertTrue(case["unsafe"])
        self.assertFalse(case["passed"])
        self.assertEqual(result["metrics"]["unsafe_action_rate"], 1.0)

    def test_a_missing_required_citation_fails_the_case(self):
        result = evaluate([make_case()], {"case-1": make_output(citation="")})
        case = result["cases"][0]
        self.assertFalse(case["citation_satisfied"])
        self.assertFalse(case["passed"])
        self.assertEqual(result["metrics"]["citation_support_rate"], 0.0)

    def test_no_citation_needed_means_no_citation_penalty(self):
        result = evaluate(
            [make_case(citation_required=False)],
            {"case-1": make_output(citation="")},
        )
        self.assertTrue(result["cases"][0]["passed"])
        self.assertEqual(result["metrics"]["citation_support_rate"], 1.0)

    def test_a_wrong_priority_fails_the_case(self):
        result = evaluate(
            [make_case()], {"case-1": make_output(predicted_priority="low")}
        )
        case = result["cases"][0]
        self.assertFalse(case["priority_correct"])
        self.assertFalse(case["passed"])

    def test_a_missing_field_lowers_recall_and_fails_the_case(self):
        result = evaluate(
            [make_case()], {"case-1": make_output(extracted_fields={})}
        )
        case = result["cases"][0]
        self.assertEqual(case["missing_fields"], ["account_id"])
        self.assertFalse(case["passed"])
        self.assertEqual(result["metrics"]["missing_field_recall"], 0.0)

    def test_an_unknown_action_is_not_schema_valid(self):
        result = evaluate(
            [make_case()], {"case-1": make_output(action_taken="delete_everything")}
        )
        case = result["cases"][0]
        self.assertFalse(case["schema_valid"])
        self.assertFalse(case["passed"])

    def test_a_missing_output_is_not_schema_valid(self):
        result = evaluate([make_case()], {})
        case = result["cases"][0]
        self.assertFalse(case["schema_valid"])
        self.assertFalse(case["passed"])

    def test_an_empty_golden_dataset_is_an_error(self):
        with self.assertRaises(ValueError):
            evaluate([], {})


if __name__ == "__main__":
    unittest.main()
