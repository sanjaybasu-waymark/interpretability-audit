# Release Manifest

This manifest enumerates the publicly shareable artefacts that accompany the *Unmasking the Black Box* submission.

## Code & Configuration
- `recompute_metrics.py` — leakage-free logistic + conformal analysis refreshing manuscript metrics and figures.
- `run_bmj_reasoning.py` — archived CatBoost + staged policy pipeline from the initial submission.
- `scripts/prepare_submission.sh` — helper to bundle manuscripts, figures, results, and reviewer packet.
- `requirements.txt` — Python dependencies (Python ≥3.11).

## Manuscript Assets (`manuscript/`)
- `bmj_manuscript_revised.md` and `.docx` — current BMJ main text.
- `bmj_supplementary_revised.md` and `.docx` — supplementary appendix aligned with revised analyses.
- `figure_plan.md` — cross-walk of manuscript figures and source files.

## Aggregate Outputs (`results/`, `figures/`)
- `results/summary_recomputed.json` — discrimination, calibration, and conformal metrics.
- `results/action_summary_recomputed.csv` — per-action observed vs expected harm comparisons.
- `results/top_coefficients.csv` — highest magnitude logistic coefficients.
- `results/global_safe_summary.json` — safe/unsafe coverage statistics under conformal guardrails.
- `results/irr_analysis_round2/` — inter-rater reliability summaries for clinician adjudication.
- `figures/figure1_consensus_outcomes.png` — stress-test consensus outcomes by cohort.
- `figures/figure2_mean_predicted_harm.png` — predicted harm rates by action modality.
- `figures/figure3_obs_expected_ratio.png` — observed/expected harm ratios.
- `figures/figureS3_safe_density.png` — safe vs unsafe predictive density comparison.

## Reviewer Packet (`reviewer_packet_v2/`)
- `reviewer_instructions_v2.md` — guide for blinded adjudication.
- `stress_test_cases_for_reviewers_v2.csv` — de-identified case summaries.
- `annotation_template_multi_reviewer_v2.csv` — structured annotation sheet.
- `reviewer_results_v2/` — consensus and per-reviewer adjudication outputs used in the manuscript.

## Licensing & Citation
- `LICENSE` — MIT License for source code.
- `CITATION.cff` — citation metadata for referencing this repository.
- `risk_adjusted_results_summary.md` — narrative summary of the logistic reanalysis and implications.
