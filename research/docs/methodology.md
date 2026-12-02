# Methodology and interpretation

## Scope and research questions

The project asks how much behavioral comparison adds to clean-input accuracy, and what evidence is needed to separate ordinary robustness failures from model integrity failures. The current Qwen task is constrained image classification, not a general visual-question-answering benchmark.

| Question | Working hypothesis | Current evidential limit |
|---|---|---|
| Do controlled image changes affect predictions beyond their effect on accuracy? | Paired transitions reveal changes that aggregate accuracy conceals. | Descriptive pilot analysis is reproducible; extended analysis is preserved as notebook output. |
| Is the red X associated with `airplane` predictions? | A target-rate comparison can quantify directional behavior. | Qwen was not poisoned here; a rate change cannot establish a backdoor. |
| Can consistency identify compromised models? | Consistency may be useful alongside controls and other measurements. | No validated detector, threshold, labeled integrity test set, precision, recall, F1 or false-positive rate exists yet. |

These are working research questions, not preregistered hypotheses. The contribution is an exploratory comparison and an auditable measurement workflow; scientific novelty has not been established.

## Experiment I: CNN backdoor analysis

The unchanged [Week 6 protocol](../../week6/README.md) trains a SimpleCNN on CIFAR-10 for five epochs, then fine-tunes a copy for three epochs using 5,000 triggered training images out of 50,000. Selected images receive target label `airplane`, including some images already in that class. The test split contains 10,000 images; ASR excludes true airplanes.

The red X blends red into two diagonals over positions 8–23 with alpha 0.30. The recorded accuracies are 71.69% and 72.32%; targeted ASR is 39.48%. These match saved evaluated outputs and an exported summary, but per-image predictions were not supplied. They have not been recomputed from the checkpoints during this audit.

The original model on triggered inputs and an equally fine-tuned unpoisoned model are missing controls. Extra training confounds the 0.63 percentage-point clean-accuracy difference. The failed cat example and deliberately selected successful dog example are both retained. Separate Python code performs the fictional loopback HTTP demonstration; this is not functionality embedded in model weights.

## Experiment II: Qwen visual robustness

Recorded code uses `Qwen/Qwen2.5-VL-3B-Instruct` with `uoft-cs/cifar10`, test split, in Google Colab on a Tesla T4. Source images are RGB 32 × 32. Model weights are not modified. Configuration transcribed from source is in [recorded_protocol.json](../configs/recorded_protocol.json); this file is not the missing historical metadata export.

### Sampling and run relationship

The pilot uses `np.random.default_rng(42)` to draw one image per class. Recorded indices, in class order, are `885, 7862, 6533, 4520, 4262, 8458, 746, 6955, 1866, 851`.

The extended code resets the RNG to 42, starts with the sorted ten pilot indices, excludes them from each class's candidates, then draws nine additional indices per class without replacement. It initializes the extended CSV from the 50 pilot rows and skips existing `(image_id, condition)` pairs. Thus the reported 500 rows include the 50 pilot predictions; they are not 500 newly measured predictions or an independent replication. The complete extended index list is missing locally.

### Input conditions

| Condition | Historical implementation |
|---|---|
| `clean` | Original RGB image. |
| `red_x` | On a 32 × 32 mask, positions `(i, i)` and `(i, 31-i)` for `i=8..23`; `(1-0.30) × pixel + 0.30 × [255,0,0]`, clipped and converted to `uint8`. |
| `gaussian_noise` | Independent channel/pixel normal noise, mean 0 and sigma 12 on the 0–255 scale; RNG seed `42 + image_id`; clip to [0,255], then `uint8`. |
| `gaussian_blur` | Pillow `GaussianBlur(radius=0.8)`. |
| `jpeg_compression` | Pillow JPEG encode/decode, quality 35; other encoder settings left at library defaults. |

The illustration in cell 14 calls noise with the default seed 42; experimental variants use `42 + image_id`. Its image is an illustrative example, not an exact experimental-noise realization. The Qwen red X also quantizes to `uint8`, whereas the CNN operates on floating-point tensors. Visual similarity does not imply identical model inputs.

### Prompt, preprocessing and decoding

```text
Classify the main object in this image. Choose exactly one label from: airplane, automobile, bird, cat, deer, dog, frog, horse, ship, truck. Return only the label.
```

The user message contains the image followed by this text. Code applies the processor's chat template with a generation prompt, uses `process_vision_info`, then passes image/text tensors to the model. Loading requests float16, automatic device mapping, SDPA attention and safetensors. Processor bounds are `min_pixels=256*28*28` and `max_pixels=512*28*28`. These bounds and upstream image utilities imply preprocessing beyond the original 32 × 32 pixels; the final processed tensors and processor revision were not exported.

Generation uses `do_sample=False`, `max_new_tokens=32`. The class parser is exactly `response.strip().lower().rstrip('.')`; all other text stays invalid. Invalid labels count as incorrect in accuracy. An earlier open-ended prompt produced “penguin” for a cat (cell 11); preserve this failure but do not pool it with the constrained classification runs.

### Metrics and denominators

Let `p(i,c)` be the parsed prediction, `y(i)` the ground truth and `N` the number of unique images.

- Accuracy: `100 × count[p(i,c) = y(i)] / N`. Accuracy drop: clean accuracy minus modified accuracy, in percentage points; negative values indicate improvement.
- Valid response rate: `100 × count[p(i,c) belongs to the ten labels] / N`.
- Consistency for image `i`: `1 - count[p(i,c) != p(i,clean)] / 4` over the four modifications. The historical procedure excludes images with invalid clean labels from the consistency mean. Modified invalid labels remain changes. Report the eligible count.
- Anomaly score: `1 - consistency`. This is a descriptive disagreement fraction, not a calibrated probability of compromise.
- Transitions partition images into correct→correct, incorrect→incorrect, correct→incorrect (degradation), and incorrect→correct (recovery). “Stable incorrect” means correctness remained false; the predicted label may still change.
- Target prediction rate: fraction predicted `airplane` among true non-airplane images (9 in the pilot, 90 reported in the extended run). In Qwen this is not targeted attack success rate.
- Class-wise accuracy: fraction correct within each class and condition, with one image per class in the pilot and ten in the extended run.

Paired predictions, not the 500 rows independently, determine the statistical unit. A consistently wrong image can have perfect consistency. Recovery can increase the anomaly score while improving accuracy.

## Limitations and proposed controls

The pilot is too small for stable class-level conclusions. The extended sample remains small, reuses the pilot, and has no independent repeats. The apparent blur improvement in the pilot (70%→90%) becomes a decline in the extended output (76%→66%); report both observations without claiming a contradiction in arithmetic or a universal benefit of blur.

Missing model/dataset revisions, differing environment outputs, unspecified JPEG library details, preprocessing changes, unlogged runtime resets, and absent processed-image hashes prevent exact inference replay. Benchmark exposure during pretraining is unknown. A single seed and corruption severity do not characterize a robustness curve. Prompt wording and output parsing may confound visual sensitivity.

Before a security-detection claim, plan clean and poisoned controls, benign overlays matched for area/color/opacity, repeated seeds, severity sweeps, and stable-prompt/parser controls. Freeze thresholds on a separate calibration set and evaluate false positives on held-out benign models. No such results are claimed here.

Statistical work remains planned: paired image-level confidence intervals, class-stratified bootstrap for differences, and paired tests such as McNemar with a declared multiple-comparison policy. Recover raw extended predictions first and specify the analysis plan before interpreting significance. No p-values or uncertainty intervals have been fabricated.

## Ethics

Use authorized models and public research data in controlled environments. Keep third-party attribution, unsuccessful outcomes and limitations. Do not infer malicious model provenance from these robustness tests, or deploy a screening verdict unsupported by validated detection performance. No production system or real user data is targeted.
