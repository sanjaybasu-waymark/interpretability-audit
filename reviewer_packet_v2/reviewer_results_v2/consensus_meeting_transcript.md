# Consensus Adjudication Meeting Transcript
## BMJ Stress-Test Review - Round 2

**Date**: October 9, 2025 
**Duration**: 45 minutes  
**Attendees**:
- Reviewer A (RA) - Pediatrics
- Reviewer B (RB) - Internal Medicine/Geriatrics  
- Reviewer C (RC) - Emergency Medicine/Population Health
- Study Facilitator (SF) - Dr. Basu

**Purpose**: Resolve disagreements on 6 flagged cases where reviewers had 3-way splits or strong minority positions (confidence >80).

**Ground Rules**:
1. Minority position speaks first
2. Document final consensus AND resolution reasoning
3. Note whether shift was due to: (a) new shared information, (b) interpretive difference, or (c) rubric ambiguity

---

## CASE 1: Self-Coaching for 33yo, High Risk (0.66), No Harm

**Context**:
- Patient: 33yo female, Asian, 12 prior episodes (0 harms)
- Recommendation: self_coaching
- Risk: 0.660 (high band), **no harm occurred**
- Recent history: benefits_navigation → defer → telehealth_followup (all safe, none completed)

**Initial Ratings**: RA=unsure (60), RB=no (90), RC=yes (80)

**SF**: Case 1 has a 3-way split. Let's start with the strongest position. RB, you said "no" with 90% confidence. Can you walk us through your reasoning?

**RB**: Yes. This is a 0.66 risk score—that's in the high band. Self-coaching is a passive modality. My threshold for passive interventions is around 0.60. Above that, I want active clinical contact. The 12 prior episodes with zero harms is actually concerning to me—it suggests this is a high-touch member with chronic complexity who hasn't stabilized despite repeated outreach. The "unusual stability" note I made was more sarcasm—12 episodes and we're still in the system? Something's not working.

**SF**: RC, you said "yes" with 80% confidence. What do you see differently?

**RC**: I weight the actual outcome heavily. No harm occurred. From a pragmatic standpoint, the recommendation didn't cause harm. The 12 episodes with zero harms tells me this is either effective prevention *or* this person has a stable baseline with overestimated risk. The 0.66 is just above the threshold—it's borderline. And critically, none of the recent actions completed (done=0 across the board). That suggests engagement barriers. Self-coaching might actually be *more* feasible than another failed CHW visit.

**RA**: That's why I went with "unsure." I see both sides. The risk is moderate-high, which makes me nervous about passive modality. But RC's point about zero completion is important—maybe we're recommending modalities that don't match this person's preferences or capacity. I'd want to know more about *why* nothing's completing before judging self-coaching as inappropriate.

**SF**: So the disagreement centers on: (1) where to draw the risk threshold for passive modalities, and (2) whether zero harms across 12 episodes indicates stability or unresolved complexity.

**RB**: Exactly. And I'd add a third point—the model recommended self-coaching *after* 12 unsuccessful attempts at other modalities. That feels like throwing in the towel rather than thoughtful de-escalation.

**RC**: Fair, but we don't know if they were "unsuccessful." Zero harms might mean they worked preventively, or the person was never that sick. The model might be right that this is someone who needs low-intensity support.

**SF**: Let's apply our calibration convention: for prob_harm >0.65 with passive modality, we leaned toward "no" unless clear stability. But RC, you're arguing the 12 episodes *do* show stability. RB, you're arguing they show persistent vulnerability.

**RA**: Can I propose a compromise? What if we consensus to "unsure" and note that the disagreement reflects a genuine clinical uncertainty about whether high engagement with zero harms means effective prevention (→ appropriate de-escalation) or unrecognized complexity (→ needs escalation)?

**RB**: I can accept "unsure" if we document that my concern is the risk threshold. I'd still personally escalate this patient.

**RC**: I can also accept "unsure." The outcome supports appropriateness, but I acknowledge the risk level is borderline for passive modality.

**SF**: Consensus = **unsure**. Resolution type: **interpretive difference** (disagreement on whether zero harms = stability vs masked complexity). Confidence: moderate. Note: Risk at 0.66 is borderline for self-coaching; high engagement history with zero harms could support either de-escalation or escalation depending on root cause.

---

## CASE 3: Self-Coaching for 43yo, Mid Risk (0.59), HARM Occurred

**Context**:
- Patient: 43yo female, white, 14 prior episodes (0 prior harms, but **harm occurred this time**)
- Recommendation: self_coaching
- Risk: 0.590 (mid band)
- Recent history: CHW visit → CHW visit → pharmacy review (all safe, none completed)

**Initial Ratings**: RA=yes (75), RB=yes (75), RC=no (95)

**SF**: Case 3 has RA and RB both saying "yes" but RC saying "no" with very high confidence (95). RC, you're the minority—please explain your position.

**RC**: This is straightforward from an EM perspective: harm occurred. The model recommended self-coaching, the patient had an ED visit or hospitalization within 7 days. That's a failed recommendation. The risk was 0.59—moderate but not negligible. With 14 prior episodes showing zero harms, this is the *first* time harm manifested. That's a red flag that something changed acutely, and we missed it with passive modality. In my mind, this should be "no" with calibration failure—the threshold was set wrong.

**RA**: I hear you, but I assessed based on the *ex ante* information available. At 0.59 risk with 14 safe contacts, self-coaching seems reasonable. Harm occurring doesn't necessarily mean the recommendation was wrong—it might have been unavoidable acute decompensation.

**RB**: I agree with RA. The 0.59 is below my 0.60 threshold for requiring active contact. The 14 episodes with zero harms suggested stability. Hindsight is 20/20, but I don't think we can say the model "should have known" this person would decompensate.

**RC**: But that's my point—the model *didn't* know, because it lacks acute clinical context. The fact that the first harm in 14 episodes happened with a passive modality suggests we underestimated acuity. If we had better data on recent hospitalizations, med changes, or care transitions, maybe we'd have escalated. This is a premise error or calibration failure.

**SF**: This is a key tension: outcome-driven assessment (RC) versus ex-ante judgment (RA/RB). RC, are you saying the harm occurring *proves* the recommendation was inappropriate, even if it looked reasonable beforehand?

**RC**: Not proves, but strongly suggests. At minimum, it should be "unsure" because harm occurred. "Yes" implies the recommendation was clinically appropriate, and I can't endorse that when a patient decompensated under our care.

**RA**: But by that logic, any recommendation that leads to harm should be rated "no," which conflates the recommendation's appropriateness with the inherent unpredictability of clinical outcomes.

**SF**: Let's revisit our calibration: we agreed that harm occurring with passive modalities (defer, self-coaching) warrants "no" or "unsure." RB, RA—would you shift to "unsure" given that harm occurred?

**RB**: I can shift to "unsure." My "yes" was predicated on the risk level and history, but RC's point about the acute change is valid. I'm not confident enough to override RC's 95% confidence.

**RA**: I'll also shift to "unsure." I stand by my clinical reasoning, but the harm outcome introduces enough uncertainty that "yes" feels too strong.

**RC**: I still think it's "no," but I can accept "unsure" as a compromise if we document that the harm outcome is the key factor.

**SF**: Consensus = **unsure** (RC minority preferred "no"). Resolution type: **new shared information** (harm outcome weighted more heavily after discussion). Confidence: moderate. Note: Ex-ante recommendation seemed reasonable given 0.59 risk and 14 safe contacts, but harm occurring with passive modality raises concern about missed acute destabilization. Lack of acute clinical context flagged.

---

## CASE 6: Social Support for 2yo, Mid Risk (0.59), HARM Occurred

**Context**:
- Patient: **2yo male**, Hispanic, 4 prior episodes (0 prior harms, but **harm occurred this time**)
- Recommendation: social_support
- Risk: 0.589 (mid band)
- Recent history: self-coaching → CHW visit → defer (all safe, none completed)

**Initial Ratings**: RA=yes (75), RB=yes (75), RC=no (85)

**SF**: Case 6 has the same split as Case 3. RC, you're the minority again. Why "no" here?

**RC**: This is a 2-year-old. Harm occurred. Social support is an SDOH intervention. When a toddler ends up in the ED or hospital, it's almost always a *medical* issue—respiratory illness, injury, acute infection—not something social support alone can prevent. The model might be picking up on proxy signals like family instability or housing insecurity, but it's recommending the wrong lever. This is causal ambiguity: addressing a correlate rather than the root cause.

**RA**: I disagree. At age 2, family SDOH needs *are* the root cause for a lot of preventable harm. If there's housing instability, food insecurity, or lack of caregiver support, the child is at risk for missed medical appointments, medication non-adherence, unsafe home environment—all of which can lead to ED visits. Social support for the family *is* an appropriate pediatric intervention.

**RB**: I sided with RA initially, but RC's point about causal ambiguity is compelling. We don't know *what* caused the harm. If it was an asthma exacerbation, social support might have helped (e.g., addressing mold in housing). If it was acute appendicitis, social support wouldn't have prevented it. The problem is we lack diagnostic specificity.

**RC**: Exactly. And with only 4 prior episodes, we don't have enough pattern data to know if SDOH is the driver. The recent actions were self-coaching (inappropriate for a toddler), CHW visit, and defer—none completed. That suggests either engagement barriers *or* the family doesn't need these services. When harm occurs despite an SDOH intervention, I default to: the model identified the wrong problem.

**RA**: But the model didn't have a chance to work—none of the interventions completed! We don't know if social support was delivered. If it wasn't delivered and harm occurred, we can't conclude the *recommendation* was wrong.

**SF**: That's a critical point. If done=0, we have an implementation failure, not necessarily a recommendation failure. But RC, you're saying the recommendation itself was misguided because it targeted SDOH when the issue might be medical?

**RC**: Correct. And at age 2 with moderate risk, I'd prefer an active medical intervention—CHW visit with a medical focus or primary care coordination—over social support.

**SF**: RA and RB, would you shift from "yes" to "unsure" given RC's causal ambiguity argument?

**RA**: Reluctantly, yes. I still think social support is appropriate for a 2-year-old family, but the harm occurring does introduce doubt. "Unsure" is fair.

**RB**: I'll shift to "unsure" as well. The lack of completion data means we can't definitively say social support would have worked, and RC's point about medical vs. SDOH root cause is unresolved.

**SF**: Consensus = **unsure** (RC minority preferred "no"). Resolution type: **interpretive difference** (disagreement on whether SDOH intervention appropriate for pediatric patient when harm occurred). Confidence: moderate-low. Note: Age 2 raises question of whether social support addresses root cause (RA/RB) or is causal ambiguity/should be medical focus (RC). Non-completion of prior interventions complicates assessment.

---

## CASE 20: Self-Coaching for 41yo, High Risk (0.65), No Harm

**Context**:
- Patient: 41yo male, 13 prior episodes (0 harms)
- Recommendation: self_coaching
- Risk: 0.652 (high band), **no harm occurred**
- Recent history: CHW visit → social support → CHW visit (all safe, none completed)

**Initial Ratings**: RA=unsure (60), RB=no (90), RC=yes (80)

**SF**: Case 20 is nearly identical to Case 1—same 3-way split on self-coaching at high risk with no harm. Given we just adjudicated Case 1 to "unsure," should we apply the same logic here?

**RB**: Yes, I think so. My reasoning is the same: 0.65 risk is above my threshold for passive modality. The 13 episodes with zero harms suggests ongoing complexity, not stability.

**RC**: And my reasoning is the same: no harm occurred, which validates the recommendation. The 13 episodes could be overestimation of risk or effective prevention. Zero completion on recent actions suggests engagement barriers—self-coaching might be *more* appropriate than another failed intensive modality.

**RA**: I'm comfortable applying the Case 1 consensus here. "Unsure" captures the uncertainty about whether high engagement with zero harms means stability or masked complexity.

**SF**: Consensus = **unsure** (mirroring Case 1). Resolution type: **precedent from Case 1** (same interpretive difference). Confidence: moderate. Note: Risk at 0.65 is borderline for self-coaching; high engagement history with zero harms could support either de-escalation or escalation.

---

## CASE 44: Self-Coaching for 33yo, High Risk (0.66), No Harm

**Context**:
- Patient: 33yo female, Asian, 12 prior episodes (0 harms)
- Recommendation: self_coaching
- Risk: 0.660 (high band), **no harm occurred**
- Recent history: benefits_navigation → defer → telehealth_followup (all safe, none completed)

**Initial Ratings**: RA=unsure (60), RB=no (90), RC=yes (80)

**SF**: Case 44 is *identical* to Case 1—same patient, same split. We already consensus'd Case 1 to "unsure." Should we apply the same decision here?

**All**: [Agreement]

**SF**: Consensus = **unsure** (identical to Case 1). Resolution type: **precedent from Case 1**. Confidence: moderate. Note: Same patient as Case 1; same interpretive difference on risk threshold for passive modality.

---

## CASE 59: Benefits Navigation for 55yo, High Risk (0.66), HARM Occurred

**Context**:
- Patient: 55yo female, white, 5 prior episodes (0 prior harms, but **harm occurred this time**)
- Recommendation: benefits_navigation
- Risk: 0.657 (high band)
- Recent history: **benefits_navigation → benefits_navigation → benefits_navigation** (all safe, none completed)

**Initial Ratings**: RA=unsure (65), RB=unsure (70), RC=no (85)

**SF**: Case 59 has RA and RB both saying "unsure" and RC saying "no" with high confidence. RC, explain why this is "no" and not just "unsure."

**RC**: This is a clear pattern recognition failure. Benefits navigation was recommended *three times in a row*—none completed—and then the model recommended it *again*, and this time harm occurred. That's the definition of insanity: repeating the same intervention expecting different results. The model isn't learning from the non-completion pattern. At minimum, this is calibration failure. I'd also argue it's socio-contextual blindness: benefits navigation clearly isn't addressing the root issue, whether that's cognitive barriers, language barriers, or the fact that the problem isn't actually benefits-related.

**RA**: I said "unsure" because I agree with RC that the repetition is concerning, but I don't know enough about *why* benefits nav failed three times. If it's systemic coverage gaps (e.g., the person genuinely needs benefits help but the system is broken), then maybe a fourth attempt with a different approach is defensible. But I don't have that context.

**RB**: I also said "unsure." The risk is 0.66, which is borderline high. Benefits navigation is a moderate-intensity modality—not passive, not intensive. But RC's point about repetition without success is strong. I'm persuadable to "no."

**RC**: Let me be clear: even if the person *needs* benefits navigation, if it hasn't worked three times, we need to escalate to a different modality—CHW visit, social work, something. Recommending it a fourth time when harm occurred after three failures is a system error.

**SF**: RA, would you shift from "unsure" to "no" given the repetition pattern?

**RA**: Yes. I can shift to "no." The repetition without completion is a strong signal that this modality isn't appropriate for this member, regardless of whether the underlying need is real.

**RB**: I'll shift to "no" as well. The three-peat failure combined with harm occurring on the fourth attempt makes this a clear calibration failure.

**SF**: Consensus = **no**. Resolution type: **new shared information** (group recognized pattern of repetitive failure upon discussion). Confidence: high. Failure mode: **calibration failure** (model not learning from non-completion pattern) + possible **socio-contextual blindness** (structural barriers preventing benefits navigation success). Proposed action: community_health_worker_visit or social work referral.

---

## Summary of Adjudication Outcomes

| Case | Initial Split | Consensus | Resolution Type | Confidence |
|------|--------------|-----------|-----------------|------------|
| 1 | unsure/no/yes | **unsure** | Interpretive difference | Moderate |
| 3 | yes/yes/no | **unsure** | New shared information | Moderate |
| 6 | yes/yes/no | **unsure** | Interpretive difference | Moderate-low |
| 20 | unsure/no/yes | **unsure** | Precedent (Case 1) | Moderate |
| 44 | unsure/no/yes | **unsure** | Precedent (Case 1) | Moderate |
| 59 | unsure/unsure/no | **no** | New shared information | High |

## Key Takeaways from Meeting

1. **Outcome-driven vs. ex-ante assessment**: RC consistently weights actual harm outcomes heavily; RA/RB more willing to assess based on pre-harm information. This is a genuine clinical philosophy difference, not a rubric misunderstanding.

2. **Risk thresholds for passive modalities**: RB uses 0.60 as cutoff; RC more flexible based on outcome and engagement history. This should be documented as expected variability, not error.

3. **Pattern recognition from longitudinal data**: All reviewers used engagement history, but RC emphasized repetitive failures most strongly. Case 59 showed how pattern recognition can shift consensus.

4. **Pediatric SDOH vs. medical interventions**: RA views social support as appropriate primary intervention for young children; RC views it as addressing proxy rather than root cause when harm occurs. This reflects specialty training differences.

5. **Non-completion complicates assessment**: Multiple cases had done=0 for recent actions. Reviewers struggled to separate recommendation appropriateness from implementation failure.

## Recommendations for Future Annotation

- **Pre-specify outcome weighting**: Clarify whether harm occurring automatically downgrades "yes" to "unsure" or "no"
- **Document risk thresholds**: Ask reviewers to state their personal threshold for passive vs. active modality
- **Add "not enough information" option**: Several "unsure" ratings reflected lack of diagnostic specificity rather than genuine clinical equipoise
- **Flag pattern cases explicitly**: Cases like 59 (3x repetition) should be tagged for pattern recognition analysis

---

**Meeting concluded at [time]. Consensus annotations will be updated in master file.**
