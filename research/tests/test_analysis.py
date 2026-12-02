"""Offline regression and malformed-input tests for scientific counting rules."""

import copy
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from analyze_results import analyze, export_report, read_csv

PILOT = Path(__file__).resolve().parents[1] / "results/pilot/qwen_pilot_results.csv"


class AnalysisTests(unittest.TestCase):
    def setUp(self):
        self.rows = read_csv(PILOT)

    def test_known_pilot_and_row_order_invariance(self):
        result = analyze(self.rows, 10)
        reverse = analyze(list(reversed(self.rows)), 10)
        self.assertEqual(result, reverse)
        self.assertEqual([r["correct"] for r in result["accuracy_summary"]], [7, 7, 5, 9, 6])
        self.assertEqual(result["overview"]["mean_consistency"], 0.675)
        self.assertEqual(result["overview"]["fully_stable_images"], 3)

    def test_paired_transitions_and_target_denominator(self):
        result = analyze(self.rows, 10)
        noise = result["behavioral_transitions"][1]
        self.assertEqual((noise["stable_correct"], noise["stable_incorrect"],
                          noise["degradation"], noise["recovery"], noise["prediction_changes"]),
                         (4, 2, 3, 1, 6))
        self.assertEqual([r["eligible_images"] for r in result["target_class_analysis"]], [9] * 5)
        self.assertEqual([r["target_predictions"] for r in result["target_class_analysis"]], [0, 0, 3, 0, 1])
        # Label changes among incorrect pairs explain changes beyond degradation+recovery.
        self.assertGreater(noise["prediction_changes"], noise["degradation"] + noise["recovery"])

    def test_duplicate_pair_is_rejected_even_with_expected_row_count(self):
        self.rows[-1] = copy.deepcopy(self.rows[-2])
        with self.assertRaisesRegex(ValueError, "Duplicate prediction key"):
            analyze(self.rows, 10)

    def test_missing_row_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "Expected 50"):
            analyze(self.rows[:-1], 10)

    def test_incomplete_condition_set_is_rejected(self):
        # Move one condition to an extra image; row count alone cannot catch this.
        self.rows[-1]["image_id"] = "9999"
        with self.assertRaisesRegex(ValueError, "unique images"):
            analyze(self.rows, 10)

    def test_inconsistent_ground_truth_is_rejected(self):
        self.rows[-1]["ground_truth"] = "cat"
        self.rows[-1]["correct"] = "False"
        with self.assertRaisesRegex(ValueError, "Ground truth changes"):
            analyze(self.rows, 10)

    def test_saved_boolean_cannot_override_labels(self):
        self.rows[0]["correct"] = "False"
        with self.assertRaisesRegex(ValueError, "Recorded correct"):
            analyze(self.rows, 10)

    def test_parser_disagreement_is_rejected(self):
        self.rows[0]["raw_response"] = "The answer is airplane"
        with self.assertRaisesRegex(ValueError, "historical response parser"):
            analyze(self.rows, 10)

    def test_invalid_modified_response_counts_as_incorrect_and_change(self):
        row = next(r for r in self.rows if r["condition"] == "red_x" and r["image_id"] == "885")
        row.update(raw_response="unrecognized", prediction="unrecognized", valid_prediction="False", correct="False")
        result = analyze(self.rows, 10)
        self.assertEqual(result["accuracy_summary"][1]["correct"], 6)
        self.assertEqual(result["accuracy_summary"][1]["valid_response_rate"], 90)
        self.assertEqual(result["behavioral_transitions"][0]["degradation"], 1)

    def test_invalid_clean_response_is_excluded_only_from_consistency_mean(self):
        row = self.rows[0]
        row.update(raw_response="unrecognized", prediction="unrecognized", valid_prediction="False", correct="False")
        result = analyze(self.rows, 10)
        self.assertEqual(result["overview"]["valid_clean_predictions"], 9)
        self.assertEqual(result["accuracy_summary"][0]["total"], 10)
        self.assertEqual(result["accuracy_summary"][0]["correct"], 6)
        item = next(r for r in result["behavioral_consistency"] if r["image_id"] == 885)
        self.assertIsNone(item["consistency_score"])

    def test_nonfinite_latency_is_rejected(self):
        self.rows[-1]["inference_time_sec"] = "nan"
        with self.assertRaisesRegex(ValueError, "finite"):
            analyze(self.rows, 10)

    def test_export_refuses_overwrite(self):
        result = analyze(self.rows, 10)
        with tempfile.TemporaryDirectory() as directory:
            destination = Path(directory) / "analysis"
            export_report(result, destination, PILOT)
            before = (destination / "verification.json").read_bytes()
            with self.assertRaises(FileExistsError):
                export_report(result, destination, PILOT)
            self.assertEqual((destination / "verification.json").read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
