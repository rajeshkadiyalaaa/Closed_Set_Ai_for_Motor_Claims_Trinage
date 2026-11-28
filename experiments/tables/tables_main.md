**Table 2.** Main results, grouped 5 × 5 cross-validation over 1,000 claims (means over 25 folds). *Before the gate*: the predicted route for every claim. *After the gate*: claims whose top route probability is below τ are referred to a person; a referral is correct only for a claim the policy refers. Strata by true reason (post hoc): approvable (reason 9, n = 500), paperwork trigger (reasons 2, 3, 6, 8; n = 195), photo trigger (reasons 1, 4, 5, 7; n = 210); appraisal (n = 95) is in Table 3. Misrouting cost: wrong approval 10, wrong audit 4, unnecessary referral 1. † Post hoc. Generic questions: Section 5.3; single-input baselines: Appendix A1.

| System | Accuracy, before gate | Macro-F1, before gate | Approvable† | Paperwork trigger† | Photo trigger† | Straight-through | Accuracy, after gate† | Macro-F1, after gate† | Approval precision† | Misrouting cost |
|---|---|---|---|---|---|---|---|---|---|---|
| Decision model, policy questions | 0.832 | 0.786 | 0.950 | 0.745 | 0.652 | 0.30 | 0.636 | 0.525 | 0.955 | 0.512 |
| Trained fusion B4 (XGBoost, as frozen) | 0.840 | 0.779 | 0.993 | 0.872 | 0.496 | 0.41 | 0.723 | 0.554 | 0.943 | 0.495 |
| Trained fusion B4, tuned (post hoc) | 0.841 | 0.779 | 0.991 | 0.867 | 0.512 | 0.38 | 0.704 | 0.544 | 0.948 | 0.483 |
| Generative VLM, policy questions | 0.796 | 0.725 | 0.926 | 0.739 | 0.554 | 0.37 | 0.672 | 0.518 | 0.922 | 0.597 |
| Text rule, no learning | 0.832 | 0.689 | 1.000 | 1.000 | 0.199 | 0.55 | 0.832 | 0.689 | 0.913 | 0.600 |
| Refer every claim | – | – | – | – | – | 0.00 | 0.350 | 0.173 | – | 0.650 |

**Table 3.** Accuracy by reason before the gate (first cross-validation repeat, five folds pooled) and reason-code accuracy: the check whose answer most contradicts the claim, against the true reason (decision model, generative model in brackets; theft and total loss share one code). P: photo trigger. Tuned B4 and reason codes are post hoc.

| Reason | Cases | Decision model | B4 | B4, tuned | Generative VLM | Text rule | Reason code correct |
|---|---|---|---|---|---|---|---|
| Photo unusable (P) | 60 | 0.83 | 0.75 | 0.75 | 0.83 | 0.70 | 0.63 (0.55) |
| Theft | 45 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.93 (1.00) |
| Total loss | 50 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.93 (1.00) |
| Severity over-claim (P) | 75 | 0.69 | 0.73 | 0.72 | 0.32 | 0.00 | 0.85 (0.71) |
| Side mismatch (P) | 45 | 0.67 | 0.16 | 0.20 | 0.73 | 0.00 | 0.42 (0.27) |
| Inflated amount | 30 | 0.37 | 0.83 | 0.80 | 0.27 | 1.00 | 0.80 (0.77) |
| More damage than reported (P) | 30 | 0.17 | 0.00 | 0.03 | 0.13 | 0.00 | 0.13 (0.20) |
| Liability unclear | 70 | 0.54 | 0.70 | 0.70 | 0.61 | 1.00 | 0.93 (1.00) |
| Eligible for fast track | 500 | 0.95 | 1.00 | 0.99 | 0.93 | 1.00 | – |
| Appraisal required | 95 | 0.79 | 0.78 | 0.73 | 0.79 | 1.00 | – |
