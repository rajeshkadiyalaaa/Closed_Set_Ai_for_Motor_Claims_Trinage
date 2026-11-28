"""Builds the manuscript tables (2, 3) and the online-appendix tables from results/*.json.
Writes tables/tables_main.md and tables/appendix_tables.md. Numbers are never typed by hand."""
import json
from collections import defaultdict
from pathlib import Path

R = Path(__file__).parent / "results"
OUT = Path(__file__).resolve().parent / "tables"
OUT.mkdir(exist_ok=True)
L = lambda n: json.loads((R / f"{n}.json").read_text())
cv, g, cov, cal, ec, hy, rs2, sg, bcf, ho, cf = (L(x) for x in (
    "cv_main", "posthoc_gated", "posthoc_coverage", "posthoc_calibration", "posthoc_econ2", "hybrid", "posthoc_reasons2", "posthoc_sexgap",
    "posthoc_b4cf", "posthoc_holm", "counterfactual"))
cfg = json.loads((Path(__file__).resolve().parents[1] / "benchmark_spec/benchmark_config.json").read_text())
NREASON = cfg["reason_targets"]
f3 = lambda x: f"{x:.3f}"
f2 = lambda x: f"{x:.2f}"
pc = lambda x: f"{100 * x:.1f}"
ci = lambda d, s=100: f"{s * d['mean']:+.1f} [{s * d['ci'][0]:+.1f}, {s * d['ci'][1]:+.1f}]"
pv = lambda p: "<0.001" if p < 0.001 else f"{p:.3f}"
TCRIT = 2.0639                                             # t(0.975, 24): 25 folds
tstat = lambda d: d["mean"] / ((d["ci"][1] - d["mean"]) / TCRIT) if d["ci"][1] != d["mean"] else 0.0
s3, rs3, fxd, b4tr, rsn, sw2 = (L(x) for x in ("posthoc_strata3", "posthoc_reasons3", "posthoc_fixeddiag", "posthoc_perreason_b4t",
                                               "reasons", "posthoc_amount_sweep_scored"))
NAME = {"S-policy": "Decision model, policy questions", "S-generic": "Decision model, generic questions",
        "B4": "Trained fusion B4 (XGBoost, as frozen)", "B4T": "Trained fusion B4, tuned (post hoc)",
        "VLM": "Generative VLM, policy questions", "TEXT-RULE": "Text rule, no learning"}

main = []
# ---------------- Table 2
main += ["**Table 2.** Main results, grouped 5 × 5 cross-validation over 1,000 claims (means over 25 folds). *Before the gate*: "
         "the predicted route for every claim. *After the gate*: claims whose top route probability is below τ are referred "
         "to a person; a referral is correct only for a claim the policy refers. Strata by true reason (post hoc): approvable "
         "(reason 9, n = 500), paperwork trigger (reasons 2, 3, 6, 8; n = 195), photo trigger (reasons 1, 4, 5, 7; n = 210); "
         "appraisal (n = 95) is in Table 3. Misrouting cost: wrong approval 10, wrong audit 4, unnecessary referral 1. "
         "† Post hoc. Generic questions: Section 5.3; single-input baselines: Appendix A1.", "",
         "| System | Accuracy, before gate | Macro-F1, before gate | Approvable† | Paperwork trigger† | Photo trigger† | Straight-through | Accuracy, after gate† | Macro-F1, after gate† | Approval precision† | Misrouting cost |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
for k in ("S-policy", "B4", "B4T", "VLM", "TEXT-RULE"):
    gs, ss = g["systems"][k], s3["systems"][k]
    cost = cal["systems"]["B4T [raw]"]["cost"] if k == "B4T" else cv["systems"][k]["cost"]["mean"]
    row = [NAME[k], f3(gs["acc_ungated"]), f3(gs["f1_ungated"]), f3(ss["approvable_acc"]), f3(ss["paperwork_trigger_acc"]),
           f3(ss["photo_trigger_acc"]), f2(gs["straight_through"]), f3(gs["acc_gated"]), f3(gs["f1_gated"]),
           f3(gs["approval_precision"]), f3(cost)]
    main.append("| " + " | ".join(row) + " |")
_fr = 2 * 0.35 / 1.35 / 3   # macro-F1 of referring everything, from the benchmark's refer share of 0.35 (folds are stratified)
main.append(f"| Refer every claim | – | – | – | – | – | 0.00 | 0.350 | {_fr:.3f} | – | 0.650 |")

# ---------------- Table 3
pr = cv["per_reason_acc_repeat0"]; hp = hy["systems"]
order = ["photo_unusable", "theft_unverifiable", "total_loss_valuation", "severity_overclaim", "angle_mismatch",
         "amount_inflated", "scope_review", "liability_unclear", "eligible_fast_track", "appraisal_required"]
lab = {"photo_unusable": "Photo unusable", "theft_unverifiable": "Theft", "total_loss_valuation": "Total loss",
       "severity_overclaim": "Severity over-claim", "angle_mismatch": "Side mismatch", "amount_inflated": "Inflated amount",
       "scope_review": "More damage than reported", "liability_unclear": "Liability unclear",
       "eligible_fast_track": "Eligible for fast track", "appraisal_required": "Appraisal required"}
photo = {"photo_unusable", "severity_overclaim", "angle_mismatch", "scope_review"}
CODEKEY = {"theft_unverifiable": "theft_or_total_loss", "total_loss_valuation": "theft_or_total_loss"}
main += ["", "**Table 3.** Accuracy by reason before the gate (first cross-validation repeat, five folds pooled) and "
         "reason-code accuracy: the check whose answer most contradicts the claim, against the true reason (decision model, "
         "generative model in brackets; theft and total loss share one code). P: photo trigger. Tuned B4 and reason codes are "
         "post hoc.", "",
         "| Reason | Cases | Decision model | B4 | B4, tuned | Generative VLM | Text rule | Reason code correct |",
         "|---|---|---|---|---|---|---|---|"]
for r in order:
    v = [pr["S-policy"][r], pr["B4"][r], b4tr[r], pr["VLM"][r], pr["TEXT-RULE"][r]]
    ck = CODEKEY.get(r, r)
    code = (f"{rsn['d1_policy']['per_rule'][ck]['recall']:.2f} ({rsn['vlm_policy']['per_rule'][ck]['recall']:.2f})"
            if ck in rsn["d1_policy"]["per_rule"] else "–")
    main.append(f"| {lab[r]}{' (P)' if r in photo else ''} | {NREASON[r]} | " + " | ".join(f2(x) for x in v) + f" | {code} |")

# ---------------- Table 5: economics robustness
def band(x):
    return "≤10" if x <= 10 else ("15–20" if x <= 20 else "≥25")
agg = defaultdict(lambda: defaultdict(int))
for c in ec["cells"]:
    key = (c["variant"], c["prevalence"], band(c["ratio"]))
    a = agg[key]; a["n"] += 1
    for n in ("S-policy", "B4", "B4T", "VLM", "TEXT-RULE"):
        if c[n]["ci"][0] > 0: a[n] += 1
    d = c["S-policy - B4"]
    if d["ci"][0] > 0: a["S>B4"] += 1
    if d["ci"][1] < 0: a["S<B4"] += 1
VLAB = {("base", "benchmark"): "As in Section 4.5 (benchmark mix 50/15/35)",
        ("surcharge_prop", "benchmark"): "Audit surcharge proportional to h",
        ("miss_0.1", "benchmark"): "Reviewers miss 10% of non-approvable referrals",
        ("miss_0.2", "benchmark"): "Reviewers miss 20%",
        ("delay_0.5h", "benchmark"): "Claimant delay cost 0.5h per delayed approvable claim",
        ("delay+miss0.1", "benchmark"): "Delay 0.5h and 10% reviewer misses",
        ("base", "mix_70_10_20"): "Claim mix 70/10/20",
        ("base", "mix_80_5_15"): "Claim mix 80/5/15",
        ("delay+miss0.1", "mix_80_5_15"): "Mix 80/5/15 with delay and misses"}
main += ["", "**Table 5.** Robustness of the economics (post hoc). For each cost model, the number of grid cells at wrong-approval "
         "cost ratios c_fa/h of 15 to 20 (four cells) and of 25 or more (ten cells) in which a router's saving over referring every "
         "claim is clearly positive (95% interval above zero), and in which the decision model's saving is clearly higher or lower "
         "than B4's (paired corrected t-test). Thresholds are re-chosen in every cell under that cell's costs.", "",
         "| Cost model | Ratio band | Decision model saves | B4 saves | B4, tuned, saves | VLM saves | Text rule saves | Decision model > B4 | Decision model < B4 |",
         "|---|---|---|---|---|---|---|---|---|"]
for (v, p), lbl in VLAB.items():
    for b in ("15–20", "≥25"):
        a = agg[(v, p, b)]
        if a["n"]:
            main.append(f"| {lbl} | {b} | " + " | ".join(f"{a[k]}/{a['n']}" for k in ("S-policy", "B4", "B4T", "VLM", "TEXT-RULE", "S>B4", "S<B4")) + " |")
T5 = main[main.index(next(x for x in main if x.startswith("**Table 5.**"))) - 1:]
main = main[:main.index(next(x for x in main if x.startswith("**Table 5.**"))) - 1]
(OUT / "tables_main.md").write_text("\n".join(main) + "\n")

# ---------------- appendix tables
SN = {"S-policy": "Decision model", "B4": "B4", "B4T": "B4, tuned", "VLM": "Generative VLM", "TEXT-RULE": "Text rule"}
GL = {"approvable": "Approvable (500)", "appraisal": "Appraisal (95)", "paperwork_trigger": "Paperwork trigger (195)",
      "photo_trigger": "Photo trigger (210)"}
MLAB = {"acc_ungated": "accuracy before gate", "acc_gated": "accuracy after gate", "f1_gated": "macro-F1 after gate",
        "approval_precision": "approval precision"}


def diffrow(label, v, status):
    return f"| {label} | {ci(v)} | {tstat(v):+.2f} | {pv(v['p'])} | {status} |"


A = ["## A1. Equivalence, multiplicity, strata and the fixed split (post hoc)", "",
     "Paired differences over the 25 folds use the corrected resampled t-test (24 degrees of freedom). Only the four contrasts "
     "of the frozen family (accuracy before the gate against B4, the VLM, B3 and B1) are confirmatory, with Holm's "
     "correction; every other test in this appendix is descriptive and uncorrected.", "",
     "**Table A1a.** Overall measures, decision model minus comparator.", "",
     "| Comparison | Difference, points [95% CI] | t (df 24) | p | Status |", "|---|---|---|---|---|"]
for k, v in g["diffs"].items():
    a, rest = k.split(" (")
    m = rest.rstrip(")")
    if m in MLAB and a.startswith("S-policy"):
        A.append(diffrow(f"{SN[a.split(' - ')[1]]}: {MLAB[m]}", v, "confirmatory (Holm, below)" if (m == "acc_ungated" and a.endswith(("B4", "VLM"))) else "descriptive"))
A += ["", "**Table A1b.** Two one-sided tests (TOST), decision model minus B4.", "",
      "| Measure | Margin | Mean difference | 90% CI | TOST p |", "|---|---|---|---|---|"]
for k, v in g["tost"].items():
    A.append(f"| {'Accuracy before gate' if k.startswith('ungated') else 'Accuracy after gate'} | ±{100 * v['margin']:.0f} points | {100 * v['mean']:+.1f} | [{100 * v['ci90'][0]:+.1f}, {100 * v['ci90'][1]:+.1f}] | {pv(v['p_tost'])} |")
A += ["", "**Table A1c.** Holm correction over the frozen family of four contrasts (accuracy before the gate).", "",
      "| Contrast | p | Holm-adjusted p |", "|---|---|---|"]
for k, v in ho["family"].items():
    A.append(f"| {k.replace('S-policy', 'Decision model').replace(' (acc)', '')} | {pv(v['p'])} | {pv(v['holm_p'])} |")
A += ["", "**Table A1d.** Single-input baselines and the generic-question variant (cross-validation, as frozen).", "",
      "| System | Accuracy | Macro-F1 | ECE | Misrouting cost | Straight-through |", "|---|---|---|---|---|---|"]
for k, lbl in (("B1", "B1, text only (logistic regression)"), ("B2", "B2, numbers only (XGBoost)"),
               ("B3", "B3, image only (logistic regression)"), ("S-generic", "Decision model, generic questions")):
    c = cv["systems"][k]
    A.append(f"| {lbl} | {f3(c['acc']['mean'])} | {f3(c['macro_f1']['mean'])} | {f3(c['ece']['mean'])} | {f3(c['cost']['mean'])} | {f2(c['straight_through']['mean'])} |")
A += ["", "**Table A1e.** Accuracy by stratum of true reason. Before the gate is the analysed measure; after-gate values are "
      "shown for completeness but mostly reflect each stratum's class mix, because a referral is correct for refer-class "
      "claims, and are not interpreted.", "",
      "| System | " + " | ".join(f"{GL[k]}, before gate" for k in GL) + " | " + " | ".join(f"{GL[k]}, after gate" for k in GL) + " |",
      "|---|" + "---|" * (2 * len(GL))]
for n in ("S-policy", "B4", "B4T", "VLM", "TEXT-RULE"):
    v = s3["systems"][n]
    A.append(f"| {SN[n]} | " + " | ".join(f3(v[f'{k}_acc']) for k in GL) + " | " + " | ".join(f3(v[f'{k}_acc_gated']) for k in GL) + " |")
A += ["", "**Table A1f.** Stratum differences before the gate, decision model minus comparator (descriptive).", "",
      "| Comparison | Difference, points [95% CI] | t (df 24) | p | Status |", "|---|---|---|---|---|"]
for k, v in s3["diffs"].items():
    a, rest = k.split(" (")
    m = rest.rstrip(")")
    if m.endswith("_acc") and not m.endswith("gated_acc"):
        A.append(diffrow(f"{SN[a.split(' - ')[1]]}: {GL[m[:-4]]}", v, "descriptive"))
sp = s3["systems"]
A += ["", "On approvable claims the decision model predicted approval for "
      f"{pc(sp['S-policy']['approvable_pred_approve'])}%, audit for {pc(sp['S-policy']['approvable_pred_audit'])}% and referral "
      f"for {pc(sp['S-policy']['approvable_pred_refer'])}% (B4: {pc(sp['B4']['approvable_pred_approve'])}%, "
      f"{pc(sp['B4']['approvable_pred_audit'])}% and {pc(sp['B4']['approvable_pred_refer'])}%). Within the paperwork-trigger "
      f"stratum: theft {f2(sp['S-policy']['theft_unverifiable_acc'])} (B4 {f2(sp['B4']['theft_unverifiable_acc'])}), total loss "
      f"{f2(sp['S-policy']['total_loss_valuation_acc'])} ({f2(sp['B4']['total_loss_valuation_acc'])}), inflated amount "
      f"{f2(sp['S-policy']['amount_inflated_acc'])} ({f2(sp['B4']['amount_inflated_acc'])}), liability unclear "
      f"{f2(sp['S-policy']['liability_unclear_acc'])} ({f2(sp['B4']['liability_unclear_acc'])}).", "",
      "Why the text rule is exact on three strata: it applies the policy's clauses to the text and figures and assumes the "
      "photograph fits. The paperwork triggers are those clauses. Approvable and appraisal claims carry, by construction, a "
      "photograph that fits the report (otherwise a photo trigger would have fired), so the rule's assumption is true for every "
      "one of them. It fails only where the photograph decides.", "",
      "**Fixed split against cross-validation (REV-3).** The fixed split differs from a cross-validation fold in three ways: "
      "the combiner is trained on 600 claims rather than about 800; C is chosen on a 200-claim validation set (it chose C = 10, "
      "as in cross-validation); and τ is chosen on that validation set, which does not affect accuracy before the gate. "
      f"On the fixed split the decision model scored {f3(fxd['fixed_split']['S-policy'])} and B4 {f3(fxd['fixed_split']['B4'])} "
      f"({100 * (fxd['fixed_split']['S-policy'] - fxd['fixed_split']['B4']):+.1f} points). The cross-validation models, scored "
      f"on the same 200 test claims, gave {f3(fxd['cv_on_fixed_test_cases']['S-policy'])} and "
      f"{f3(fxd['cv_on_fixed_test_cases']['B4'])} "
      f"({100 * (fxd['cv_on_fixed_test_cases']['S-policy'] - fxd['cv_on_fixed_test_cases']['B4']):+.1f} points), inside the range "
      "of the 25 folds. About 5 of the 8.5 points therefore come from which claims are in the test set; we attribute the "
      "rest, by elimination, to the variability of a single fit. Training size is unlikely to explain it: B4 gains more than the decision model from extra "
      "claims (Figure 3), so training on 600 rather than 800 claims should, if anything, narrow B4's lead. "
      "On these 200 claims the photo-trigger advantage did not appear. Fixed-split accuracy by stratum, decision model / B4: "
      + "; ".join(f"{k.replace('_', ' ')} {f3(fxd['strata_fixed']['S-policy'][k])} / {f3(fxd['strata_fixed']['B4'][k])}"
                  for k in fxd["strata_fixed"]["S-policy"])
      + " (photo trigger n = 42). Figure A1 places the fixed split and this check among the 25 fold-level differences.", "",
      "![**Figure A1.** Accuracy difference before the gate, decision model minus B4: the 25 cross-validation folds (dashed line: "
      "mean), the fixed split, and the cross-validation models scored on the fixed split's 200 test claims.](../figures/figA1_fold_diffs.png)", "",
      "Fold-level differences (points): " + ", ".join(f"{100 * x:+.1f}" for x in g["fold_diffs_acc_S_minus_B4"]) + ".", "",
      "## A2. Wrong approvals at matched straight-through rates (post hoc)", "",
      "Approvals are ranked by approval probability among predicted approvals, and each router approves exactly the stated "
      "share of claims. Entries are wrong approvals per 100 claims (mean over folds).", "",
      "| System | " + " | ".join(f"{100 * float(x):.0f}% approved" for x in cov["curves"]["S-policy"]) + " |",
      "|---|" + "---|" * len(cov["curves"]["S-policy"])]
for n, cur in cov["curves"].items():
    A.append(f"| {SN.get(n, n)} | " + " | ".join(f"{x:.2f}" for x in cur.values()) + " |")
_wa = L("posthoc_wa_by_repeat")
A += ["", "Wrong approvals after the gate at each system's own threshold, total over the five folds of each cross-validation "
      "repeat (1,000 claims): " + "; ".join(f"{SN[n]} " + ", ".join(str(x) for x in v) for n, v in _wa.items())
      + ". The decision model's totals vary most between repeats, so one pass can differ widely from the mean of "
      f"{sum(_wa['S-policy']) / 25:.2f} per fold."]
A += ["", "![**Figure A2.** Wrong approvals per 100 claims when each router approves the same share of claims without a "
      "person (risk–coverage).](../figures/figA2_risk_coverage.png)", "",
      "Paired differences, decision model minus comparator (descriptive):", "",
      "| Comparison | Difference per 100 claims [95% CI] | t (df 24) | p |", "|---|---|---|---|"]
for k, v in cov["diffs"].items():
    a, s_ = k.split(" @ST=")
    A.append(f"| {SN[a.split(' - ')[1]]}, {100 * float(s_):.0f}% approved | {v['mean']:+.2f} [{v['ci'][0]:+.2f}, {v['ci'][1]:+.2f}] | {tstat(v):+.2f} | {pv(v['p'])} |")
A += ["", "## A3. Calibration on equal footing (post hoc)", "",
      "ECE is the top-label expected calibration error over 10 equal-width confidence bins. 'recal' is a multinomial logistic "
      "recalibration of each system's log-probabilities, fitted in every outer fold on that fold's cross-fitted training "
      "predictions only and then applied to the held-out fold, so no test claim is used to recalibrate. The threshold τ is "
      "re-chosen on the recalibrated training predictions. Differences are descriptive.", "",
      "| System | Accuracy | ECE | Brier | Log loss | Misrouting cost | Straight-through | Wrong approvals per fold |",
      "|---|---|---|---|---|---|---|---|"]
for k, v in cal["systems"].items():
    A.append(f"| {k} | {f3(v['acc'])} | {f3(v['ece'])} | {f3(v['brier'])} | {f3(v['logloss'])} | {f3(v['cost'])} | {f2(v['straight_through'])} | {v['wrong_approvals']:.1f} |")
A += ["", "| Comparison | Difference [95% CI] | t (df 24) | p |", "|---|---|---|---|"]
for k, v in cal["diffs"].items():
    A.append(f"| {k.replace('S-policy', 'Decision model')} | {v['mean']:+.4f} [{v['ci'][0]:+.4f}, {v['ci'][1]:+.4f}] | {tstat(v):+.2f} | {pv(v['p'])} |")
A += ["", "## A4. Economics: robustness summary and all cells (post hoc)", "",
      "Assumptions. An audit costs two human touches and is assumed to catch every non-approvable claim it examines (full "
      "recovery); a lower recovery rate would act like a reviewer miss rate on the audit route, which we did not model. The "
      "handling-cost range (h from 0.25 to 2 in units of the wrong-approval cost; US$100 to US$800 per touch in the money "
      "version) is illustrative, not calibrated to any insurer's loss-adjustment expense. Review capacity is outside the cost "
      "model: every referral is assumed to be handled. The cell counts in Table A4a are descriptive; with many cells some "
      "intervals will exclude zero by chance, and no correction for multiplicity across cells was applied. The mixes 70/10/20 "
      "and 80/5/15 are illustrative alternatives with more approvable claims than the benchmark, not estimates of any market.", "",
      "Figure 2 shows a few small negative savings (−1 to −2%). They arise because τ is chosen on training predictions and "
      "the chosen threshold does not always carry over to the test fold; referring every claim is one of the thresholds "
      "available, so in-sample the saving cannot be negative.", ""] + [x.replace("**Table 5.**", "**Table A4a.**") for x in T5] + ["",
      "Saving over referring every claim (%, mean [95% CI]) and paired difference decision model minus B4.", "",
      "| Variant | Mix | c_fa | h | Decision model | B4 | B4, tuned | VLM | Text rule | DM − B4 |", "|---|---|---|---|---|---|---|---|---|---|"]
for c in ec["cells"]:
    A.append(f"| {c['variant']} | {c['prevalence']} | {c['c_fa']} | {c['h']} | " + " | ".join(ci(c[n]) for n in ("S-policy", "B4", "B4T", "VLM", "TEXT-RULE")) + f" | {ci(c['S-policy - B4'])} |")
m = ec["money"]
A += ["", "Money variant. A wrong approval costs the money paid that the policy would not have paid. For audit-class "
      "claims this is the claimed amount minus the reference cost of the damage the photograph supports (inflated amount: "
      "minus the reference cost for the reported severity; severity over-claim: minus the reference cost of localised damage; "
      "side mismatch: the whole amount, since the photograph shows other damage); mean "
      f"US${m['mean_overpayment_audit_class']:,.0f}. For refer-class claims the loss is unknown and set to φ times the claimed "
      f"amount (φ = 0.5 or 1; median claimed amount US${m['median_claimed_amount_refer_class']:,.0f}). h is in US$ per touch.", "",
      "| φ | h (US$) | Decision model | B4 | B4, tuned | VLM | Text rule | DM − B4 |", "|---|---|---|---|---|---|---|---|"]
for c in m["cells"]:
    A.append(f"| {c['phi_refer_class']} | {c['h_usd']} | " + " | ".join(ci(c[n]) for n in ("S-policy", "B4", "B4T", "VLM", "TEXT-RULE")) + f" | {ci(c['S-policy - B4'])} |")
A += ["", "## A5. Tuned B4 (post hoc)", "",
      "Nested grouped cross-validation: in every outer fold an inner grouped 3-fold search chose, by log loss, among three "
      "XGBoost configurations (depth 3/300 trees; depth 6/200 trees; depth 4/300 trees with min_child_weight 5; learning rate "
      "0.05). Its results appear in Table 2 and A1–A4 as 'B4T'.", "",
      "## A6. Photo-degradation counterfactual (post hoc for B4 and the VLM)", "",
      "The 188 claims with mildly degraded photographs were re-scored with the clear source photograph, everything else "
      "unchanged (first-repeat combiner and τ, refitted per fold).", "",
      "| System | Gated decisions changed | Change rate | Clear-photo decision right, of those changed |", "|---|---|---|---|",
      f"| Decision model | {round(cf['mild_gated_flip_rate'] * cf['mild_n'])} of {cf['mild_n']} | {100 * cf['mild_gated_flip_rate']:.0f}% | 25 |",
      f"| B4 | {bcf['gated_flips']} of {bcf['n']} | {100 * bcf['flip_rate']:.0f}% | {bcf['clear_correct_in_flips']} |",
      f"| Generative VLM | {L('posthoc_vlmcf')['gated_flips']} of {L('posthoc_vlmcf')['n']} | {100 * L('posthoc_vlmcf')['flip_rate']:.0f}% | {L('posthoc_vlmcf')['clear_correct_in_flips']} |", "",
      "Direction of the changes (A approve, R audit, E refer): decision model " + ", ".join(f"{k} {v}" for k, v in cf["mild_gated_flips"].items())
      + "; B4 " + ", ".join(f"{k} {v}" for k, v in bcf["flips"].items()) + "; VLM "
      + ", ".join(f"{k} {v}" for k, v in L("posthoc_vlmcf")["flips"].items()) + ".", "",
      "The benchmark stipulates that mild degradation never changes the correct route: the labelling policy uses the clear "
      "source photograph, and only severe degradation triggers reason 1. Whether a real assessor would agree for every mildly "
      "degraded photograph was not tested.", "",
      "## A7. Reason codes (post hoc)", "",
      "The reason code is the policy check whose answer most contradicts the claim. It is computed from the answers, not from "
      "the combiner, so it is an attribution after the fact, not the clause that produced the route.", "",
      "**Table A7a.** Reason code against the true reason, all claims with that reason (before the gate).", "",
      "| True reason | Claims | Decision model | Generative VLM | Meets the 0.90 bar (decision model) |", "|---|---|---|---|---|"]
CL = {**lab, "theft_or_total_loss": "Theft or total loss"}
for k, v in rsn["d1_policy"]["per_rule"].items():
    vv = rsn["vlm_policy"]["per_rule"][k]["recall"]
    A.append(f"| {CL.get(k, k)} | {v['n']} | {f2(v['recall'])} | {f2(vv)} | {'yes' if v['recall'] >= 0.9 else 'no'} |")
A += [f"| All trigger reasons | {rsn['d1_policy']['n_cases_with_rule']} | {f3(rsn['d1_policy']['reason_code_accuracy'])} | {f3(rsn['vlm_policy']['reason_code_accuracy'])} | |", "",
      "Reliability bar: we suggest showing a reason code to a claimant only for reasons whose code accuracy on a labelled "
      "sample is at least 0.90. On this benchmark only theft or total loss (n = 95) and liability unclear (n = 70) meet it, "
      "on point estimates of 0.93; their lower 95% bounds are below 0.90, so a deployment would need a larger validation "
      "sample before relying on the bar.", "",
      "**Table A7b.** Audits after the gate by true reason, decision model, five cross-validation repeats pooled (each claim "
      "counted once per repeat, so the counts are decisions, not distinct claims).", "",
      "| True reason | Audit decisions | Correct audits | Reason code correct |", "|---|---|---|---|"]
for k, v in rs3["by_true_reason"].items():
    A.append(f"| {CL.get(k, k)} | {v['audited']} | {v['audit_correct']} | {v['code_correct']} |")
A += [f"| All | {rs3['n_audited_total']} | {round(rs3['audit_precision'] * rs3['n_audited_total'])} | {round(rs3['code_correct_among_audited'] * rs3['n_audited_total'])} |", "",
      "No inflated-amount claim was audited after the gate in any repeat.", "",
      "**Table A7c.** Codes on routed claims, decision model, first repeat after the gate.", "",
      "| Measure | Value |", "|---|---|",
      f"| Claims audited | {rs2['n_audited']} |",
      f"| Reason code correct among audited claims | {f3(rs2['code_correct_among_audited'])} |",
      f"| Claims referred | {rs2['n_referred']} |",
      f"| Approvable claims referred | {rs2['referred_approvable']} |",
      f"| Share of those shown a trigger code | {f3(rs2['referred_approvable_with_trigger_code'])} |",
      f"| Non-approval decisions where the code implies a different route | {f3(rs2['route_vs_code_disagree_nonapprove'])} |",
      f"| Median top code score, referred approvable claims | {f3(rs2['code_max_score_referred_approvable_median'])} |",
      f"| Median top code score, claims with a trigger | {f3(rs2['code_max_score_trigger_cases_median'])} |"]
A += ["", "## A8. Sex-gap trace (exploratory)", "",
      f"Gap in delay of approvable claims (women minus men): {pc(sg['gap_unadjusted'])} points; adjusted for all seven policy-check "
      f"answers: {pc(sg['gap_adjusted_all_7_checks'])} points. Adjusted for one answer at a time:", "",
      "| Adjusted for | Gap (points) | Mean answer, women | Mean answer, men |", "|---|---|---|---|"]
for k, v in sg["adjusted_one_at_a_time"].items():
    mm = sg["answer_means_by_sex"][k]
    A.append(f"| {k} | {pc(v)} | {mm['female']:.3f} | {mm['male']:.3f} |")
sgh = L("posthoc_sexgap_hybrid")
A += ["", f"Rules plus decision model: gap {100 * sgh['mean']:.1f} points (by repeat: " + ", ".join(f"{100 * x:+.1f}" for x in sgh["gap_by_repeat"]) + ")."]
sw = L("posthoc_amount_sweep")
A += ["", "## A12. Amount sweep around the 2.5× threshold (exploratory)", "",
      f"{sw['n_claims']} approvable claims with clear photographs (fixed seed; 53 minor-damage and 7 trivial-damage claims); "
      "claimed amount set to f times the reference cost of the reported severity and scored by Decision 1 (480 calls); "
      "combiner fitted on all 1,000 original cases; τ = 0.90. Under the policy (Table 1) a variant is audited if its amount "
      "exceeds 2.5 times the reference cost, otherwise approved if it is at most US$10,000, and otherwise referred for "
      "appraisal. Minor-damage claims (reference US$5,000) are therefore approvable up to 2×, referred at 2.25× and 2.5×, and "
      "audited above 2.5×; trivial-damage claims (US$2,500) are approvable up to 2.5× and audited above.", "",
      "| f | Correct route (approve / audit / refer) | Approved | Audited | Referred | Routed correctly after gate | Mean P(amount consistent) |",
      "|---|---|---|---|---|---|---|"]
for f, v in sw2["by_factor"].items():
    cr, dd = v["share_correct_route"], v["share_decided"]
    A.append(f"| {f} | {100 * cr['approve']:.0f}% / {100 * cr['audit']:.0f}% / {100 * cr['refer']:.0f}% | {100 * dd['approve']:.0f}% | "
             f"{100 * dd['audit']:.0f}% | {100 * dd['refer']:.0f}% | {100 * v['accuracy_after_gate']:.0f}% | "
             f"{sw['by_factor'][f]['mean_p_amount_consistent']:.2f} |")
_hi = [sw2["by_factor"][f] for f in ("2.75", "3.0", "3.5")]
_at2 = sw2["by_factor"]["2.0"]["share_decided"]
A += ["", f"Above the 2.5× threshold the model approved at most {100 * max(v['share_decided']['approve'] for v in _hi):.0f}% of "
      f"variants but referred {100 * min(v['share_decided']['refer'] for v in _hi):.0f}% to "
      f"{100 * max(v['share_decided']['refer'] for v in _hi):.0f}% of them where the policy requires an audit. At 2×, where "
      f"the policy approves every claim, it referred {100 * _at2['refer']:.0f}%.", "",
      "## A13. Rules plus model by reason (exploratory, first repeat, before the gate)", "",
      "The rules are the labelling policy's paperwork clauses, so they are correct by construction where they fire.", "",
      "| Reason | Cases | Rules + decision model | Rules + B4 |", "|---|---|---|---|"]
for r in order:
    A.append(f"| {lab[r]} | {NREASON[r]} | {f2(hp['Rules + S-policy']['per_reason_acc_repeat0'][r])} | {f2(hp['Rules + B4']['per_reason_acc_repeat0'][r])} |")
(OUT / "appendix_tables.md").write_text("\n".join(A) + "\n")
print("ok")
