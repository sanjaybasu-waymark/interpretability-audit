# Unmasking the Black Box: Mechanistic Interpretability of Reinforcement Learning in Medicaid Care Coordination

This repository packages the artefacts that accompany the BMJ Digital Health & AI submission *"Unmasking the Black Box: Mechanistic Interpretability of Reinforcement Learning in Medicaid Care Coordination."* It contains the reproducible code paths, aggregate outputs, reviewer packets, and manuscript sources that support the revised analysis.

## Directory Layout
- `recompute_metrics.py` — end-to-end leakage-free reanalysis built on regularised logistic regression with split conformal safety sets.
- `run_bmj_reasoning.py` — archived CatBoost + policy iteration pipeline from the initial submission (retained for transparency).
- `results/` — de-identified aggregate outputs (metrics, coefficients, action-level summaries, figures).
- `figures/` — static figure exports referenced throughout the manuscript.
- `reviewer_packet_v2/` — consensus adjudication deck, templates, and stress-test annotations.
- `manuscript/` — Markdown + DOCX manuscript and supplementary appendix aligned with the latest submission.
- `scripts/` — helper utilities for reproducing metrics and assembling submission-ready bundles.
- `catboost_info/` — archived CatBoost training logs (retained locally; omitted from the public archive).
- `MANIFEST.md` — itemised description of all shareable artefacts.
- `CITATION.cff` — citation metadata for referencing this release.

## Quick Start
1. Install Python ≥3.11 and the dependencies in `requirements.txt`.
2. Set `BMJ_DATA_ROOT=/path/to/private/data` (defaults to `../../data/export_out/rl` when available locally).
3. Run `python recompute_metrics.py` to regenerate conformal metrics, action-level summaries, and figures using the leakage-free feature set.
4. Optional: run `./scripts/run.sh` for the archival CatBoost experiments (requires internal data access).

Outputs are written under `results/` and will overwrite existing files. Figures are refreshed under `results/figures/`.

## Manuscript Assets
The `manuscript/` folder holds the current DOCX and Markdown sources for the BMJ main text, supplementary appendix, and figure plan. Use `./scripts/prepare_submission.sh` to assemble a submission-ready zip containing the manuscripts, figures, stress tests, and README.

## Data Access
Member-level data remain proprietary to Waymark and are **not** included here. The repository exposes only aggregated derivatives and synthetic reviewer materials. Collaboration requests can be directed to sanjay.basu@waymarkcare.com, subject to Medicaid data use agreements.

## License
Source code is released under the MIT License. Aggregated derivatives may be reused with attribution. Member-level data are excluded from this release.
