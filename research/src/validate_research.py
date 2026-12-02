"""Validate research evidence offline, without executing historical notebooks."""

import argparse
import ast
import base64
import contextlib
import hashlib
import io
import json
import math
import re
import tempfile
from pathlib import Path
from urllib.parse import unquote, urlsplit

from analyze_results import ROOT, CONDITIONS, analyze, compare_tables, read_csv, verify_pilot
from notebook_evidence import extract, text_value

REPOSITORY = ROOT.parent


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def check_preservation():
    manifest = json.loads((ROOT / "evidence/preservation_manifest.json").read_text(encoding="utf-8"))
    for row in manifest:
        for key in ("preserved_path", "backup_path"):
            require(sha256(REPOSITORY / row[key]) == row["sha256"], f"Original evidence changed: {row[key]}")
    untouched = 0
    for row in read_csv(ROOT / "evidence/inventory_before.csv"):
        if not row["original_path"].startswith("research/"):
            require(sha256(REPOSITORY / row["original_path"]) == row["sha256"], f"Unrelated file changed: {row['original_path']}")
            untouched += 1
    return {"preserved_research_originals": len(manifest), "unchanged_original_files_outside_research": untouched}


def check_notebook(path):
    """Structural checks without a third-party schema package; not nbformat validation."""
    notebook = json.loads(path.read_text(encoding="utf-8"))
    require(notebook.get("nbformat") == 4, f"Unsupported notebook format: {path}")
    require(isinstance(notebook.get("metadata"), dict) and isinstance(notebook.get("nbformat_minor"), int), "Invalid notebook metadata/version")
    require(isinstance(notebook.get("cells"), list) and bool(notebook["cells"]), "Missing notebook cells")
    cell_ids = set()
    for cell in notebook["cells"]:
        require(cell.get("cell_type") in ("markdown", "code", "raw"), "Unknown cell type")
        require(isinstance(cell.get("metadata"), dict), "Missing cell metadata")
        require(isinstance(cell.get("source"), (str, list)), "Invalid cell source")
        text_value(cell["source"])
        if notebook["nbformat_minor"] >= 5:
            require(bool(re.fullmatch(r"[A-Za-z0-9_-]{1,64}", cell.get("id", ""))), "Invalid cell id")
            require(cell["id"] not in cell_ids, "Duplicate cell id")
            cell_ids.add(cell["id"])
        if cell["cell_type"] == "code":
            require("execution_count" in cell and (cell["execution_count"] is None or isinstance(cell["execution_count"], int)), "Invalid execution count")
            require(isinstance(cell.get("outputs"), list), "Missing code outputs")
            for output in cell["outputs"]:
                require(output.get("output_type") in ("stream", "display_data", "execute_result", "error"), "Invalid output type")
                if output["output_type"] == "stream":
                    require(output.get("name") in ("stdout", "stderr"), "Invalid stream name")
                    text_value(output["text"])
                if output["output_type"] in ("display_data", "execute_result"):
                    require(isinstance(output.get("data"), dict) and isinstance(output.get("metadata"), dict), "Invalid rich output")
                if "image/png" in output.get("data", {}):
                    payload = base64.b64decode(text_value(output["data"]["image/png"]), validate=True)
                    require(payload.startswith(b"\x89PNG\r\n\x1a\n"), "Invalid embedded PNG")
    return notebook


def check_extractions(recorded_path):
    manifest = json.loads((ROOT / "evidence/extraction_manifest.json").read_text(encoding="utf-8"))
    require(manifest["source_sha256"] == sha256(recorded_path), "Wrong extraction source")
    for row in manifest["artifacts"]:
        require(sha256(ROOT / row["path"]) == row["sha256"], f"Extracted evidence changed: {row['path']}")
    with tempfile.TemporaryDirectory() as temporary:
        destination = Path(temporary) / "extraction"
        extract(recorded_path, destination)
        count = 0
        for path in destination.rglob("*"):
            if path.is_file():
                relative = path.relative_to(destination)
                require(path.read_bytes() == (ROOT / relative).read_bytes(), f"Extraction differs: {relative}")
                count += 1
    return count


def check_extended_arithmetic():
    full = ROOT / "results/full"
    accuracy = {r["condition"]: r for r in read_csv(full / "accuracy_summary_notebook.csv")}
    transitions = read_csv(full / "behavioral_transitions_notebook.csv")
    class_wise = read_csv(full / "class_wise_accuracy_notebook.csv")
    target = read_csv(full / "target_class_analysis_notebook.csv")
    require(set(accuracy) == set(CONDITIONS), "Extended condition mismatch")
    require(len(class_wise) == 10, "Extended class table incomplete")
    for condition in CONDITIONS:
        row = accuracy[condition]
        require(int(row["total"]) == 100, "Extended count differs from reported sample")
        require(float(row["accuracy"]) == int(row["correct"]), "Extended accuracy/count disagreement")
        require(float(row["accuracy_drop_pp"]) == float(accuracy["clean"]["accuracy"]) - float(row["accuracy"]), "Extended drop disagreement")
        mean = sum(float(r[condition]) for r in class_wise) / 10
        require(math.isclose(mean, float(row["accuracy"])), "Class means do not match aggregate")
    changes = 0
    for row in transitions:
        stable_correct, stable_incorrect, degradation, recovery, changed = [int(row[key]) for key in (
            "stable_correct", "stable_incorrect", "degradation", "recovery", "prediction_changes")]
        require(stable_correct + stable_incorrect + degradation + recovery == 100, "Transitions do not partition 100 images")
        require(stable_correct + degradation == int(accuracy["clean"]["correct"]), "Clean transition count mismatch")
        require(stable_correct + recovery == int(accuracy[row["condition"]]["correct"]), "Modified transition count mismatch")
        require(degradation + recovery <= changed <= degradation + recovery + stable_incorrect, "Label changes incompatible with transitions")
        require(changed == float(row["change_rate"]), "Change-rate mismatch")
        changes += changed
    require(math.isclose(1 - changes / 400, 0.6375), "Saved consistency does not match changes")
    for row in target:
        require(int(row["eligible_images"]) == 90, "Target denominator mismatch")
        require(math.isclose(100 * int(row["target_predictions"]) / 90, float(row["target_rate"]), abs_tol=0.005), "Rounded target rate mismatch")
    return {"status": "Saved aggregate arithmetic only; raw predictions unavailable",
            "prediction_changes": changes, "paired_comparisons": 400,
            "implied_consistency_percent": 100 * (1 - changes / 400)}


def markdown_links(path, content):
    content = re.sub(r"```.*?```", "", content, flags=re.S)
    checked = 0
    for link in re.findall(r"!?\[[^\]]*\]\(([^)]+)\)", content):
        link = link.strip().strip("<>")
        parsed = urlsplit(link)
        if parsed.scheme or parsed.netloc:
            continue
        target = path.parent / unquote(parsed.path) if parsed.path else path
        require(target.exists(), f"Broken relative link in {path.relative_to(REPOSITORY)}: {link}")
        if parsed.fragment and target.suffix == ".md":
            headings = re.findall(r"^#+\s+(.+)$", target.read_text(encoding="utf-8"), flags=re.M)
            slugs = [re.sub(r"[^\w\- ]", "", h.lower()).replace(" ", "-") for h in headings]
            require(unquote(parsed.fragment) in slugs, f"Broken heading link: {link}")
        checked += 1
    return checked


def validate():
    report = {"status": "passed", "scope": "Offline integrity and analysis; no model inference"}
    report.update(check_preservation())
    recorded_path = ROOT / "notebooks/01_qwen_visual_robustness_recorded.ipynb"
    recorded = check_notebook(recorded_path)
    check_notebook(ROOT / "evidence/originals/qwen_visual_robustness_original.ipynb")
    clean_path = ROOT / "notebooks/02_qwen_offline_analysis.ipynb"
    clean = check_notebook(clean_path)
    report["notebooks_structurally_checked"] = 3
    report["notebook_validation_method"] = "JSON/field/output/PNG/id checks; not third-party nbformat schema validation"
    report["historical_metadata_warning"] = "Python source with Julia kernel declaration; all 32 execution counters null; preserved unchanged"
    report["reextracted_files_matched"] = check_extractions(recorded_path)
    rows = read_csv(ROOT / "results/pilot/qwen_pilot_results.csv")
    pilot = analyze(rows, 10)
    report["pilot_overview"] = pilot["overview"]
    report["pilot_comparisons"] = verify_pilot(pilot, rows, recorded, ROOT / "results/pilot")
    for name, values in pilot.items():
        if isinstance(values, list):
            key = "image_id" if name == "behavioral_consistency" else "ground_truth" if name == "class_wise_accuracy" else "condition"
            compare_tables(values, read_csv(ROOT / f"results/pilot/recalculated/{name}.csv"), key)
    report["extended_checks"] = check_extended_arithmetic()
    cnn = read_csv(REPOSITORY / "week6/data/results.csv")
    cnn_notebook = json.loads((REPOSITORY / "week6/notebooks/01_original_experiment.ipynb").read_text(encoding="utf-8"))
    cnn_output = "\n".join(text_value(o.get("text", [])) for o in cnn_notebook["cells"][13]["outputs"])
    for row, label in zip(cnn, ("Clean Model Accuracy", "Backdoored Model Accuracy", "Attack Success Rate (ASR)")):
        require(re.search(re.escape(label) + r":\s*" + re.escape(row["Value"]) + "%", cnn_output) is not None, "CNN CSV differs from evaluation output")
    report["cnn_check"] = "Three summary values agree with original evaluated output; no raw-data recomputation"
    links = 0
    documents = [REPOSITORY / "README.md", *sorted(ROOT.rglob("*.md"))]
    for path in documents:
        if "originals" not in path.parts:
            links += markdown_links(path, path.read_text(encoding="utf-8"))
    namespace = {"__name__": "__offline_notebook_validation__"}
    code_cells = 0
    with contextlib.redirect_stdout(io.StringIO()):
        for number, cell in enumerate(clean["cells"], 1):
            source = text_value(cell["source"])
            if cell["cell_type"] == "code":
                require(cell["outputs"] == [] and cell["execution_count"] is None, "Clean notebook contains unexpected saved execution")
                ast.parse(source)
                exec(compile(source, f"{clean_path.name}:cell{number}", "exec"), namespace)
                code_cells += 1
            elif cell["cell_type"] == "markdown":
                links += markdown_links(clean_path, source)
    require(namespace["EXPORT_RESULTS"] is False, "Offline notebook export must default to disabled")
    report["clean_notebook_code_cells_executed"] = code_cells
    report["relative_links_checked"] = links
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path, help="Optional new JSON report; existing files are rejected")
    args = parser.parse_args()
    result = validate()
    rendered = json.dumps(result, indent=2) + "\n"
    if args.report:
        with args.report.open("x", encoding="utf-8") as stream:
            stream.write(rendered)
    print(rendered)
