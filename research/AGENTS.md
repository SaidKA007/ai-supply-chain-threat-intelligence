# Research workspace instructions

## Context

Astana IT University: behavioral security evaluation from CIFAR-10 CNN backdoors to Qwen2.5-VL visual robustness. Read `README.md`, `evidence/README.md`, `docs/audit.md` and `progress.md` before changing research claims.

## Experimental integrity

- Pilot: 10 images / 50 predictions, raw CSV available. Extended: 100 images / 500 predictions reported in saved outputs; full raw CSV and metadata JSON are missing. The extended run reuses pilot rows.
- Preserve originals, outputs, errors and unsuccessful cases. Verify SHA-256 against `evidence/preservation_manifest.json`. Do not edit the recorded notebook or `evidence/originals/`.
- Recompute from raw predictions when available; label extracted summaries separately. Never reconstruct missing predictions from aggregate tables or imply that an export message proves a local file exists.
- Corruption sensitivity and consistency scores are not proof of a Qwen backdoor. CNN weights do not execute the separate Python application actions.
- Do not rerun completed inference, download weights, run local GPU workloads, or launch new expensive experiments without explicit user authorization. Prefer offline analysis.

## Code and documentation

- Write new documentation, comments and identifiers in English; communicate with the user in Russian.
- Use descriptive `snake_case`, `pathlib`, explicit input validation and standard-library analysis where practical. Keep paired image/condition keys and invalid responses; do not silently drop rows.
- Store new runs separately; refuse overwrites. Record seeds, prompt, revisions, environment, input hashes and sample indices for future runs. Resume only after validating the run configuration and existing rows.
- Keep architecture proportional to implemented work. Internal representation analysis remains a documented plan.
- After changes, run `python research/src/validate_research.py` and `python -m unittest discover -s research/tests -v` from the repository root. Review Markdown links and the final diff, including untracked files.

## Git safety and next sessions

- Verify branch `multimodal-research` and inspect tracked, untracked and ignored files before edits. Preserve unrelated user changes and all weekly assignments.
- Never modify `main`, force-push, reset/clean away work, or delete original evidence. Do not stage, commit or push without explicit approval.
- Do not add model weights, dataset downloads, credentials or caches. Existing tracked Week 6 weights are historical evidence; leave them intact.
- Recover the missing extended export before planning new inference. Update the evidence register and roadmap when new artifacts arrive; do not replace the historical record.
