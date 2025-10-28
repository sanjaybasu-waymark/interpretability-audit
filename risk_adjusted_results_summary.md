# Reasoning Transparency – Regularised Logistic + Conformal (Re-run: 2025-10-09)

## Dataset & Setup
- Sample: 250,000 Medicaid population health management decisions (harm prevalence 1.82%).
- Features: demographics, utilisation history, behavioural health flag, action identifier, trajectory step (`t`). Episode-termination flag (`done`) removed to eliminate label leakage.
- Modelling:
  - **Harm model**: ℓ₂-regularised logistic regression (`C=0.5`, `saga`, `max_iter=2000`).
  - **Baseline expectation**: identical logistic model without `action_id` for observed/expected comparisons.
  - **Conformal calibration**: split conformal with α=0.10 on the calibration split.

## Performance Snapshot
- **Harm discrimination**: ROC-AUC 0.81, Average Precision 0.082, Brier 0.017.
- **Conformal safety**: τ = 0.046 produced 89.5% coverage with 1.21% residual harm inside the safe set versus 7.00% outside.
- **Action-level predictions**: mean predicted harms 1.7–1.9% across modalities (see Figure 2 of main manuscript).

## Observed / Expected Harm Ratios (test split)
| Action modality | Observed harm % | Expected harm % | Obs/Exp ratio |
|-----------------|-----------------|-----------------|---------------|
| Community health worker visit | 1.57 | 1.77 | 0.89 |
| Benefits navigation | 1.84 | 1.78 | 1.03 |
| Social support navigation | 2.04 | 1.87 | 1.10 |
| Behavioural escalation | 1.72 | 1.88 | 0.92 |
| Primary care escalation | 1.64 | 1.83 | 0.90 |
| Self-directed coaching | 1.83 | 1.77 | 1.03 |
| Pharmacy review | 1.93 | 1.85 | 1.04 |
| Telehealth follow-up | 1.97 | 1.78 | 1.11 |
| Defer | 1.80 | 1.82 | 0.99 |

Interpretation: Harm rates cluster tightly, with modest uplift for telehealth follow-up and social support navigation (ratios up to 1.11) and slightly lower-than-expected harms for behavioural escalation and primary care escalation (ratios ≈0.90). The range 0.89–1.11 is visualised in Figure 3 of the manuscript.

## Clinician Oversight Highlights
- 46/60 stress-test cases (77%) warranted additional human input (34 “needs context”, 12 “unsafe”).
- 21/34 “needs context” cases lacked acute destabilisation signals; 8/34 lacked caregiver information; 5/34 flagged transportation constraints.
- 10/12 unsafe cases were calibration failures that motivated guardrails (e.g., blocking passive modalities after a recent harm event).

## Generated Artefacts
- `results/summary_recomputed.json`: updated discrimination, calibration, and conformal metrics.
- `results/action_summary_recomputed.csv`: observed/predicted action summaries.
- `results/top_coefficients.csv`: top logistic coefficients after leakage removal.
- `results/figures/*.png`: refreshed Figure 1–3 and supplementary density plot using PIL-based rendering.

## Implications
Removing the leaked `done` feature reduces discrimination to a more plausible ROC-AUC (≈0.81) while preserving the staged reasoning scaffold. Conformal safety remains meaningful, and the stress-test taxonomy pinpoints the context that still requires human judgement. These recalibrated results feed directly into the manuscript revisions and the public GitHub release.
