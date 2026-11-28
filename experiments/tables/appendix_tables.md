## A1. Equivalence, multiplicity, strata and the fixed split (post hoc)

Paired differences over the 25 folds use the corrected resampled t-test (24 degrees of freedom). Only the four contrasts of the frozen family (accuracy before the gate against B4, the VLM, B3 and B1) are confirmatory, with Holm's correction; every other test in this appendix is descriptive and uncorrected.

**Table A1a.** Overall measures, decision model minus comparator.

| Comparison | Difference, points [95% CI] | t (df 24) | p | Status |
|---|---|---|---|---|
| B4: accuracy before gate | -0.8 [-3.5, +1.9] | -0.62 | 0.541 | confirmatory (Holm, below) |
| B4: accuracy after gate | -8.7 [-17.7, +0.4] | -1.98 | 0.060 | descriptive |
| B4: macro-F1 after gate | -2.9 [-15.0, +9.2] | -0.49 | 0.627 | descriptive |
| B4: approval precision | +1.2 [-2.7, +5.0] | +0.62 | 0.538 | descriptive |
| B4, tuned: accuracy before gate | -1.0 [-3.4, +1.5] | -0.81 | 0.424 | descriptive |
| B4, tuned: accuracy after gate | -6.8 [-15.7, +2.2] | -1.56 | 0.132 | descriptive |
| B4, tuned: macro-F1 after gate | -1.9 [-13.7, +9.9] | -0.33 | 0.741 | descriptive |
| B4, tuned: approval precision | +0.7 [-3.3, +4.6] | +0.35 | 0.728 | descriptive |
| Generative VLM: accuracy before gate | +3.6 [+0.4, +6.8] | +2.32 | 0.029 | confirmatory (Holm, below) |
| Generative VLM: accuracy after gate | -3.6 [-12.3, +5.2] | -0.84 | 0.410 | descriptive |
| Generative VLM: macro-F1 after gate | +0.7 [-10.9, +12.2] | +0.12 | 0.906 | descriptive |
| Generative VLM: approval precision | +3.3 [+0.7, +5.9] | +2.60 | 0.016 | descriptive |
| Text rule: accuracy before gate | -0.0 [-2.6, +2.6] | -0.01 | 0.990 | descriptive |
| Text rule: accuracy after gate | -19.6 [-28.7, -10.4] | -4.39 | <0.001 | descriptive |
| Text rule: macro-F1 after gate | -16.4 [-28.7, -4.1] | -2.76 | 0.011 | descriptive |
| Text rule: approval precision | +4.2 [+0.8, +7.6] | +2.57 | 0.017 | descriptive |

**Table A1b.** Two one-sided tests (TOST), decision model minus B4.

| Measure | Margin | Mean difference | 90% CI | TOST p |
|---|---|---|---|---|
| Accuracy before gate | ±3 points | -0.8 | [-3.0, +1.4] | 0.050 |
| Accuracy after gate | ±3 points | -8.7 | [-16.1, -1.2] | 0.896 |
| Accuracy before gate | ±5 points | -0.8 | [-3.0, +1.4] | 0.002 |
| Accuracy after gate | ±5 points | -8.7 | [-16.1, -1.2] | 0.794 |

**Table A1c.** Holm correction over the frozen family of four contrasts (accuracy before the gate).

| Contrast | p | Holm-adjusted p |
|---|---|---|
| Decision model - B4 | 0.541 | 0.541 |
| Decision model - VLM | 0.029 | 0.059 |
| Decision model - B3 | <0.001 | <0.001 |
| Decision model - B1 | <0.001 | <0.001 |

**Table A1d.** Single-input baselines and the generic-question variant (cross-validation, as frozen).

| System | Accuracy | Macro-F1 | ECE | Misrouting cost | Straight-through |
|---|---|---|---|---|---|
| B1, text only (logistic regression) | 0.771 | 0.634 | 0.054 | 0.656 | 0.01 |
| B2, numbers only (XGBoost) | 0.608 | 0.511 | 0.127 | 0.650 | 0.00 |
| B3, image only (logistic regression) | 0.622 | 0.458 | 0.061 | 0.653 | 0.00 |
| Decision model, generic questions | 0.700 | 0.598 | 0.064 | 0.636 | 0.12 |

**Table A1e.** Accuracy by stratum of true reason. Before the gate is the analysed measure; after-gate values are shown for completeness but mostly reflect each stratum's class mix, because a referral is correct for refer-class claims, and are not interpreted.

| System | Approvable (500), before gate | Appraisal (95), before gate | Paperwork trigger (195), before gate | Photo trigger (210), before gate | Approvable (500), after gate | Appraisal (95), after gate | Paperwork trigger (195), after gate | Photo trigger (210), after gate |
|---|---|---|---|---|---|---|---|---|
| Decision model | 0.950 | 0.800 | 0.745 | 0.652 | 0.563 | 0.985 | 0.845 | 0.461 |
| B4 | 0.993 | 0.725 | 0.872 | 0.496 | 0.775 | 0.986 | 0.845 | 0.363 |
| B4, tuned | 0.991 | 0.723 | 0.867 | 0.512 | 0.727 | 0.988 | 0.848 | 0.382 |
| Generative VLM | 0.926 | 0.775 | 0.739 | 0.554 | 0.684 | 0.991 | 0.841 | 0.342 |
| Text rule | 1.000 | 1.000 | 1.000 | 0.199 | 1.000 | 1.000 | 1.000 | 0.199 |

**Table A1f.** Stratum differences before the gate, decision model minus comparator (descriptive).

| Comparison | Difference, points [95% CI] | t (df 24) | p | Status |
|---|---|---|---|---|
| B4: Approvable (500) | -4.4 [-6.8, -1.9] | -3.63 | 0.001 | descriptive |
| B4: Appraisal (95) | +7.5 [-4.3, +19.3] | +1.31 | 0.202 | descriptive |
| B4: Paperwork trigger (195) | -12.7 [-21.2, -4.2] | -3.08 | 0.005 | descriptive |
| B4: Photo trigger (210) | +15.6 [+4.1, +27.1] | +2.80 | 0.010 | descriptive |
| B4, tuned: Approvable (500) | -4.2 [-6.4, -1.9] | -3.76 | <0.001 | descriptive |
| B4, tuned: Appraisal (95) | +7.7 [-2.9, +18.3] | +1.49 | 0.149 | descriptive |
| B4, tuned: Paperwork trigger (195) | -12.3 [-20.0, -4.6] | -3.30 | 0.003 | descriptive |
| B4, tuned: Photo trigger (210) | +13.9 [+3.1, +24.7] | +2.67 | 0.014 | descriptive |
| Generative VLM: Approvable (500) | +2.3 [-1.7, +6.4] | +1.19 | 0.244 | descriptive |
| Generative VLM: Appraisal (95) | +2.4 [-10.9, +15.8] | +0.37 | 0.711 | descriptive |
| Generative VLM: Paperwork trigger (195) | +0.6 [-7.0, +8.1] | +0.15 | 0.878 | descriptive |
| Generative VLM: Photo trigger (210) | +9.8 [+0.8, +18.8] | +2.25 | 0.034 | descriptive |
| Text rule: Approvable (500) | -5.0 [-7.3, -2.7] | -4.52 | <0.001 | descriptive |
| Text rule: Appraisal (95) | -20.0 [-29.7, -10.3] | -4.27 | <0.001 | descriptive |
| Text rule: Paperwork trigger (195) | -25.5 [-32.9, -18.1] | -7.12 | <0.001 | descriptive |
| Text rule: Photo trigger (210) | +45.2 [+35.3, +55.2] | +9.36 | <0.001 | descriptive |

On approvable claims the decision model predicted approval for 95.0%, audit for 1.1% and referral for 3.9% (B4: 99.3%, 0.2% and 0.4%). Within the paperwork-trigger stratum: theft 1.00 (B4 1.00), total loss 1.00 (1.00), inflated amount 0.39 (0.83), liability unclear 0.56 (0.73).

Why the text rule is exact on three strata: it applies the policy's clauses to the text and figures and assumes the photograph fits. The paperwork triggers are those clauses. Approvable and appraisal claims carry, by construction, a photograph that fits the report (otherwise a photo trigger would have fired), so the rule's assumption is true for every one of them. It fails only where the photograph decides.

**Fixed split against cross-validation (REV-3).** The fixed split differs from a cross-validation fold in three ways: the combiner is trained on 600 claims rather than about 800; C is chosen on a 200-claim validation set (it chose C = 10, as in cross-validation); and τ is chosen on that validation set, which does not affect accuracy before the gate. On the fixed split the decision model scored 0.780 and B4 0.865 (-8.5 points). The cross-validation models, scored on the same 200 test claims, gave 0.797 and 0.848 (-5.1 points), inside the range of the 25 folds. About 5 of the 8.5 points therefore come from which claims are in the test set; we attribute the rest, by elimination, to the variability of a single fit. Training size is unlikely to explain it: B4 gains more than the decision model from extra claims (Figure 3), so training on 600 rather than 800 claims should, if anything, narrow B4's lead. On these 200 claims the photo-trigger advantage did not appear. Fixed-split accuracy by stratum, decision model / B4: approvable 0.910 / 1.000; appraisal 0.684 / 0.684; paperwork trigger 0.692 / 0.872; photo trigger 0.595 / 0.619 (photo trigger n = 42). Figure A1 places the fixed split and this check among the 25 fold-level differences.

![**Figure A1.** Accuracy difference before the gate, decision model minus B4: the 25 cross-validation folds (dashed line: mean), the fixed split, and the cross-validation models scored on the fixed split's 200 test claims.](../figures/figA1_fold_diffs.png)

Fold-level differences (points): -3.5, -4.5, +1.5, +0.0, -3.0, +4.0, -1.5, +2.5, -2.0, -4.0, +0.5, -0.5, -6.5, +1.5, +1.0, -2.5, -0.5, +1.5, +1.0, -1.5, -2.0, +0.5, -1.0, -1.0, +0.0.

## A2. Wrong approvals at matched straight-through rates (post hoc)

Approvals are ranked by approval probability among predicted approvals, and each router approves exactly the stated share of claims. Entries are wrong approvals per 100 claims (mean over folds).

| System | 5% approved | 10% approved | 15% approved | 20% approved | 25% approved | 30% approved | 35% approved | 40% approved | 45% approved |
|---|---|---|---|---|---|---|---|---|---|
| Decision model | 0.18 | 0.20 | 0.26 | 0.46 | 0.78 | 1.38 | 1.98 | 2.68 | 3.80 |
| B4 | 0.06 | 0.08 | 0.32 | 0.60 | 0.88 | 1.16 | 1.54 | 2.18 | 2.82 |
| B4, tuned | 0.06 | 0.14 | 0.34 | 0.52 | 0.80 | 1.16 | 1.54 | 2.12 | 2.64 |
| Generative VLM | 0.48 | 1.12 | 1.52 | 1.70 | 1.72 | 2.02 | 2.44 | 3.46 | 4.40 |

Wrong approvals after the gate at each system's own threshold, total over the five folds of each cross-validation repeat (1,000 claims): Decision model 9, 17, 17, 21, 14; B4 24, 28, 20, 27, 20; B4, tuned 19, 19, 20, 23, 21; Generative VLM 28, 32, 29, 29, 29. The decision model's totals vary most between repeats, so one pass can differ widely from the mean of 3.12 per fold.

![**Figure A2.** Wrong approvals per 100 claims when each router approves the same share of claims without a person (risk–coverage).](../figures/figA2_risk_coverage.png)

Paired differences, decision model minus comparator (descriptive):

| Comparison | Difference per 100 claims [95% CI] | t (df 24) | p |
|---|---|---|---|
| B4, 5% approved | +0.12 [-0.21, +0.45] | +0.75 | 0.463 |
| B4, 10% approved | +0.12 [-0.21, +0.45] | +0.75 | 0.463 |
| B4, 15% approved | -0.06 [-0.60, +0.48] | -0.23 | 0.820 |
| B4, 20% approved | -0.14 [-0.83, +0.55] | -0.42 | 0.681 |
| B4, 25% approved | -0.10 [-0.90, +0.70] | -0.26 | 0.800 |
| B4, 30% approved | +0.22 [-0.60, +1.04] | +0.56 | 0.583 |
| B4, 35% approved | +0.44 [-0.64, +1.52] | +0.84 | 0.408 |
| B4, 40% approved | +0.50 [-0.49, +1.49] | +1.04 | 0.306 |
| B4, 45% approved | +0.98 [+0.25, +1.70] | +2.79 | 0.010 |
| B4, tuned, 5% approved | +0.12 [-0.21, +0.45] | +0.75 | 0.463 |
| B4, tuned, 10% approved | +0.06 [-0.31, +0.43] | +0.33 | 0.742 |
| B4, tuned, 15% approved | -0.08 [-0.55, +0.39] | -0.35 | 0.729 |
| B4, tuned, 20% approved | -0.06 [-0.62, +0.50] | -0.22 | 0.830 |
| B4, tuned, 25% approved | -0.02 [-0.80, +0.76] | -0.05 | 0.960 |
| B4, tuned, 30% approved | +0.22 [-0.58, +1.02] | +0.57 | 0.575 |
| B4, tuned, 35% approved | +0.44 [-0.69, +1.57] | +0.81 | 0.428 |
| B4, tuned, 40% approved | +0.56 [-0.46, +1.58] | +1.14 | 0.267 |
| B4, tuned, 45% approved | +1.16 [+0.35, +1.97] | +2.95 | 0.007 |
| Generative VLM, 5% approved | -0.30 [-0.83, +0.23] | -1.17 | 0.254 |
| Generative VLM, 10% approved | -0.92 [-1.60, -0.25] | -2.81 | 0.010 |
| Generative VLM, 15% approved | -1.26 [-1.96, -0.56] | -3.70 | 0.001 |
| Generative VLM, 20% approved | -1.24 [-1.91, -0.58] | -3.85 | <0.001 |
| Generative VLM, 25% approved | -0.94 [-1.61, -0.27] | -2.90 | 0.008 |
| Generative VLM, 30% approved | -0.64 [-1.23, -0.05] | -2.24 | 0.035 |
| Generative VLM, 35% approved | -0.46 [-1.23, +0.31] | -1.24 | 0.227 |
| Generative VLM, 40% approved | -0.78 [-1.52, -0.04] | -2.19 | 0.039 |
| Generative VLM, 45% approved | -0.60 [-1.45, +0.25] | -1.46 | 0.158 |

## A3. Calibration on equal footing (post hoc)

ECE is the top-label expected calibration error over 10 equal-width confidence bins. 'recal' is a multinomial logistic recalibration of each system's log-probabilities, fitted in every outer fold on that fold's cross-fitted training predictions only and then applied to the held-out fold, so no test claim is used to recalibrate. The threshold τ is re-chosen on the recalibrated training predictions. Differences are descriptive.

| System | Accuracy | ECE | Brier | Log loss | Misrouting cost | Straight-through | Wrong approvals per fold |
|---|---|---|---|---|---|---|---|
| S-policy [raw] | 0.832 | 0.044 | 0.240 | 0.407 | 0.512 | 0.30 | 3.1 |
| S-policy [recal] | 0.836 | 0.049 | 0.238 | 0.402 | 0.545 | 0.32 | 4.0 |
| B4 [raw] | 0.840 | 0.066 | 0.237 | 0.412 | 0.495 | 0.41 | 4.8 |
| B4 [recal] | 0.848 | 0.048 | 0.219 | 0.366 | 0.500 | 0.39 | 4.4 |
| B4T [raw] | 0.841 | 0.058 | 0.234 | 0.401 | 0.483 | 0.38 | 4.1 |
| B4T [recal] | 0.846 | 0.049 | 0.222 | 0.371 | 0.495 | 0.36 | 3.9 |
| VLM [raw] | 0.796 | 0.058 | 0.280 | 0.461 | 0.597 | 0.37 | 5.9 |
| VLM [recal] | 0.807 | 0.056 | 0.278 | 0.461 | 0.597 | 0.37 | 5.8 |

| Comparison | Difference [95% CI] | t (df 24) | p |
|---|---|---|---|
| Decision model - B4 [raw] (ece) | -0.0226 [-0.0459, +0.0007] | -2.00 | 0.057 |
| Decision model - B4 [raw] (brier) | +0.0034 [-0.0269, +0.0336] | +0.23 | 0.820 |
| Decision model - B4 [raw] (logloss) | -0.0046 [-0.0494, +0.0402] | -0.21 | 0.833 |
| Decision model - B4 [raw] (cost) | +0.0171 [-0.1009, +0.1352] | +0.30 | 0.767 |
| Decision model - B4 [raw] (acc) | -0.0080 [-0.0345, +0.0186] | -0.62 | 0.541 |
| Decision model - B4 [recal] (ece) | +0.0005 [-0.0198, +0.0208] | +0.05 | 0.958 |
| Decision model - B4 [recal] (brier) | +0.0192 [-0.0078, +0.0461] | +1.47 | 0.155 |
| Decision model - B4 [recal] (logloss) | +0.0360 [-0.0021, +0.0740] | +1.95 | 0.063 |
| Decision model - B4 [recal] (cost) | +0.0442 [-0.0637, +0.1521] | +0.85 | 0.406 |
| Decision model - B4 [recal] (acc) | -0.0124 [-0.0385, +0.0137] | -0.98 | 0.337 |
| Decision model - B4T [raw] (ece) | -0.0139 [-0.0371, +0.0093] | -1.24 | 0.228 |
| Decision model - B4T [raw] (brier) | +0.0063 [-0.0239, +0.0364] | +0.43 | 0.671 |
| Decision model - B4T [raw] (logloss) | +0.0055 [-0.0374, +0.0485] | +0.27 | 0.792 |
| Decision model - B4T [raw] (cost) | +0.0293 [-0.0796, +0.1382] | +0.55 | 0.584 |
| Decision model - B4T [raw] (acc) | -0.0096 [-0.0339, +0.0147] | -0.81 | 0.424 |
| Decision model - B4T [recal] (ece) | -0.0008 [-0.0213, +0.0198] | -0.08 | 0.939 |
| Decision model - B4T [recal] (brier) | +0.0167 [-0.0114, +0.0448] | +1.23 | 0.231 |
| Decision model - B4T [recal] (logloss) | +0.0308 [-0.0103, +0.0720] | +1.55 | 0.135 |
| Decision model - B4T [recal] (cost) | +0.0496 [-0.0692, +0.1684] | +0.86 | 0.397 |
| Decision model - B4T [recal] (acc) | -0.0096 [-0.0352, +0.0160] | -0.77 | 0.448 |
| Decision model - VLM [raw] (ece) | -0.0139 [-0.0298, +0.0020] | -1.81 | 0.083 |
| Decision model - VLM [raw] (brier) | -0.0398 [-0.0583, -0.0214] | -4.46 | <0.001 |
| Decision model - VLM [raw] (logloss) | -0.0538 [-0.0770, -0.0305] | -4.78 | <0.001 |
| Decision model - VLM [raw] (cost) | -0.0851 [-0.1844, +0.0143] | -1.77 | 0.090 |
| Decision model - VLM [raw] (acc) | +0.0359 [+0.0039, +0.0679] | +2.32 | 0.029 |
| Decision model - VLM [recal] (ece) | -0.0073 [-0.0288, +0.0142] | -0.70 | 0.489 |
| Decision model - VLM [recal] (brier) | -0.0398 [-0.0594, -0.0202] | -4.19 | <0.001 |
| Decision model - VLM [recal] (logloss) | -0.0593 [-0.0853, -0.0333] | -4.70 | <0.001 |
| Decision model - VLM [recal] (cost) | -0.0521 [-0.1533, +0.0492] | -1.06 | 0.299 |
| Decision model - VLM [recal] (acc) | +0.0286 [-0.0029, +0.0600] | +1.87 | 0.073 |

## A4. Economics: robustness summary and all cells (post hoc)

Assumptions. An audit costs two human touches and is assumed to catch every non-approvable claim it examines (full recovery); a lower recovery rate would act like a reviewer miss rate on the audit route, which we did not model. The handling-cost range (h from 0.25 to 2 in units of the wrong-approval cost; US$100 to US$800 per touch in the money version) is illustrative, not calibrated to any insurer's loss-adjustment expense. Review capacity is outside the cost model: every referral is assumed to be handled. The cell counts in Table A4a are descriptive; with many cells some intervals will exclude zero by chance, and no correction for multiplicity across cells was applied. The mixes 70/10/20 and 80/5/15 are illustrative alternatives with more approvable claims than the benchmark, not estimates of any market.

Figure 2 shows a few small negative savings (−1 to −2%). They arise because τ is chosen on training predictions and the chosen threshold does not always carry over to the test fold; referring every claim is one of the thresholds available, so in-sample the saving cannot be negative.


**Table A4a.** Robustness of the economics (post hoc). For each cost model, the number of grid cells at wrong-approval cost ratios c_fa/h of 15 to 20 (four cells) and of 25 or more (ten cells) in which a router's saving over referring every claim is clearly positive (95% interval above zero), and in which the decision model's saving is clearly higher or lower than B4's (paired corrected t-test). Thresholds are re-chosen in every cell under that cell's costs.

| Cost model | Ratio band | Decision model saves | B4 saves | B4, tuned, saves | VLM saves | Text rule saves | Decision model > B4 | Decision model < B4 |
|---|---|---|---|---|---|---|---|---|
| As in Section 4.5 (benchmark mix 50/15/35) | 15–20 | 4/4 | 0/4 | 0/4 | 0/4 | 0/4 | 1/4 | 0/4 |
| As in Section 4.5 (benchmark mix 50/15/35) | ≥25 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 |
| Audit surcharge proportional to h | 15–20 | 4/4 | 0/4 | 0/4 | 0/4 | 0/4 | 3/4 | 0/4 |
| Audit surcharge proportional to h | ≥25 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 |
| Reviewers miss 10% of non-approvable referrals | 15–20 | 4/4 | 0/4 | 1/4 | 0/4 | 0/4 | 1/4 | 0/4 |
| Reviewers miss 10% of non-approvable referrals | ≥25 | 1/10 | 0/10 | 0/10 | 0/10 | 0/10 | 1/10 | 0/10 |
| Reviewers miss 20% | 15–20 | 1/4 | 1/4 | 1/4 | 0/4 | 0/4 | 0/4 | 0/4 |
| Reviewers miss 20% | ≥25 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 |
| Claimant delay cost 0.5h per delayed approvable claim | 15–20 | 4/4 | 1/4 | 1/4 | 0/4 | 0/4 | 0/4 | 0/4 |
| Claimant delay cost 0.5h per delayed approvable claim | ≥25 | 2/10 | 0/10 | 0/10 | 0/10 | 0/10 | 1/10 | 0/10 |
| Delay 0.5h and 10% reviewer misses | 15–20 | 4/4 | 4/4 | 4/4 | 1/4 | 1/4 | 0/4 | 0/4 |
| Delay 0.5h and 10% reviewer misses | ≥25 | 4/10 | 0/10 | 0/10 | 0/10 | 0/10 | 3/10 | 0/10 |
| Claim mix 70/10/20 | 15–20 | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 | 0/4 | 0/4 |
| Claim mix 70/10/20 | ≥25 | 5/10 | 1/10 | 2/10 | 0/10 | 0/10 | 0/10 | 0/10 |
| Claim mix 80/5/15 | 15–20 | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 | 0/4 | 4/4 |
| Claim mix 80/5/15 | ≥25 | 6/10 | 4/10 | 4/10 | 2/10 | 2/10 | 0/10 | 0/10 |
| Mix 80/5/15 with delay and misses | 15–20 | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 | 0/4 | 4/4 |
| Mix 80/5/15 with delay and misses | ≥25 | 8/10 | 6/10 | 7/10 | 5/10 | 5/10 | 1/10 | 0/10 |

Saving over referring every claim (%, mean [95% CI]) and paired difference decision model minus B4.

| Variant | Mix | c_fa | h | Decision model | B4 | B4, tuned | VLM | Text rule | DM − B4 |
|---|---|---|---|---|---|---|---|---|---|
| base | benchmark | 5 | 0.25 | +8.6 [+0.4, +16.9] | -1.7 [-11.1, +7.7] | -1.8 [-14.2, +10.6] | +0.1 [-0.2, +0.3] | -44.2 [-63.3, -25.1] | +10.3 [-1.7, +22.3] |
| base | benchmark | 5 | 0.5 | +12.3 [+4.6, +20.0] | +16.3 [+6.6, +26.0] | +16.9 [+9.3, +24.5] | +8.2 [+0.6, +15.9] | +3.8 [-4.9, +12.5] | -4.0 [-15.1, +7.1] |
| base | benchmark | 5 | 1.0 | +21.1 [+16.1, +26.1] | +29.6 [+24.0, +35.3] | +28.7 [+23.7, +33.8] | +22.0 [+18.3, +25.6] | +27.8 [+24.2, +31.4] | -8.5 [-14.1, -3.0] |
| base | benchmark | 5 | 2.0 | +28.2 [+25.1, +31.4] | +37.6 [+34.6, +40.6] | +36.6 [+33.7, +39.6] | +29.0 [+26.0, +32.1] | +39.8 [+38.7, +40.9] | -9.4 [-13.6, -5.1] |
| base | benchmark | 10 | 0.25 | -0.2 [-4.7, +4.4] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [-0.1, +0.1] | -140.2 [-180.1, -100.3] | -0.2 [-4.7, +4.4] |
| base | benchmark | 10 | 0.5 | +9.4 [+1.6, +17.2] | -1.7 [-11.1, +7.7] | -1.8 [-14.2, +10.6] | +0.1 [-0.2, +0.3] | -44.2 [-63.3, -25.1] | +11.1 [-0.4, +22.6] |
| base | benchmark | 10 | 1.0 | +12.7 [+5.1, +20.3] | +16.3 [+6.6, +26.0] | +16.9 [+9.3, +24.5] | +8.3 [+0.6, +16.0] | +3.8 [-4.9, +12.5] | -3.6 [-14.7, +7.5] |
| base | benchmark | 10 | 2.0 | +21.3 [+16.3, +26.3] | +29.6 [+24.0, +35.3] | +28.7 [+23.7, +33.8] | +22.0 [+18.2, +25.7] | +27.8 [+24.2, +31.4] | -8.4 [-13.8, -2.9] |
| base | benchmark | 20 | 0.25 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [-0.1, +0.1] | -332.2 [-413.7, -250.7] | +0.0 [+0.0, +0.0] |
| base | benchmark | 20 | 0.5 | +0.5 [-4.9, +5.9] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [-0.1, +0.1] | -140.2 [-180.1, -100.3] | +0.5 [-4.9, +5.9] |
| base | benchmark | 20 | 1.0 | +9.8 [+2.1, +17.5] | -1.7 [-11.1, +7.7] | -1.8 [-14.2, +10.6] | +0.1 [-0.2, +0.3] | -44.2 [-63.3, -25.1] | +11.5 [+0.1, +22.9] |
| base | benchmark | 20 | 2.0 | +12.9 [+5.3, +20.5] | +16.3 [+6.6, +26.0] | +16.9 [+9.3, +24.5] | +8.4 [+0.7, +16.0] | +3.8 [-4.9, +12.5] | -3.4 [-14.5, +7.8] |
| base | benchmark | 30 | 0.25 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [-0.1, +0.1] | -524.2 [-647.4, -401.1] | +0.0 [+0.0, +0.0] |
| base | benchmark | 30 | 0.5 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [-0.1, +0.1] | -236.2 [-296.9, -175.5] | +0.0 [+0.0, +0.0] |
| base | benchmark | 30 | 1.0 | +4.4 [-5.5, +14.2] | +0.0 [+0.0, +0.0] | -3.6 [-16.2, +9.1] | +0.0 [-0.1, +0.1] | -92.2 [-121.7, -62.7] | +4.4 [-5.5, +14.2] |
| base | benchmark | 30 | 2.0 | +12.2 [+6.3, +18.1] | +3.0 [-10.5, +16.5] | +7.6 [-5.1, +20.2] | -1.6 [-7.9, +4.7] | -20.2 [-34.1, -6.3] | +9.2 [-6.3, +24.7] |
| base | benchmark | 50 | 0.25 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [-0.1, +0.1] | -908.3 [-1114.6, -701.9] | +0.0 [+0.0, +0.0] |
| base | benchmark | 50 | 0.5 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [-0.1, +0.1] | -428.2 [-530.5, -325.9] | +0.0 [+0.0, +0.0] |
| base | benchmark | 50 | 1.0 | -1.2 [-6.2, +3.8] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [-0.1, +0.1] | -188.2 [-238.5, -137.9] | -1.2 [-6.2, +3.8] |
| base | benchmark | 50 | 2.0 | +7.8 [-1.8, +17.4] | +0.0 [+0.0, +0.0] | -2.1 [-11.4, +7.2] | +0.1 [-0.2, +0.3] | -68.2 [-92.5, -43.9] | +7.8 [-1.8, +17.4] |
| base | mix_70_10_20 | 5 | 0.25 | +16.8 [+5.2, +28.3] | +26.9 [+14.2, +39.5] | +27.4 [+18.3, +36.6] | +16.0 [+7.0, +25.1] | +15.9 [+5.1, +26.7] | -10.1 [-23.9, +3.8] |
| base | mix_70_10_20 | 5 | 0.5 | +33.7 [+26.1, +41.2] | +44.3 [+37.4, +51.2] | +43.9 [+37.8, +50.0] | +32.4 [+27.1, +37.6] | +43.3 [+38.4, +48.2] | -10.7 [-18.0, -3.4] |
| base | mix_70_10_20 | 5 | 1.0 | +43.4 [+38.7, +48.0] | +54.0 [+50.2, +57.9] | +54.0 [+50.2, +57.9] | +41.0 [+36.6, +45.5] | +57.0 [+55.1, +59.0] | -10.7 [-15.7, -5.6] |
| base | mix_70_10_20 | 5 | 2.0 | +50.2 [+46.5, +53.9] | +59.7 [+57.5, +62.0] | +59.6 [+57.0, +62.2] | +49.1 [+44.2, +53.9] | +63.9 [+63.3, +64.5] | -9.5 [-13.3, -5.7] |
| base | mix_70_10_20 | 10 | 0.25 | +14.6 [+4.8, +24.5] | -0.2 [-17.0, +16.6] | +1.7 [-16.4, +19.8] | +0.1 [-0.3, +0.4] | -39.0 [-61.6, -16.3] | +14.8 [-3.6, +33.2] |
| base | mix_70_10_20 | 10 | 0.5 | +17.7 [+6.3, +29.1] | +26.9 [+14.2, +39.5] | +27.4 [+18.3, +36.6] | +16.3 [+7.3, +25.2] | +15.9 [+5.1, +26.7] | -9.1 [-23.2, +4.9] |
| base | mix_70_10_20 | 10 | 1.0 | +34.3 [+27.3, +41.3] | +44.3 [+37.4, +51.2] | +43.9 [+37.8, +50.0] | +32.4 [+27.3, +37.5] | +43.3 [+38.4, +48.2] | -10.0 [-16.7, -3.3] |
| base | mix_70_10_20 | 10 | 2.0 | +43.2 [+38.4, +48.0] | +54.0 [+50.2, +57.9] | +54.0 [+50.2, +57.9] | +42.6 [+37.8, +47.5] | +57.0 [+55.1, +59.0] | -10.8 [-15.8, -5.8] |
| base | mix_70_10_20 | 20 | 0.25 | +1.9 [-11.4, +15.2] | +0.0 [+0.0, +0.0] | -6.7 [-28.0, +14.5] | +0.0 [-0.1, +0.2] | -148.7 [-195.0, -102.3] | +1.9 [-11.4, +15.2] |
| base | mix_70_10_20 | 20 | 0.5 | +15.7 [+6.7, +24.8] | -0.2 [-17.0, +16.6] | +1.7 [-16.4, +19.8] | +0.1 [-0.3, +0.4] | -39.0 [-61.6, -16.3] | +15.9 [-2.5, +34.4] |
| base | mix_70_10_20 | 20 | 1.0 | +18.3 [+7.0, +29.5] | +26.9 [+14.2, +39.5] | +27.4 [+18.3, +36.6] | +16.4 [+7.4, +25.3] | +15.9 [+5.1, +26.7] | -8.6 [-22.6, +5.4] |
| base | mix_70_10_20 | 20 | 2.0 | +34.7 [+27.8, +41.5] | +44.3 [+37.4, +51.2] | +43.9 [+37.8, +50.0] | +32.4 [+27.3, +37.5] | +43.3 [+38.4, +48.2] | -9.7 [-16.2, -3.2] |
| base | mix_70_10_20 | 30 | 0.25 | -0.7 [-4.8, +3.3] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [-0.1, +0.2] | -258.4 [-328.5, -188.3] | -0.7 [-4.8, +3.3] |
| base | mix_70_10_20 | 30 | 0.5 | +10.8 [-2.3, +24.0] | +0.0 [+0.0, +0.0] | -3.0 [-16.2, +10.2] | +0.1 [-0.3, +0.4] | -93.8 [-128.3, -59.3] | +10.8 [-2.3, +24.0] |
| base | mix_70_10_20 | 30 | 1.0 | +18.8 [+11.8, +25.9] | +13.8 [-3.5, +31.0] | +15.9 [+2.1, +29.7] | -3.5 [-12.6, +5.7] | -11.5 [-28.3, +5.2] | +5.1 [-15.1, +25.2] |
| base | mix_70_10_20 | 30 | 2.0 | +26.3 [+16.7, +36.0] | +34.7 [+25.4, +44.0] | +34.4 [+26.2, +42.6] | +24.3 [+17.5, +31.1] | +29.6 [+21.8, +37.5] | -8.3 [-18.1, +1.5] |
| base | mix_70_10_20 | 50 | 0.25 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [-0.1, +0.2] | -477.8 [-595.3, -360.3] | +0.0 [+0.0, +0.0] |
| base | mix_70_10_20 | 50 | 0.5 | +0.7 [-7.1, +8.5] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [-0.1, +0.2] | -203.5 [-261.8, -145.3] | +0.7 [-7.1, +8.5] |
| base | mix_70_10_20 | 50 | 1.0 | +13.8 [+2.8, +24.8] | -2.5 [-16.6, +11.5] | -1.3 [-12.7, +10.1] | +0.1 [-0.3, +0.4] | -66.4 [-95.0, -37.8] | +16.3 [-0.2, +32.8] |
| base | mix_70_10_20 | 50 | 2.0 | +17.5 [+6.1, +28.9] | +20.6 [+6.0, +35.3] | +21.8 [+10.3, +33.4] | +8.4 [-3.0, +19.8] | +2.2 [-11.6, +15.9] | -3.1 [-21.0, +14.7] |
| base | mix_80_5_15 | 5 | 0.25 | +32.2 [+19.5, +44.9] | +45.3 [+35.0, +55.5] | +44.1 [+36.5, +51.6] | +31.0 [+23.2, +38.8] | +39.9 [+31.7, +48.1] | -13.0 [-25.0, -1.1] |
| base | mix_80_5_15 | 5 | 0.5 | +46.7 [+40.0, +53.5] | +58.8 [+53.1, +64.4] | +59.0 [+53.4, +64.6] | +42.4 [+36.0, +48.8] | +60.5 [+56.7, +64.2] | -12.0 [-19.3, -4.8] |
| base | mix_80_5_15 | 5 | 1.0 | +56.1 [+49.7, +62.5] | +67.0 [+63.8, +70.3] | +67.3 [+63.3, +71.2] | +54.0 [+48.1, +59.9] | +70.8 [+69.2, +72.3] | -10.9 [-16.5, -5.3] |
| base | mix_80_5_15 | 5 | 2.0 | +64.4 [+60.5, +68.3] | +72.3 [+70.4, +74.2] | +71.4 [+68.7, +74.1] | +62.9 [+58.2, +67.5] | +75.9 [+75.4, +76.4] | -7.9 [-11.5, -4.3] |
| base | mix_80_5_15 | 10 | 0.25 | +17.1 [+2.4, +31.9] | +22.4 [+5.1, +39.7] | +23.8 [+10.9, +36.8] | +6.9 [-7.0, +20.7] | -1.2 [-18.3, +15.8] | -5.3 [-25.9, +15.4] |
| base | mix_80_5_15 | 10 | 0.5 | +34.4 [+24.0, +44.9] | +45.3 [+35.0, +55.5] | +44.1 [+36.5, +51.6] | +31.1 [+23.7, +38.6] | +39.9 [+31.7, +48.1] | -10.8 [-20.2, -1.5] |
| base | mix_80_5_15 | 10 | 1.0 | +47.5 [+41.7, +53.3] | +58.8 [+53.1, +64.4] | +59.0 [+53.4, +64.6] | +44.1 [+38.2, +49.9] | +60.5 [+56.7, +64.2] | -11.3 [-17.7, -4.8] |
| base | mix_80_5_15 | 10 | 2.0 | +57.2 [+52.5, +61.9] | +67.1 [+63.9, +70.3] | +67.1 [+63.3, +71.0] | +55.1 [+50.2, +60.1] | +70.8 [+69.2, +72.3] | -9.9 [-13.9, -5.9] |
| base | mix_80_5_15 | 20 | 0.25 | +13.4 [-0.5, +27.3] | +0.0 [+0.0, +0.0] | -2.1 [-15.1, +10.9] | +0.1 [-0.3, +0.5] | -83.5 [-118.3, -48.7] | +13.4 [-0.5, +27.3] |
| base | mix_80_5_15 | 20 | 0.5 | +18.4 [+4.3, +32.5] | +22.4 [+5.1, +39.7] | +23.8 [+10.9, +36.8] | +7.2 [-6.6, +21.0] | -1.2 [-18.3, +15.8] | -4.0 [-24.5, +16.5] |
| base | mix_80_5_15 | 20 | 1.0 | +35.5 [+25.2, +45.8] | +45.3 [+35.0, +55.5] | +44.1 [+36.5, +51.6] | +31.2 [+23.7, +38.7] | +39.9 [+31.7, +48.1] | -9.8 [-18.4, -1.1] |
| base | mix_80_5_15 | 20 | 2.0 | +47.5 [+41.4, +53.6] | +58.8 [+53.1, +64.4] | +59.0 [+53.4, +64.6] | +46.4 [+40.8, +52.0] | +60.5 [+56.7, +64.2] | -11.3 [-17.7, -4.9] |
| base | mix_80_5_15 | 30 | 0.25 | +3.4 [-12.5, +19.4] | +0.0 [+0.0, +0.0] | -7.1 [-29.1, +15.0] | +0.0 [-0.1, +0.2] | -165.8 [-218.4, -113.2] | +3.4 [-12.5, +19.4] |
| base | mix_80_5_15 | 30 | 0.5 | +18.5 [+8.4, +28.6] | +2.5 [-17.3, +22.3] | +4.0 [-15.0, +23.0] | +0.1 [-0.3, +0.5] | -42.4 [-68.3, -16.4] | +15.9 [-6.6, +38.5] |
| base | mix_80_5_15 | 30 | 1.0 | +23.6 [+9.9, +37.3] | +31.8 [+17.6, +46.0] | +32.9 [+23.1, +42.8] | +19.1 [+8.8, +29.4] | +19.3 [+6.7, +32.0] | -8.3 [-22.0, +5.5] |
| base | mix_80_5_15 | 30 | 2.0 | +41.9 [+34.4, +49.5] | +52.1 [+44.5, +59.7] | +51.3 [+43.4, +59.2] | +35.9 [+29.7, +42.2] | +50.2 [+44.2, +56.2] | -10.2 [-16.7, -3.6] |
| base | mix_80_5_15 | 50 | 0.25 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [-0.1, +0.2] | -330.3 [-418.5, -242.2] | +0.0 [+0.0, +0.0] |
| base | mix_80_5_15 | 50 | 0.5 | +11.2 [-5.1, +27.5] | +0.0 [+0.0, +0.0] | -4.0 [-20.1, +12.2] | +0.1 [-0.3, +0.5] | -124.6 [-168.4, -80.9] | +11.2 [-5.1, +27.5] |
| base | mix_80_5_15 | 50 | 1.0 | +21.0 [+12.5, +29.5] | +12.4 [-8.9, +33.7] | +15.8 [-0.6, +32.1] | -5.7 [-16.5, +5.2] | -21.8 [-43.3, -0.3] | +8.6 [-15.6, +32.7] |
| base | mix_80_5_15 | 50 | 2.0 | +29.4 [+17.4, +41.5] | +37.5 [+26.1, +48.8] | +37.9 [+28.0, +47.8] | +25.0 [+16.2, +33.7] | +29.6 [+19.2, +40.0] | -8.0 [-19.8, +3.7] |
| delay_0.5h | benchmark | 5 | 0.25 | +14.7 [+8.0, +21.5] | +9.6 [-6.0, +25.3] | +11.8 [-0.6, +24.3] | -4.2 [-11.6, +3.2] | -15.4 [-30.6, -0.1] | +5.1 [-13.0, +23.2] |
| delay_0.5h | benchmark | 5 | 0.5 | +20.6 [+11.9, +29.4] | +28.4 [+20.0, +36.8] | +28.5 [+21.2, +35.8] | +19.9 [+13.9, +25.9] | +23.0 [+16.1, +30.0] | -7.7 [-16.4, +1.0] |
| delay_0.5h | benchmark | 5 | 1.0 | +32.0 [+27.4, +36.6] | +41.4 [+36.5, +46.2] | +40.7 [+36.2, +45.2] | +30.5 [+26.8, +34.2] | +42.2 [+39.4, +45.1] | -9.4 [-14.4, -4.4] |
| delay_0.5h | benchmark | 5 | 2.0 | +38.9 [+35.5, +42.3] | +48.3 [+45.4, +51.2] | +48.1 [+45.5, +50.7] | +39.9 [+36.0, +43.8] | +51.8 [+51.0, +52.7] | -9.4 [-13.8, -5.0] |
| delay_0.5h | benchmark | 10 | 0.25 | +7.9 [-4.4, +20.2] | +0.0 [+0.0, +0.0] | -3.0 [-15.5, +9.5] | +0.1 [-0.2, +0.4] | -92.2 [-124.0, -60.3] | +7.9 [-4.4, +20.2] |
| delay_0.5h | benchmark | 10 | 0.5 | +15.4 [+8.9, +21.8] | +9.6 [-6.0, +25.3] | +11.8 [-0.6, +24.3] | -4.2 [-11.6, +3.2] | -15.4 [-30.6, -0.1] | +5.7 [-12.4, +23.8] |
| delay_0.5h | benchmark | 10 | 1.0 | +21.0 [+12.4, +29.5] | +28.4 [+20.0, +36.8] | +28.5 [+21.2, +35.8] | +19.9 [+13.8, +25.9] | +23.0 [+16.1, +30.0] | -7.4 [-15.9, +1.2] |
| delay_0.5h | benchmark | 10 | 2.0 | +32.2 [+27.7, +36.7] | +41.4 [+36.5, +46.2] | +40.7 [+36.2, +45.2] | +30.5 [+26.6, +34.3] | +42.2 [+39.4, +45.1] | -9.2 [-14.1, -4.3] |
| delay_0.5h | benchmark | 20 | 0.25 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [-0.1, +0.2] | -245.8 [-310.9, -180.7] | +0.0 [+0.0, +0.0] |
| delay_0.5h | benchmark | 20 | 0.5 | +8.5 [-3.6, +20.6] | +0.0 [+0.0, +0.0] | -3.0 [-15.5, +9.5] | +0.1 [-0.2, +0.4] | -92.2 [-124.0, -60.3] | +8.5 [-3.6, +20.6] |
| delay_0.5h | benchmark | 20 | 1.0 | +15.7 [+9.3, +22.1] | +9.6 [-6.0, +25.3] | +11.8 [-0.6, +24.3] | -4.4 [-11.8, +2.9] | -15.4 [-30.6, -0.1] | +6.0 [-12.1, +24.2] |
| delay_0.5h | benchmark | 20 | 2.0 | +21.1 [+12.6, +29.7] | +28.4 [+20.0, +36.8] | +28.5 [+21.2, +35.8] | +19.7 [+13.5, +25.9] | +23.0 [+16.1, +30.0] | -7.2 [-15.7, +1.3] |
| delay_0.5h | benchmark | 30 | 0.25 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [-0.1, +0.2] | -399.4 [-497.7, -301.0] | +0.0 [+0.0, +0.0] |
| delay_0.5h | benchmark | 30 | 0.5 | +0.8 [-5.7, +7.2] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [-0.1, +0.2] | -169.0 [-217.4, -120.5] | +0.8 [-5.7, +7.2] |
| delay_0.5h | benchmark | 30 | 1.0 | +12.2 [+3.0, +21.4] | -2.1 [-13.5, +9.4] | -2.3 [-17.2, +12.5] | +0.1 [-0.2, +0.4] | -53.8 [-77.3, -30.2] | +14.2 [+0.6, +27.9] |
| delay_0.5h | benchmark | 30 | 2.0 | +15.2 [+5.9, +24.5] | +19.0 [+7.1, +30.9] | +19.9 [+10.6, +29.2] | +8.8 [-0.5, +18.0] | +3.8 [-7.3, +14.9] | -3.8 [-18.2, +10.6] |
| delay_0.5h | benchmark | 50 | 0.25 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [-0.1, +0.2] | -706.6 [-871.4, -541.7] | +0.0 [+0.0, +0.0] |
| delay_0.5h | benchmark | 50 | 0.5 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [-0.1, +0.2] | -322.6 [-404.3, -240.8] | +0.0 [+0.0, +0.0] |
| delay_0.5h | benchmark | 50 | 1.0 | +4.1 [-8.5, +16.7] | +0.0 [+0.0, +0.0] | -5.8 [-24.0, +12.4] | +0.0 [-0.1, +0.2] | -130.6 [-170.7, -90.4] | +4.1 [-8.5, +16.7] |
| delay_0.5h | benchmark | 50 | 2.0 | +14.1 [+6.3, +21.8] | -0.0 [-14.3, +14.3] | +1.5 [-13.7, +16.8] | +0.1 [-0.2, +0.4] | -34.6 [-54.0, -15.2] | +14.1 [-1.9, +30.1] |
| miss_0.1 | benchmark | 5 | 0.25 | +5.6 [+2.2, +9.1] | -0.5 [-6.4, +5.4] | -0.0 [-5.8, +5.7] | +0.0 [-0.1, +0.2] | -14.3 [-23.4, -5.2] | +6.1 [-0.5, +12.8] |
| miss_0.1 | benchmark | 5 | 0.5 | +9.0 [+3.4, +14.7] | +12.7 [+6.8, +18.6] | +13.4 [+9.1, +17.6] | +7.5 [+3.1, +11.9] | +7.7 [+2.2, +13.2] | -3.6 [-9.5, +2.2] |
| miss_0.1 | benchmark | 5 | 1.0 | +19.9 [+16.2, +23.6] | +25.8 [+22.2, +29.5] | +25.7 [+22.3, +29.0] | +18.9 [+16.1, +21.8] | +25.4 [+22.7, +28.0] | -6.0 [-9.5, -2.4] |
| miss_0.1 | benchmark | 5 | 2.0 | +27.1 [+24.5, +29.8] | +34.7 [+32.4, +37.0] | +34.3 [+32.1, +36.6] | +27.9 [+24.9, +30.9] | +37.1 [+36.3, +37.9] | -7.6 [-10.8, -4.4] |
| miss_0.1 | benchmark | 10 | 0.25 | +1.4 [-2.4, +5.1] | +0.0 [+0.0, +0.0] | -0.5 [-3.1, +2.1] | +0.0 [-0.1, +0.1] | -36.4 [-49.1, -23.6] | +1.4 [-2.4, +5.1] |
| miss_0.1 | benchmark | 10 | 0.5 | +6.0 [+2.9, +9.2] | -0.5 [-6.4, +5.4] | -0.0 [-5.8, +5.7] | +0.0 [-0.1, +0.2] | -14.3 [-23.4, -5.2] | +6.5 [-0.1, +13.2] |
| miss_0.1 | benchmark | 10 | 1.0 | +9.4 [+3.8, +15.0] | +12.7 [+6.8, +18.6] | +13.4 [+9.1, +17.6] | +7.3 [+2.8, +11.8] | +7.7 [+2.2, +13.2] | -3.3 [-9.0, +2.4] |
| miss_0.1 | benchmark | 10 | 2.0 | +20.1 [+16.4, +23.7] | +25.8 [+22.2, +29.5] | +25.7 [+22.3, +29.0] | +18.7 [+16.0, +21.4] | +25.4 [+22.7, +28.0] | -5.8 [-9.2, -2.4] |
| miss_0.1 | benchmark | 20 | 0.25 | -0.2 [-0.8, +0.5] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [-0.0, +0.0] | -54.0 [-69.6, -38.3] | -0.2 [-0.8, +0.5] |
| miss_0.1 | benchmark | 20 | 0.5 | +1.5 [-2.5, +5.4] | +0.0 [+0.0, +0.0] | -0.5 [-3.1, +2.1] | +0.0 [-0.1, +0.1] | -36.4 [-49.1, -23.6] | +1.5 [-2.5, +5.4] |
| miss_0.1 | benchmark | 20 | 1.0 | +6.2 [+3.1, +9.4] | -0.5 [-6.4, +5.4] | -0.0 [-5.8, +5.7] | +0.0 [-0.1, +0.2] | -14.3 [-23.4, -5.2] | +6.7 [+0.1, +13.4] |
| miss_0.1 | benchmark | 20 | 2.0 | +9.6 [+4.0, +15.1] | +12.7 [+6.8, +18.6] | +13.4 [+9.1, +17.6] | +7.3 [+2.8, +11.9] | +7.7 [+2.2, +13.2] | -3.1 [-8.9, +2.6] |
| miss_0.1 | benchmark | 30 | 0.25 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [-0.0, +0.0] | -61.5 [-78.4, -44.6] | +0.0 [+0.0, +0.0] |
| miss_0.1 | benchmark | 30 | 0.5 | -0.1 [-1.8, +1.6] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [-0.0, +0.0] | -47.4 [-61.9, -32.8] | -0.1 [-1.8, +1.6] |
| miss_0.1 | benchmark | 30 | 1.0 | +3.8 [-0.0, +7.5] | +0.0 [+0.0, +0.0] | -0.8 [-4.5, +2.9] | +0.0 [-0.1, +0.1] | -27.5 [-38.8, -16.3] | +3.8 [-0.0, +7.5] |
| miss_0.1 | benchmark | 30 | 2.0 | +6.9 [+0.8, +13.0] | +5.4 [-1.9, +12.6] | +6.5 [+0.9, +12.2] | -2.2 [-5.8, +1.3] | -4.9 [-12.4, +2.7] | +1.5 [-7.2, +10.3] |
| miss_0.1 | benchmark | 50 | 0.25 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [-0.0, +0.0] | -68.4 [-86.5, -50.4] | +0.0 [+0.0, +0.0] |
| miss_0.1 | benchmark | 50 | 0.5 | -0.2 [-1.0, +0.6] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [-0.0, +0.0] | -58.4 [-74.8, -42.0] | -0.2 [-1.0, +0.6] |
| miss_0.1 | benchmark | 50 | 1.0 | +0.8 [-2.2, +3.7] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [-0.0, +0.0] | -42.6 [-56.4, -28.9] | +0.8 [-2.2, +3.7] |
| miss_0.1 | benchmark | 50 | 2.0 | +5.0 [+1.5, +8.4] | +0.0 [+0.0, +0.0] | -0.5 [-4.0, +3.0] | +0.0 [-0.1, +0.1] | -21.7 [-32.0, -11.3] | +5.0 [+1.5, +8.4] |
| miss_0.2 | benchmark | 5 | 0.25 | +3.4 [-1.0, +7.9] | +1.6 [-3.6, +6.8] | +2.6 [-1.1, +6.3] | -0.2 [-1.7, +1.2] | -4.3 [-10.1, +1.5] | +1.8 [-4.1, +7.7] |
| miss_0.2 | benchmark | 5 | 0.5 | +11.2 [+6.7, +15.6] | +12.4 [+8.5, +16.3] | +12.5 [+9.2, +15.7] | +6.8 [+3.2, +10.5] | +9.7 [+5.8, +13.6] | -1.3 [-4.9, +2.3] |
| miss_0.2 | benchmark | 5 | 1.0 | +19.4 [+16.7, +22.1] | +23.4 [+20.4, +26.3] | +23.6 [+20.7, +26.5] | +16.9 [+14.4, +19.5] | +23.7 [+21.7, +25.7] | -4.0 [-7.0, -0.9] |
| miss_0.2 | benchmark | 5 | 2.0 | +26.7 [+24.4, +29.0] | +32.9 [+31.4, +34.4] | +32.7 [+31.0, +34.5] | +26.7 [+23.9, +29.6] | +35.0 [+34.4, +35.6] | -6.2 [-8.7, -3.6] |
| miss_0.2 | benchmark | 10 | 0.25 | +1.3 [-4.2, +6.7] | +0.0 [+0.0, +0.0] | -0.6 [-2.7, +1.5] | +0.0 [-0.0, +0.1] | -15.6 [-22.9, -8.2] | +1.3 [-4.2, +6.7] |
| miss_0.2 | benchmark | 10 | 0.5 | +3.8 [-0.6, +8.1] | +1.6 [-3.6, +6.8] | +2.6 [-1.1, +6.3] | -1.0 [-4.2, +2.2] | -4.3 [-10.1, +1.5] | +2.1 [-3.7, +8.0] |
| miss_0.2 | benchmark | 10 | 1.0 | +11.2 [+6.9, +15.5] | +12.2 [+8.1, +16.3] | +12.5 [+9.2, +15.7] | +7.0 [+3.5, +10.5] | +9.7 [+5.8, +13.6] | -1.0 [-4.7, +2.8] |
| miss_0.2 | benchmark | 10 | 2.0 | +19.3 [+16.4, +22.3] | +23.4 [+20.4, +26.3] | +23.6 [+20.7, +26.5] | +17.3 [+14.9, +19.7] | +23.7 [+21.7, +25.7] | -4.1 [-7.2, -0.9] |
| miss_0.2 | benchmark | 20 | 0.25 | +0.3 [-1.3, +2.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [-0.0, +0.0] | -23.1 [-31.4, -14.7] | +0.3 [-1.3, +2.0] |
| miss_0.2 | benchmark | 20 | 0.5 | +1.4 [-4.1, +6.9] | +0.0 [+0.0, +0.0] | -0.6 [-2.7, +1.5] | +0.0 [-0.0, +0.1] | -15.6 [-22.9, -8.2] | +1.4 [-4.1, +6.9] |
| miss_0.2 | benchmark | 20 | 1.0 | +3.9 [-0.4, +8.2] | +1.6 [-3.6, +6.8] | +2.6 [-1.1, +6.3] | -1.3 [-4.6, +2.0] | -4.3 [-10.1, +1.5] | +2.3 [-3.6, +8.2] |
| miss_0.2 | benchmark | 20 | 2.0 | +11.3 [+7.1, +15.6] | +12.2 [+8.1, +16.3] | +12.5 [+9.2, +15.7] | +7.0 [+3.5, +10.6] | +9.7 [+5.8, +13.6] | -0.8 [-4.6, +2.9] |
| miss_0.2 | benchmark | 30 | 0.25 | -0.1 [-1.4, +1.3] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [-0.0, +0.0] | -25.9 [-34.7, -17.2] | -0.1 [-1.4, +1.3] |
| miss_0.2 | benchmark | 30 | 0.5 | +0.8 [-1.3, +3.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [-0.0, +0.0] | -20.4 [-28.4, -12.4] | +0.8 [-1.3, +3.0] |
| miss_0.2 | benchmark | 30 | 1.0 | +2.7 [-2.2, +7.5] | +0.0 [+0.0, +0.0] | -1.3 [-4.4, +1.9] | +0.0 [-0.0, +0.1] | -11.4 [-18.1, -4.6] | +2.7 [-2.2, +7.5] |
| miss_0.2 | benchmark | 30 | 2.0 | +5.9 [+1.1, +10.8] | +5.4 [+0.6, +10.3] | +6.4 [+3.0, +9.9] | +1.3 [-3.2, +5.8] | +1.3 [-3.8, +6.3] | +0.5 [-4.4, +5.4] |
| miss_0.2 | benchmark | 50 | 0.25 | -0.0 [-0.6, +0.5] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [-0.0, +0.0] | -28.4 [-37.5, -19.3] | -0.0 [-0.6, +0.5] |
| miss_0.2 | benchmark | 50 | 0.5 | +0.2 [-1.2, +1.7] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [-0.0, +0.0] | -24.8 [-33.3, -16.2] | +0.2 [-1.2, +1.7] |
| miss_0.2 | benchmark | 50 | 1.0 | +1.7 [-0.7, +4.0] | +0.0 [+0.0, +0.0] | -0.3 [-1.8, +1.2] | +0.0 [-0.0, +0.1] | -18.4 [-26.1, -10.7] | +1.7 [-0.7, +4.0] |
| miss_0.2 | benchmark | 50 | 2.0 | +3.5 [-0.9, +7.9] | -0.2 [-3.4, +3.0] | -0.4 [-3.1, +2.3] | +0.0 [-0.1, +0.1] | -8.4 [-14.7, -2.0] | +3.7 [-0.0, +7.4] |
| delay+miss0.1 | benchmark | 5 | 0.25 | +7.8 [+1.5, +14.1] | +8.3 [+0.6, +16.0] | +9.1 [+3.2, +15.0] | +0.5 [-4.9, +6.0] | -1.6 [-9.7, +6.5] | -0.5 [-9.8, +8.8] |
| delay+miss0.1 | benchmark | 5 | 0.5 | +19.1 [+13.3, +24.9] | +23.9 [+18.2, +29.5] | +23.4 [+19.0, +27.8] | +16.2 [+12.0, +20.4] | +20.9 [+16.2, +25.6] | -4.8 [-9.7, +0.1] |
| delay+miss0.1 | benchmark | 5 | 1.0 | +29.4 [+26.2, +32.7] | +36.5 [+32.9, +40.1] | +36.5 [+33.0, +39.9] | +27.2 [+23.7, +30.6] | +37.8 [+35.6, +40.0] | -7.1 [-11.0, -3.2] |
| delay+miss0.1 | benchmark | 5 | 2.0 | +37.4 [+34.6, +40.2] | +45.5 [+43.5, +47.4] | +45.4 [+43.2, +47.7] | +37.7 [+34.1, +41.3] | +48.5 [+47.9, +49.2] | -8.1 [-11.6, -4.5] |
| delay+miss0.1 | benchmark | 10 | 0.25 | +4.6 [+0.7, +8.5] | +0.0 [+0.0, +0.0] | -0.9 [-5.0, +3.1] | +0.0 [-0.1, +0.1] | -25.9 [-37.6, -14.1] | +4.6 [+0.7, +8.5] |
| delay+miss0.1 | benchmark | 10 | 0.5 | +8.2 [+1.9, +14.4] | +8.3 [+0.6, +16.0] | +9.1 [+3.2, +15.0] | +0.5 [-5.1, +6.2] | -1.6 [-9.7, +6.5] | -0.2 [-9.5, +9.2] |
| delay+miss0.1 | benchmark | 10 | 1.0 | +19.4 [+13.6, +25.1] | +23.9 [+18.2, +29.5] | +23.4 [+19.0, +27.8] | +15.9 [+11.1, +20.6] | +20.9 [+16.2, +25.6] | -4.5 [-9.3, +0.3] |
| delay+miss0.1 | benchmark | 10 | 2.0 | +29.6 [+26.4, +32.8] | +36.5 [+32.9, +40.1] | +36.5 [+33.0, +39.9] | +28.2 [+24.7, +31.8] | +37.8 [+35.6, +40.0] | -6.9 [-10.8, -3.1] |
| delay+miss0.1 | benchmark | 20 | 0.25 | +0.2 [-2.5, +2.8] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [-0.0, +0.0] | -46.6 [-61.5, -31.8] | +0.2 [-2.5, +2.8] |
| delay+miss0.1 | benchmark | 20 | 0.5 | +4.8 [+1.0, +8.7] | +0.0 [+0.0, +0.0] | -0.9 [-5.0, +3.1] | +0.0 [-0.1, +0.1] | -25.9 [-37.6, -14.1] | +4.8 [+1.0, +8.7] |
| delay+miss0.1 | benchmark | 20 | 1.0 | +8.4 [+2.1, +14.6] | +8.3 [+0.6, +16.0] | +9.1 [+3.2, +15.0] | +0.2 [-6.2, +6.6] | -1.6 [-9.7, +6.5] | +0.1 [-9.3, +9.4] |
| delay+miss0.1 | benchmark | 20 | 2.0 | +19.5 [+13.8, +25.2] | +23.9 [+18.2, +29.5] | +23.4 [+19.0, +27.8] | +15.5 [+10.9, +20.2] | +20.9 [+16.2, +25.6] | -4.4 [-9.1, +0.4] |
| delay+miss0.1 | benchmark | 30 | 0.25 | -0.1 [-0.7, +0.4] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [-0.0, +0.0] | -56.0 [-72.3, -39.7] | -0.1 [-0.7, +0.4] |
| delay+miss0.1 | benchmark | 30 | 0.5 | +1.7 [-2.5, +5.9] | +0.0 [+0.0, +0.0] | -0.5 [-3.4, +2.3] | +0.0 [-0.1, +0.1] | -38.7 [-52.4, -25.0] | +1.7 [-2.5, +5.9] |
| delay+miss0.1 | benchmark | 30 | 1.0 | +7.0 [+3.6, +10.4] | -0.2 [-6.1, +5.8] | -0.0 [-5.8, +5.7] | +0.0 [-0.1, +0.2] | -15.9 [-26.2, -5.7] | +7.1 [+0.7, +13.6] |
| delay+miss0.1 | benchmark | 30 | 2.0 | +11.1 [+4.6, +17.6] | +13.9 [+7.0, +20.8] | +14.7 [+9.6, +19.7] | +7.4 [+1.4, +13.4] | +8.2 [+1.7, +14.8] | -2.8 [-9.8, +4.1] |
| delay+miss0.1 | benchmark | 50 | 0.25 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [-0.0, +0.0] | -64.7 [-82.3, -47.0] | +0.0 [+0.0, +0.0] |
| delay+miss0.1 | benchmark | 50 | 0.5 | -0.2 [-2.1, +1.7] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [-0.0, +0.0] | -52.1 [-67.8, -36.3] | -0.2 [-2.1, +1.7] |
| delay+miss0.1 | benchmark | 50 | 1.0 | +3.5 [-0.7, +7.7] | +0.0 [+0.0, +0.0] | -1.2 [-5.7, +3.3] | +0.0 [-0.1, +0.1] | -33.1 [-46.0, -20.3] | +3.5 [-0.7, +7.7] |
| delay+miss0.1 | benchmark | 50 | 2.0 | +7.3 [+0.1, +14.5] | +2.4 [-5.9, +10.6] | +4.9 [-1.9, +11.7] | -1.8 [-6.7, +3.1] | -9.5 [-18.7, -0.2] | +4.9 [-4.6, +14.4] |
| delay+miss0.1 | mix_70_10_20 | 5 | 0.25 | +27.2 [+20.1, +34.3] | +32.8 [+26.3, +39.3] | +33.3 [+27.5, +39.1] | +22.3 [+17.2, +27.5] | +31.0 [+25.6, +36.3] | -5.6 [-11.9, +0.7] |
| delay+miss0.1 | mix_70_10_20 | 5 | 0.5 | +39.6 [+33.9, +45.3] | +49.0 [+45.0, +53.0] | +49.2 [+44.8, +53.6] | +36.0 [+31.3, +40.6] | +50.3 [+47.5, +53.1] | -9.4 [-14.3, -4.5] |
| delay+miss0.1 | mix_70_10_20 | 5 | 1.0 | +51.2 [+47.1, +55.3] | +59.9 [+57.4, +62.5] | +59.9 [+56.8, +63.0] | +48.6 [+44.4, +52.8] | +62.9 [+61.7, +64.1] | -8.7 [-12.2, -5.3] |
| delay+miss0.1 | mix_70_10_20 | 5 | 2.0 | +60.4 [+57.7, +63.1] | +66.8 [+65.1, +68.5] | +66.2 [+63.9, +68.5] | +59.0 [+55.0, +63.0] | +70.2 [+69.9, +70.6] | -6.4 [-9.0, -3.7] |
| delay+miss0.1 | mix_70_10_20 | 10 | 0.25 | +10.8 [+2.2, +19.3] | +13.4 [+4.5, +22.2] | +14.5 [+8.2, +20.9] | +5.5 [-2.2, +13.3] | +5.9 [-2.7, +14.4] | -2.6 [-11.7, +6.5] |
| delay+miss0.1 | mix_70_10_20 | 10 | 0.5 | +27.7 [+21.2, +34.3] | +32.8 [+26.3, +39.3] | +33.3 [+27.5, +39.1] | +21.7 [+16.3, +27.1] | +31.0 [+25.6, +36.3] | -5.1 [-10.9, +0.8] |
| delay+miss0.1 | mix_70_10_20 | 10 | 1.0 | +40.1 [+35.1, +45.2] | +49.0 [+45.0, +53.0] | +49.0 [+44.8, +53.3] | +38.1 [+33.8, +42.5] | +50.3 [+47.5, +53.1] | -8.9 [-13.1, -4.7] |
| delay+miss0.1 | mix_70_10_20 | 10 | 2.0 | +52.3 [+49.0, +55.6] | +60.0 [+57.5, +62.5] | +59.7 [+56.3, +63.1] | +49.7 [+45.9, +53.4] | +62.9 [+61.7, +64.1] | -7.7 [-10.4, -5.0] |
| delay+miss0.1 | mix_70_10_20 | 20 | 0.25 | +6.7 [+2.8, +10.6] | -0.8 [-5.3, +3.7] | -1.0 [-7.5, +5.5] | +0.0 [-0.1, +0.2] | -20.2 [-32.2, -8.2] | +7.5 [+2.1, +12.9] |
| delay+miss0.1 | mix_70_10_20 | 20 | 0.5 | +11.1 [+2.6, +19.6] | +13.4 [+4.5, +22.2] | +14.5 [+8.2, +20.9] | +5.6 [-2.0, +13.2] | +5.9 [-2.7, +14.4] | -2.2 [-11.3, +6.8] |
| delay+miss0.1 | mix_70_10_20 | 20 | 1.0 | +27.8 [+21.6, +34.1] | +32.8 [+26.3, +39.3] | +33.3 [+27.5, +39.1] | +21.8 [+16.6, +27.1] | +31.0 [+25.6, +36.3] | -5.0 [-10.8, +0.8] |
| delay+miss0.1 | mix_70_10_20 | 20 | 2.0 | +40.3 [+35.5, +45.0] | +48.9 [+44.9, +52.9] | +48.9 [+44.4, +53.5] | +38.7 [+34.5, +42.9] | +50.3 [+47.5, +53.1] | -8.6 [-13.0, -4.2] |
| delay+miss0.1 | mix_70_10_20 | 30 | 0.25 | +3.7 [-0.7, +8.1] | +0.0 [+0.0, +0.0] | -1.3 [-6.0, +3.4] | +0.0 [-0.1, +0.1] | -33.6 [-47.4, -19.9] | +3.7 [-0.7, +8.1] |
| delay+miss0.1 | mix_70_10_20 | 30 | 0.5 | +8.2 [+0.4, +16.0] | +3.0 [-5.7, +11.7] | +5.4 [-2.3, +13.1] | -1.4 [-6.0, +3.2] | -9.7 [-20.2, +0.9] | +5.2 [-4.6, +14.9] |
| delay+miss0.1 | mix_70_10_20 | 30 | 1.0 | +19.3 [+11.1, +27.4] | +21.7 [+14.5, +28.8] | +21.9 [+16.0, +27.7] | +13.0 [+6.2, +19.8] | +16.7 [+9.6, +23.9] | -2.4 [-9.7, +4.8] |
| delay+miss0.1 | mix_70_10_20 | 30 | 2.0 | +33.0 [+27.3, +38.8] | +39.3 [+33.7, +44.9] | +40.1 [+34.4, +45.8] | +28.2 [+23.8, +32.6] | +39.8 [+35.7, +44.0] | -6.3 [-11.9, -0.6] |
| delay+miss0.1 | mix_70_10_20 | 50 | 0.25 | +0.7 [-2.5, +3.9] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [-0.0, +0.0] | -47.4 [-62.9, -31.8] | +0.7 [-2.5, +3.9] |
| delay+miss0.1 | mix_70_10_20 | 50 | 0.5 | +5.3 [+1.1, +9.4] | +0.0 [+0.0, +0.0] | -0.9 [-5.2, +3.4] | +0.0 [-0.1, +0.1] | -27.9 [-40.8, -14.9] | +5.3 [+1.1, +9.4] |
| delay+miss0.1 | mix_70_10_20 | 50 | 1.0 | +9.3 [+1.9, +16.7] | +7.7 [-2.5, +17.8] | +9.4 [+2.3, +16.4] | -1.7 [-8.2, +4.8] | -2.7 [-12.4, +7.0] | +1.7 [-10.5, +13.9] |
| delay+miss0.1 | mix_70_10_20 | 50 | 2.0 | +23.2 [+16.1, +30.4] | +26.9 [+20.1, +33.8] | +26.5 [+20.7, +32.4] | +16.9 [+11.0, +22.9] | +23.3 [+17.0, +29.6] | -3.7 [-9.8, +2.3] |
| delay+miss0.1 | mix_80_5_15 | 5 | 0.25 | +38.7 [+32.0, +45.3] | +47.7 [+42.1, +53.3] | +48.2 [+42.5, +53.9] | +33.3 [+27.1, +39.5] | +47.8 [+43.6, +52.0] | -9.1 [-16.1, -2.1] |
| delay+miss0.1 | mix_80_5_15 | 5 | 0.5 | +52.2 [+45.0, +59.4] | +62.3 [+58.6, +65.9] | +62.5 [+58.1, +66.9] | +49.5 [+44.3, +54.8] | +64.7 [+62.5, +66.9] | -10.1 [-16.1, -4.1] |
| delay+miss0.1 | mix_80_5_15 | 5 | 1.0 | +64.5 [+60.3, +68.7] | +72.2 [+69.9, +74.4] | +71.4 [+68.4, +74.4] | +62.1 [+57.7, +66.4] | +74.9 [+73.9, +75.8] | -7.7 [-11.5, -3.9] |
| delay+miss0.1 | mix_80_5_15 | 5 | 2.0 | +71.9 [+69.1, +74.7] | +77.7 [+76.2, +79.2] | +77.3 [+75.3, +79.3] | +70.0 [+65.4, +74.7] | +80.5 [+80.2, +80.8] | -5.8 [-8.8, -2.8] |
| delay+miss0.1 | mix_80_5_15 | 10 | 0.25 | +23.3 [+14.3, +32.3] | +28.3 [+20.4, +36.3] | +28.2 [+21.7, +34.7] | +18.1 [+11.7, +24.5] | +23.2 [+15.9, +30.5] | -5.0 [-12.1, +2.1] |
| delay+miss0.1 | mix_80_5_15 | 10 | 0.5 | +39.0 [+32.5, +45.5] | +47.7 [+42.1, +53.3] | +47.9 [+42.3, +53.5] | +34.9 [+29.7, +40.1] | +47.8 [+43.6, +52.0] | -8.7 [-15.1, -2.3] |
| delay+miss0.1 | mix_80_5_15 | 10 | 1.0 | +53.5 [+48.6, +58.5] | +62.4 [+58.7, +66.0] | +62.4 [+57.7, +67.1] | +51.0 [+47.3, +54.8] | +64.7 [+62.5, +66.9] | -8.8 [-12.8, -4.9] |
| delay+miss0.1 | mix_80_5_15 | 10 | 2.0 | +65.7 [+62.5, +68.9] | +72.2 [+70.1, +74.3] | +71.5 [+68.6, +74.4] | +63.2 [+59.1, +67.2] | +74.9 [+73.9, +75.8] | -6.5 [-9.5, -3.4] |
| delay+miss0.1 | mix_80_5_15 | 20 | 0.25 | +8.7 [+0.0, +17.4] | +8.0 [-2.3, +18.2] | +9.6 [+1.9, +17.3] | -2.9 [-7.5, +1.7] | -6.4 [-17.3, +4.6] | +0.7 [-11.6, +13.1] |
| delay+miss0.1 | mix_80_5_15 | 20 | 0.5 | +24.2 [+15.7, +32.7] | +28.3 [+20.4, +36.3] | +28.2 [+21.7, +34.7] | +17.2 [+10.6, +23.9] | +23.2 [+15.9, +30.5] | -4.2 [-10.8, +2.5] |
| delay+miss0.1 | mix_80_5_15 | 20 | 1.0 | +39.0 [+33.0, +45.1] | +47.5 [+41.9, +53.1] | +48.0 [+42.4, +53.6] | +37.2 [+32.4, +42.1] | +47.8 [+43.6, +52.0] | -8.5 [-14.3, -2.7] |
| delay+miss0.1 | mix_80_5_15 | 20 | 2.0 | +54.5 [+50.3, +58.7] | +62.3 [+58.7, +65.9] | +62.5 [+57.9, +67.1] | +51.8 [+48.4, +55.2] | +64.7 [+62.5, +66.9] | -7.8 [-11.5, -4.1] |
| delay+miss0.1 | mix_80_5_15 | 30 | 0.25 | +7.2 [+2.8, +11.6] | -0.9 [-6.9, +5.1] | -0.9 [-8.0, +6.2] | +0.0 [-0.1, +0.2] | -23.5 [-36.6, -10.4] | +8.1 [+1.1, +15.0] |
| delay+miss0.1 | mix_80_5_15 | 30 | 0.5 | +12.2 [+3.2, +21.2] | +15.3 [+5.9, +24.8] | +16.9 [+9.8, +23.9] | +6.6 [-1.6, +14.8] | +6.1 [-3.3, +15.5] | -3.2 [-12.6, +6.3] |
| delay+miss0.1 | mix_80_5_15 | 30 | 1.0 | +31.3 [+24.6, +38.0] | +36.4 [+29.0, +43.8] | +37.4 [+30.5, +44.2] | +24.5 [+19.2, +29.7] | +34.3 [+28.3, +40.2] | -5.1 [-12.1, +1.8] |
| delay+miss0.1 | mix_80_5_15 | 30 | 2.0 | +45.6 [+40.1, +51.1] | +54.6 [+50.1, +59.0] | +54.6 [+49.0, +60.2] | +44.3 [+40.1, +48.5] | +55.8 [+52.5, +59.0] | -9.0 [-13.9, -4.0] |
| delay+miss0.1 | mix_80_5_15 | 50 | 0.25 | +2.4 [-2.4, +7.2] | +0.0 [+0.0, +0.0] | -1.7 [-7.3, +3.9] | +0.0 [-0.1, +0.1] | -42.5 [-57.9, -27.0] | +2.4 [-2.4, +7.2] |
| delay+miss0.1 | mix_80_5_15 | 50 | 0.5 | +7.8 [-1.7, +17.3] | +1.9 [-7.3, +11.2] | +1.8 [-5.6, +9.2] | +0.0 [-0.1, +0.2] | -15.9 [-28.1, -3.8] | +5.9 [-4.2, +16.0] |
| delay+miss0.1 | mix_80_5_15 | 50 | 1.0 | +18.2 [+8.5, +28.0] | +21.1 [+12.7, +29.5] | +21.3 [+14.8, +27.9] | +11.4 [+3.6, +19.2] | +13.9 [+5.5, +22.4] | -2.9 [-11.4, +5.7] |
| delay+miss0.1 | mix_80_5_15 | 50 | 2.0 | +35.6 [+29.8, +41.4] | +41.3 [+34.6, +48.0] | +42.2 [+35.7, +48.8] | +31.4 [+26.0, +36.9] | +40.7 [+35.5, +45.8] | -5.7 [-11.8, +0.4] |
| surcharge_prop | benchmark | 5 | 0.25 | +10.0 [+2.3, +17.7] | -1.7 [-11.1, +7.7] | -1.8 [-14.2, +10.6] | +0.1 [-0.2, +0.3] | -44.2 [-63.3, -25.1] | +11.7 [+0.4, +23.1] |
| surcharge_prop | benchmark | 5 | 0.5 | +12.9 [+5.3, +20.5] | +16.3 [+6.6, +26.0] | +16.9 [+9.3, +24.5] | +8.4 [+0.7, +16.0] | +3.8 [-4.9, +12.5] | -3.4 [-14.5, +7.8] |
| surcharge_prop | benchmark | 5 | 1.0 | +21.3 [+16.3, +26.3] | +29.6 [+24.0, +35.3] | +28.7 [+23.7, +33.8] | +22.0 [+18.2, +25.7] | +27.8 [+24.2, +31.4] | -8.4 [-13.8, -2.9] |
| surcharge_prop | benchmark | 5 | 2.0 | +28.2 [+25.1, +31.4] | +37.6 [+34.6, +40.6] | +36.6 [+33.7, +39.6] | +29.0 [+26.0, +32.1] | +39.8 [+38.7, +40.9] | -9.4 [-13.6, -5.1] |
| surcharge_prop | benchmark | 10 | 0.25 | +0.7 [-4.6, +5.9] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [-0.1, +0.1] | -140.2 [-180.1, -100.3] | +0.7 [-4.6, +5.9] |
| surcharge_prop | benchmark | 10 | 0.5 | +10.0 [+2.3, +17.7] | -1.7 [-11.1, +7.7] | -1.8 [-14.2, +10.6] | +0.1 [-0.2, +0.3] | -44.2 [-63.3, -25.1] | +11.7 [+0.4, +23.1] |
| surcharge_prop | benchmark | 10 | 1.0 | +12.9 [+5.3, +20.5] | +16.3 [+6.6, +26.0] | +16.9 [+9.3, +24.5] | +8.4 [+0.7, +16.0] | +3.8 [-4.9, +12.5] | -3.4 [-14.5, +7.8] |
| surcharge_prop | benchmark | 10 | 2.0 | +21.3 [+16.3, +26.3] | +29.6 [+24.0, +35.3] | +28.7 [+23.7, +33.8] | +22.0 [+18.2, +25.7] | +27.8 [+24.2, +31.4] | -8.4 [-13.8, -2.9] |
| surcharge_prop | benchmark | 20 | 0.25 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [-0.1, +0.1] | -332.2 [-413.7, -250.7] | +0.0 [+0.0, +0.0] |
| surcharge_prop | benchmark | 20 | 0.5 | +0.7 [-4.6, +5.9] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [-0.1, +0.1] | -140.2 [-180.1, -100.3] | +0.7 [-4.6, +5.9] |
| surcharge_prop | benchmark | 20 | 1.0 | +10.0 [+2.3, +17.7] | -1.7 [-11.1, +7.7] | -1.8 [-14.2, +10.6] | +0.1 [-0.2, +0.3] | -44.2 [-63.3, -25.1] | +11.7 [+0.4, +23.1] |
| surcharge_prop | benchmark | 20 | 2.0 | +12.9 [+5.3, +20.5] | +16.3 [+6.6, +26.0] | +16.9 [+9.3, +24.5] | +8.4 [+0.7, +16.0] | +3.8 [-4.9, +12.5] | -3.4 [-14.5, +7.8] |
| surcharge_prop | benchmark | 30 | 0.25 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [-0.1, +0.1] | -524.2 [-647.4, -401.1] | +0.0 [+0.0, +0.0] |
| surcharge_prop | benchmark | 30 | 0.5 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [-0.1, +0.1] | -236.2 [-296.9, -175.5] | +0.0 [+0.0, +0.0] |
| surcharge_prop | benchmark | 30 | 1.0 | +4.5 [-5.3, +14.3] | +0.0 [+0.0, +0.0] | -3.6 [-16.2, +9.1] | +0.0 [-0.1, +0.1] | -92.2 [-121.7, -62.7] | +4.5 [-5.3, +14.3] |
| surcharge_prop | benchmark | 30 | 2.0 | +12.2 [+6.3, +18.1] | +3.0 [-10.5, +16.5] | +7.6 [-5.1, +20.2] | -1.6 [-7.9, +4.7] | -20.2 [-34.1, -6.3] | +9.2 [-6.3, +24.7] |
| surcharge_prop | benchmark | 50 | 0.25 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [-0.1, +0.1] | -908.3 [-1114.6, -701.9] | +0.0 [+0.0, +0.0] |
| surcharge_prop | benchmark | 50 | 0.5 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [-0.1, +0.1] | -428.2 [-530.5, -325.9] | +0.0 [+0.0, +0.0] |
| surcharge_prop | benchmark | 50 | 1.0 | -1.2 [-6.1, +3.8] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [-0.1, +0.1] | -188.2 [-238.5, -137.9] | -1.2 [-6.1, +3.8] |
| surcharge_prop | benchmark | 50 | 2.0 | +7.8 [-1.8, +17.4] | +0.0 [+0.0, +0.0] | -2.1 [-11.4, +7.2] | +0.1 [-0.2, +0.3] | -68.2 [-92.5, -43.9] | +7.8 [-1.8, +17.4] |

Money variant. A wrong approval costs the money paid that the policy would not have paid. For audit-class claims this is the claimed amount minus the reference cost of the damage the photograph supports (inflated amount: minus the reference cost for the reported severity; severity over-claim: minus the reference cost of localised damage; side mismatch: the whole amount, since the photograph shows other damage); mean US$10,829. For refer-class claims the loss is unknown and set to φ times the claimed amount (φ = 0.5 or 1; median claimed amount US$9,545). h is in US$ per touch.

| φ | h (US$) | Decision model | B4 | B4, tuned | VLM | Text rule | DM − B4 |
|---|---|---|---|---|---|---|---|
| 0.5 | 100 | +7.3 [-5.5, +20.0] | -2.1 [-13.6, +9.4] | -7.0 [-23.7, +9.6] | +0.1 [-0.2, +0.3] | -63.3 [-94.5, -32.1] | +9.3 [-8.3, +27.0] |
| 0.5 | 200 | +11.4 [+1.8, +21.0] | +12.1 [-3.9, +28.1] | +11.8 [-3.1, +26.6] | -2.9 [-12.6, +6.9] | -5.8 [-20.6, +9.1] | -0.7 [-21.1, +19.7] |
| 0.5 | 400 | +18.4 [+8.4, +28.4] | +25.3 [+17.0, +33.7] | +24.1 [+16.8, +31.3] | +18.7 [+12.5, +25.0] | +23.0 [+16.2, +29.8] | -6.9 [-16.4, +2.5] |
| 0.5 | 800 | +26.3 [+21.2, +31.3] | +35.4 [+30.9, +39.8] | +34.5 [+30.3, +38.7] | +27.5 [+24.1, +30.9] | +37.4 [+34.6, +40.3] | -9.1 [-15.0, -3.2] |
| 1.0 | 100 | -3.1 [-18.0, +11.8] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.1 [-0.2, +0.3] | -178.4 [-242.2, -114.6] | -3.1 [-18.0, +11.8] |
| 1.0 | 200 | +7.3 [-5.5, +20.0] | -2.1 [-13.6, +9.4] | -5.1 [-21.0, +10.8] | +0.1 [-0.2, +0.3] | -63.3 [-94.5, -32.1] | +9.3 [-8.3, +27.0] |
| 1.0 | 400 | +10.6 [+1.2, +20.1] | +14.2 [+0.1, +28.2] | +13.8 [+2.3, +25.3] | +1.6 [-6.2, +9.5] | -5.8 [-20.6, +9.1] | -3.5 [-21.7, +14.6] |
| 1.0 | 800 | +19.8 [+12.4, +27.1] | +26.6 [+19.1, +34.1] | +25.9 [+19.6, +32.2] | +20.0 [+15.5, +24.5] | +23.0 [+16.2, +29.8] | -6.9 [-13.9, +0.2] |

## A5. Tuned B4 (post hoc)

Nested grouped cross-validation: in every outer fold an inner grouped 3-fold search chose, by log loss, among three XGBoost configurations (depth 3/300 trees; depth 6/200 trees; depth 4/300 trees with min_child_weight 5; learning rate 0.05). Its results appear in Table 2 and A1–A4 as 'B4T'.

## A6. Photo-degradation counterfactual (post hoc for B4 and the VLM)

The 188 claims with mildly degraded photographs were re-scored with the clear source photograph, everything else unchanged (first-repeat combiner and τ, refitted per fold).

| System | Gated decisions changed | Change rate | Clear-photo decision right, of those changed |
|---|---|---|---|
| Decision model | 30 of 188 | 16% | 25 |
| B4 | 21 of 188 | 11% | 17 |
| Generative VLM | 16 of 188 | 9% | 15 |

Direction of the changes (A approve, R audit, E refer): decision model A->E 23, R->E 4, E->A 3; B4 A->E 14, E->A 4, R->E 3; VLM A->E 15, E->A 1.

The benchmark stipulates that mild degradation never changes the correct route: the labelling policy uses the clear source photograph, and only severe degradation triggers reason 1. Whether a real assessor would agree for every mildly degraded photograph was not tested.

## A7. Reason codes (post hoc)

The reason code is the policy check whose answer most contradicts the claim. It is computed from the answers, not from the combiner, so it is an attribution after the fact, not the clause that produced the route.

**Table A7a.** Reason code against the true reason, all claims with that reason (before the gate).

| True reason | Claims | Decision model | Generative VLM | Meets the 0.90 bar (decision model) |
|---|---|---|---|---|
| Photo unusable | 60 | 0.63 | 0.55 | no |
| Theft or total loss | 95 | 0.93 | 1.00 | yes |
| Severity over-claim | 75 | 0.85 | 0.71 | no |
| Side mismatch | 45 | 0.42 | 0.27 | no |
| Inflated amount | 30 | 0.80 | 0.77 | no |
| More damage than reported | 30 | 0.13 | 0.20 | no |
| Liability unclear | 70 | 0.93 | 1.00 | yes |
| All trigger reasons | 405 | 0.746 | 0.721 | |

Reliability bar: we suggest showing a reason code to a claimant only for reasons whose code accuracy on a labelled sample is at least 0.90. On this benchmark only theft or total loss (n = 95) and liability unclear (n = 70) meet it, on point estimates of 0.93; their lower 95% bounds are below 0.90, so a deployment would need a larger validation sample before relying on the bar.

**Table A7b.** Audits after the gate by true reason, decision model, five cross-validation repeats pooled (each claim counted once per repeat, so the counts are decisions, not distinct claims).

| True reason | Audit decisions | Correct audits | Reason code correct |
|---|---|---|---|
| Side mismatch | 68 | 68 | 41 |
| Appraisal required | 8 | 0 | 0 |
| Eligible for fast track | 5 | 0 | 0 |
| Severity over-claim | 38 | 38 | 38 |
| All | 119 | 106 | 79 |

No inflated-amount claim was audited after the gate in any repeat.

**Table A7c.** Codes on routed claims, decision model, first repeat after the gate.

| Measure | Value |
|---|---|
| Claims audited | 19 |
| Reason code correct among audited claims | 0.684 |
| Claims referred | 712 |
| Approvable claims referred | 239 |
| Share of those shown a trigger code | 1.000 |
| Non-approval decisions where the code implies a different route | 0.466 |
| Median top code score, referred approvable claims | 0.763 |
| Median top code score, claims with a trigger | 0.890 |

## A8. Sex-gap trace (exploratory)

Gap in delay of approvable claims (women minus men): 7.4 points; adjusted for all seven policy-check answers: 5.0 points. Adjusted for one answer at a time:

| Adjusted for | Gap (points) | Mean answer, women | Mean answer, men |
|---|---|---|---|
| p1_photo_usable | 5.8 | 0.812 | 0.824 |
| p2_severity_consistent | 5.9 | 0.665 | 0.682 |
| p3_more_damage_than_reported | 6.6 | 0.298 | 0.275 |
| p4_side_matches | 7.5 | 0.887 | 0.884 |
| p5_amount_consistent | 7.1 | 0.484 | 0.496 |
| p6_liability_unclear | 5.3 | 0.238 | 0.213 |
| p7_theft_or_total_loss | 8.0 | 0.136 | 0.138 |
| mild | 6.9 | 0.215 | 0.181 |

Rules plus decision model: gap 1.6 points (by repeat: +3.0, +4.0, +1.5, +4.0, -4.5).

## A12. Amount sweep around the 2.5× threshold (exploratory)

60 approvable claims with clear photographs (fixed seed; 53 minor-damage and 7 trivial-damage claims); claimed amount set to f times the reference cost of the reported severity and scored by Decision 1 (480 calls); combiner fitted on all 1,000 original cases; τ = 0.90. Under the policy (Table 1) a variant is audited if its amount exceeds 2.5 times the reference cost, otherwise approved if it is at most US$10,000, and otherwise referred for appraisal. Minor-damage claims (reference US$5,000) are therefore approvable up to 2×, referred at 2.25× and 2.5×, and audited above 2.5×; trivial-damage claims (US$2,500) are approvable up to 2.5× and audited above.

| f | Correct route (approve / audit / refer) | Approved | Audited | Referred | Routed correctly after gate | Mean P(amount consistent) |
|---|---|---|---|---|---|---|
| 1.0 | 100% / 0% / 0% | 60% | 2% | 38% | 60% | 0.43 |
| 1.5 | 100% / 0% / 0% | 58% | 2% | 40% | 58% | 0.33 |
| 2.0 | 100% / 0% / 0% | 20% | 2% | 78% | 20% | 0.20 |
| 2.25 | 12% / 0% / 88% | 8% | 0% | 92% | 97% | 0.21 |
| 2.5 | 12% / 0% / 88% | 2% | 2% | 97% | 88% | 0.18 |
| 2.75 | 0% / 100% / 0% | 0% | 2% | 98% | 2% | 0.17 |
| 3.0 | 0% / 100% / 0% | 0% | 2% | 98% | 2% | 0.14 |
| 3.5 | 0% / 100% / 0% | 2% | 3% | 95% | 3% | 0.13 |

Above the 2.5× threshold the model approved at most 2% of variants but referred 95% to 98% of them where the policy requires an audit. At 2×, where the policy approves every claim, it referred 78%.

## A13. Rules plus model by reason (exploratory, first repeat, before the gate)

The rules are the labelling policy's paperwork clauses, so they are correct by construction where they fire.

| Reason | Cases | Rules + decision model | Rules + B4 |
|---|---|---|---|
| Photo unusable | 60 | 0.88 | 0.73 |
| Theft | 45 | 1.00 | 1.00 |
| Total loss | 50 | 1.00 | 1.00 |
| Severity over-claim | 75 | 0.77 | 0.85 |
| Side mismatch | 45 | 0.76 | 0.27 |
| Inflated amount | 30 | 1.00 | 1.00 |
| More damage than reported | 30 | 0.07 | 0.00 |
| Liability unclear | 70 | 1.00 | 1.00 |
| Eligible for fast track | 500 | 0.98 | 1.00 |
| Appraisal required | 95 | 0.79 | 0.62 |
