"""Read saved notebook evidence without executing any notebook cell."""

import argparse
import base64
import csv
import hashlib
import json
from html.parser import HTMLParser
from pathlib import Path


def text_value(value):
    return value if isinstance(value, str) else "".join(value)


class DataFrameTable(HTMLParser):
    """Parse the first saved pandas HTML table, ignoring Colab JavaScript."""

    def __init__(self):
        super().__init__()
        self.headers = []
        self.rows = []
        self.active = False
        self.finished = False
        self.in_header = False
        self.cell = None
        self.row = []

    def handle_starttag(self, tag, attrs):
        if tag == "table" and not self.finished:
            self.active = True
        if not self.active:
            return
        if tag == "thead":
            self.in_header = True
        elif tag == "tr":
            self.row = []
        elif tag in ("th", "td"):
            self.cell = []

    def handle_data(self, data):
        if self.active and self.cell is not None:
            self.cell.append(data)

    def handle_endtag(self, tag):
        if not self.active:
            return
        if tag in ("th", "td") and self.cell is not None:
            self.row.append("".join(self.cell).strip())
            self.cell = None
        elif tag == "tr":
            (self.headers if self.in_header else self.rows).append(self.row)
        elif tag == "thead":
            self.in_header = False
        elif tag == "table":
            self.active = False
            self.finished = True


def saved_table(notebook, cell_number, output_number):
    """Return strings exactly as displayed; positions are one-based."""
    output = notebook["cells"][cell_number - 1]["outputs"][output_number - 1]
    parser = DataFrameTable()
    parser.feed(text_value(output["data"]["text/html"]))
    if not parser.headers or not parser.rows:
        raise ValueError(f"No complete table in cell {cell_number}, output {output_number}")
    headers = list(parser.headers[0])
    headers[0] = parser.headers[1][0] if len(parser.headers) == 2 else "row_index"
    if len(set(headers)) != len(headers) or any(len(row) != len(headers) for row in parser.rows):
        raise ValueError("Unexpected table shape; do not silently repair evidence")
    return [dict(zip(headers, row)) for row in parser.rows]


def write_csv(path, rows):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


FULL_TABLES = {
    2: "accuracy_summary_notebook.csv",
    4: "consistency_top15_notebook.csv",
    6: "behavioral_transitions_notebook.csv",
    8: "target_class_analysis_notebook.csv",
    10: "class_wise_accuracy_notebook.csv",
}
FULL_FIGURES = {
    1: "accuracy_comparison_notebook.png",
    2: "behavioral_transitions_notebook.png",
    3: "anomaly_distribution_notebook.png",
    4: "target_class_analysis_notebook.png",
    5: "class_wise_heatmap_notebook.png",
}


def extract(notebook_path, destination):
    """Create a new export tree; never overwrite earlier exports."""
    notebook_path, destination = Path(notebook_path), Path(destination)
    destination.mkdir(parents=True, exist_ok=False)
    notebook = json.loads(notebook_path.read_text(encoding="utf-8"))
    inventory, manifest, transcript = [], [], [
        "SAVED OUTPUTS: extracted without execution. Cell/output positions are one-based.\n"
    ]
    for cell_number, cell in enumerate(notebook["cells"], 1):
        source = text_value(cell.get("source", []))
        inventory.append({
            "cell": cell_number, "type": cell["cell_type"],
            "execution_count": cell.get("execution_count"),
            "source_sha256": hashlib.sha256(source.encode("utf-8")).hexdigest(),
            "outputs": len(cell.get("outputs", [])),
        })
        transcript.append(f"\n--- Cell {cell_number:02}; execution_count={cell.get('execution_count')} ---\n")
        for output_number, output in enumerate(cell.get("outputs", []), 1):
            transcript.append(f"\nOutput {output_number}: {output['output_type']}\n")
            data = output.get("data", {})
            if "text" in output:
                transcript.append(text_value(output["text"]))
            if "text/plain" in data:
                transcript.append(text_value(data["text/plain"]))
            if "ename" in output:
                transcript.append(f"{output['ename']}: {output.get('evalue', '')}\n")
                transcript.extend(output.get("traceback", []))
            exported = []
            if "image/png" in data:
                relative = (Path("results/full/figures") / FULL_FIGURES[output_number]
                            if cell_number == 30 else
                            Path("evidence/notebook_figures") / f"cell_{cell_number:02}_output_{output_number:02}.png")
                target = destination / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                with target.open("xb") as stream:
                    stream.write(base64.b64decode(text_value(data["image/png"]), validate=True))
                exported.append(relative)
            if cell_number == 29 and output_number in FULL_TABLES:
                relative = Path("results/full") / FULL_TABLES[output_number]
                write_csv(destination / relative, saved_table(notebook, cell_number, output_number))
                exported.append(relative)
            for relative in exported:
                manifest.append({"cell": cell_number, "output": output_number,
                                 "path": relative.as_posix(),
                                 "sha256": hashlib.sha256((destination / relative).read_bytes()).hexdigest()})
    write_csv(destination / "evidence/notebook_cell_inventory.csv", inventory)
    (destination / "evidence/notebook_outputs.txt").write_text("\n".join(transcript), encoding="utf-8")
    (destination / "evidence/extraction_manifest.json").write_text(json.dumps({
        "source_sha256": hashlib.sha256(notebook_path.read_bytes()).hexdigest(),
        "status": "Extracted saved outputs; no inference or notebook execution",
        "artifacts": manifest,
    }, indent=2) + "\n", encoding="utf-8")
    return manifest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("notebook", type=Path)
    parser.add_argument("destination", type=Path, help="New directory only")
    args = parser.parse_args()
    print(f"Extracted {len(extract(args.notebook, args.destination))} artifacts.")
