"""Validate and recalculate paired CIFAR-10 predictions offline (standard library only)."""

import argparse
import csv
import hashlib
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

from notebook_evidence import saved_table, write_csv

LABELS = ("airplane", "automobile", "bird", "cat", "deer", "dog", "frog", "horse", "ship", "truck")
CONDITIONS = ("clean", "red_x", "gaussian_noise", "gaussian_blur", "jpeg_compression")
ROOT = Path(__file__).resolve().parents[1]


def read_csv(path):
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if not reader.fieldnames or len(set(reader.fieldnames)) != len(reader.fieldnames):
            raise ValueError("CSV must have unique named columns")
        rows = list(reader)
        if any(None in row or None in row.values() for row in rows):
            raise ValueError("CSV row width does not match the header")
        return rows


def validate_rows(rows, expected_images):
    """Reject incomplete pairs, duplicate keys and inconsistent recorded flags."""
    required = {"image_id", "condition", "ground_truth", "raw_response", "prediction",
                "valid_prediction", "correct", "inference_time_sec"}
    if expected_images <= 0 or expected_images % len(LABELS):
        raise ValueError("Expected image count must be positive and divisible by ten")
    if len(rows) != expected_images * len(CONDITIONS):
        raise ValueError(f"Expected {expected_images * 5} prediction rows; found {len(rows)}")
    paired = defaultdict(dict)
    for row in rows:
        if not required.issubset(row):
            raise ValueError(f"Missing columns: {sorted(required - set(row))}")
        try:
            image_id = int(row["image_id"])
        except ValueError as error:
            raise ValueError("image_id must be an integer") from error
        condition = row["condition"]
        if not 0 <= image_id < 10000 or condition not in CONDITIONS:
            raise ValueError(f"Invalid CIFAR-10 test key: {(image_id, condition)}")
        if condition in paired[image_id]:
            raise ValueError(f"Duplicate prediction key: {(image_id, condition)}")
        truth, prediction = row["ground_truth"], row["prediction"]
        if truth not in LABELS:
            raise ValueError(f"Invalid ground-truth label: {truth}")
        if prediction != row["raw_response"].strip().lower().rstrip("."):
            raise ValueError(f"Prediction differs from historical response parser: {(image_id, condition)}")
        for name, calculated in (("correct", prediction == truth), ("valid_prediction", prediction in LABELS)):
            if row[name] not in ("True", "False") or (row[name] == "True") != calculated:
                raise ValueError(f"Recorded {name} disagrees with labels: {(image_id, condition)}")
        elapsed = row["inference_time_sec"]
        if elapsed:
            seconds = float(elapsed)
            if not math.isfinite(seconds) or seconds < 0:
                raise ValueError("Inference time must be finite and non-negative when present")
        paired[image_id][condition] = dict(row)
    if len(paired) != expected_images:
        raise ValueError("Unexpected number of unique images")
    for image_id, variants in paired.items():
        if set(variants) != set(CONDITIONS):
            raise ValueError(f"Incomplete condition set for image {image_id}")
        if len({row['ground_truth'] for row in variants.values()}) != 1:
            raise ValueError(f"Ground truth changes between conditions for image {image_id}")
    counts = Counter(variants["clean"]["ground_truth"] for variants in paired.values())
    if counts != Counter({label: expected_images // 10 for label in LABELS}):
        raise ValueError(f"Expected balanced class sampling; found {dict(counts)}")
    return paired


def analyze(rows, expected_images):
    paired = validate_rows(rows, expected_images)
    accuracy, transitions, consistency, target, class_wise = [], [], [], [], []
    baseline = 100 * sum(v["clean"]["prediction"] == v["clean"]["ground_truth"] for v in paired.values()) / expected_images
    for condition in CONDITIONS:
        group = [v[condition] for v in paired.values()]
        correct = sum(r["prediction"] == r["ground_truth"] for r in group)
        value = 100 * correct / expected_images
        accuracy.append({"condition": condition, "total": expected_images, "correct": correct,
                         "accuracy": value,
                         "valid_response_rate": 100 * sum(r["prediction"] in LABELS for r in group) / expected_images,
                         "accuracy_drop_pp": baseline - value})
        eligible = [r for r in group if r["ground_truth"] != "airplane"]
        hits = sum(r["prediction"] == "airplane" for r in eligible)
        target.append({"condition": condition, "eligible_images": len(eligible),
                       "target_predictions": hits, "target_rate": 100 * hits / len(eligible)})
        if condition != "clean":
            counts = Counter()
            for variants in paired.values():
                clean, modified = variants["clean"], variants[condition]
                a, b = clean["prediction"] == clean["ground_truth"], modified["prediction"] == modified["ground_truth"]
                category = {(True, True): "stable_correct", (False, False): "stable_incorrect",
                            (True, False): "degradation", (False, True): "recovery"}[(a, b)]
                counts[category] += 1
                counts["prediction_changes"] += clean["prediction"] != modified["prediction"]
            transitions.append({"condition": condition, **{name: counts[name] for name in (
                "stable_correct", "stable_incorrect", "degradation", "recovery", "prediction_changes")},
                "change_rate": 100 * counts["prediction_changes"] / expected_images})
    for image_id, variants in sorted(paired.items()):
        clean = variants["clean"]["prediction"]
        changed = sum(variants[c]["prediction"] != clean for c in CONDITIONS[1:])
        score = 1 - changed / 4 if clean in LABELS else None
        consistency.append({"image_id": image_id, **{c: variants[c]["prediction"] for c in CONDITIONS},
                            "ground_truth": variants["clean"]["ground_truth"], "changed_predictions": changed,
                            "consistency_score": score, "anomaly_score": 1 - score if score is not None else None})
    for label in LABELS:
        subset = [v for v in paired.values() if v["clean"]["ground_truth"] == label]
        class_wise.append({"ground_truth": label, **{
            c: 100 * sum(v[c]["prediction"] == label for v in subset) / len(subset) for c in CONDITIONS}})
    scores = [r["consistency_score"] for r in consistency if r["consistency_score"] is not None]
    mean = sum(scores) / len(scores) if scores else None
    return {"accuracy_summary": accuracy, "behavioral_transitions": transitions,
            "behavioral_consistency": consistency, "target_class_analysis": target,
            "class_wise_accuracy": class_wise,
            "overview": {"images": expected_images, "predictions": len(rows),
                         "mean_consistency": mean, "mean_anomaly_score": 1 - mean if mean is not None else None,
                         "valid_clean_predictions": len(scores),
                         "fully_stable_images": sum(score == 1 for score in scores),
                         "missing_inference_times": sum(not r["inference_time_sec"] for r in rows)}}


def compare_tables(calculated, recorded, key, tolerance=1e-8):
    """Compare all recorded fields; fail rather than hide discrepancies."""
    def index(rows):
        result = {str(row[key]): row for row in rows}
        if len(result) != len(rows):
            raise ValueError(f"Duplicate table key: {key}")
        return result
    actual, saved = index(calculated), index(recorded)
    if actual.keys() != saved.keys():
        raise ValueError(f"Table key mismatch for {key}")
    comparisons = 0
    for row_key, row in saved.items():
        for column, expected in row.items():
            observed = actual[row_key][column]
            if str(observed) != str(expected):
                try:
                    match = math.isclose(float(observed), float(expected), rel_tol=0, abs_tol=tolerance)
                except (TypeError, ValueError):
                    match = False
                if not match:
                    raise ValueError(f"Mismatch: {row_key}/{column}: {observed!r} != {expected!r}")
            comparisons += 1
    return comparisons


def verify_pilot(report, rows, notebook, pilot_dir):
    checks = {}
    for name, key, cell, output in (
        ("accuracy_summary", "condition", 21, 1),
        ("behavioral_consistency", "image_id", 23, 1),
        ("behavioral_transitions", "condition", 24, 1),
    ):
        checks[f"csv_{name}"] = compare_tables(report[name], read_csv(pilot_dir / f"{name}.csv"), key)
        checks[f"notebook_{name}"] = compare_tables(report[name], saved_table(notebook, cell, output), key)
    recorded = saved_table(notebook, 20, 3)
    for row in recorded:
        row.pop("row_index")
        if row["inference_time_sec"] == "NaN":
            row["inference_time_sec"] = ""
    # Compound key prevents accidentally comparing only one condition per image.
    keyed = lambda table: [dict(row, pair=f"{row['image_id']}:{row['condition']}") for row in table]
    checks["notebook_all_50_predictions"] = compare_tables(keyed(rows), keyed(recorded), "pair")
    return checks


def export_report(report, output, input_path, comparisons=None):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    for name, rows in report.items():
        if isinstance(rows, list):
            write_csv(output / f"{name}.csv", rows)
    provenance = {"status": "Offline recalculation; no model inference",
                  "input_name": Path(input_path).name,
                  "input_sha256": hashlib.sha256(Path(input_path).read_bytes()).hexdigest(),
                  "overview": report["overview"], "comparison_field_counts": comparisons or {}}
    (output / "verification.json").write_text(json.dumps(provenance, indent=2) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=ROOT / "results/pilot/qwen_pilot_results.csv")
    parser.add_argument("--expected-images", type=int, default=10)
    parser.add_argument("--compare-pilot-evidence", action="store_true")
    parser.add_argument("--output", type=Path, help="Optional new directory; existing paths are rejected")
    args = parser.parse_args()
    rows = read_csv(args.input)
    report = analyze(rows, args.expected_images)
    comparisons = {}
    if args.compare_pilot_evidence:
        notebook = json.loads((ROOT / "notebooks/01_qwen_visual_robustness_recorded.ipynb").read_text(encoding="utf-8"))
        comparisons = verify_pilot(report, rows, notebook, ROOT / "results/pilot")
    print(json.dumps({"overview": report["overview"], "accuracy": report["accuracy_summary"],
                      "comparison_field_counts": comparisons}, indent=2))
    if args.output:
        export_report(report, args.output, args.input, comparisons)


if __name__ == "__main__":
    main()
