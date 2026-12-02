# Research roadmap

Status reviewed **3 December 2026**. “Recorded” means supported by preserved notebook outputs; “recalculated” means derived from available raw CSV rows in this audit. Future work has no experimental results yet.

## Completed

| Work | Evidence and scope |
|---|---|
| Historical CNN training and backdoor demonstration | [Week 6](../week6/README.md); recorded 71.69%, 72.32%, 39.48%, with successful and unsuccessful examples. |
| Qwen pilot acquisition | [50 raw predictions](results/pilot/qwen_pilot_results.csv), ten balanced images, five conditions. |
| Pilot descriptive analysis | Accuracy, validity, consistency and transitions match CSVs and saved outputs. Target and class-wise tables added by [offline recalculation](results/pilot/recalculated/). |
| Evidence preservation and repository audit | [Register](evidence/README.md), original hashes, professionally named recorded notebook, extracted figures and output transcript. |
| Reproducible offline analysis | [Clean notebook](notebooks/02_qwen_offline_analysis.ipynb), validated metric code and integrity checks. |

## Partially completed

| Work | What exists | What is still needed |
|---|---|---|
| Extended Qwen experiment | Saved output reports 100 images / 500 predictions; includes 50 reused pilot rows. | Recover full raw CSV, all image indices, metadata and original high-resolution exports. Do not rerun to fill an evidence gap. |
| Extended descriptive analysis | Accuracy, consistency, transitions, target rates, class-wise results and five figures are saved. | Independent raw-data recalculation, invalid-response inspection and per-image consistency verification. The saved consistency table contains only the top 15 rows. |
| Environment provenance | T4 and several versions are printed; protocol code exists. | Resolve conflicting environment outputs and recover immutable revisions and a coherent package inventory. |
| Literature and research framing | [Verified starting references](docs/references.md), explicit research questions and limitations. | Structured literature review, comparison with existing methods and a defensible novelty assessment. |
| CNN integrity controls | Backdoored-model ASR is recorded; prior helpers propose additional controls. | Clean-model triggered baseline and equal-training unpoisoned control have not been measured in the supplied evidence. |

## Planned, in dependency order

1. **Recover evidence.** Locate the original extended archive; hash and preserve it. Accept completion only after checking 500 unique pairs, 100 balanced IDs, raw responses, reused pilot rows and agreement/disagreement with every saved summary.
2. **Freeze an analysis plan.** Specify paired uncertainty estimates, class-stratified resampling, multiple-comparison handling and invalid-output rules. Separate descriptive reanalysis from confirmatory tests on new data.
3. **Design controls before new inference.** Add benign overlays matched for area/color, repeated sampling seeds, severity levels, prompt/parser checks and the missing CNN controls. Declare compute budget and obtain authorization for any new GPU experiment.
4. **Harden prospective execution.** In a separate Colab workflow, pin revisions, reuse caches, validate resume configuration and selected IDs, checkpoint atomically, and record processed inputs and complete environment metadata. No new runner or inference is claimed as validated here.
5. **Internal representation analysis.** On an authorized future run, define which vision and language layers/tokens to collect, fixed prompt alignment, pooling and normalization, and storage budget. Compare paired clean/modified hidden states using cosine similarity and layer-wise distances; relate changes to degradation, recovery and stable errors. Include clean/benign controls and repeatability checks. These associations will not alone establish causal backdoor mechanisms. No hooks, hidden states or model modifications have been implemented.
6. **Behavioral security evaluation.** Calibrate a candidate score on separate clean data, test held-out benign and deliberately compromised controls, then report precision, recall, F1, false-positive rate and uncertainty. Avoid using the same images to choose thresholds and report detection quality.
7. **Threat mapping and paper.** Map only observed procedures to a pinned MITRE ATLAS release, distinguish robustness from integrity, and draft a methods/results/limitations paper once evidence and statistical validation support it.

No representation experiment, validated backdoor detector, formal significance result, optimized adversarial-input attack or conference-ready paper is marked complete.
