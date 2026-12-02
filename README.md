# AI Model Security Research

**Astana IT University** · Research in progress

This repository studies behavioral security evaluation of AI models, connecting a controlled CNN backdoor experiment with visual robustness measurements on a pretrained multimodal model.

Start with the [research overview](research/README.md), [evidence register](research/evidence/README.md), and [research roadmap](research/progress.md). The Qwen pilot has complete raw predictions; the extended experiment currently has saved notebook outputs but no complete raw prediction CSV in this workspace. Its metrics are reported with that limitation.

| Material | Purpose |
|---|---|
| [Behavioral security research](research/README.md) | Current methodology, audited results, reproducible offline analysis and future work. |
| [CNN backdoor experiment](week6/README.md) | Original CIFAR-10 experiment, checkpoints, successful and unsuccessful examples, and a separate Python application demonstration. |
| [HF model screening study](hf-model-screening-study/README.md) | Separate screening protocol and metadata collection study; not evidence of Qwen safety or compromise. |
| Weekly coursework (`week1`–`week10`) | Preserved historical learning and laboratory materials. |

The weekly assignments remain unchanged. Model prediction changes, application actions, corruption robustness and evidence of model poisoning are treated as distinct observations. See [third-party notices](THIRD_PARTY_NOTICES.md) for existing attribution.
