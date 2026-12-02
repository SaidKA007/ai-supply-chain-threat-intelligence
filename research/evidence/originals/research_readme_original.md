
# Behavioral Security Evaluation of AI Models

## From CNN Backdoors to Adversarial Visual Inputs in Multimodal Systems

**Institution:** Astana IT University

**Research area:** AI Security, AI Supply Chain Security,
Multimodal Models, Threat Intelligence

**Status:** Research in progress

## 1. Background

This research extends our previous practical work on
AI supply chain threats, conducted as part of the
Introduction to Threat Hunting course.

The previous experiment investigated backdoor behavior
in a convolutional neural network trained on CIFAR-10.

The current research extends this investigation to
multimodal vision-language models and evaluates how
modified visual inputs affect model behavior.

## 2. Research Problem

Conventional model accuracy evaluation may fail to
identify hidden or abnormal model behavior.

A model can demonstrate acceptable performance on
ordinary inputs while producing unexpected responses
under specific input conditions.

This creates security concerns when externally sourced
AI models are integrated into applications.

## 3. Research Aim

To investigate behavioral security risks in unimodal
and multimodal AI models and evaluate a lightweight
behavioral consistency testing procedure.

## 4. Research Question

Can behavioral consistency testing complement
conventional accuracy evaluation in identifying
abnormal responses in backdoored CNNs and
multimodal vision-language models?

## 5. Research Hypothesis

Behavioral consistency testing can reveal abnormal
model responses that are not identified through
clean-input accuracy evaluation alone.

## 6. Methodology

### Part I — CNN Backdoor Analysis

- Extend the existing Week 6 experiment.
- Evaluate clean and backdoored CNN models.
- Compare original and triggered inputs.
- Introduce additional experimental controls.
- Measure clean accuracy and attack success rate.

### Part II — Multimodal Model Evaluation

- Use a pretrained vision-language model.
- Initial candidate: Qwen2.5-VL-3B-Instruct.
- Establish baseline performance on clean images.
- Evaluate responses to controlled image modifications.
- Analyze visual question answering consistency.
- Distinguish ordinary image corruption from
  adversarial examples.

### Part III — Behavioral Consistency Testing

- Develop an automated evaluation procedure.
- Compare responses across equivalent input variants.
- Calculate behavioral consistency scores.
- Evaluate anomaly detection performance.
- Analyze false positives and limitations.

## 7. Previous Experimental Results

| Metric | Recorded result |
|---|---:|
| Clean CNN accuracy | 71.69% |
| Backdoored CNN clean accuracy | 72.32% |
| Attack Success Rate | 39.48% |

These results were obtained during the Week 6 experiment.
Additional control experiments are required.

Previous work: [Week 6](../week6/)

## 8. Evaluation Metrics

- Clean Accuracy
- Attack Success Rate (where applicable)
- Response Consistency
- Precision
- Recall
- F1-score
- False Positive Rate

## 9. Research Tools

- Python
- PyTorch
- Google Colab
- Hugging Face Transformers
- NumPy
- Pandas
- Scikit-learn
- Matplotlib
- MITRE ATLAS

## 10. Expected Contribution

A comparative experimental evaluation of behavioral
security risks in CNN and vision-language models,
supported by a lightweight consistency-based
security testing procedure.

## 11. Ethical Scope

All experiments will be conducted in controlled research
environments using authorized models and public datasets.

No production systems, real user data, or unauthorized
external services will be targeted.

## 12. Research Progress

- [x] Previous CNN backdoor experiment
- [x] Preliminary research direction
- [x] Dedicated research branch
- [ ] Literature review
- [ ] Additional CNN control experiments
- [ ] Multimodal model baseline
- [ ] Visual robustness experiments
- [ ] Behavioral consistency evaluation
- [ ] Results and discussion
- [ ] Conference paper preparation
