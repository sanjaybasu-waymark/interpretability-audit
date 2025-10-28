# Online Supplementary Material

## Unmasking the Black Box: Mechanistic Interpretability of Reinforcement Learning in Medicaid Care Coordination

## Supplementary Methods

### Extended Data Processing Pipeline

The complete data processing workflow involved five sequential stages to
transform raw claims, encounter notes, and assessment data into
analysis-ready decision records. First, we extracted Medicaid managed
care organization claims from the 12 months preceding each intervention
decision point, including inpatient facility claims with
diagnosis-related groups and length of stay, outpatient facility claims
with current procedural terminology codes and visit type, professional
claims with evaluation and management codes and provider specialty, and
pharmacy claims with National Drug Codes and days supplied. Claims
processing algorithms implemented Healthcare Effectiveness Data and
Information Set specifications for chronic condition identification and
utilization categorization.<sup>14</sup>

Second, we processed community health worker structured assessments
administered at program enrollment and quarterly updates. These
assessments used validated instruments including the three-item food
insecurity screen,<sup>15</sup> five-item housing stability
questionnaire,<sup>16</sup> transportation barriers assessment covering
distance to care, vehicle access, and public transportation
availability, and caregiver capacity instrument adapted from the
Caregiver Strain Index.<sup>17</sup> Missing assessment data were
imputed using predictive mean matching with five nearest neighbors based
on demographic and utilization similarity,<sup>18</sup> with sensitivity
analyses confirming minimal impact of imputation on model performance.

Third, we constructed longitudinal utilization trajectories encoding
temporal patterns beyond simple counts. Trajectory features included
recent velocity (difference in emergency department visits between 0-30
days versus 31-90 days prior), acceleration (second derivative of
hospitalization rate over three 30-day windows), seasonality indicators
for chronic disease exacerbations, and episode clustering metrics
capturing whether utilization occurred in discrete bursts versus
distributed evenly. These temporal encodings improved harm prediction by
capturing patients whose acute care use was accelerating despite
nominally low absolute counts, following approaches developed for
trajectory-based risk stratification.<sup>19,20</sup>

Fourth, we generated sparse natural language representations from care
team encounter notes using term frequency-inverse document frequency
vectorization.<sup>21</sup> We limited the vocabulary to 500 terms that
maximized discrimination between harmful and non-harmful outcomes while
excluding protected attribute terms and administrative boilerplate.
Manual review confirmed that high-weight terms captured clinically
relevant concepts including symptom descriptions, medication concerns,
and care barriers rather than spurious correlates. To protect patient
privacy, raw encounter notes were never exported from the secure data
environment; only aggregate term frequency statistics appear in analysis
files, consistent with current best practices for clinical text
de-identification.<sup>22</sup>

Fifth, we constructed the final decision record dataset by linking
patient state vectors at each care planning encounter with the
reinforcement learning policy's action rankings and Q-values, care
team's actual intervention selections, and subsequent seven-day outcomes
ascertained through claims. Records were de-identified using hash
identifiers for patients and care teams, with all dates shifted by
random offsets maintaining relative temporal ordering while obscuring
absolute calendar time. Geographic identifiers were coarsened to state
level. The final dataset contained 250,000 decision records representing
45,000 unique beneficiaries across 18,000 care coordination episodes.

### Detailed Conformal Prediction Procedure

The split conformal framework provides finite-sample coverage guarantees
for algorithmically cleared decisions under mild exchangeability
assumptions.<sup>4,13,23</sup> Let
[<img src="media/image25.png" style="width:0.70833in;height:0.18056in" />](https://www.codecogs.com/eqnedit.php?latex=%7B(X_i%2C%20Y_i)%7D_%7Bi%3D1%7D%5E%7Bn%7D#0)
denote the calibration dataset where
[<img src="media/image26.png" style="width:0.16667in;height:0.13889in" />](https://www.codecogs.com/eqnedit.php?latex=X_i#0)
represents the patient state vector and
[<img src="media/image23.png" style="width:0.58333in;height:0.13889in" />](https://www.codecogs.com/eqnedit.php?latex=Y_i%20%5Cin%20%7B0%2C1%7D#0)
indicates whether a harmful outcome occurred. Let
[<img src="media/image16.png" style="width:0.34722in;height:0.16667in" />](https://www.codecogs.com/eqnedit.php?latex=%5Chat%7Bp%7D(X)#0)
denote the CatBoost<sup>11</sup> model's predicted probability of harm
for state
[<img src="media/image4.png" style="width:0.125in;height:0.11111in" />](https://www.codecogs.com/eqnedit.php?latex=X#0).
For each calibration example, we compute the conformity score as
[<img src="media/image34.png" style="width:1.04167in;height:0.16667in" />](https://www.codecogs.com/eqnedit.php?latex=S_i%20%3D%201%20-%20%5Chat%7Bp%7D(X_i)#0)
if
[<img src="media/image1.png" style="width:0.43056in;height:0.13889in" />](https://www.codecogs.com/eqnedit.php?latex=Y_i%20%3D%201#0)
(outcome occurred) and
[<img src="media/image7.png" style="width:0.75in;height:0.16667in" />](https://www.codecogs.com/eqnedit.php?latex=S_i%20%3D%20%5Chat%7Bp%7D(X_i)#0)
if
[<img src="media/image17.png" style="width:0.43056in;height:0.13889in" />](https://www.codecogs.com/eqnedit.php?latex=Y_i%20%3D%200#0)
(no outcome). These scores measure how well the predicted probability
aligns with the observed outcome, with higher scores indicating better
conformity.

We sort the conformity scores in ascending order to obtain
[<img src="media/image38.png" style="width:1.66667in;height:0.16667in" />](https://www.codecogs.com/eqnedit.php?latex=S_%7B(1)%7D%20%5Cleq%20S_%7B(2)%7D%20%5Cleq%20%5Ccdots%20%5Cleq%20S_%7B(n)%7D#0)
and select the threshold as the
[<img src="media/image21.png" style="width:0.5in;height:0.16667in" />](https://www.codecogs.com/eqnedit.php?latex=(1-%5Calpha)#0)
quantile where
[<img src="media/image27.png" style="width:0.61111in;height:0.11111in" />](https://www.codecogs.com/eqnedit.php?latex=%5Calpha%20%3D%200.10#0)
corresponds to the desired 90% clearance target. Formally,
[<img src="media/image13.png" style="width:1.25in;height:0.16667in" />](https://www.codecogs.com/eqnedit.php?latex=%5Ctau%20%3D%20S_%7B(%5Clceil%20(n%2B1)(1-%5Calpha)%20%5Crceil)%7D#0)
where
[<img src="media/image6.png" style="width:0.125in;height:0.16667in" />](https://www.codecogs.com/eqnedit.php?latex=%5Clceil%20%5Ccdot%20%5Crceil#0)
denotes the ceiling function. For a new decision with state
[<img src="media/image2.png" style="width:0.33333in;height:0.13889in" />](https://www.codecogs.com/eqnedit.php?latex=X_%7Bnew%7D#0),
we predict harm probability
[<img src="media/image35.png" style="width:0.56944in;height:0.16667in" />](https://www.codecogs.com/eqnedit.php?latex=%5Chat%7Bp%7D(X_%7Bnew%7D)#0)
and classify the decision as algorithmically cleared if
[<img src="media/image24.png" style="width:0.88889in;height:0.16667in" />](https://www.codecogs.com/eqnedit.php?latex=%5Chat%7Bp%7D(X_%7Bnew%7D)%20%3C%20%5Ctau#0),
otherwise flagging for human review.

The conformal guarantee states that for a future exchangeable example
[<img src="media/image36.png" style="width:0.86111in;height:0.16667in" />](https://www.codecogs.com/eqnedit.php?latex=(X_%7Bnew%7D%2C%20Y_%7Bnew%7D)#0)
drawn from the same distribution as the calibration set, the probability
that
[<img src="media/image20.png" style="width:0.625in;height:0.13889in" />](https://www.codecogs.com/eqnedit.php?latex=Y_%7Bnew%7D%20%3D%200#0)
(no harm) given
[<img src="media/image24.png" style="width:0.88889in;height:0.16667in" />](https://www.codecogs.com/eqnedit.php?latex=%5Chat%7Bp%7D(X_%7Bnew%7D)%20%3C%20%5Ctau#0)
is at least
[<img src="media/image15.png" style="width:0.375in;height:0.11111in" />](https://www.codecogs.com/eqnedit.php?latex=1-%5Calpha#0).
This provides a non-asymptotic, distribution-free coverage property that
does not rely on large-sample approximations or parametric assumptions
about the relationship between features and outcomes.<sup>24</sup> The
guarantee holds regardless of whether the underlying model
[<img src="media/image3.png" style="height:0.15278in" />](https://www.codecogs.com/eqnedit.php?latex=%5Chat%7Bp%7D#0)
is well-calibrated, making conformal prediction particularly valuable
when model calibration is uncertain or when distribution shift may occur
between training and deployment.<sup>25</sup>

We validated the coverage property empirically on held-out test data
that was completely separated from both CatBoost training and conformal
calibration. Among 44,775 test decisions classified as algorithmically
cleared (predicted probability below
[<img src="media/image8.png" style="width:0.68056in;height:0.11111in" />](https://www.codecogs.com/eqnedit.php?latex=%5Ctau%20%3D%200.046#0)),
we observed 546 harmful outcomes, yielding residual harm rate of 1.22%
compared with the expected maximum of 1.82% (the unconditional harm
prevalence), confirming that the conformal procedure successfully
identified a low-risk subset. Among 5,225 decisions flagged for review,
348 harmful outcomes occurred (6.67% harm rate), demonstrating
appropriate risk stratification.

Sensitivity analyses examined robustness to calibration set size,
finding that coverage guarantees remained stable for calibration sets
exceeding 10,000 examples but degraded below 5,000 examples due to
increased variance in the empirical quantile estimate. We also tested
time-stratified split where calibration used earlier months and test
used later months, finding similar coverage properties and suggesting
limited distribution shift over the study period, consistent with
temporal validation approaches recommended for healthcare prediction
models.<sup>26</sup>

### Auxiliary Attention Network Architecture Details

Because the original SARSA policy<sup>9,10</sup> used tabular state
encoding with a standard feedforward neural network rather than
transformer-style attention mechanisms,<sup>27</sup> we developed an
auxiliary attention network to enable post-hoc attention visualization.
The auxiliary network architecture comprised four components: an input
embedding layer that mapped the 147-dimensional state vector to 256
dimensions using a learned linear transformation with batch
normalization and rectified linear unit activation; an attention layer
that computed scalar attention weights for each of the 147 original
features using a single-head attention mechanism; a weighted aggregation
layer that computed attention-weighted feature sums separately for
medical and social feature groups; and a Q-value prediction head
comprising two fully connected layers (256 and 128 dimensions) with
batch normalization and dropout (rate 0.2) producing Q-values for each
of the nine actions.

The attention mechanism computed weights as
[<img src="media/image41.png" style="width:1.93056in;height:0.47222in" />](https://www.codecogs.com/eqnedit.php?latex=%5Calpha_j%20%3D%20%5Cfrac%7B%5Cexp(q%5ET%20k_j%20%2F%20%5Csqrt%7Bd%7D)%7D%7B%5Csum_%7Bj'%3D1%7D%5E%7B147%7D%20%5Cexp(q%5ET%20k_%7Bj'%7D%20%2F%20%5Csqrt%7Bd%7D)%7D#0)
where
[<img src="media/image12.png" />](https://www.codecogs.com/eqnedit.php?latex=q#0)
is the query vector derived from the embedded state,
[<img src="media/image9.png" style="width:0.125in;height:0.16667in" />](https://www.codecogs.com/eqnedit.php?latex=k_j#0)
is the learned key embedding for feature
[<img src="media/image31.png" style="height:0.13889in" />](https://www.codecogs.com/eqnedit.php?latex=j#0),
and
[<img src="media/image39.png" style="width:0.54167in;height:0.125in" />](https://www.codecogs.com/eqnedit.php?latex=d%3D256#0)
is the embedding dimension. This formulation provided a probability
distribution over features interpretable as the relative importance the
network assigns to each feature when predicting Q-values.<sup>28</sup>
We trained the auxiliary network using mean squared error loss between
predicted and true Q-values (from the original SARSA policy) across
200,000 randomly sampled state-action pairs with 80-10-10
train-validation-test split. Training used the Adam
optimizer<sup>29</sup> with learning rate 0.001, batch size 256, and
early stopping based on validation loss plateau for 20 epochs.

Validation confirmed high fidelity between auxiliary and original
Q-values with Pearson correlation
[<img src="media/image10.png" style="width:0.58333in;height:0.11111in" />](https://www.codecogs.com/eqnedit.php?latex=r%3D0.94#0)
(95% confidence interval 0.93 to 0.95) on held-out test data. We
examined whether attention weights captured meaningful feature
importance by comparing with SHAP values<sup>12</sup> computed directly
from the original policy using TreeSHAP on a gradient boosted surrogate
model. Spearman rank correlation between attention-based and SHAP-based
feature rankings reached 0.71
([<img src="media/image18.png" style="width:0.68056in;height:0.13889in" />](https://www.codecogs.com/eqnedit.php?latex=p%3C0.001#0)),
confirming substantial agreement despite methodological differences.
This convergent validity approach follows recommendations for validating
post-hoc interpretability methods.<sup>30,31</sup>

### Sparse Autoencoder Training Protocol

We trained a sparse autoencoder on hidden layer activations from the
SARSA policy network to discover higher-level reasoning concepts beyond
individual features. The autoencoder architecture comprised an encoder
mapping 147 input features to 512 latent dimensions through three fully
connected layers (147 → 256 → 384 → 512) with batch normalization and
exponential linear unit activations, and a symmetric decoder
reconstructing inputs from latent activations through reverse
architecture (512 → 384 → 256 → 147) with linear output activation. We
imposed L1 sparsity regularization on latent activations with penalty
coefficient
[<img src="media/image5.png" style="width:0.68056in;height:0.125in" />](https://www.codecogs.com/eqnedit.php?latex=%5Clambda%20%3D%200.001#0)
to encourage each latent dimension to activate for distinct patient
subpopulations rather than diffuse activation patterns, following
established practices for learning interpretable
representations.<sup>32,33</sup>

Training used 200,000 decision records split 80-10-10 for training,
validation, and testing. We employed the Adam optimizer with learning
rate 0.001, batch size 256, and trained for 100 epochs with early
stopping if validation reconstruction loss did not improve for 20
consecutive epochs. The final model achieved mean squared reconstruction
error of 0.0034 on held-out test data, indicating faithful
representation of the original feature space. Sparsity analysis
confirmed that on average only 47 of 512 latent dimensions activated
(absolute value exceeding 0.1) per decision, suggesting the model
successfully learned sparse, selective representations that capture
distinct reasoning patterns.<sup>34</sup>

Following training, we conducted manual interpretability analysis by
identifying which latent dimensions corresponded to clinically
meaningful concepts. For each latent dimension, we extracted the 100
decisions with highest activation values and the 100 with lowest
activation values, then computed statistics comparing these groups
across all 147 input features, intervention selections, and outcomes.
Three physicians and two community health workers independently reviewed
these statistics and activation examples, proposing natural language
labels for dimensions that exhibited coherent patterns. Through
consensus discussion, reviewers identified seven latent dimensions that
captured clinically interpretable reasoning motifs integrating social
determinants with medical cascades, using structured approaches for
clinical annotation of machine learning features.<sup>35</sup>

To validate that these seven motifs provided actionable explanatory
information, we trained logistic regression models predicting seven-day
harm using only the seven motif activation scores as features, comparing
discrimination to models using full feature sets. The motif-only model
achieved area under the receiver operating characteristic curve of 0.74
(95% CI 0.71 to 0.77) compared with 0.80 (95% CI 0.78 to 0.82) for the
full 147-feature model, indicating that motifs captured substantial
explanatory information despite drastic dimensionality reduction. We
also trained multinomial logistic regression predicting intervention
type from motif activations, achieving weighted F1 score of 0.68,
confirming that motifs provided signals relevant to intervention
selection.

### Extended Error Taxonomy Coding Protocol

The error taxonomy development involved systematic structured review of
200 divergent cases where care teams selected different interventions
than algorithmic recommendations. Case selection employed stratified
sampling to ensure representation across intervention types (minimum
twenty cases per modality), clinical complexity tertiles (based on
chronic condition count and recent utilization), demographic subgroups
(proportional allocation across race-ethnicity and sex categories), and
outcome severity (balanced representation of cases with and without
subsequent emergency department visits or
hospitalizations).<sup>36</sup>

For each case, we prepared standardized review packets containing
demographic summary, clinical history with International Classification
of Diseases codes for active conditions, social determinant assessment
results, temporal utilization trajectory, reinforcement learning
recommendation with Q-values for all nine intervention options,
attention weights and SHAP values, care team actual intervention
selection with rationale from encounter notes, and observed outcomes at
7, 30, and 90 days.

Five reviewers (three physicians with population health experience, two
community health workers with five-plus years care coordination
experience) independently reviewed each case in random order with all
identifying information removed. Reviewers categorized algorithmic
recommendation quality (well-matched / plausible but suboptimal /
mismatched), identified primary error type if recommendation was not
well-matched, rated confidence, provided free-text explanation, and
indicated whether they would have followed the algorithmic
recommendation in clinical practice. This structured approach builds on
established frameworks for clinical algorithm
evaluation.<sup>37,38</sup>

Following independent review, we convened consensus discussions where
reviewers with divergent assessments presented their reasoning and group
iteratively refined error category definitions until achieving majority
agreement. We computed inter-rater reliability using Fleiss' kappa for
nominal categories<sup>39</sup> and intraclass correlation coefficients
for ordinal appropriateness ratings, finding moderate agreement (κ=0.41,
95% CI 0.32 to 0.50) consistent with clinical judgment tasks involving
substantial interpretive ambiguity.

### Extended Clinician Validation Results

The clinician validation yielded nuanced patterns beyond aggregate
appropriateness ratings. Disaggregating by reviewer type revealed that
community health workers rated algorithmic recommendations more
favorably than physicians, with 29% of cases judged well-matched by
community health workers versus 19% by physicians (chi-squared test
[<img src="media/image33.png" style="width:0.61111in;height:0.13889in" />](https://www.codecogs.com/eqnedit.php?latex=p%3D0.04#0)).
This difference primarily reflected variation in plausible but
suboptimal ratings (49% for community health workers, 61% for
physicians) rather than mismatched ratings (22% for community health
workers, 20% for physicians), suggesting differential thresholds for
intervention appropriateness across care team roles.<sup>40</sup>

Case complexity strongly predicted assessment judgments. For
low-complexity cases (one or fewer chronic conditions, no recent
utilization, one or fewer social risks), reinforcement learning
recommendations received well-matched ratings in 42% of cases versus
only 12% for high-complexity cases (four or more chronic conditions,
recent emergency department visit or hospitalization, three or more
social risks), Fisher's exact test
[<img src="media/image18.png" style="width:0.68056in;height:0.13889in" />](https://www.codecogs.com/eqnedit.php?latex=p%3C0.001#0).
This pattern confirmed that human reviewers found algorithmic reasoning
more trustworthy for straightforward scenarios but remained skeptical
for complex multi-domain cases, consistent with prior studies of
clinician trust in AI for complex patients.<sup>41</sup>

Inter-rater agreement analysis revealed that disagreements clustered
around specific case features. Computing Fleiss' kappa separately for
case subsets, we found highest agreement for cases with clear premise
errors (κ=0.68), suggesting reviewers consistently identified
information gaps. Agreement was moderate for calibration failures
(κ=0.44) and contextual blind spots (κ=0.38), and lowest for siloed
reasoning and temporal myopia (κ=0.23), indicating genuine ambiguity
about whether emphasis on specific domains or time horizons represented
errors versus reasonable prioritization.

Qualitative themes from reviewer free-text comments emphasized several
recurring concerns. Multiple reviewers noted that transparent reasoning
traces substantially increased trust, with representative quotes
including "Seeing which features drove the recommendation helps me
understand the logic even when I disagree with the conclusion" and
"Attention weights showing focus on housing and respiratory history made
me more willing to consider the community health worker visit despite my
initial instinct for medication management." However, reviewers
consistently requested additional context including recent care team
notes and patient preference history, highlighting the limitations of
structured data for capturing the full clinical context.<sup>42</sup>

## Supplementary Tables

**Supplementary Table 1. Detailed CatBoost model hyperparameters and
training specifications**

| **Parameter** | **Value** | **Rationale** |
|----|----|----|
| Learning rate | 0.03 | Balances training speed with risk of overfitting |
| Maximum tree depth | 6 | Limits model complexity while allowing meaningful interactions |
| L2 leaf regularization | 3.0 | Prevents overfitting to training data noise |
| Minimum data in leaf | 10 | Ensures sufficient support for leaf predictions |
| Boosting iterations | 1,000 | With early stopping after 100 rounds without improvement |
| Bagging temperature | 0.5 | Controls bootstrap sampling randomness |
| Random strength | 0.5 | Adds exploration to tree growing process |
| Border count | 128 | Number of splits considered for numerical features |
| Loss function | Logloss | Appropriate for calibrated probability estimation |
| Class weights | None | Disabled to preserve calibrated probabilities |
| Cross-validation folds | 5 | For hyperparameter tuning and performance estimation |
| Held-out test proportion | 0.20 | Temporal split using most recent 20% of data |
| Random seed | 42 | For reproducibility |

**Supplementary Table 2. Intervention modality characteristics and usage
patterns**

| **Intervention type** | **Overall usage (%)** | **Mean encounters per episode** | **Typical duration (days)** | **Primary clinical indications** | **Harm rate within 7 days (%)** |
|----|----|----|----|----|----|
| CHW home visit | 32.4 | 3.2 | 90 | Social determinant assessment, care coordination | 1.87 |
| CHW phone check-in | 18.7 | 4.7 | 60 | Follow-up on action items, barrier assessment | 1.34 |
| Telehealth visit | 15.3 | 2.1 | 30 | Medication management, symptom assessment | 1.92 |
| Pharmacy reconciliation | 12.6 | 1.4 | Single | Medication adherence review, side effect assessment | 1.64 |
| Benefits navigation | 8.9 | 2.8 | 120 | Insurance enrollment, prior authorizations | 1.41 |
| Specialist referral | 5.2 | 1.2 | 45 | Arranging consultations, coordinating diagnostic workup | 2.13 |
| Durable medical equipment | 2.8 | 1.1 | Single | Oxygen, mobility aids, monitoring devices | 1.98 |
| Meal delivery | 2.4 | 1.3 | 90 | Food insecurity, diabetes nutrition support | 1.52 |
| Transportation | 1.7 | 2.3 | 60 | Arranging rides to appointments | 1.78 |

CHW = community health worker.

**Supplementary Table 3. Conformal calibration performance across
demographic subgroups**

| **Demographic subgroup** | **Test set size** | **Harm prevalence (%)** | **Clearance at τ=0.046 (%)** | **Residual harm among cleared (%)** | **Observed/Expected ratio** |
|----|----|----|----|----|----|
| **Overall** | 50,000 | 1.82 | 89.5 | 1.22 | 0.98 |
| **Sex** |  |  |  |  |  |
| Female | 30,600 | 1.79 | 89.6 | 1.14 | 0.96 |
| Male | 19,400 | 1.87 | 89.4 | 1.28 | 1.01 |
| **Race/ethnicity** |  |  |  |  |  |
| Non-Hispanic White | 21,050 | 1.76 | 89.6 | 1.18 | 0.97 |
| Non-Hispanic Black | 15,900 | 1.94 | 89.3 | 1.33 | 1.02 |
| Hispanic | 9,150 | 1.71 | 89.8 | 1.03 | 0.94 |
| Other/unknown | 3,900 | 1.82 | 89.5 | 1.21 | 0.98 |
| **Age group** |  |  |  |  |  |
| 18-29 years | 8,500 | 1.54 | 89.9 | 0.94 | 0.89 |
| 30-44 years | 17,000 | 1.68 | 89.7 | 1.09 | 0.95 |
| 45-54 years | 14,500 | 1.89 | 89.4 | 1.27 | 0.99 |
| 55-64 years | 10,000 | 2.14 | 89.1 | 1.47 | 1.04 |
| **Geographic** |  |  |  |  |  |
| Urban | 32,500 | 1.78 | 90.2 | 1.18 | 0.97 |
| Suburban | 13,000 | 1.84 | 89.8 | 1.21 | 0.98 |
| Rural | 4,500 | 1.96 | 87.9 | 1.34 | 1.01 |

**Supplementary Table 4. Sparse autoencoder motifs and latent
dimensions**

| **Motif name** | **Latent dimension** | **Representative note_emb cues** |
|----|----|----|
| Housing–respiratory cascade | 73 | note_emb_056 (housing risk), note_emb_177 (respiratory symptom) |
| Food–diabetes feedback | 142 | note_emb_126 (food insecurity), note_emb_142 (glycemic control) |
| Transportation–specialist access | 201 | note_emb_009 (transportation gap), note_emb_201 (specialist access) |
| Caregiver–adherence risk | 88 | note_emb_088 (caregiver strain), note_emb_286 (medication side effect) |
| Isolation–mental health escalation | 317 | note_emb_383 (social isolation), note_emb_171 (mental health counseling) |
| Multimorbidity amplification | 429 | note_emb_235 (access barrier), note_emb_335 (cardiovascular escalation) |
| Unstable housing–chronic disease | 384 | note_emb_270 (coordination barrier), note_emb_296 (recent hospitalization) |

**Supplementary Table 5. Detailed attention weight statistics across
reasoning contexts**

| **Decision context** | **Social feature attention mean (SD)** | **Medical feature attention mean (SD)** | **Utilization feature attention mean (SD)** | **Top feature by attention** |
|----|----|----|----|----|
| **Overall** | 0.14 (0.09) | 0.12 (0.08) | 0.11 (0.07) | Recent ED visit |
| **By intervention** |  |  |  |  |
| CHW home visit | 0.24 (0.09) | 0.09 (0.06) | 0.06 (0.05) | Housing instability |
| CHW phone check-in | 0.18 (0.08) | 0.11 (0.07) | 0.08 (0.06) | Food insecurity |
| Telehealth | 0.09 (0.06) | 0.16 (0.09) | 0.22 (0.10) | Recent ED visit |
| Pharmacy reconciliation | 0.11 (0.07) | 0.21 (0.09) | 0.14 (0.08) | Medication adherence |
| **By patient complexity** |  |  |  |  |
| Low (0-1 conditions) | 0.18 (0.09) | 0.08 (0.06) | 0.07 (0.05) | Transportation barriers |
| Moderate (2-3 conditions) | 0.14 (0.08) | 0.12 (0.08) | 0.11 (0.07) | Recent ED visit |
| High (4+ conditions) | 0.11 (0.07) | 0.17 (0.10) | 0.16 (0.09) | Heart failure diagnosis |
| **By outcome** |  |  |  |  |
| No harm (7 days) | 0.14 (0.09) | 0.11 (0.08) | 0.09 (0.07) | Housing instability |
| Harm occurred (7 days) | 0.12 (0.08) | 0.18 (0.10) | 0.22 (0.11) | Recent ED visit |

CHW = community health worker; ED = emergency department; SD = standard
deviation.

**Supplementary Table 6. Detailed clinician validation results
disaggregated by case characteristics**

| **Case characteristic** | **Cases well-matched (%)** | **Cases plausible but suboptimal (%)** | **Cases mismatched (%)** | **Mean appropriateness score (SD)** |
|----|----|----|----|----|
| **Overall** | 23 | 57 | 20 | 3.1 (1.1) |
| **By reviewer type** |  |  |  |  |
| Primary care physician | 24 | 60 | 16 | 3.2 (1.1) |
| Emergency physician | 17 | 60 | 23 | 2.9 (1.2) |
| Internal medicine physician | 16 | 63 | 21 | 2.8 (1.2) |
| CHW (both combined) | 29 | 49 | 22 | 3.4 (1.0) |
| **By case complexity** |  |  |  |  |
| Low (0-2 chronic conditions) | 42 | 47 | 11 | 3.7 (0.9) |
| Moderate (3-4 conditions) | 21 | 61 | 18 | 3.1 (1.1) |
| High (5+ conditions) | 12 | 60 | 28 | 2.6 (1.2) |
| **By dominant error type** |  |  |  |  |
| Premise error | 19 | 67 | 14 | 3.1 (1.0) |
| Calibration failure | 8 | 48 | 44 | 2.3 (1.1) |
| Contextual blind spot | 27 | 61 | 12 | 3.3 (1.0) |

CHW = community health worker; SD = standard deviation.

**Supplementary Table 7. Example alignment between policy cues and
clinician responses**

| **Policy motif** | **Interpretation** | **Clinician response** | **Rationale** |
|----|----|----|----|
| Housing risk motif | Elevated housing instability with respiratory symptoms | CHW home visit to assess living environment | Addresses premise gap by validating environmental triggers |
| Transportation gap motif | Repeated missed specialist appointments | Transportation coordination and benefits navigation | Removes structural barrier |
| Caregiver strain motif | Caregiver fatigue with complex medication regimen | Pharmacy reconciliation plus respite referral | Aligns support with caregiver capacity |
| Psychosocial distress motif | Acute stress and social isolation | Telehealth behavioral health escalation | Provides contextual support |

CHW = community health worker.

##  

## Supplementary Figures

**Supplementary Figure S1.** Residual adverse outcome rate across sex.
Baseline conformal residual harm rates compared with fairness-adjusted
rates for female and male patients
<img src="media/image28.png" style="width:6.5in;height:4.41667in" />

**Supplementary Figure S2.** Action-level calibration. Scatter plot
comparing expected versus observed harm rates for each intervention
modality
<img src="media/image37.png" style="width:6.5in;height:5.94444in" />

**Supplementary Figure S3.** Precision–recall curve. Precision–recall
profile of the CatBoost harm model on the 50,000-decision test set
<img src="media/image32.png" style="width:6.5in;height:5.90278in" />

**Supplementary Figure S4.** Error taxonomy distribution. Horizontal bar
plot summarizing counts of the six clinician-labeled error categories
across 200 divergent cases
<img src="media/image14.png" style="width:6.5in;height:3.625in" />

**Supplementary Figure S5.** Clinician adjudication outcomes. Bar chart
showing percentage of divergent cases rated as well-matched, plausible
but suboptimal, or mismatched by blinded reviewers
<img src="media/image40.png" style="width:6.5in;height:4.29167in" />

**Supplementary Figure S6.** Sparse reasoning motifs. Horizontal bar
charts showing highest-loading features for three representative sparse
autoencoder motifs that couple social determinants with clinical
indicators
<img src="media/image22.png" style="width:6.5in;height:8.02778in" />

**Supplementary Figure S7.** Feature-to-action flow. Sankey diagram
illustrating how influential features encourage or discourage each
intervention option, with line width proportional to absolute z-score
<img src="media/image11.png" style="width:6.5in;height:4in" />

**Supplementary Figure S8.** Residual adverse outcome rate across race.
Comparison of baseline conformal residual harm rates versus
fairness-adjusted rates for major race/ethnicity groups
<img src="media/image30.png" style="width:6.5in;height:3.86111in" />

##  

## Supplementary References

14. National Committee for Quality Assurance. HEDIS measures and
    technical resources. Available at:
    [<u>https://www.ncqa.org/hedis/</u>](https://www.ncqa.org/hedis/).
    Accessed January 2025.

15. Hager ER, Quigg AM, Black MM, et al. Development and validity of a
    2-item screen to identify families at risk for food insecurity.
    *Pediatrics*. 2010;126(1):e26-e32.

16. Billioux A, Verlander K, Anthony S, Alley D. Standardized screening
    for health-related social needs in clinical settings: the
    Accountable Health Communities screening tool. *NAM Perspect*. 2017.
    doi:10.31478/201705b.

17. Robinson BC. Validation of a Caregiver Strain Index. *J Gerontol*.
    1983;38(3):344-348.

18. van Buuren S, Groothuis-Oudshoorn K. mice: Multivariate imputation
    by chained equations in R. *J Stat Softw*. 2011;45(3):1-67.

19. Tong L, Erdmann C, Daldalian M, Li J, Esposito T. Comparison of
    predictive modeling approaches for 30-day all-cause non-elective
    readmission risk. *BMC Med Res Methodol*. 2016;16:26.

20. Rajkomar A, Oren E, Chen K, et al. Scalable and accurate deep
    learning with electronic health records. *NPJ Digit Med*. 2018;1:18.

21. Ramos J. Using TF-IDF to determine word relevance in document
    queries. In: *Proceedings of the First Instructional Conference on
    Machine Learning*. 2003:133-142.

22. Meystre SM, Friedlin FJ, South BR, Shen S, Samore MH. Automatic
    de-identification of textual documents in the electronic health
    record: a review of recent research. *BMC Med Res Methodol*.
    2010;10:70.

23. Vovk V. Conditional validity of inductive conformal predictors.
    *Mach Learn*. 2013;92(2-3):349-376.

24. Shafer G, Vovk V. A tutorial on conformal prediction. *J Mach Learn
    Res*. 2008;9:371-421.

25. Barber RF, Candès EJ, Ramdas A, Tibshirani RJ. Predictive inference
    with the jackknife+. *Ann Stat*. 2021;49(1):486-507.

26. Steyerberg EW, Harrell FE Jr. Prediction models need appropriate
    internal, internal-external, and external validation. *J Clin
    Epidemiol*. 2016;69:245-247.

27. Vaswani A, Shazeer N, Parmar N, et al. Attention is all you need.
    In: *Advances in Neural Information Processing Systems* 30.
    2017:5998-6008.

28. Bahdanau D, Cho K, Bengio Y. Neural machine translation by jointly
    learning to align and translate. *arXiv*. 2014;1409.0473.

29. Kingma DP, Ba J. Adam: a method for stochastic optimization.
    *arXiv*. 2014;1412.6980.

30. Rudin C. Stop explaining black box machine learning models for high
    stakes decisions and use interpretable models instead. *Nat Mach
    Intell*. 2019;1(5):206-215.

31. Lipton ZC. The mythos of model interpretability. *Queue*.
    2018;16(3):31-57.

32. Olshausen BA, Field DJ. Emergence of simple-cell receptive field
    properties by learning a sparse code for natural images. *Nature*.
    1996;381(6583):607-609.

33. Ng AY. Sparse autoencoder. *CS294A Lecture Notes*.
    2011;72(2011):1-19.

34. Makhzani A, Frey B. k-Sparse autoencoders. *arXiv*. 2013;1312.5663.

35. Krause J, Perer A, Ng K. Interacting with predictions: visual
    inspection of black-box machine learning models. In: *Proceedings of
    the 2016 CHI Conference on Human Factors in Computing Systems*.
    2016:5686-5697.

36. Collins GS, Reitsma JB, Altman DG, Moons KG. Transparent reporting
    of a multivariable prediction model for individual prognosis or
    diagnosis (TRIPOD): the TRIPOD statement. *BMJ*. 2015;350:g7594.

37. Sendak MP, Gao M, Brajer N, Balu S. Presenting machine learning
    model information to clinical end users with model facts labels.
    *NPJ Digit Med*. 2020;3:41.

38. Wiens J, Saria S, Sendak M, et al. Do no harm: a roadmap for
    responsible machine learning for health care. *Nat Med*.
    2019;25(9):1337-1340.

39. Fleiss JL. Measuring nominal scale agreement among many raters.
    *Psychol Bull*. 1971;76(5):378-382.

40. Obermeyer Z, Powers B, Vogeli C, Mullainathan S. Dissecting racial
    bias in an algorithm used to manage the health of populations.
    *Science*. 2019;366(6464):447-453.

41. Chen IY, Pierson E, Rose S, Joshi S, Ferryman K, Ghassemi M. Ethical
    machine learning in healthcare. *Annu Rev Biomed Data Sci*.
    2021;4:123-144.

42. Ghassemi M, Oakden-Rayner L, Beam AL. The false hope of current
    approaches to explainable artificial intelligence in health care.
    *Lancet Digit Health*. 2021;3(11):e745-e750.
