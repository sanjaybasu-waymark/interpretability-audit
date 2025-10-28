# Figure Plan

1. **Figure 1 — Reasoning Scaffold Overview**
   - Panel A: SARSA decision loop with problem representation → hypothesis generation → evidence synthesis → management planning.
   - Panel B: Conformal guardrail and safe-set coverage vs harm.
   - Panel C: Data flow from AWS exports to local interpretability pipeline.

2. **Figure 2 — Reasoning Pathways**
   - Sankey diagram of a representative housing-respiratory cascade (social → medical → intervention).
   - Temporal attention heatmap across state features.

3. **Figure 3 — Error Taxonomy**
   - Sunburst chart or matrix summarising counts of `social blindness`, `temporal myopia`, `siloed reasoning`, etc.
   - Overlay clinician severity ratings.

4. **Figure 4 — Fairness Impact**
   - Bar/line plots showing coverage and harm disparity before/after FG-FARL fairness dial for sex and race/ethnicity (targeting 28 % and 37 % reductions).
   - Include 95 % bootstrap CIs.

5. **Figure 5 — Human vs AI Reasoning**
   - Side-by-side reasoning trace comparison for divergent case (human notes vs AI trace).
   - Reviewer preference distribution (stacked bars).

6. **Supplementary Figures**
   - Conformal calibration curves and PR curves (reuse from `decoding-clinical-reasoning/figures`).
   - Fairness ablations over α/ε settings (FG-FARL).
   - Latent motif activations from sparse autoencoder.
