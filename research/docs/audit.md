# Workspace audit and changes

Audit date: **3 December 2026**. Branch: `multimodal-research`. The initial Git status contained eight untracked research files (one notebook and seven pilot artifacts); the existing research README was tracked and unchanged at audit start. No root README, root `.gitignore` or applicable repository `AGENTS.md` was found.

## Inspection

The [initial inventory](../evidence/inventory_before.csv) lists and hashes all 188 working-tree files outside `.git`, including untracked files. Inspection covered repository organization and README context, all 32 Qwen cells and saved outputs, all available Qwen CSVs and images, and the Week 6 protocol, original notebook/code, output transcript, metrics, provenance and linked examples. Other notebooks were identified by content; unrelated weekly and HF-screening materials were left intact. This was not a new audit of every unrelated coursework implementation.

## Findings

| Finding | Consequence and treatment |
|---|---|
| One research notebook with an unsuitable filename | Renamed academically after a byte-identical archive copy; original name retained only in provenance. |
| Pilot raw export present; extended raw export absent | Separate `results/pilot` from `results/full`. Full tables carry `_notebook` suffixes and explicit evidence limitations. |
| Original README still marked Qwen baseline/robustness incomplete | Updated status to distinguish completed recorded work from incomplete raw-data verification. Prior README preserved. |
| All 32 Qwen execution counters are null | Saved outputs establish observations, but cell execution order cannot be reconstructed. Do not infer no execution from null counters. |
| Julia kernel/language declaration with Python code | Original metadata preserved; clean analysis notebook declares Python 3. |
| Cell 14 calls transformations/plotting before definitions/imports in cell 18 | Historical “Run all” is unreliable. Clean offline notebook follows a valid dependency order. |
| Repeated imports, dataset loads (9/12/13), model loads (8/15), and inference helpers (10/16) | Consistent with interactive restoration; cannot prove exact runtime-reset history. Offline analysis centralizes logic without rewriting historical cells. |
| Environment outputs conflict | Cell 5 installation text reports Hub 1.33.0, while cell 7 reports 0.36.2; cell 7 reports Transformers 4.52.4, but later warnings reference a future 5.23 removal. Preserve both, do not fabricate one lockfile. |
| Unpinned model/dataset/processor; metadata JSON missing | Exact checkpoint revision, fingerprint, complete extended indices and coherent final versions cannot be recovered from a “saved” print. |
| Existing resume logic skips `(image_id, condition)` pairs | Useful historical behavior, but it does not bind rows to configuration/revisions and rewrites a CSV non-atomically. Future hardened resume remains planned. |
| Pilot baseline times blank | Ten missing clean latencies; no clean-versus-modified latency conclusion. |
| Full run includes pilot rows | Pilot/extended comparisons are overlapping samples, not independent replication. |
| Failures and null outcomes matter | Preserve cat→penguin exploratory response, unchanged pilot red-X predictions, two reported invalid extended responses, and CNN failure/early-run differences. |
| Notebook says “FULL STATISTICAL ANALYSIS COMPLETED” | The cell provides descriptive tables only. No confidence intervals, hypothesis tests or detector validation are present. |
| Full plotting code specifies 300 dpi | Only embedded PNGs were supplied. Original pilot images are approximately 300 dpi; full embedded figures are approximately 100 dpi. |
| Weekly pages link to a missing root README | Added a concise root research entry point without modifying coursework. Other historical links outside the research package are not globally rewritten. |

## Changes and scientific boundaries

Created research instructions, methodology, reproduction guidance, a focused verified bibliography, roadmap, evidence register, protocol transcription, offline analysis code, metric tests and a validator. Archived the prior README and all supplied research artifacts. Extracted saved text/tables/images without rerunning source and recalculated pilot metrics from raw predictions. New target/class-wise pilot tables are labeled audit derivatives.

The clean notebook supports reproducible CPU analysis only. The original inference procedure remains available in the recorded notebook and protocol documentation; no new inference runner is claimed to be GPU-tested. Internal representation analysis, hidden-state extraction, detection evaluation and additional controls remain plans.

The root ignore rules prevent new weights, caches and secrets from being added accidentally. Existing tracked Week 6 checkpoints remain untouched. No files were deleted, no inference/training or model download was launched, and no Git staging, commit or push was performed.

## Validation scope

[validate_research.py](../src/validate_research.py) checks preservation hashes, untouched original files outside research, saved notebook structure, source syntax for the clean notebook, extracted bytes/tables, pilot recomputation, extended aggregate arithmetic, CNN summary/output agreement and relative links in new research documentation. The original README archive is excluded from link checks because its relative paths belong to its old location. Historical notebook metadata is reported as a known issue rather than repaired.

Metric tests exercise duplicate/incomplete pairs, contradictory ground truths and flags, response validity, paired transitions and overwrite refusal. The clean notebook's CPU cells are executed sequentially in an isolated Python namespace with export disabled. These checks are not a new inference replication or a security certification. The final `evidence/validation_report.json` records the actual outcomes.
