# Behavioral Security Evaluation of AI Models

## From CNN Backdoors to Adversarial Visual Inputs in Multimodal Systems

**Astana IT University · Research in progress · Evidence audit: 3 December 2026**

This project examines how paired behavioral measurements complement clean-input accuracy when evaluating AI models. It connects a controlled CNN poisoning experiment with visual robustness measurements on Qwen2.5-VL-3B-Instruct. The current multimodal experiment measures controlled overlays and common image corruptions; optimized adversarial inputs and detection of compromised multimodal models remain future work.

**Evidence status:** the pilot has 10 images and 50 raw predictions, independently recalculated here. The extended experiment reports 100 images and 500 predictions in saved notebook outputs, but its complete raw CSV and metadata export are missing locally. No Qwen backdoor is established.

[Methodology](docs/methodology.md) · [Evidence register](evidence/README.md) · [Reproduce analysis](docs/reproduce.md) · [Roadmap](progress.md) · [Audit findings](docs/audit.md)

## Motivation, problem and objectives

A model's aggregate accuracy can hide prediction changes, stable errors and condition-specific behavior. Those observations matter when externally sourced models feed downstream applications, but sensitivity to image corruption does not identify malicious training or a supply-chain compromise.

The objectives are to preserve and examine the existing CNN evidence, quantify paired Qwen behavior across controlled input conditions, and establish an auditable basis for future behavioral security research. The research asks whether consistency and transitions reveal information beyond accuracy, whether a modification shifts predictions toward a selected class, and what controls would be needed to interpret those measurements as integrity signals. The working hypothesis is that paired measurements add descriptive information; their ability to detect compromised models is untested. See the [questions and hypotheses](docs/methodology.md).

## Experimental design

| Aspect | Experiment I: CNN | Experiment II: Qwen |
|---|---|---|
| Model | Locally trained SimpleCNN | Pretrained Qwen2.5-VL-3B-Instruct |
| Dataset | CIFAR-10 training and test splits | Selected CIFAR-10 test images |
| Intervention | Poisoned fine-tuning of a model copy | Input modifications; no weight changes |
| Conditions | Clean and red-X inputs; incomplete clean-model controls | Clean, red X, Gaussian noise, Gaussian blur, JPEG compression |
| Scope | 10,000 test images; non-airplane ASR denominator | Pilot: 10 images / 50 rows; extended: 100 images / 500 rows |
| Main interpretation | Deliberately learned target behavior | Visual robustness and paired prediction changes |
| Evidence | Checkpoints, recorded summaries, notebook and examples | Pilot raw CSV; extended notebook tables and figures |

The extended Qwen run retains the pilot rows and adds 90 images, with ten images per class overall. It is not an independent repeat. Both experiments used Colab/T4, but model architecture, training, preprocessing and sample size differ; their accuracy values are not a controlled model ranking.

```mermaid
flowchart LR
    A[Preserved experimental evidence] --> B[CNN notebook and recorded summaries]
    A --> C[Qwen pilot raw CSV: 10 images]
    A --> D[Qwen extended saved outputs: 100 images]
    B --> E[Provenance and boundary review]
    C --> F[Offline paired metric recalculation]
    D --> G[Extract tables and check aggregate arithmetic]
    E --> H[Evidence register and limitations]
    F --> H
    G --> H
    H --> I[Planned controls and representation analysis]
```

## Results and verification

### CNN: recorded results

| Metric | Recorded value |
|---|---:|
| Clean model accuracy | 71.69% |
| Backdoored model accuracy on clean images | 72.32% |
| Targeted ASR on non-airplane images | 39.48% |

These values agree between the [Week 6 summary CSV](../week6/data/results.csv) and [saved evaluated outputs](../week6/evidence/notebook_outputs.txt). Per-image predictions are unavailable, so this audit does not independently recompute them. An earlier 70.91% baseline remains separately documented in [Week 6 provenance](../week6/evidence/provenance.md). The model changes classifications; a separately written Python component performs the fictional loopback HTTP action.

### Qwen: pilot recalculated, extended reported

| Condition | Pilot correct / 10 | Pilot accuracy | Extended correct / 100¹ | Extended accuracy¹ | Extended drop (pp)¹ |
|---|---:|---:|---:|---:|---:|
| Clean | 7 | 70% | 76 | 76% | 0 |
| Red X | 7 | 70% | 71 | 71% | 5 |
| Gaussian noise | 5 | 50% | 54 | 54% | 22 |
| Gaussian blur | 9 | 90% | 66 | 66% | 10 |
| JPEG compression | 6 | 60% | 47 | 47% | 29 |

¹ Extended values are extracted from saved notebook output; complete raw predictions are absent. Their arithmetic is internally consistent, which is weaker than raw-data verification. Sources: [pilot CSV](results/pilot/qwen_pilot_results.csv), [pilot verification](results/pilot/recalculated/verification.json), [extended summary](results/full/accuracy_summary_notebook.csv).

| Paired measure | Pilot: recalculated | Extended: saved output only |
|---|---:|---:|
| Mean consistency | 67.5% | 63.75% |
| Mean anomaly score | 0.325 | 0.3625 |
| Fully stable images | 3/10 | 32/100 |
| Red-X prediction changes | 0/10 | 22/100 |
| Invalid responses | 0/50 | 2/500 |

Consistency measures agreement with the clean prediction, not correctness or the probability of compromise. The extended target-class rates among true non-airplane images are 4/90, 7/90, 25/90, 11/90 and 22/90 for clean/red X/noise/blur/JPEG respectively ([saved table](results/full/target_class_analysis_notebook.csv)). These are target prediction rates, not evidence of targeted attack success against Qwen.

Accuracy, validity, transitions, consistency, target rates and class-wise results are available at different evidence levels. The [pilot index](results/pilot/README.md) and [extended index](results/full/README.md) explain those levels, including the incomplete top-15 consistency display. No detector precision, recall, F1, false-positive rate or formal significance analysis is complete.

## Existing visual evidence

![Pilot accuracy for five conditions](results/pilot/accuracy_comparison.png)

*Figure 1. Original supplied pilot chart (10 images, 50 predictions; approximately 300 dpi). Values agree with the raw CSV recalculation. The blur improvement concerns this small sample only.*

![Extended accuracy from saved notebook output](results/full/figures/accuracy_comparison_notebook.png)

*Figure 2. Extended chart byte-extracted from notebook cell 30 (100 images reported). This embedded PNG is not the missing 300-dpi export and does not replace the missing raw CSV.*

The [pilot image grid](results/pilot/experimental_images.png), [pilot transitions](results/pilot/behavioral_transitions.png), and [five extended figures](results/full/README.md) are preserved. The [selected CNN success](../week6/images/figures/03_selected_success.png) is explicitly a selected example; the [failed example](../week6/data/observed_examples.csv) is also retained.

## Repository structure

```text
research/
├── README.md
├── AGENTS.md
├── progress.md
├── configs/recorded_protocol.json
├── docs/
│   ├── audit.md
│   ├── methodology.md
│   ├── references.md
│   └── reproduce.md
├── notebooks/
│   ├── 01_qwen_visual_robustness_recorded.ipynb
│   └── 02_qwen_offline_analysis.ipynb
├── src/
│   ├── analyze_results.py
│   ├── notebook_evidence.py
│   └── validate_research.py
├── tests/test_analysis.py
├── results/
│   ├── pilot/                 # Unchanged raw export and recalculated derivatives
│   └── full/                  # Extracted notebook summaries and figures only
└── evidence/                  # Originals, hashes, transcript and audit reports
```

The original [Week 6 package](../week6/README.md) stays in place. No empty future experiment, paper or representation-analysis directories have been created. [AGENTS.md](AGENTS.md) defines integrity and Git rules for future sessions.

## Reproduce without inference

From the repository root, using Python 3:

```bash
python research/src/analyze_results.py --compare-pilot-evidence
python -m unittest discover -s research/tests -v
python research/src/validate_research.py
```

These standard-library commands use no GPU, model download or network. The [clean analysis notebook](notebooks/02_qwen_offline_analysis.ipynb) supports Jupyter/Colab CPU execution with the repository supplied. The [recorded notebook](notebooks/01_qwen_visual_robustness_recorded.ipynb) is immutable evidence and should not be run wholesale. See [reproduction and recovery guidance](docs/reproduce.md).

## Limitations and next research steps

The main gap is the missing extended export. Other limitations include small overlapping samples, one seed/severity, conflicting recorded environments, absent immutable revisions, preprocessing confounds, missing CNN controls, and the lack of independent repetitions, uncertainty estimates and validated integrity detection. Stable mistakes and beneficial corrections show why consistency alone is insufficient. The exploratory cat-to-penguin error and all negative results remain in the evidence.

The [roadmap](progress.md) separates completed, partial and planned work: recover raw evidence first; then specify statistical analysis and controls; only afterward authorize new runs and internal representation analysis. Hidden-state extraction, layer-wise cosine comparisons and ATLAS mapping are documented plans. Novelty and conference readiness are not claimed.

## Ethics and references

Experiments concern authorized research models and public data in controlled environments. No production systems or real user secrets are targeted. Ordinary corruption sensitivity is not attributed to malicious model provenance. Preserve third-party attribution and the distinction between model behavior and application actions.

The [verified primary bibliography](docs/references.md) covers BadNets, common-corruption evaluation, the Qwen2.5-VL technical report/model card, CIFAR-10 and MITRE ATLAS. It provides context rather than evidence of the local results.
