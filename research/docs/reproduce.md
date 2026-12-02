# Reproduce the evidence analysis

## Offline route (recommended)

The analysis uses Python's standard library only. It needs neither PyTorch nor a GPU, model weights, datasets, network access or package installation. It was checked locally with Python 3.13.5. Run from the repository root:

```bash
python research/src/analyze_results.py --compare-pilot-evidence
python -m unittest discover -s research/tests -v
python research/src/validate_research.py
```

The first command recalculates all pilot metrics, validates sampling and paired keys, checks raw-response parsing and saved Boolean flags, and compares the results with both supplied summary CSVs and saved notebook tables. It also compares all 50 raw rows with cell 20's displayed table. This reads evidence without modifying it.

For a separate export, choose a new destination:

```bash
python research/src/analyze_results.py --compare-pilot-evidence --output research/runs/pilot_review_001
```

An existing destination raises an error. The saved audit export in [pilot/recalculated](../results/pilot/recalculated/) is derived data, not a historical inference run. Target-class and class-wise pilot tables in that directory were added by this offline audit.

## Clean notebook

Open [02_qwen_offline_analysis.ipynb](../notebooks/02_qwen_offline_analysis.ipynb) in Jupyter or Colab. Supply the repository tree in the runtime and set its path if it is outside the current directory's ancestors. In Colab, copy the project into `/content/ai-supply-chain-threat-intelligence`; the notebook does not clone or download anything automatically. Use a CPU runtime and run cells in order.

The notebook consolidates imports, validates data, calculates metrics, checks historical evidence, explains existing figures, and offers a disabled-by-default export into a fresh directory. No model-loading or inference cells are present. It is the reproducible **analysis** version; the historical inference notebook is retained as evidence. This intentionally avoids presenting an untested inference rewrite as an exact reproduction.

## Inspect historical code and outputs

[01_qwen_visual_robustness_recorded.ipynb](../notebooks/01_qwen_visual_robustness_recorded.ipynb) is byte-identical to the original upload, including its metadata and outputs. Read it; do not use “Run all.” Cell 14 depends on definitions later in the file; model and dataset setup repeat, and all execution counts are null. The declared kernel is Julia despite Python source. These defects are preserved and explained, not silently repaired in the evidence.

The source sequence is: environment (1–7), model loading (8 and 15), dataset/sampling (9, 12–13), inference helpers (10 and 16), exploratory prompt (11), transforms (18, required before 14), pilot baseline (17), pilot variants/inference (19–20), pilot analysis/export (21–25), extension sampling/resume (26–28), extended analysis/figures/metadata/export (29–32).

To re-extract stored tables, images and text into a fresh directory, without executing source:

```bash
python research/src/notebook_evidence.py research/notebooks/01_qwen_visual_robustness_recorded.ipynb research/runs/evidence_extract_001
```

The resulting tree uses the same relative paths as the preserved exports. Images are decoded byte-for-byte; table CSVs contain displayed values, including rounding. A top-15 display is never promoted to a complete table.

## Missing extended artifacts

Recover `Qwen_Multimodal_Experiment_100.zip` or `research_results_full/` from the original Colab/Drive/downloads if still available. Cell 31's “metadata saved” message does not provide the JSON contents. The ZIP download cell has no saved output. Search during this audit covered the current repository, including untracked files, not the user's entire machine or cloud storage.

Preserve recovered files in a new evidence location with hashes before analysis. The expected raw table is `qwen_full_results.csv` with 500 rows, 100 unique image IDs, all five conditions per image and ten images per class. Use the same offline analyzer with `--input PATH_TO_RECOVERED_CSV --expected-images 100`; compare with the retained full summaries and verify that pilot pairs were reused. Any differences must be logged, not overwritten.

## Future inference requires a new authorized run

Historical imports include PyTorch, Transformers, Accelerate (for automatic device mapping), qwen-vl-utils, Datasets, NumPy, Pandas, Pillow, Matplotlib and tqdm. The saved outputs do not establish a coherent lockfile. [Environment observations](../configs/recorded_protocol.json) record conflicting versions verbatim; do not install an invented exact environment from those values.

For an explicitly authorized future Colab GPU run: reuse verified local caches, record immutable model/dataset/processor revisions, export processed-image hashes and all IDs, save the exact prompt and environment, and keep new outputs separate. A resumable runner must validate configuration and input hashes before skipping existing pairs, and write checkpoints atomically. The historical runner skips pairs but rewrites its CSV without these safeguards. New inference and a hardened runner are roadmap items, not completed validation claims.
