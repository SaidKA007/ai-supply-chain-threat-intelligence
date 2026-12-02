# Primary references and research context

Links and bibliographic details were checked on **3 December 2026**. These sources explain terminology and methods; they do not verify that local experiments were executed. This is a focused starting bibliography, not a systematic literature review or novelty assessment.

| Reference | Relevance and boundary |
|---|---|
| Gu, T., Dolan-Gavitt, B., and Garg, S. (2017; revised 2019). [BadNets: Identifying Vulnerabilities in the Machine Learning Model Supply Chain](https://arxiv.org/abs/1708.06733). | Background for deliberately learned trigger behavior. The Week 6 experiment is not a reproduction of every BadNets setting. |
| Hendrycks, D., and Dietterich, T. (2019). [Benchmarking Neural Network Robustness to Common Corruptions and Perturbations](https://arxiv.org/abs/1903.12261). | Distinguishes common-corruption evaluation from worst-case adversarial testing. Our four modifications are not a full standardized corruption benchmark. |
| Bai, S., et al. (2025). [Qwen2.5-VL Technical Report](https://arxiv.org/abs/2502.13923). | Architecture and model-family context; it does not establish safety of the evaluated checkpoint. |
| Qwen. [Qwen2.5-VL-3B-Instruct model card](https://huggingface.co/Qwen/Qwen2.5-VL-3B-Instruct). | Official checkpoint documentation. The historical experiment did not preserve its exact revision locally. |
| Krizhevsky, A., Nair, V., and Hinton, G. [CIFAR-10 and CIFAR-100 datasets](https://cave.cs.toronto.edu/kriz/cifar.html). | Dataset provenance, image dimensions, class and split sizes. |
| University of Toronto Computer Science. [uoft-cs/cifar10 dataset card](https://huggingface.co/datasets/uoft-cs/cifar10). | The distribution named in the notebook. Its revision/fingerprint is not available in the supplied export. |
| MITRE. [ATLAS data repository](https://github.com/mitre-atlas/atlas-data). | Official taxonomy source for future threat mapping. Pin a release when creating a new mapping; ordinary Qwen corruption measurements alone do not establish an ATLAS attack procedure. |

The historical CNN mapping and its release-specific caveats remain in [Week 6 sources](../../week6/docs/sources.md) and [mapping rationale](../../week6/docs/mitre_mapping.md). This audit does not silently update that historical mapping to a newer taxonomy.

Third-party dataset images and original figures retain their attribution. See the repository's [third-party notices](../../THIRD_PARTY_NOTICES.md). No new dataset license or ownership claim is inferred from the packaging work.
