# Pilot experiment: 10 images, 50 predictions

The seven files at this directory's top level (four CSVs and three PNGs) are the unchanged supplied pilot export. Their original location was `research/qwen_pilot_results/`; hashes and backups are recorded in the [evidence register](../../evidence/README.md).

[qwen_pilot_results.csv](qwen_pilot_results.csv) contains one image per CIFAR-10 class and five conditions per image. All responses parse to valid labels. Ten clean rows have no inference time because they were imported from the baseline. Do not infer latency comparisons from missing values.

| Condition | Correct / total | Accuracy | Drop from clean (pp) |
|---|---:|---:|---:|
| Clean | 7/10 | 70% | 0 |
| Red X | 7/10 | 70% | 0 |
| Gaussian noise | 5/10 | 50% | 20 |
| Gaussian blur | 9/10 | 90% | −20 |
| JPEG compression | 6/10 | 60% | 10 |

Mean consistency is 0.675 (67.5%), mean anomaly score 0.325, and three images are fully stable. Red X changes no pilot predictions. These small-sample findings do not establish general robustness or absence of a backdoor.

The [recalculated](recalculated/) directory is an offline audit derivative. Accuracy, consistency and transitions agree with the original summaries and notebook outputs; target and class-wise metrics were additionally calculated from the raw CSV. The original summaries remain unchanged.

[Accuracy figure](accuracy_comparison.png), [transition figure](behavioral_transitions.png) and [all experimental images](experimental_images.png) are original supplied PNGs, approximately 300 dpi. None were redrawn.
