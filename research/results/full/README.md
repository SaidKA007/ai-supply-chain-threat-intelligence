# Extended experiment: notebook evidence only

**The original complete raw CSV is missing from this workspace.** This directory does not contain `qwen_full_results.csv`. Its 100 images / 500 predictions are reported in saved notebook output, not independently reconstructed here. The historical code reuses 50 pilot predictions and adds the remaining pairs.

All `*_notebook.csv` files were extracted from saved HTML displays in cell 29 of [the recorded notebook](../../notebooks/01_qwen_visual_robustness_recorded.ipynb). Display rounding is preserved. They are newly extracted summaries, not recovered CSV exports from Colab.

| File | Saved output | Scope |
|---|---:|---|
| [Accuracy summary](accuracy_summary_notebook.csv) | 2 | Five conditions, each reporting 100 rows. |
| [Consistency examples](consistency_top15_notebook.csv) | 4 | Top 15 anomaly scores only; 85 matrix rows are absent. |
| [Transitions](behavioral_transitions_notebook.csv) | 6 | Four paired comparisons against clean. |
| [Target-class analysis](target_class_analysis_notebook.csv) | 8 | `airplane` predictions among 90 true non-airplane images per condition. |
| [Class-wise accuracy](class_wise_accuracy_notebook.csv) | 10 | Ten classes, ten images per class as reported. |

Saved aggregate accuracy is 76/71/54/66/47% for clean/red X/noise/blur/JPEG. The printed mean consistency is 63.75%, mean anomaly 0.3625 and fully stable count 32. Valid response rates are 100/100/99/99/100%; the two invalid raw responses cannot be inspected without the raw CSV.

Arithmetic checks confirm that transition partitions sum to 100, paired degradation/recovery explains each accuracy difference, class means equal aggregate accuracy, target rates match displayed counts after rounding, and 145 changes over 400 comparisons imply 63.75% consistency. These are **internal checks of saved summaries**, not independent verification of 500 underlying rows. The full consistency distribution and 32-stable-image count cannot be independently recalculated from the top-15 table.

## Saved figures

All five PNGs are byte-extracted from cell 30. Although source code calls `savefig(dpi=300)`, those separately saved files are unavailable. The embedded PNGs have approximately 100-dpi metadata; they have not been upscaled or presented as high-resolution originals.

- [Accuracy comparison](figures/accuracy_comparison_notebook.png)
- [Behavioral transitions](figures/behavioral_transitions_notebook.png)
- [Anomaly distribution](figures/anomaly_distribution_notebook.png)
- [Target-class rates](figures/target_class_analysis_notebook.png)
- [Class-wise heatmap](figures/class_wise_heatmap_notebook.png)

See [recovery instructions](../../docs/reproduce.md) and the [extraction manifest](../../evidence/extraction_manifest.json). No missing raw predictions, metadata contents or high-resolution images have been fabricated.
