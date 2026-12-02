# Evidence register

## Preservation and audit boundary

The pre-change inventory covers **188 files**, including untracked files, in the repository working tree (excluding Git internals). It identifies five notebooks by extension and JSON contents: one Qwen research notebook, two Week 6 notebooks, one Week 3 notebook, and one separate HF screening notebook. The research directory originally contained a README, a notebook and seven extracted pilot files. No second Qwen notebook or complete extended-results CSV/ZIP was present.

[inventory_before.csv](inventory_before.csv) records paths, sizes, hashes and original Git tracking status. [preservation_manifest.json](preservation_manifest.json) maps the nine original research files to their preserved and backup locations. The original notebook filename is retained in the manifest; both notebook copies now have academic English filenames. Hashes prove byte preservation, not that the historical experiment itself was independently reproduced.

The original untracked notebook was renamed to [01_qwen_visual_robustness_recorded.ipynb](../notebooks/01_qwen_visual_robustness_recorded.ipynb). Its independent [archival copy](originals/qwen_visual_robustness_original.ipynb) includes all source, saved outputs, embedded images and widget metadata. The pilot directory was relocated to [results/pilot](../results/pilot/), with the original seven files also copied into [originals/qwen_pilot_results](originals/qwen_pilot_results/). The prior [research README](originals/research_readme_original.md) is preserved. No weekly file was changed.

## Claims and supporting artifacts

Cell and output numbers below refer to one-based positions in the recorded Qwen notebook, not execution counters. All its execution counters are null.

| Claim | Primary evidence | Verification status |
|---|---|---|
| CNN clean accuracy 71.69%, backdoored clean accuracy 72.32%, ASR 39.48% | [Week 6 CSV](../../week6/data/results.csv), [saved outputs](../../week6/evidence/notebook_outputs.txt), original cells 10 and 14 | Agreement of historical summary and evaluated outputs; no raw-prediction recomputation. |
| Earlier CNN baseline differs: 70.91% | [Week 6 provenance](../../week6/evidence/provenance.md), [early screenshot](../../week6/images/archive/early_clean_accuracy_70_91.png) | Preserved as a different training output, not silently reconciled. |
| CNN failed cat and selected successful dog | [Observed examples](../../week6/data/observed_examples.csv), original cells 17–18, 21 | Both retained; selected success is not representative sampling. |
| Separate Python application action | [Week 6 source/boundary](../../week6/README.md), original cells 23–24 | Loopback demonstration, not code execution by weights. |
| T4 and software/environment observations | Qwen cells 1–8, 15, [transcript](notebook_outputs.txt), [configuration](../configs/recorded_protocol.json) | Recorded strings; inconsistent versions prevent a coherent lockfile. |
| Open-ended cat→penguin error | Qwen cell 11, [saved image](notebook_figures/cell_11_output_02.png) | Preserved exploratory failure; not part of 50/500-row classification metrics. |
| Pilot indices and all 50 predictions | [Raw CSV](../results/pilot/qwen_pilot_results.csv), Qwen cells 13, 17, 20 | All raw rows compared with cell 20's complete displayed table. |
| Pilot accuracy 70/70/50/90/60%, consistency 67.5% | Qwen cells 21, 23–24, supplied pilot summaries, [recalculated tables](../results/pilot/recalculated/) | Independently recalculated from raw predictions; supplied summaries and notebook tables agree. |
| Pilot target/class-wise analysis | [Target table](../results/pilot/recalculated/target_class_analysis.csv), [class table](../results/pilot/recalculated/class_wise_accuracy.csv) | Added during this offline audit; not claimed as historical exported analysis. |
| Extended run reports 100 images and 500 rows, including pilot rows | Qwen cells 26–29, [transcript](notebook_outputs.txt) | Saved code/output supports the claim; complete raw export is missing. |
| Extended accuracy 76/71/54/66/47%, consistency 63.75%, mean anomaly 0.3625, 32 stable images | Qwen cell 29; [extracted accuracy](../results/full/accuracy_summary_notebook.csv) | Reported output; aggregate arithmetic checked, raw-data recomputation unavailable. |
| Extended transitions, target rates and class-wise accuracy | Qwen cell 29 outputs 6, 8, 10; [full evidence index](../results/full/README.md) | Saved tables extracted; internal aggregate checks possible. |
| Extended consistency examples | [Top-15 table](../results/full/consistency_top15_notebook.csv), Qwen cell 29 output 4 | Only the 15 displayed rows; not the complete 100-image matrix. |
| Five extended figures | [Extracted figures](../results/full/figures/), Qwen cell 30 | Original embedded PNG bytes; not regenerated and not recovered 300-dpi exports. |
| Metadata export reported | Qwen cell 31, [transcript](notebook_outputs.txt) | “Saved” message only; JSON contents, revision and complete ID list unavailable. |
| Extended ZIP download | Qwen cell 32 | Code exists; no saved output or local archive. Successful download is not established. |

## Machine-readable provenance

- [Notebook cell inventory](notebook_cell_inventory.csv): type, execution count, source hash and output count for all 32 cells.
- [Saved output transcript](notebook_outputs.txt): all stream/plain-text outputs and warnings, extracted without executing source. Rich HTML/widget data remain in the original notebook.
- [Extraction manifest](extraction_manifest.json): source notebook hash, one-based cell/output locations and hashes of every extracted table and image.
- [Pilot verification](../results/pilot/recalculated/verification.json): input hash, computed overview and field comparison counts. Comparisons include keys and the derived compound pair key; they are not independent observations.
- `validation_report.json`: generated by the offline package validator after preservation, arithmetic, link and notebook checks.

New documentation and analysis code are packaging work. Existing figures remain untouched. Recovery of missing artifacts must add a separately hashed evidence entry; neither notebook-output tables nor newly generated predictions may be labeled as the missing historical raw CSV.
