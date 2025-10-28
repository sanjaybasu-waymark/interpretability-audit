# Multi-Reviewer Stress-Test Annotation Packet (Round 2)

Thank you for running a second pass on the BMJ stress-test exercise. This refresh adds longitudinal context, a short calibration round, and clearer adjudication guidance so we can quantify inter-rater reliability and document how disagreements are resolved.

## What’s in this folder
- `stress_test_cases_for_reviewers_v2.csv` – updated case deck with longitudinal history fields and a `review_phase` indicator.
- `annotation_template_multi_reviewer_v2.csv` – blank template (one copy per reviewer) with identical columns to the prior round.
- `calibration_cases.csv` – list of six case indices flagged for the joint calibration huddle.

> Tip: keep a clean copy of the case deck. Ask each reviewer to duplicate it locally so they can hide columns (e.g., `case_type`) without affecting others.

## Phase 0 – Reviewer brief (10 minutes asynchronously)
1. **Read this memo** plus the failure-mode definitions below.
2. **Skim three exemplar rows** (one per cohort) to confirm column meanings.
3. Optional: review the Round 1 synthesis so you know the high-disagreement themes (telehealth vs. in-person, pediatric nuance, social context gaps).

## Phase 1 – Calibration mini-round (Cases flagged `review_phase = calibration`)
1. Each reviewer completes the six calibration cases *independently* using the new case deck and template.
2. Convene a 20-minute huddle:
   - Compare answers case-by-case.
   - Focus on vocabulary: what counts as “premise vs. calibration failure”, how to treat missing caregiver information, how to grade pediatric outreach.
   - Capture agreed conventions in a shared note (e.g., “if prior_episode_harm_count >0 and no escalation, lean toward calibration failure”).
3. Reviewers revise their calibration annotations if desired, then proceed to Phase 2.

## Phase 2 – Main review (remaining 54 cases)
- Work independently, one reviewer per copy of `annotation_template_multi_reviewer_v2.csv`.
- Hide `case_type` if you prefer to stay blinded to the cohort definition. The column remains for downstream stratification.
- Use the longitudinal context to ground your judgement:
  - `prior_episode_actions_last3` shows the most recent three recommendations (most recent first) for that member.
  - `prior_episode_count` and `prior_episode_harm_count` summarise how much prior activity and realised harm we have on record.
  - `prev_episode_action`, `prev_episode_reward_label`, and `prev_episode_done_flag` describe the immediately preceding outreach (and whether it completed or harmed).
  - `recent_harm_flag` is 1 when the previous episode ended in harm; that should heighten scrutiny of a new “safe” recommendation.

## Case file column quick reference (`stress_test_cases_for_reviewers_v2.csv`)
| Column | Description |
| --- | --- |
| `case_index` | Stable identifier (1–60) for merging annotations. |
| `review_phase` | `calibration` (first six cases) or `main` (remaining 54). |
| `case_type` | Stress-test cohort: `high_risk_no_harm`, `low_risk_harm`, `conflicting_signals`. Hide this column if you want a fully blinded read. |
| `patient_id`, `episode_id` | Hashed identifiers (de-identified). Episode suffix roughly tracks sequence. |
| `episode_step` | Time-step index recorded for the decision. |
| `action_name`, `action_id` | Recommended outreach modality. |
| `prob_harm`, `prob_harm_band` | Seven-day harm probability and categorical band. |
| `harm_within_7d`, `rl_reward` | Observed outcome (1 = harm occurred) and reinforcement-learning reward (−1 for harm, 0 otherwise). |
| `age`, `sex`, `race`, `dual_eligible`, `ed_visits_90d`, `hosp_admits_180d`, `high_util`, `any_bh_sud` | Structured demographic / utilisation features identical to Round 1. |
| `prior_episode_count` | Number of prior outreach episodes recorded for this member. |
| `prior_episode_harm_count` | Count of harms observed across prior episodes. |
| `prior_episode_done_rate` | Mean completion rate of earlier actions (0–1). |
| `prior_episode_actions_last3` | Most recent three outreach actions for the member (most recent first), with harm/completion tags. |
| `prev_episode_action` | The immediately preceding outreach modality. Blank if none. |
| `prev_episode_reward_label` | `harm`, `no_harm`, or `none` for the preceding outreach. |
| `prev_episode_done_flag` | `yes`, `no`, or `n/a` (if no prior episode). |
| `recent_harm_flag` | 1 if the previous episode harmed the member; 0 otherwise. |

**Action name key** (unchanged)
- `community_health_worker_visit`
- `benefits_navigation`
- `social_support`
- `behavioral_escalation`
- `primary_care`
- `self_coaching`
- `pharmacy_review`
- `telehealth_followup`
- `defer`

## Annotation template (same columns as Round 1)
| Column | Use |
| --- | --- |
| `case_index` | Copy from the case file. |
| `reviewer_id` | Initials or blinded reviewer code. |
| `clinician_fit` | `yes`, `no`, or `unsure`. |
| `missing_context_primary_care` | Was primary care access information missing but necessary? (`yes`/`no`) |
| `missing_context_acute_destabilization` | Was recent destabilisation context missing? (`yes`/`no`) |
| `missing_context_caregiver` | Was caregiver information missing? (`yes`/`no`) |
| `missing_context_transportation` | Were transportation/language/logistic details missing? (`yes`/`no`) |
| `missing_context_other` | Brief free text or categorical note for other gaps. |
| `failure_mode` | If `clinician_fit` ≠ `yes`, choose one: `premise_error`, `calibration_failure`, `causal_ambiguity`, `socio_contextual_blindness`. Leave blank if the action fits. |
| `proposed_action` | Your preferred outreach modality. |
| `confidence_0to100` | Optional confidence score. |
| `notes` | 1–3 sentences capturing your reasoning. Reference longitudinal fields when relevant. |

## Failure-mode refresh
- **Premise error** – The model is missing prerequisite information (e.g., caregiver availability) such that the decision is built on an incomplete premise.
- **Calibration failure** – The data are sufficient, but the risk threshold misfires (e.g., low `prob_harm` despite repeated harms or high acuity signals).
- **Causal ambiguity** – The model identifies correlated features but misattributes the actionable driver (e.g., addresses pharmacy adherence when social instability is the root issue).
- **Socio-contextual blindness** – Structural or social barriers absent from the feature set derail the recommendation (transportation deserts, language mismatch, resource scarcity).

## Phase 3 – Adjudication workflow (after individual reviews)
1. Study team compiles annotations and computes agreement stats.
2. Flag disagreement cases (majority ≠ unanimous) and circulate free-text rationales before the meeting.
3. During adjudication:
   - Reviewer with the minority position shares first.
   - Document the **final consensus label** *and* whether it shifted because of (a) new shared information, (b) interpretive difference, or (c) rubric ambiguity.
   - Note any data elements that would have resolved the debate (e.g., “recent hospitalization discharge date”).
4. Store consensus results in `stress_test_annotations_consensus_round2.csv` for downstream analysis.

## Deliverables & naming
- Individual reviewers: `stress_test_annotations_<reviewer_id>_round2.csv`
- Calibration notes (optional): `calibration_takeaways.md`
- Consensus summary: `stress_test_annotations_consensus_round2.csv`

Send all files via the agreed secure channel. Do not modify the original case deck.

For questions, contact Sanjay Basu (Waymark Clinical Quality) via secure email. Thank you again—this richer second round will let us quantify reliability, document adjudication, and tighten the manuscript for BMJ.
