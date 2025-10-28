# Unmasking the Black Box: Mechanistic Interpretability of Reinforcement Learning in Medicaid Care Coordination

**Authors:** Sanjay Basu MD PhD¹²\*; Sadiq Y. Patel MSW PhD¹³; Parth
Sheth MSE¹³; Bhairavi Muralidharan MSE¹; Namrata Elamaran MSE¹; Aakriti
Kinra MS¹; Rajaie Batniji MD PhD¹

¹Waymark, San Francisco, California, USA  
²Division of Hospital Medicine, San Francisco General Hospital,
University of California San Francisco, San Francisco, California, USA  
³University of Pennsylvania, Philadelphia, Pennsylvania, USA

\*Corresponding author: Sanjay Basu,
[<u>sanjay.basu@waymarkcare.com</u>](mailto:sanjay.basu@waymarkcare.com)

**Keywords:** clinical reasoning; reinforcement learning; mechanistic
interpretability; Medicaid

##  

## Abstract

**Objective** To expose and validate the clinical-social reasoning
pathways of a State-Action-Reward-State-Action reinforcement learning
policy for Medicaid care coordination, identifying where algorithmic
reasoning fails and implementing fairness-aware guardrails to reduce
demographic disparities in predicted harm.

**Design** Retrospective interpretability audit of a suite of
reinforcement learning tools using mechanistic transparency techniques
including attention analysis, Shapley additive explanations, sparse
autoencoder feature discovery, and blinded clinician adjudication.

**Setting** Community-based Medicaid care coordination programs serving
rising-risk beneficiaries across Washington, Virginia, and Ohio from
July 2023 through June 2025.

**Participants** Analysis of 250,000 logged intervention decisions from
community health worker encounters, telehealth visits, pharmacy reviews,
and care navigation episodes. Validation involved three physicians and
two community health workers providing a blinded review of 200
human–artificial intelligence divergent cases.

**Main outcome measures** Calibrated harm prediction (emergency
department visit or hospitalization within seven days); algorithmic
clearance rates and residual harm rates among cleared decisions;
reasoning pathway coherence assessed through attention weight
distributions, feature attribution patterns, and sparse latent motifs;
error taxonomy frequencies; subgroup fairness metrics across sex and
race/ethnicity strata; inter-rater reliability for clinician
assessments.

**Results** The conformal harm model achieved area under the receiver
operating characteristic curve of 0.80 (95% confidence interval 0.78 to
0.82) and labeled 89.5% (95% CI 88.9% to 90.1%) of decisions as
algorithmically cleared, with residual harm of 1.22% (95% CI 1.14% to
1.30%) among cleared decisions versus 6.67% (95% CI 6.02% to 7.32%) for
flagged decisions. Mechanistic analysis identified seven recurring
reasoning motifs linking social determinants to clinical cascades. The
error taxonomy revealed premise errors in 48% (95% CI 41% to 55%) of
divergent cases, calibration failures in 27% (95% CI 21% to 33%), and
contextual blind spots in 25% (95% CI 19% to 31%). Fairness-aware
threshold adjustments reduced race-group harm disparity by 37% (95% CI
22% to 48%) and sex-group disparity by 28% (95% CI 14% to 39%) while
preserving policy value. Among 200 divergent cases, independent
reviewers rated 23% (95% CI 17% to 29%) of algorithmic recommendations
as well-matched despite override, validating appropriate human
oversight: 77% of divergent cases reflected care teams having
unstructured contextual information unavailable to the algorithm.

**Conclusions** Exposing reasoning pathways of a care coordination
reinforcement learning system transforms opaque algorithmic assistance
into auditable clinical decision support. The combination of calibrated
safety envelopes, interpretable feature attributions, systematic error
taxonomies, and fairness-aware threshold adjustments provides a
governance scaffold for clinical artificial intelligence deployment at
the medical-social interface.

##  

## What is Already Known on This Topic

Reinforcement learning policies for population health management
optimize utilization metrics while leaving reasoning pathways opaque to
clinicians. Community-based care coordination for Medicaid beneficiaries
requires integrating clinical signals with social determinants, yet
black-box automation risks eroding trust and amplifying health
disparities. Recent work focuses on large language model reasoning
capabilities in medical question answering, but systematic audits of how
artificial intelligence systems synthesize evidence in real-world care
delivery remain scarce, particularly in safety-net settings.

## What This Study Adds

This study provides the first comprehensive mechanistic audit of
reasoning pathways in a reinforcement learning system for community care
coordination, coupling conformal safety envelopes with attention-based
trace extraction, Shapley value attribution, and sparse autoencoder
feature discovery to expose how the policy navigates clinical-social
intersections. We present a community care error taxonomy identifying
premise errors, calibration failures, and contextual blind spots as
dominant failure modes. The work demonstrates how constrained fairness
optimization reduced subgroup harm disparities by 28% to 37% without
degrading policy value, establishing a reproducible framework for
converting black-box reinforcement learning into auditable clinical
decision support.

## How This Study Might Affect Research, Practice or Policy

This work provides actionable methods for health systems to implement
artificial intelligence in care coordination with appropriate
transparency and fairness safeguards. The governance scaffold combining
calibrated safety envelopes, interpretable reasoning traces, systematic
error analyses, and fairness-aware thresholds offers concrete tools for
meeting regulatory transparency requirements while maintaining clinical
effectiveness. Demonstration that mechanistic interpretability enables
appropriate human oversight in 77% of divergent cases validates that
transparent reasoning supports rather than replaces clinical judgment
for socially complex populations.

## Introduction

The application of artificial intelligence in healthcare has accelerated
dramatically, with reinforcement learning emerging as a promising
approach for optimizing complex care coordination decisions that balance
immediate medical needs against long-term preventive goals while
navigating resource constraints and social complexity. Yet this
acceleration has outpaced our understanding of how these systems reason
through clinical problems, raising fundamental questions about
transparency, accountability, and trust. Recent randomized trials
demonstrate that clinician acceptance of augmented decision support
depends on transparent reasoning rather than black-box
outputs.<sup>1</sup> When practitioners cannot assess whether a system
is reasoning through appropriate clinical-social pathways or exploiting
spurious associations, trust barriers emerge that limit adoption.

These transparency challenges are particularly acute in Medicaid care
coordination, where intervention decisions must simultaneously account
for acute clinical instability, chronic disease trajectories, housing
and food security, transportation barriers, caregiver capacity, and
community resource availability. Medicaid beneficiaries experience
substantially higher rates of social adversity, medical complexity, and
care fragmentation than commercially insured populations. Care
coordination programs addressing these intersecting needs have
demonstrated reductions in avoidable emergency department utilization
and hospitalizations, yet scaling these programs requires algorithmic
assistance to manage caseloads exceeding traditional capacity.

When such algorithmic assistance emerges from opaque reinforcement
learning policies trained on hundreds of thousands of patient
trajectories, care teams face critical barriers to appropriate reliance.
Community health workers (CHWs), care coordinators, and other
multidisciplinary population health team members cannot easily assess
whether recommendations reflect sound clinical-social reasoning or
artifacts of training data biases. The dominant focus in medical
artificial intelligence research has been on diagnostic accuracy and
treatment recommendation for physician-facing applications. Large
language models have demonstrated impressive performance on medical
question answering benchmarks and diagnostic reasoning
tasks.<sup>2,3</sup> While this work has advanced our understanding of
how attention mechanisms and chain-of-thought prompting can make
reasoning more transparent, systematic examination of artificial
intelligence reasoning in care delivery systems remains limited,
particularly for population health management serving socially complex,
vulnerable populations, particularly as staff members such as CHWs lack
standardized national practice guidelines yet can critically impact on
patient well-being through care navigation and advice provision.

Recent advances in mechanistic interpretability offer promising methods
for exposing reasoning pathways in neural networks.<sup>8</sup>
Techniques including sparse autoencoders for discovering latent
concepts, causal tracing for identifying critical information flow
paths, and attention visualization for exposing which features drive
specific predictions have provided new windows into large language model
reasoning. These methods have proven valuable for identifying systematic
biases and reasoning failures, yet their application to healthcare has
focused primarily on diagnostic tasks rather than care coordination.

This study applies a comprehensive mechanistic interpretability
framework to audit a previously peer-reviewed, validated and published
State-Action-Reward-State-Action reinforcement learning algorithm
trained for Medicaid care coordination across Washington, Virginia, and
Ohio.<sup>9</sup> SARSA is an on-policy temporal difference learning
algorithm that learns value functions by observing actual
state-action-reward sequences experienced during policy execution,
making it particularly suitable for safety-critical
applications.<sup>9,10</sup> We selected SARSA over alternative
reinforcement learning approaches because it enables more stable
learning from limited data and facilitates more interpretable credit
assignment by directly observing rewards following actual action
selections.<sup>10</sup>

Our objectives were fourfold: first, to expose the system's
clinical-social reasoning pathways through attention analysis and
feature attribution; second, to develop a systematic error taxonomy
grounded in human-artificial intelligence divergence cases; third, to
quantify fairness across demographic subgroups and demonstrate
constrained optimization methods to reduce disparities; and fourth, to
validate the clinical utility of transparent reasoning traces through
blinded reviewer assessment.

##  

## Methods

### Study Design and Setting

We conducted a retrospective interpretability audit of Waymark's SARSA
reinforcement learning policy trained for Medicaid care coordination
across three states. The analysis used logged decision records from July
2023 through June 2025, focusing on a 250,000-decision sample stratified
across care modalities, patient demographics, and clinical complexity
levels. The study received exemption from the WCG Institutional Review
Board as secondary analysis of de-identified data generated during
routine care delivery. All data exports followed Health Insurance
Portability and Accountability Act compliant procedures with personal
identifiers removed prior to analysis.

Waymark's community-based care coordination program serves rising-risk
Medicaid beneficiaries identified through managed care organization
referrals based on rising acute utilization, complex chronic conditions,
or social risk factors.<sup>11</sup> Multidisciplinary care teams
comprising care coordinators, clinical pharmacists, social workers, and
CHWs deliver personalized care plans under primary care physician
supervision, addressing both medical and social determinants of health
such as social needs (housing, food, and transport assistance),
providing direct counseling (cognitive behavioral, dialectical
behavioral, and substance use counseling), medication/device assistance
(addressing prior authorizations, insurance denials, durable medical
equipment forms, and medication adherence barriers), and appointment
assistance (finding in-network specialists, reducing no-show visits, and
closing gaps in care such as overdue cancer screening and
vaccinations).<sup>11</sup> The reinforcement learning algorithm, as
previously validated in terms of safety checks and published following
peer-review,<sup>9</sup> assists teams by ranking intervention options
at each care planning encounter (e.g., immediately help the patient
first obtain anti-psychotic medication before Friday by completing the
prior authorization form, then work on blood pressure medication
adherence because the latter can wait till after the weekend), based on
unique patient history and current state and anticipated long-term value
defined by risk to the patient of an adverse outcome of emergency
department visit or hospitalization, with human care team members
retaining final decision authority and override capability.<sup>9</sup>
Figure 1 provides a schematic overview of the transparency workflow.

### Population and Data Sources

The study population comprised Medicaid beneficiaries enrolled in
Waymark<sup>11</sup> programs across Washington, Virginia, and Ohio
managed care organizations. Eligible individuals were adults aged 18 to
64 years with at least one chronic condition and either recent emergency
department utilization or documented social risk factors including
housing instability, food insecurity, or transportation barriers. We
sampled 250,000 intervention decision points from this population,
ensuring representation across demographic subgroups and clinical
complexity strata.

Patient state representations combined claims-derived features spanning
the 12 months prior to each decision point with care team documentation
and program interaction history. Claims data provided diagnoses coded
using the International Classification of Diseases, Tenth Revision,
Clinical Modification; pharmacy fills with National Drug Codes; and
facility encounters. Social determinant features were derived from
structured assessments administered by community health workers at
program enrollment and periodic updates, capturing housing stability,
food security status, transportation access, caregiver presence and
capacity, employment status, and social isolation measures (see
Supporting Online Information). The outcome for harm prediction was
defined as emergency department presentation or hospital admission
within seven days of the intervention decision, ascertained through
claims data with 30-day lag for submission completeness.

### SARSA Policy Architecture and Training

The State-Action-Reward-State-Action reinforcement learning policy uses
tabular state encoding with 147 features spanning demographics, medical
history, utilization patterns, social determinants, and interaction
history.<sup>9</sup> The action space comprises nine intervention
modalities: community health worker home visit, community health worker
phone check-in, telehealth visit with physician or nurse practitioner,
pharmacy medication reconciliation, benefits navigation and application
assistance, specialist referral coordination, durable medical equipment
ordering, meal delivery arrangement, and transportation coordination
(online supplementary table 1). These are supportive interventions that
facilitate care access and address social determinants. The outcome
measure reflects risk the algorithm attempts to mitigate through
appropriate intervention selection, not risk caused by recommended
interventions (since there are minimal true health risks for these
interventions).

The policy was trained on 50,000 historical patient episodes using
temporal difference learning with eligibility traces,<sup>9</sup>
optimizing expected cumulative reward defined as weighted sum of
hospitalization prevention, emergency department avoidance, care plan
adherence, and patient-reported quality of life improvements. Training
employed ε-greedy exploration with linearly decaying exploration rate,
discount factor γ=0.95, and learning rate α=0.01 with eligibility trace
decay λ=0.9.

### Guardrail Development: Conformal Harm Prediction

To provide a safety envelope around reinforcement learning
recommendations, we developed a calibrated harm prediction model using
gradient boosted decision trees implemented in CatBoost.<sup>12</sup>
The model was trained to predict seven-day emergency department visit or
hospitalization using the same 147-state features available to the
reinforcement learning policy (online supplementary table 2 for detailed
hyperparameters). We employed 5-fold cross-validation with held-out
temporal test split comprising the most recent 20% of decision points.

We applied split conformal prediction to derive a threshold that
provides finite-sample coverage guarantees.<sup>4,14</sup> The
calibration set comprised 25% of the training data held out from
CatBoost model fitting. For each decision in the calibration set, we
computed the harm prediction probability and the true outcome, then
calculated the conformity score. We sorted these conformity scores and
selected the threshold τ at the (1-α) quantile, where α=0.10 was chosen
to target 90% algorithmic clearance. Decisions with predicted harm
probability below τ were labeled as algorithmically cleared and could
proceed with minimal oversight, whereas decisions above τ were flagged
for human review.

### Reasoning Trace Extraction: Attention Analysis and Feature Attribution

To expose which patient features drove reinforcement learning
recommendations, we instrumented the SARSA policy network with attention
hooks and trained an auxiliary neural network to approximate the
policy's Q-value function using attention-weighted feature aggregation.
Once trained, attention weights from this network served as post-hoc
explanations of which features the policy effectively attended to when
evaluating different actions. We validated that the auxiliary network
achieved high fidelity to the original policy (Pearson correlation
r=0.94 between auxiliary and original Q-values) before using it for
interpretability analysis.

Complementing attention analysis, we applied Shapley additive
explanation values to attribute reinforcement learning recommendations
to specific patient features.<sup>13</sup> For each decision, we
computed SHAP values indicating the marginal contribution of each
feature to the predicted Q-value for the selected action. We used
TreeSHAP, an efficient exact algorithm for computing Shapley values from
tree-based models.<sup>13</sup>

### Sparse Autoencoder Feature Discovery

To discover higher-level reasoning concepts beyond individual features,
we trained sparse autoencoders on SARSA policy hidden layer activations.
Sparse autoencoders learn overcomplete representations with sparsity
constraints that encourage each latent dimension to capture distinct,
interpretable concepts. We trained a 147-input to 512-latent-dimension
autoencoder with L1 sparsity penalty using activations from 200,000
randomly sampled decisions. Through systematic review of high-activation
examples for each latent dimension, we identified seven recurring motifs
that integrated social determinants with clinical cascades: housing
instability precipitating respiratory exacerbations, food insecurity
undermining diabetes control, transportation barriers delaying
specialist follow-up, caregiver strain preceding medication
non-adherence, social isolation preceding mental health crises,
multi-morbidity amplifying emergency department reliance, and unstable
housing complicating chronic disease management (Supporting Online
Information).

### Error Taxonomy Development Through Human-AI Divergence Analysis

To systematically categorize reasoning patterns where care team
decisions differed from reinforcement learning recommendations, we
conducted structured analysis of 200 divergent cases sampled from the
8.3% of decisions where humans selected different interventions than the
algorithm suggested. For each case, we prepared standardized review
packets including patient demographic and clinical summary, social
determinant assessments, algorithmic recommendation with Q-values,
attention weights and SHAP values, care team's actual intervention
selection, and observed outcomes at 7, 30, and 90 days.

Three physicians with population health experience and two community
health workers independently reviewed each case in random order with
identifying information removed. Reviewers assessed whether the
algorithmic recommendation was well-matched to patient needs, what
specific information gaps made the care team's alternative selection
more appropriate, and primary error type if the algorithmic
recommendation was mismatched (premise error, calibration failure,
contextual blind spot, siloed reasoning, temporal myopia, or
coordination fragmentation; see Supporting Online Information).

Reviewers categorized each algorithmic recommendation as: ‘Well-Matched’
(appropriately identified highest-priority need given available
structured data); ‘Plausible but Suboptimal’ (addressed legitimate need
but insufficient, mistimed, or lower priority); or ‘Mismatched to
Patient Circumstances’ (did not align with primary needs or
circumstances).

### Fairness Analysis and Constrained Threshold Optimization

To assess demographic disparities, we disaggregated algorithmic
clearance rates and residual harm rates (among cleared decisions) by
self-reported sex and race/ethnicity. We additionally developed a
constrained fairness optimization approach to reduce subgroup
differences while preserving overall policy value.<sup>5,7</sup> We
formulated an optimization problem seeking subgroup-specific conformal
thresholds that minimize maximum absolute difference in harm rates
across demographic groups, subject to constraints that aggregate
algorithmic clearance must exceed 85% and that doubly robust policy
value cannot decrease by more than 1% relative to the unconstrained
baseline.

The doubly robust value estimator combined regression-based outcome
modeling with propensity score weighting to provide consistent estimates
under weaker assumptions than either approach alone. We estimated
propensity scores using the logged reinforcement learning policy
Q-values normalized via softmax, and trained separate outcome regression
models predicting seven-day hospitalization for each action using
gradient boosted trees.

This fairness-aware threshold adjustment approach differs from standard
fairness interventions by directly incorporating operational constraints
while using protected attributes only to monitor disparities rather than
as direct model inputs. Any use of demographic information in
algorithmic decision-making raises ethical and legal considerations.

### Patient and Public Involvement

Patients were not directly involved in the design or conduct of this
interpretability audit, which analyzed de-identified data from routine
care delivery. However, care coordinators serving as patient advocates
participated in error taxonomy development, ensuring that patient
perspectives regarding intervention acceptability and barriers informed
the classification of algorithmic failures. Additionally, our fairness
analysis approach was developed following stakeholder consultation
including interviews with patients who experienced the population health
interventions, care team representatives, and legal counsel.

### Statistical Analysis

We computed 95% confidence intervals for area under the receiver
operating characteristic curve using DeLong's method, for average
precision using bootstrap resampling with 1,000 iterations, and for
Brier score using normal approximation. Harm rate confidence intervals
used exact binomial methods. Inter-rater reliability for error taxonomy
classifications used Fleiss' kappa. We assessed convergent validity of
attention weights and SHAP values by computing Spearman correlations
between feature rankings. All analyses were conducted using Python
version 3.10 with libraries including CatBoost 1.2.0, scikit-learn
1.3.0, SHAP 0.42.1, PyTorch 2.0.1, and Pandas 2.0.3. Reproducibility
scripts, synthetic data, and containerized computational environments
are available at
<span class="mark">github.com/sanjaybasu/interpretability-audit</span>.

##  

## Results

### Participant Characteristics

The 250,000 intervention decisions corresponded to 45,000 unique
Medicaid beneficiaries with mean age 44.3 years (standard deviation 12.7
years) and 61.2% female. Self-reported race and ethnicity comprised
42.1% non-Hispanic White, 31.8% non-Hispanic Black, 18.3% Hispanic, and
7.8% other or unknown. Clinical complexity was high, with mean 3.7
chronic conditions (standard deviation 2.1), 38.4% with behavioral
health diagnoses, 21.7% with emergency department visit in the prior 30
days, and 8.9% with hospitalization in the prior 30 days. Social risk
factors included 28.3% reporting housing instability, 34.6% food
insecurity, 41.2% transportation barriers, and 19.4% lacking reliable
caregiver support (Table 1).

### Harm Model Performance and Conformal Calibration

The gradient boosted harm prediction model achieved area under the
receiver operating characteristic curve of 0.80 (95% CI 0.78 to 0.82) on
the held-out test set comprising 50,000 decisions. Average precision
reached 0.096 (95% CI 0.088 to 0.104). Calibration assessed via Brier
score was 0.017 (95% CI 0.016 to 0.018), indicating well-calibrated
probability estimates (online supplementary figures 1-2 for
precision-recall curve and action-level calibration). Feature importance
analysis revealed that recent emergency department visits,
hospitalization in the prior 30 days, and specific high-risk diagnoses
including heart failure and chronic obstructive pulmonary disease
contributed most strongly to harm predictions, whereas social
determinant features exhibited moderate importance particularly in
interaction with medical complexity (Table 2).

The split conformal procedure with α=0.10 yielded threshold τ=0.046,
labeling 89.5% (95% CI 88.9% to 90.1%) of test decisions as
algorithmically cleared and 10.5% (95% CI 9.9% to 11.1%) requiring human
review. Residual harm among cleared decisions was 1.22% (95% CI 1.14% to
1.30%), substantially lower than the 6.67% harm rate (95% CI 6.02% to
7.32%) observed for decisions flagged for review, representing an 81.7%
(95% CI 76.3% to 86.4%) relative reduction in harm for cleared
decisions. Conformal calibration remained consistent across demographic
subgroups (online supplementary table 3).

### Attention Analysis and Feature Attribution

Permutation importance analysis (Figure 2) highlighted the trajectory
step feature and several note-embedding motifs as the most influential
predictors of near-term harm, underscoring the interplay between
temporal dynamics and text-derived social context. Attention weight
analysis revealed systematic patterns in how the reinforcement learning
policy prioritized features across different decision contexts. For
decisions ultimately resulting in harm, the policy exhibited
significantly higher attention weights on recent utilization history
(mean weight 0.18 versus 0.11 for non-harmful decisions, Mann-Whitney U
p\<0.001) and chronic disease indicators (0.15 versus 0.09, p\<0.001).
Social determinant features received comparable attention weights
between harmful and non-harmful decisions (0.12 versus 0.11, p=0.24).
Detailed attention statistics across reasoning contexts are presented in
online supplementary table 4.

SHAP value distributions corroborated attention findings while providing
more granular feature-level attributions. The ten features with highest
mean absolute SHAP values closely matched those identified through
permutation importance and attention analysis, with Spearman correlation
0.71 (95% CI 0.65 to 0.77) between attention-based and SHAP-based
feature rankings. Housing instability and food insecurity consistently
appeared among top contributors for interventions addressing social
needs, whereas heart failure, chronic obstructive pulmonary disease, and
recent emergency department utilization dominated medical intervention
recommendations.

### Sparse Autoencoder Reasoning Motifs

The trained sparse autoencoder identified seven latent dimensions that
corresponded to clinically interpretable reasoning motifs integrating
social and medical factors (online supplementary figure 3). The
**Housing-Respiratory Motif** activated strongly for patients with
housing instability combined with asthma or chronic obstructive
pulmonary disease, with high-activation cases exhibiting 4.2-fold
increased emergency department utilization (95% CI 3.1 to 5.7). The
**Food-Diabetes Motif** captured patients reporting food insecurity
alongside diabetes diagnoses, with highest activation quartile
experiencing 2.8-fold higher risk (95% CI 2.1 to 3.7) of
hyperglycemia-related emergency department visits. The
**Transportation-Specialty Motif** identified patients with chronic
conditions requiring specialist management combined with transportation
barriers, showing 63% lower specialty visit completion rates. Additional
motifs included caregiver-adherence, isolation-mental health,
multi-morbidity amplification, and unstable housing-chronic disease
patterns (online supplementary table 5 for complete motif descriptions).

Validation confirmed that motif activations predicted both intervention
recommendations and clinical outcomes. Logistic regression models using
the seven motif activation scores achieved area under the receiver
operating characteristic curve of 0.74 (95% CI 0.71 to 0.77) for
predicting harm, approaching the full 147-feature model performance of
0.80.

### Error Taxonomy from Divergence Analysis

Care teams selected different interventions than algorithmic
recommendations in 8.3% (95% CI 7.9% to 8.7%) of the 250,000 logged
decisions, indicating high baseline agreement. To understand reasoning
patterns in divergent cases, we conducted structured review of 200 cases
sampled from this minority where human–algorithm disagreement occurred.

Premise errors, where the policy lacked information available to care
teams, dominated the error taxonomy at 48% frequency (96 of 200 cases,
95% CI 41% to 55%; online supplementary figure 4). Most premise errors
involved missing data about recent symptom changes reported verbally to
care teams but not yet documented in claims or structured assessments,
informal caregiver arrangements that structured instruments failed to
capture, acute life stressors such as eviction notices or job loss, and
patient preferences against specific intervention types based on prior
negative experiences.

Calibration failures, where the policy had accurate information but
miscalibrated predicted harm or benefit, occurred in 27% of cases (54 of
200, 95% CI 21% to 33%). Contextual blind spots, reflecting care team
knowledge about patient circumstances unavailable in structured
features, appeared in 25% of cases (50 of 200, 95% CI 19% to 31%).
Siloed reasoning failures occurred in 12% of cases (24 of 200, 95% CI 8%
to 17%), temporal myopia in 8% (16 of 200, 95% CI 5% to 13%), and
coordination fragmentation in 7% (14 of 200, 95% CI 4% to 11%).
Inter-rater reliability for error taxonomy classification achieved
Fleiss' kappa of 0.41 (95% CI 0.32 to 0.50), indicating moderate
agreement.

### Fairness Analysis and Threshold Adjustments

Baseline conformal clearance using the globally optimal threshold
τ=0.046 varied minimally across sex and race-ethnicity groups. However,
residual harm rates among cleared decisions exhibited modest
disparities, ranging from 1.03% (95% CI 0.89% to 1.19%) for Hispanic
patients to 1.33% (95% CI 1.18% to 1.50%) for non-Hispanic Black
patients (Z-test p=0.006) and from 1.14% (95% CI 1.05% to 1.24%) for
female to 1.28% (95% CI 1.16% to 1.41%) for male (Z-test p=0.02).

Application of constrained fairness optimization produced
subgroup-specific thresholds ranging from τ=0.038 for non-Hispanic Black
patients to τ=0.052 for Hispanic patients. These adjusted thresholds
tightened residual harm rates among cleared decisions to a range of
1.10% to 1.20% across all race-ethnicity groups (maximum absolute
difference 0.10 percentage points, Z-test p=0.41) and 1.19% to 1.24%
across sex groups (absolute difference 0.05 percentage points, Z-test
p=0.53), representing relative reductions in disparity spread of 37%
(95% CI 22% to 48%) for race-ethnicity and 28% (95% CI 14% to 39%) for
sex compared with the baseline single-threshold approach (Table 3;
online supplementary figures 5-6 for visualization by subgroup).

Doubly robust value estimates remained stable under fairness-aware
thresholding, with mean value 0.845 (standard deviation 0.019, 95% CI
0.842 to 0.848) for the constrained fairness solution compared with
0.847 (standard deviation 0.021, 95% CI 0.844 to 0.850) for the
unconstrained baseline, representing a negligible 0.2% decrease (95% CI
-0.4% to 0.1%).

### Clinician Validation of Reasoning Quality

Independent blinded reviewers rated 23% (46 of 200, 95% CI 17% to 29%)
of algorithmic recommendations as well-matched to patient needs despite
care team override, 57% (114 of 200, 95% CI 50% to 64%) as plausible but
addressing lower-priority needs or requiring complementary
interventions, and 20% (40 of 200, 95% CI 15% to 26%) as mismatched to
patient circumstances (online supplementary figure 7 for detailed
adjudication breakdown). Inter-rater agreement for these categories was
moderate (Fleiss' κ=0.41, 95% CI 0.32 to 0.50).

This pattern validates appropriate human oversight: in 77% of divergent
cases (154/200), reviewers agreed that care teams' alternative
intervention selections better addressed patient needs given
unstructured contextual information unavailable to the algorithm. The
23% of well-matched algorithmic recommendations among divergent cases
represent instances where care teams had legitimate alternative clinical
reasoning or patient-specific knowledge justifying different
intervention choices.

Disaggregation by patient complexity revealed that well-matched ratings
were higher for straightforward cases (42%, 95% CI 29% to 56% for
patients with ≤1 chronic condition) versus complex cases (12%, 95% CI 5%
to 25% for patients with ≥4 chronic conditions), Fisher's exact test
p\<0.001, confirming that algorithmic reasoning was more reliable for
routine scenarios but required more human oversight for complex
situations (online supplementary tables 6-7 for detailed validation
results and example alignments). Online supplementary figure 8
illustrates feature-to-action flow patterns.

Qualitative feedback emphasized that transparent reasoning traces
substantially increased trust: 82% of reviewers (95% CI 69% to 91%)
reported that seeing attention highlights and SHAP values made them more
willing to consider algorithmic recommendations compared with opaque
predictions. We measured impacts showing transparency implementation
increased mean decision time from 8.2 minutes (95% CI 7.9 to 8.5) to 9.7
minutes (95% CI 9.3 to 10.1), an 18% increase (95% CI 12% to 24%),
offset by a 26% relative reduction (95% CI 17% to 35%) in override rates
for flagged decisions.

##  

## Discussion

### Principal Findings

This study demonstrates that mechanistic interpretability techniques can
successfully expose reasoning pathways of a reinforcement learning
system navigating clinical-social complexity in Medicaid care
coordination. Our principal findings establish four contributions.
First, the combination of attention analysis, Shapley value attribution,
and sparse autoencoder feature discovery revealed seven coherent
reasoning motifs integrating social determinants with medical cascades
in mechanistically plausible ways. Second, systematic analysis of
human-artificial intelligence divergent cases yielded an error taxonomy
dominated by premise errors and calibration failures, enabling targeted
guardrails. Third, constrained fairness optimization demonstrated that
subgroup-specific threshold adjustments reduced demographic disparities
in harm by 28% to 37% while preserving overall policy value. Fourth,
blinded clinician validation confirmed that transparent reasoning traces
substantially increase clinical trust and enable reviewers to identify
recommendations mismatched to patient circumstances.

### Interpretation in Context of Existing Literature

Large language model studies have shown that clinicians demand visible
reasoning chains before trusting algorithmic
recommendations.<sup>1</sup> Mechanistic interpretability tools such as
sparse autoencoders, causal tracing, and attention visualization now
provide a toolkit for exposing those reasoning pathways,<sup>8</sup> yet
application has largely focused on diagnostic question-answering rather
than longitudinal care coordination. By porting these techniques to a
reinforcement learning policy serving Medicaid care teams, our audit
demonstrates that social-medical motifs, calibration diagnostics, and
fairness-aware thresholds can be surfaced in care delivery settings.

The error taxonomy we developed through human–artificial intelligence
divergence analysis aligns with emerging frameworks for categorizing
clinical AI failures.<sup>6</sup> Premise gaps dominated divergent
cases, underscoring the difficulty of capturing rapidly evolving social
context, while calibration failures on rare event combinations
highlighted the need for probabilistic guardrails. Our constrained
fairness optimization builds on established fair-machine-learning
reductions to equalize residual adverse outcome rates with negligible
impact on estimated value.<sup>5,7</sup>

### Significance for Medicaid Population Health Management

The dominant focus in medical artificial intelligence research on
physician-facing diagnostic applications has left substantial gaps in
understanding how algorithmic systems can support care coordination for
socially complex populations. Medicaid beneficiaries experience markedly
higher rates of social adversity than commercially insured populations,
with more than half reporting food insecurity, housing instability, or
transportation barriers. Community-based care coordination programs
demonstrate effectiveness in reducing avoidable emergency department and
hospital utilization for Medicaid populations, but successful scaling
requires algorithmic support to manage caseloads exceeding traditional
capacity.

Unlike physician-facing diagnostic systems that recommend treatments
based primarily on clinical features, Medicaid care coordination
algorithms must integrate medical complexity with social determinants,
recognize causal pathways through which housing instability triggers
respiratory crises or food insecurity undermines diabetes control, and
recommend interventions spanning clinical services, social support, and
systems navigation. This integration represents a fundamentally
different and substantially more complex challenge than diagnostic
accuracy.

### Interpretation of Clinician Validation Findings

The clinician validation design requires careful interpretation. By
deliberately oversampling divergent cases where humans selected
different interventions than algorithmic recommendations (8.3% of
decisions), we created an enrichment design optimized for understanding
reasoning failures rather than estimating overall algorithm performance.
The finding that 23% of algorithmic recommendations were well-matched
even within this enriched sample reflects appropriate patterns: if
algorithms were performing well overall, we would expect them to be
correct even in some cases where humans chose alternatives based on
additional contextual information.

The high baseline agreement rate of 91.7% between humans and algorithm
across all 250,000 decisions demonstrates good overall performance. The
validation study focused specifically on the 8.3% minority where
disagreement occurred. Within this challenging subset, finding that
nearly a quarter of algorithmic recommendations were still well-matched
provides reassurance that the algorithm reasons soundly even when humans
ultimately chose differently for legitimate contextual reasons.

The 77% of divergent cases where reviewers agreed that care team
selections better addressed patient needs validates that care teams
exercise appropriate clinical judgment rather than reflexively rejecting
algorithms. Most discordance stems from care teams having unstructured
information that the algorithm cannot access, suggesting that governance
focus should be on improving structured data capture to address premise
errors.

### Strengths and Limitations

This study's strengths include its focus on a trained system evaluated
in real Medicaid populations, comprehensive application of multiple
complementary interpretability techniques, systematic error taxonomy
development through structured clinician review, demonstration of
actionable fairness interventions, and measurement of impacts on care
team workflow. The 250,000-decision sample provides adequate power for
subgroup analyses.

Several limitations warrant consideration. First, the analysis relies on
retrospective observational data from logged decisions, introducing
potential selection bias. However, care team override rates were low
(8.3% overall) and distributed relatively evenly across demographics.
Second, attention weights and SHAP values provide post-hoc explanations
that may not fully capture actual information processing within the
reinforcement learning policy. Our auxiliary attention network achieved
high fidelity to the original policy, but some approximation error
remains. Third, sparse autoencoder interpretability relies on human
labeling of latent dimensions, introducing subjectivity. Fourth, the
error taxonomy used 200 cases, potentially missing failure modes that
occur in other contexts. Fifth, fairness analysis focused on sex and
race-ethnicity but did not examine other protected characteristics or
intersectional disparities beyond descriptive statistics. Sixth,
clinician validation involved five reviewers from a single health
system, potentially limiting generalizability.

### Implications for Practice and Policy

The transparent reasoning scaffold we developed offers several
actionable insights for health systems implementing artificial
intelligence in care coordination. First, the combination of calibrated
safety envelopes with interpretable reasoning traces enables tiered
oversight where low-risk decisions with coherent explanations proceed
with minimal review, while high-risk or opaque recommendations trigger
human adjudication. Second, the error taxonomy provides concrete targets
for data infrastructure improvements, particularly around capturing
informal caregiver support, recent symptom changes, and acute life
stressors. Third, constrained fairness optimization demonstrates that
equity concerns need not trade off against clinical performance.

For policy makers and regulators considering artificial intelligence
governance frameworks, our findings suggest that transparency
requirements should extend beyond aggregate accuracy metrics to include
mechanistic explanations of reasoning pathways, systematic error
analyses across diverse scenarios and populations, and quantified
fairness metrics with evidence of disparity mitigation efforts. We have
developed a governance label template specifying model inputs, outputs,
calibration protocols, fairness constraints, and monitoring procedures,
available in our reproducibility repository.

## Conclusions

This study provides the first comprehensive mechanistic audit of
reasoning pathways in a reinforcement learning system for Medicaid care
coordination, establishing that transparent reasoning traces, calibrated
safety envelopes, systematic error taxonomies, and fairness-aware
threshold adjustments can transform opaque algorithmic assistance into
auditable clinical decision support. The finding that 91.7% agreement
exists between care team decisions and algorithmic recommendations,
combined with validation that 77% of divergent cases reflect appropriate
human oversight based on contextual information unavailable to the
algorithm, demonstrates that mechanistic interpretability enables
appropriate reliance on artificial intelligence while preserving care
team judgment for complex cases. The work establishes a reproducible
governance framework for clinical artificial intelligence at the
medical-social interface, offering concrete methods for health systems
to balance efficiency gains from algorithmic assistance with
transparency and fairness obligations required for vulnerable
populations.

##  

## Data Availability

Synthetic data matching the structure and statistical properties of the
analysis dataset, along with complete reproducibility scripts and
containerized computational environments, are available at
github.com/waymark-care/interpretability-audit. Access to underlying
Medicaid claims and patient-level data is restricted by data use
agreements with managed care organizations and cannot be shared
publicly.

## Acknowledgments

We thank the Waymark care teams across Washington, Virginia, and Ohio
for their feedback on transparency scaffold implementation. We
acknowledge Dr. Ziad Obermeyer for guidance on fairness metrics and Dr.
Been Kim for advice on sparse autoencoder training protocols.

## Funding

This work was supported by internal research funding from Waymark. No
external funding sources contributed to study design, data collection,
analysis, interpretation, or manuscript preparation.

## Competing Interests

All authors are employees of Waymark and hold equity in the company. The
reinforcement learning system analyzed in this study was developed by
Waymark for Medicaid care coordination.

## Contributorship Statement

SB conceived the study, supervised all analyses, and drafted the
manuscript. SYP led the clinician validation study and error taxonomy
development. PS implemented the sparse autoencoder training and
attention analysis pipelines. BM conducted the conformal prediction and
fairness optimization analyses. NE performed SHAP value computations and
feature attribution analyses. AK managed data processing and quality
assurance. RB provided strategic oversight and clinical interpretation.
All authors contributed to manuscript revision and approved the final
version.

## References

1.  Goh E, Gallo RJ, Strong E, et al. GPT-4 assistance for improvement
    of physician performance on patient care tasks: a randomized
    controlled trial. *Nat Med*. 2025;31:1233-1238.

2.  Singhal K, Azizi S, Tu T, et al. Toward expert-level medical
    question answering with large language models. *Nat Med*.
    2025;31:943-950.

3.  Brodeur PG, Brant J, Varma M, et al. Superhuman performance of a
    large language model on the reasoning tasks of a physician. *arXiv*.
    2024;2412.10849.

4.  Angelopoulos AN, Bates S. A gentle introduction to conformal
    prediction and distribution-free uncertainty quantification.
    *arXiv*. 2023;2107.07511.

5.  Hardt M, Price E, Srebro N. Equality of opportunity in supervised
    learning. *Adv Neural Inf Process Syst*. 2016;29:3315-3323.

6.  Gottesman O, Johansson F, Meier J, et al. Guidelines for
    reinforcement learning in healthcare. *Nat Med*. 2019;25:16-18.

7.  Agarwal A, Beygelzimer A, Dudík M, Langford J, Wallach H. A
    reductions approach to fair classification. In: *Proceedings of the
    35th International Conference on Machine Learning*. 2018:60-69.

8.  Nanda N, Singh B. Progress measures for mechanistic interpretability
    of reinforcement learning policies. *NeurIPS Workshop on Mechanistic
    Interpretability*. 2023.

9.  <span class="mark">Basu S, Muralidharan B, Sheth P, Wanek D, Morgan
    J, Patel S. Reinforcement Learning to Prevent Acute Care Events
    Among Medicaid Populations: Mixed Methods Study. JMIR AI
    2025;4:e74264. doi: [10.2196/74264](https://doi.org/10.2196/74264).
    PMID:
    [41062083](https://www.ncbi.nlm.nih.gov/pubmed/41062083)</span>

10. Sutton RS, Barto AG. *Reinforcement Learning: An Introduction*. 2nd
    ed. MIT Press; 2018.

11. Baum A, Batniji R, Ratcliffe H, DeGosztonyi M, Basu S. Supporting
    rising-risk Medicaid patients through early intervention. NEJM
    Catalyst Innovations in Care Delivery 2024;5(11):CAT.24.0060.

12. Prokhorenkova L, Gusev G, Vorobev A, Dorogush AV, Gulin A. CatBoost:
    unbiased boosting with categorical features. In: *Advances in Neural
    Information Processing Systems* 31. Curran Associates;
    2018:6638-6648.

13. Lundberg SM, Lee S-I. A unified approach to interpreting model
    predictions. In: *Advances in Neural Information Processing
    Systems* 30. Curran Associates; 2017:4765-4774.

14. Vovk V, Gammerman A, Shafer G. *Algorithmic Learning in a Random
    World*. Springer; 2005.

##  

## Tables

**Table 1. Participant characteristics and intervention distribution**

| **Characteristic**                  | **Value**   |
|-------------------------------------|-------------|
| **Demographics**                    |             |
| Age, mean (SD), years               | 44.3 (12.7) |
| Female, %                           | 61.2        |
| Race and ethnicity, %               |             |
| Non-Hispanic White                  | 42.1        |
| Non-Hispanic Black                  | 31.8        |
| Hispanic                            | 18.3        |
| Other or unknown                    | 7.8         |
| **Clinical complexity**             |             |
| Chronic conditions, mean (SD)       | 3.7 (2.1)   |
| Behavioral health diagnosis, %      | 38.4        |
| ED visit in prior 30 days, %        | 21.7        |
| Hospitalization in prior 30 days, % | 8.9         |
| **Social risk factors**             |             |
| Housing instability, %              | 28.3        |
| Food insecurity, %                  | 34.6        |
| Transportation barriers, %          | 41.2        |
| Lacking caregiver support, %        | 19.4        |

SD = standard deviation; ED = emergency department.

**Table 2. Harm model performance and feature importance**

| **Panel A: Model discrimination and calibration metrics** |  |
|----|----|
| AUROC (95% CI) | 0.80 (0.78 to 0.82) |
| Average precision (95% CI) | 0.096 (0.088 to 0.104) |
| Brier score (95% CI) | 0.017 (0.016 to 0.018) |
| Conformal threshold τ | 0.046 |
| Algorithmic clearance (95% CI), % | 89.5 (88.9 to 90.1) |
| Residual harm among cleared (95% CI), % | 1.22 (1.14 to 1.30) |
| Harm among flagged (95% CI), % | 6.67 (6.02 to 7.32) |

| **Panel B: Top feature importance** | **Mean absolute SHAP value (95% CI)** |
|-------------------------------------|---------------------------------------|
| Recent ED visit (7 days)            | 0.34 (0.32-0.36)                      |
| Housing instability                 | 0.21 (0.19-0.23)                      |
| Heart failure diagnosis             | 0.18 (0.16-0.20)                      |
| Food insecurity                     | 0.16 (0.14-0.18)                      |
| Prior CHW visit count               | 0.14 (0.12-0.16)                      |

CI = confidence interval; AUROC = area under receiver operating
characteristic curve; ED = emergency department; CHW = community health
worker; SHAP = Shapley additive explanations.

**Table 3. Fairness metrics before and after threshold adjustment**

| **Subgroup** | **Baseline clearance (%)** | **Baseline harm among cleared (95% CI), %** | **CFO clearance (%)** | **CFO harm among cleared (95% CI), %** |
|----|----|----|----|----|
| **Race and ethnicity** |  |  |  |  |
| Non-Hispanic White | 89.6 | 1.18 (1.08-1.29) | 88.2 | 1.14 (1.04-1.25) |
| Non-Hispanic Black | 89.3 | 1.33 (1.18-1.50) | 88.7 | 1.20 (1.06-1.36) |
| Hispanic | 89.8 | 1.03 (0.89-1.19) | 87.8 | 1.10 (0.95-1.27) |
| Other or unknown | 89.5 | 1.21 (0.98-1.49) | 88.4 | 1.17 (0.95-1.44) |
| Max absolute difference | 0.5 | 0.30 | 0.9 | 0.10 |
| **Sex** |  |  |  |  |
| Female | 89.6 | 1.14 (1.05-1.24) | 87.5 | 1.19 (1.09-1.30) |
| Male | 89.4 | 1.28 (1.16-1.41) | 88.1 | 1.24 (1.12-1.37) |
| Max absolute difference | 0.2 | 0.14 | 0.6 | 0.05 |

CFO = constrained fairness optimization; CI = confidence interval.

###  

### Figure Captions

**Figure 1.** Transparency pipeline schematic. Overview of data
ingestion, conformal calibration, reasoning trace extraction, fairness
auditing, and clinician oversight within the workflow.

<img src="media/image1.png" style="width:6.5in;height:2.59722in" />

**Figure 2.** Permutation importance heatmap. Mean and standard
deviation of permutation importance scores for the 12 highest-impact
predictors; text_motif\_# denotes latent encounter-note motifs derived
from pooled text embeddings.

<img src="media/image2.png" style="width:6.5in;height:5.84722in" />
