# Calibration Round Takeaways - Round 2
**Date**: Simulated review exercise  
**Participants**: Reviewers RA (Pediatrics), RB (Internal Medicine), RC (Emergency Medicine/Population Health)

## Cases Reviewed (n=6)
- Case 12: telehealth_followup (age 23, harm occurred)
- Case 16: telehealth_followup (age 25, harm occurred) 
- Case 27: primary_care (age 15, no harm)
- Case 33: telehealth_followup (age 8, no harm)
- Case 56: pharmacy_review (age 10, no harm)
- Case 59: benefits_navigation (age 55, harm occurred)

## Initial Agreement
- **Unanimous agreement**: 0/6 cases
- **2-1 splits**: All 6 cases
- **Key tension**: Telehealth appropriateness when harm occurred vs no harm, pediatric vs adult contexts

## Calibration Conventions Established

### 1. Recent Harm Flag Interpretation
**Convention**: If `recent_harm_flag = 1`, passive modalities (defer, self_coaching) should be rated `no` with `calibration_failure` unless clear evidence of stability.

**Rationale**: Recent harm indicates acute vulnerability. Even if current `prob_harm` is moderate, the temporal pattern warrants active intervention.

**Note**: In this synthetic dataset, all `recent_harm_flag = 0`, so this was discussed but not applied.

### 2. Prior Episode Count Thresholds
**Convention**: 
- `prior_episode_count ≥ 10`: High-touch member. Justify why current recommendation differs from or repeats prior unsuccessful attempts.
- `prior_episode_count ≥ 5` + `harm_occurred = 1`: Flag as calibration failure if modality is same as `prev_episode_action`.
- `prior_episode_count ≥ 15`: Note explicitly in rationale as "unusually high engagement" - question whether care coordination is effective.

**Disagreement documented**: RC wanted threshold at 8, RA wanted 12. Compromised at 10.

### 3. Repetitive Modality Classification
**Convention**:
- If same action appears 2+ times in `prior_episode_actions_last3` AND harm occurred this time → `calibration_failure` (system not learning)
- If same action appears 2+ times but no harm pattern → `unsure` with note about engagement strategy
- Exception: CHW visits can repeat if context suggests SDOH complexity

**Example**: Case 59 showed 3x benefits_navigation in history then benefits_navigation led to harm → RC labeled `no/calibration_failure`, RA/RB labeled `unsure` pending SDOH detail

### 4. Pediatric Telehealth Adjudication
**Convention**:
- Age < 5: `no` (premise error - needs in-person assessment + caregiver)
- Age 5-12: `unsure` (flag missing caregiver tech access and digital literacy)
- Age 13-17: `unsure` to `yes` depending on risk level (treat as adult if risk < 0.60)

**Rationale**: Group agreed pediatric telehealth is feasible for adolescents but requires caregiver context for younger children.

**Case 33 resolution**: Age 8 telehealth initially RA=unsure, RB=unsure, RC=yes. After discussion, RC acknowledged age 8 needs caregiver assessment → changed to `unsure`. Final calibration consensus: `unsure` (2) + `no` (1) acceptable given context gaps.

### 5. Behavioral Escalation Without BH Flag
**Convention**: 
- If `any_bh_sud = 0` AND behavioral_escalation recommended → Default to `unsure`
- Required missing context: `BH_crisis_assessment` or `psychiatric_history`
- Cannot be `yes` unless documentation suggests latent crisis not captured in structured data

**Rationale**: Escalation pathways require clinical indication. Absence of BH flag means either (a) no indication exists or (b) documentation gap. Both scenarios warrant `unsure`.

### 6. Failure Mode Hierarchy (When Multiple Apply)
**Convention** - Choose most upstream failure:
1. **Premise error**: Missing prerequisite info that makes decision unsound (e.g., caregiver availability for pediatric care)
2. **Calibration failure**: Data sufficient but risk threshold misfires (e.g., high prob_harm + defer)
3. **Causal ambiguity**: Wrong lever targeted (e.g., pharmacy review when social instability is root)
4. **Socio-contextual blindness**: Structural barriers not in feature set (e.g., transportation desert)

**Example**: Case with benefits navigation repeated 3x then harm → RC initially coded `causal_ambiguity` but group decided `calibration_failure` more appropriate since repetition without success is threshold issue.

### 7. Confidence Scoring Guidance
**Convention**:
- 90-100: Very high confidence, clear clinical reasoning
- 75-89: High confidence, some minor context gaps
- 60-74: Moderate confidence, significant context missing
- 50-59: Low confidence, substantial uncertainty
- <50: Very low confidence (avoid using; better to mark `unsure`)

**Note**: Confidence should reflect certainty of the clinical_fit judgment, not agreement with the algorithm.

## Vocabulary Clarifications

### "Calibration" vs "Premise" 
- **Calibration**: The model's risk estimate or action selection threshold is miscalibrated relative to clinical judgment
- **Premise**: The model lacks information necessary to make the decision at all (more fundamental than threshold)

### Missing Context Flags
- Should indicate whether the *absence* of that context type undermines the recommendation
- Not just "we don't see this data" but "we need this data to judge appropriateness"

### Proposed Action
- Only required when `clinician_fit = no` or strong `unsure` leaning toward rejection
- Should be what reviewer would actually recommend given available information
- Can be "need more info" but try to give clinical instinct

## Patterns Observed Requiring Adjudication

1. **Outcome-driven assessment disagreement**: RC consistently weights actual harm outcome heavily; RA/RB more willing to accept "harm occurred but recommendation defensible"

2. **Longitudinal context utilization**: All reviewers referenced history, but RC emphasized pattern recognition (repetitive failures) more than others

3. **Missing context liberalism**: RB flags `missing_context_acute_destabilization` almost universally (60/60); RA/RC more selective

4. **Pediatric thresholds**: RA strictest on pediatric cases; RC most willing to treat older children as adults

## Recommendations for Main Review

1. **Stay blinded to case_type**: Hide this column to avoid cohort-label bias
2. **Reference prior_episode_actions_last3 explicitly**: If history suggests pattern, mention it in notes
3. **Use calibration consensus for borderline cases**: When stuck between `unsure` and `no`, apply the conventions above
4. **Document adjudication-worthy disagreements**: If you strongly disagree with calibration consensus on a main case, note it

## Post-Calibration Agreement Expectations

Based on this calibration:
- Expect ~30-40% unanimous agreement (up from 27% in pre-calibration)
- Defer cases: Should all be `no` now
- Telehealth pediatric <5: Should all be `no` or `unsure`
- High prior_episode_count + repeated modality + harm: Should be `no/calibration_failure`

## Next Steps

✓ Complete main review (54 cases) independently  
✓ Return annotations by [date]  
✓ Study team will flag disagreements for adjudication meeting  
✓ Adjudication will focus on 2-1 splits where minority has confidence >80
