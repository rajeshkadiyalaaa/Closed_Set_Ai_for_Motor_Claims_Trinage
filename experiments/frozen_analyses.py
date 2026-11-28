"""Analyses E1-E10 (see FROZEN_PROTOCOL.md). Usage: python frozen_analyses.py <name> [...]
names: fixed, ablations, learning, perception, counterfactual, economics, consumer, reasons, retest, timing
Each writes results/<name>.json."""
import json
import sys

import numpy as np
import pandas as pd
from scipy.stats import binomtest
from sklearn.metrics import log_loss, roc_auc_score

from common import RESULTS, cost_matrix_cost, handling_cost
from models import (C_GRID, DF, G, N, Y, System, all_systems, corrected_t, cv_splits, gate, group_bootstrap, lr,
                    metrics, pick_tau, score_features, cross_fit)
from run_cross_validation import load_store

SPLIT = DF.split.values
TR, VA, TE = (np.where(SPLIT == s)[0] for s in ("train", "val", "test"))


def save(name, obj):
    (RESULTS / f"{name}.json").write_text(json.dumps(obj, indent=2, default=float))
    print(json.dumps(obj, indent=1, default=float)[:3500])


def holm(ps):
    order = np.argsort(ps)
    adj, run = np.empty(len(ps)), 0.0
    for rank, i in enumerate(order):
        run = max(run, (len(ps) - rank) * ps[i])
        adj[i] = min(run, 1.0)
    return adj


# ---------------------------------------------------------------- E1 secondary: fixed split
def fixed():
    systems = all_systems()
    out, correct, P_te = {}, {}, {}
    for name, s in systems.items():
        C = None
        if s.kind == "combiner":
            C = min(C_GRID, key=lambda c: log_loss(Y[VA], s.fit_predict(TR, VA, C=c), labels=[0, 1, 2]))
        Pv, Pt = s.fit_predict(TR, VA, C=C), s.fit_predict(TR, TE, C=C)
        tau = pick_tau(Pv, Y[VA], cost_matrix_cost)
        g = gate(Pt, tau)
        m = metrics(Pt, Y[TE], g)
        m.update({"C": C, "tau": float(tau)})
        m["acc_ci_group_bootstrap"] = group_bootstrap(lambda ix: float((Pt.argmax(1)[np.searchsorted(TE, ix)] == Y[ix]).mean()), TE, n=2000)
        out[name], correct[name], P_te[name] = m, Pt.argmax(1) == Y[TE], Pt
    esc = float(cost_matrix_cost(Y[TE], np.full(len(TE), 2)).mean())
    mc = []
    for b in ("B4", "VLM", "B3", "B1"):
        if b in correct and "S-policy" in correct:
            a_only = int(np.sum(correct["S-policy"] & ~correct[b])); b_only = int(np.sum(~correct["S-policy"] & correct[b]))
            mc.append({"a": "S-policy", "b": b, "a_only": a_only, "b_only": b_only,
                       "p": binomtest(a_only, a_only + b_only, 0.5).pvalue if a_only + b_only else 1.0})
    for m, p in zip(mc, holm([m["p"] for m in mc])):
        m["holm_p"] = float(p)
    np.savez(RESULTS.parent / "cache" / "fixed_test_probs.npz", **{k: v for k, v in P_te.items()})
    save("fixed", {"test_n": len(TE), "escalate_all_cost": esc, "systems": out, "mcnemar_confirmatory": mc})


# ---------------------------------------------------------------- E2 ablations (CV, combiner refits)
def _cv_combiner(X):
    s = System("x", "combiner", X)
    accs, costs = [], []
    for r, f, tr, te in cv_splits():
        tau = pick_tau(cross_fit(s, tr, seed=r), Y[tr], cost_matrix_cost)
        P = s.fit_predict(tr, te)
        accs.append(float((P.argmax(1) == Y[te]).mean())); costs.append(float(cost_matrix_cost(Y[te], gate(P, tau)).mean()))
    return accs, costs


def ablations():
    full_acc, full_cost = _cv_combiner(score_features("d1_policy")[0])
    res = {"full": {"acc": np.mean(full_acc), "cost": np.mean(full_cost)}}
    variants = {f"without {q}": score_features("d1_policy", drop_question=q)[0]
                for q in ["p0_route", "p1_photo_usable", "p2_severity_consistent", "p3_more_damage_than_reported",
                          "p4_side_matches", "p5_amount_consistent", "p6_liability_unclear", "p7_theft_or_total_loss"]}
    for tag, lab in (("d1_policy_noimage", "no image"), ("d1_policy_notext", "no text"), ("d1_policy_nonumbers", "no numbers")):
        X, _, ok = score_features(tag)
        if ok.all():
            variants[lab] = X
    for name, X in variants.items():
        a, c = _cv_combiner(X)
        res[name] = {"acc": float(np.mean(a)), "cost": float(np.mean(c)),
                     "acc_diff_vs_full": corrected_t(np.array(a) - np.array(full_acc)),
                     "cost_diff_vs_full": corrected_t(np.array(c) - np.array(full_cost))}
    save("ablations", res)


# ---------------------------------------------------------------- E3 learning curve
def learning():
    systems = {k: v for k, v in all_systems().items() if k in ("S-policy", "S-generic", "VLM", "B4", "B3", "B1")}
    ev = np.concatenate([VA, TE])
    tr_groups = pd.Series(TR).groupby(G[TR]).apply(list)
    res = {k: {} for k in systems}
    for n in (25, 50, 100, 200, 400, 600):
        draws = 10 if n < 600 else 1
        for d in range(draws):
            rng = np.random.default_rng(1000 + d)
            while True:
                gl = list(tr_groups.values)
                order = rng.permutation(len(gl))
                sub = []
                for j in order:
                    if len(sub) >= n:
                        break
                    sub += gl[j]
                sub = np.array(sub)
                if np.bincount(Y[sub], minlength=3).min() >= 2:
                    break
            for k, s in systems.items():
                P = s.fit_predict(sub, ev)
                res[k].setdefault(str(n), []).append(float((P.argmax(1) == Y[ev]).mean()))
        print("n", n, {k: round(np.mean(v[str(n)]), 3) for k, v in res.items()}, flush=True)
    save("learning", {k: {n: {"mean": float(np.mean(v)), "sd": float(np.std(v)), "draws": len(v)} for n, v in d.items()}
                      for k, d in res.items()})


# ---------------------------------------------------------------- E4 perception per question
RULE_OF = {"p1_photo_usable": ("photo_unusable", -1), "p2_severity_consistent": ("severity_overclaim", -1),
           "p3_more_damage_than_reported": ("scope_review", +1), "p4_side_matches": ("angle_mismatch", -1),
           "p5_amount_consistent": ("amount_inflated", -1), "p6_liability_unclear": ("liability_unclear", +1),
           "p7_theft_or_total_loss": ("theft_or_total_loss", +1)}
GENERIC_OF = {"g2_photo_clear": ("photo_unusable", -1), "g1_damage_match": ("severity_overclaim", -1),
              "g4_amount_match": ("amount_inflated", -1)}


def rule_indicator(rule):
    trig = DF.triggered_rules
    if rule == "theft_or_total_loss":
        return trig.apply(lambda t: "theft_unverifiable" in t or "total_loss_valuation" in t).values
    return trig.apply(lambda t: rule in t).values


def perception():
    res = {}
    for tag, mapping in (("d1_policy", RULE_OF), ("vlm_policy", RULE_OF), ("d1_generic", GENERIC_OF)):
        s = pd.read_json(RESULTS / f"scores_{tag}.jsonl", lines=True).set_index("case_id").reindex(DF.case_id)
        res[tag] = {}
        for q, (rule, sign) in mapping.items():
            y = rule_indicator(rule)
            score = s[q].values * sign
            res[tag][q] = {"rule": rule, "n_positive": int(y.sum()), "auc": float(roc_auc_score(y, score)),
                           "auc_ci": group_bootstrap(lambda ix: float(roc_auc_score(y[ix], score[ix])) if 0 < y[ix].sum() < len(ix) else np.nan,
                                                     np.arange(N), n=1000)}
    save("perception", res)


# ---------------------------------------------------------------- E5 photo-quality counterfactual
def _repeat0_models():
    """For each case, the repeat-0 fold in which it was held out: (train idx, tau)."""
    store = load_store()["S-policy"]
    where = {}
    for (r, f), d in store.items():
        if r == 0:
            tau = pick_tau(d["Pin"], Y[d["tr"]], cost_matrix_cost)
            for i in d["te"]:
                where[int(i)] = (d["tr"], tau)
    return where


def counterfactual():
    X, cols, _ = score_features("d1_policy")
    cf = pd.read_json(RESULTS / "scores_d1_policy_clearcf.jsonl", lines=True).set_index("case_id")
    where = _repeat0_models()
    rows = []
    for i in np.where(DF.case_id.isin(cf.index))[0]:
        tr, tau = where[i]
        m = lr(10).fit(X[tr], Y[tr])
        Pd = m.predict_proba(X[[i]])[0]
        Pc = m.predict_proba(cf.loc[[DF.case_id[i]], cols].values)[0]
        rows.append({"case_id": DF.case_id[i], "quality": DF.photo_quality[i], "y": int(Y[i]),
                     "base": DF.base_reason_if_clear[i], "route_deg": int(Pd.argmax()), "route_clear": int(Pc.argmax()),
                     "gate_deg": int(gate(Pd[None], tau)[0]), "gate_clear": int(gate(Pc[None], tau)[0]),
                     "p1_deg": float(X[i, cols.index("p1_photo_usable")]), "p1_clear": float(cf.loc[DF.case_id[i], "p1_photo_usable"])})
    d = pd.DataFrame(rows)
    mild = d[d.quality == "mild"]
    sev = d[d.quality == "severe"]
    lab = {0: "A", 1: "R", 2: "E"}
    res = {"mild_n": len(mild),
           "mild_route_flip_rate": float((mild.route_deg != mild.route_clear).mean()),
           "mild_gated_flip_rate": float((mild.gate_deg != mild.gate_clear).mean()),
           "mild_gated_flips": mild[mild.gate_deg != mild.gate_clear].apply(lambda r: f"{lab[r.gate_clear]}->{lab[r.gate_deg]}", axis=1).value_counts().to_dict(),
           "mild_acc_degraded": float((mild.route_deg == mild.y).mean()), "mild_acc_clear": float((mild.route_clear == mild.y).mean()),
           "mild_p1_mean_degraded": float(mild.p1_deg.mean()), "mild_p1_mean_clear": float(mild.p1_clear.mean()),
           "severe_n": len(sev), "severe_escalated_rate": float((sev.gate_deg == 2).mean()),
           "severe_clear_route_matches_base": float((sev.route_clear == sev.base.map({"eligible_fast_track": 0, "appraisal_required": 2})).mean()),
           "severe_p1_mean_degraded": float(sev.p1_deg.mean()), "severe_p1_mean_clear": float(sev.p1_clear.mean())}
    d.to_csv(RESULTS / "counterfactual_cases.csv", index=False)
    save("counterfactual", res)


# ---------------------------------------------------------------- E6 economics
def economics():
    store = load_store()
    res = {"grid": [], "note": "handling model: approve costs c_fa if wrong; audit 2h (+4 if approvable); escalate h"}
    for c_fa in (5, 10, 20, 30, 50):
        for h in (0.25, 0.5, 1.0, 2.0):
            fn = lambda y, g, c=c_fa, hh=h: handling_cost(y, g, c, hh)
            cell = {"c_fa": c_fa, "h": h}
            for name in ("S-policy", "B4", "VLM"):
                if name not in store:
                    continue
                costs, esc, st, touches = [], [], [], []
                for (r, f), d in sorted(store[name].items()):
                    tau = pick_tau(d["Pin"], Y[d["tr"]], fn)
                    g = gate(d["Pout"], tau)
                    yt = Y[d["te"]]
                    costs.append(fn(yt, g).mean()); esc.append(h); st.append(np.mean(g == 0)); touches.append(1000 * np.mean(g != 0))
                cell[name] = {"cost": float(np.mean(costs)), "saving_vs_escalate_all": corrected_t(np.array(esc) - np.array(costs)),
                              "straight_through": float(np.mean(st)), "human_touches_per_1000": float(np.mean(touches))}
            res["grid"].append(cell)
    save("economics", res)


# ---------------------------------------------------------------- E7 consumer impact
def consumer():
    store = load_store()["S-policy"]
    gated = np.full(N, -1)
    for (r, f), d in store.items():
        if r == 0:
            gated[d["te"]] = gate(d["Pout"], pick_tau(d["Pin"], Y[d["tr"]], cost_matrix_cost))
    honest = Y == 0
    delayed = honest & (gated != 0)
    q = DF.photo_quality.values
    age = pd.cut(DF.insured_age, [0, 34, 49, 200], labels=["<35", "35-49", ">=50"]).astype(str).values
    sex = DF.source_insured_sex.values
    res = {"honest_n": int(honest.sum()), "honest_delay_rate": float(delayed[honest].mean())}
    for qq in ("clear", "mild"):
        m = honest & (q == qq)
        res[f"honest_delay_rate_{qq}"] = float(delayed[m].mean())
        res[f"honest_delay_rate_{qq}_ci"] = group_bootstrap(lambda ix: float(delayed[ix].mean()), np.where(m)[0], n=2000)
    wa = (gated == 1) & (Y != 1)
    res["wrongful_audits"] = {"total": int(wa.sum()), "true_approve": int((wa & (Y == 0)).sum()), "true_escalate": int((wa & (Y == 2)).sum())}
    res["wrong_approvals"] = int(((gated == 0) & (Y != 0)).sum())
    for nm, attr in (("sex", sex), ("age_band", age)):
        res[f"by_{nm}"] = {}
        for v in sorted(set(attr)):
            m = attr == v
            res[f"by_{nm}"][v] = {"n": int(m.sum()), "error_rate": float((gated[m] != Y[m]).mean()),
                                  "honest_delay_rate": float(delayed[m & honest].mean()) if (m & honest).any() else None,
                                  "audit_rate": float((gated[m] == 1).mean())}
    sv = sorted(set(sex))
    if len(sv) == 2:
        a, b = sv
        diff = lambda ix: float((gated[ix][sex[ix] == a] != Y[ix][sex[ix] == a]).mean() - (gated[ix][sex[ix] == b] != Y[ix][sex[ix] == b]).mean())
        res["error_rate_diff_sex"] = {"pair": f"{a} - {b}", "value": diff(np.arange(N)), "ci": group_bootstrap(diff, np.arange(N), n=2000)}
    save("consumer", res)


# ---------------------------------------------------------------- E8 reason codes
REASON_Q = {"photo_unusable": ("p1_photo_usable", -1), "theft_or_total_loss": ("p7_theft_or_total_loss", +1),
            "severity_overclaim": ("p2_severity_consistent", -1), "angle_mismatch": ("p4_side_matches", -1),
            "amount_inflated": ("p5_amount_consistent", -1), "scope_review": ("p3_more_damage_than_reported", +1),
            "liability_unclear": ("p6_liability_unclear", +1)}


def reasons():
    res = {}
    for tag in ("d1_policy", "vlm_policy"):
        s = pd.read_json(RESULTS / f"scores_{tag}.jsonl", lines=True).set_index("case_id").reindex(DF.case_id)
        V = np.column_stack([s[q].values if sign > 0 else 1 - s[q].values for q, sign in REASON_Q.values()])
        names = list(REASON_Q)
        code = np.array(names)[V.argmax(1)]
        true = DF.primary_reason.replace({"theft_unverifiable": "theft_or_total_loss", "total_loss_valuation": "theft_or_total_loss"}).values
        m = np.isin(true, names)
        per = {r: {"n": int((true == r).sum()), "recall": float((code[true == r] == r).mean())} for r in names}
        res[tag] = {"n_cases_with_rule": int(m.sum()), "reason_code_accuracy": float((code[m] == true[m]).mean()),
                    "per_rule": per}
    save("reasons", res)


# ---------------------------------------------------------------- E9 same-day stability (fixed-split model)
def retest():
    X, cols, _ = score_features("d1_policy")
    r2 = pd.read_json(RESULTS / "scores_d1_policy_retest.jsonl", lines=True).set_index("case_id")
    s = System("S-policy", "combiner", X)
    C = min(C_GRID, key=lambda c: log_loss(Y[VA], s.fit_predict(TR, VA, C=c), labels=[0, 1, 2]))
    tau = pick_tau(s.fit_predict(TR, VA, C=C), Y[VA], cost_matrix_cost)
    m = lr(C).fit(X[TR], Y[TR])
    ids = [c for c in DF.case_id[TE] if c in r2.index]
    idx = [int(np.where(DF.case_id == c)[0][0]) for c in ids]
    X1, X2 = X[idx], r2.loc[ids, cols].values
    P1, P2 = m.predict_proba(X1), m.predict_proba(X2)
    g1, g2 = gate(P1, tau), gate(P2, tau)
    lab = {0: "A", 1: "R", 2: "E"}
    flips = pd.Series([f"{lab[a]}->{lab[b]}" for a, b in zip(g1, g2) if a != b]).value_counts().to_dict()
    save("retest", {"n": len(ids), "identical_responses": int(np.all(np.isclose(X1, X2, atol=1e-9), axis=1).sum()),
                    "route_answer_agreement": float(np.mean(X1[:, :3].argmax(1) == X2[:, :3].argmax(1))),
                    "combiner_route_agreement": float(np.mean(P1.argmax(1) == P2.argmax(1))),
                    "gated_agreement": float(np.mean(g1 == g2)), "gated_flips": flips,
                    "automated_first_run": int(np.sum(g1 != 2)),
                    "max_abs_answer_change": dict(zip(cols, np.abs(X1 - X2).max(0).round(4).tolist())),
                    "max_abs_combiner_prob_change": float(np.abs(P1 - P2).max())})


# ---------------------------------------------------------------- E10 efficiency
PRICES = {"decision_in": 0.10, "vlm_in": 0.75, "vlm_out": 3.75}   # US$ per million tokens, list prices on run date


def timing():
    t = pd.read_json(RESULTS / "timing_interleaved.jsonl", lines=True)
    res = {"prices_usd_per_million": PRICES}
    for sysname, d in t.groupby("system"):
        if sysname == "decision":
            usd = d.tokens_input * PRICES["decision_in"] / 1e6
        else:
            usd = d.tokens_input * PRICES["vlm_in"] / 1e6 + (d.tokens_output + d.tokens_thinking) * PRICES["vlm_out"] / 1e6
        res[sysname] = {"n": len(d), "median_latency_s": float(d.latency_s.median()), "p90_latency_s": float(d.latency_s.quantile(0.9)),
                        "mean_input_tokens": float(d.tokens_input.mean()), "mean_output_tokens": float(d.tokens_output.mean()),
                        "mean_thinking_tokens": float(d.tokens_thinking.mean()),
                        "share_with_thinking": float((d.tokens_thinking > 0).mean()), "usd_per_1000": float(1000 * usd.mean())}
    if "vlm" in res and "decision" in res:
        res["latency_ratio"] = res["vlm"]["median_latency_s"] / res["decision"]["median_latency_s"]
        res["cost_ratio"] = res["vlm"]["usd_per_1000"] / res["decision"]["usd_per_1000"]
    save("timing", res)




# ---------------------------------------------------------------- E7b exploratory: sex gap in honest-claim delay
def fairness():
    import statsmodels.formula.api as smf
    k = pd.read_csv(RESULTS.parent.parent / "Orginal_Datasets" / "insurance_claims.csv")
    sex = DF.source_insured_sex.values
    honest = Y == 0
    store = load_store()
    res = {"note": "exploratory; sex is never a model input"}
    for name in ("S-policy", "B4", "VLM"):
        gaps = []
        for r in range(5):
            g = np.full(N, -1)
            for (rr, f), d in store[name].items():
                if rr == r:
                    g[d["te"]] = gate(d["Pout"], pick_tau(d["Pin"], Y[d["tr"]], cost_matrix_cost))
            dl = honest & (g != 0)
            gaps.append(float(dl[honest & (sex == "FEMALE")].mean() - dl[honest & (sex == "MALE")].mean()))
            if r == 0 and name == "S-policy":
                g0 = g
        res[name] = {"female_minus_male_honest_delay_by_repeat": gaps, "mean": float(np.mean(gaps))}
    d = DF.copy()
    d["delayed"] = (g0 != 0).astype(int)
    for c in ("incident_type", "incident_severity", "police_report_available", "authorities_contacted", "property_damage"):
        d[c] = d.source_claim_row.map(k[c].fillna("none"))
    d["logamt"] = np.log(d.claimed_repair_amount)
    h = d[honest]
    f = ("delayed ~ C(source_insured_sex) + C(photo_quality) + C(incident_type) + C(incident_severity) + logamt + "
         "C(police_report_available) + C(authorities_contacted) + C(property_damage) + insured_age + months_as_customer + "
         "policy_annual_premium + C(policy_deductible) + witnesses + number_of_vehicles + vehicle_year")
    for label, formula in (("unadjusted", "delayed ~ C(source_insured_sex)"), ("adjusted_for_all_inputs_except_image", f)):
        m = smf.logit(formula, data=h).fit(disp=0, maxiter=200, cov_type="cluster", cov_kwds={"groups": h.group})
        k_ = "C(source_insured_sex)[T.MALE]"
        res[f"logit_{label}"] = {"male_coef": float(m.params[k_]), "p": float(m.pvalues[k_]),
                                 "ci": [float(x) for x in m.conf_int().loc[k_]]}
    save("fairness", res)




# ---------------------------------------------------------------- (a) exploratory: hybrid = paperwork rules + model
def _paperwork():
    """Rules decidable from text and numbers alone (published policy): returns (forced_label or -1, approval_eligible)."""
    from common import CONFIG
    k = pd.read_csv(RESULTS.parent.parent / "Orginal_Datasets" / "insurance_claims.csv")
    a = CONFIG["amounts"]
    forced = np.full(N, -1)
    eligible = np.zeros(N, bool)
    for i, r in DF.iterrows():
        row = k.iloc[int(r.source_claim_row)]
        sev, it = row.incident_severity, row.incident_type
        ref = a["median_by_extent"][CONFIG["reference_extent_by_severity"][sev]]
        if it == "Vehicle Theft" or sev == "Total Loss":
            forced[i] = 2
        elif r.claimed_repair_amount / ref > a["inflation_detect_ratio"]:
            forced[i] = 1
        elif it == "Multi-vehicle Collision" and row.police_report_available == "?":
            forced[i] = 2
        eligible[i] = (sev in ("Trivial Damage", "Minor Damage") and r.claimed_repair_amount <= a["fast_track_limit"]
                       and r.claimed_repair_amount >= int(r.policy_deductible) + a["min_margin_over_deductible"])
    return forced, eligible


def _hybrid_probs(s, tr, te, forced, eligible):
    """Rules decide where they fire (one-hot); the model, trained only on rule-free training cases, decides the rest.
    An approval is converted to escalation when the paperwork makes the claim ineligible for fast-track."""
    free_tr = tr[forced[tr] < 0]
    P = np.zeros((len(te), 3))
    rule = forced[te] >= 0
    P[rule, forced[te][rule]] = 1.0
    if (~rule).any():
        Pm = s.fit_predict(free_tr, te[~rule])
        inel = ~eligible[te[~rule]]
        Pm[inel, 2] += Pm[inel, 0]
        Pm[inel, 0] = 0.0
        P[~rule] = Pm
    return P


def hybrid():
    forced, eligible = _paperwork()
    systems = all_systems()
    names = ["S-policy", "VLM", "B4", "B3"]
    res = {"note": "exploratory, designed after seeing the main results", "rule_share": float((forced >= 0).mean()),
           "rule_accuracy_where_fired": float((forced[forced >= 0] == Y[forced >= 0]).mean()), "systems": {}}
    per = {}
    reasons = DF.primary_reason.values
    for nm in names:
        s = systems[nm]
        folds, pred0 = [], np.full(N, -1)
        for r, f, tr, te in cv_splits():
            Pin = np.zeros((len(tr), 3))
            for a_, b_ in __import__("sklearn.model_selection", fromlist=["StratifiedGroupKFold"]).StratifiedGroupKFold(
                    5, shuffle=True, random_state=r).split(tr, Y[tr], G[tr]):
                Pin[b_] = _hybrid_probs(s, tr[a_], tr[b_], forced, eligible)
            tau = pick_tau(Pin, Y[tr], cost_matrix_cost)
            P = _hybrid_probs(s, tr, te, forced, eligible)
            g = gate(P, tau)
            m = metrics(P, Y[te], g)
            folds.append(m)
            if r == 0:
                pred0[te] = P.argmax(1)
        per[nm] = folds
        res["systems"][f"Rules + {nm}"] = {k: float(np.nanmean([x[k] for x in folds])) for k in folds[0]}
        res["systems"][f"Rules + {nm}"]["per_reason_acc_repeat0"] = {rs: float((pred0[reasons == rs] == Y[reasons == rs]).mean())
                                                                      for rs in sorted(set(reasons))}
        print("done", nm, round(res["systems"][f"Rules + {nm}"]["acc"], 3), flush=True)
    base = {x: fold_results_for(x) for x in ("S-policy", "B4")}
    res["diffs"] = {}
    for a_, b_ in (("S-policy", "B4"), ("S-policy", "VLM"), ("S-policy", "B3")):
        for k in ("acc", "macro_f1", "cost"):
            res["diffs"][f"Rules+{a_} - Rules+{b_} ({k})"] = corrected_t([x[k] - z[k] for x, z in zip(per[a_], per[b_])])
    for nm in ("S-policy", "B4"):
        for k in ("acc", "macro_f1", "cost"):
            res["diffs"][f"Rules+{nm} - {nm} alone ({k})"] = corrected_t([x[k] - z[k] for x, z in zip(per[nm], base[nm])])
    save("hybrid", res)


def fold_results_for(name):
    store = load_store()[name]
    out = []
    for (r, f), d in sorted(store.items()):
        tau = pick_tau(d["Pin"], Y[d["tr"]], cost_matrix_cost)
        out.append(metrics(d["Pout"], Y[d["te"]], gate(d["Pout"], tau)))
    return out


# ---------------------------------------------------------------- (b) exploratory: permutation test for the sex gap
def permutation():
    rng = np.random.default_rng(SEED_PERM)
    sex = DF.source_insured_sex.values
    honest = Y == 0
    store = load_store()
    groups = DF.group.values
    gsex = pd.Series(sex, index=groups).groupby(level=0).first()   # one sex per claim
    res = {"note": "exploratory; claim-level label permutation, 10,000 draws, two-sided", "n_permutations": 10000}
    for name in ("S-policy", "VLM", "B4"):
        delayed = []
        for r in range(5):
            g = np.full(N, -1)
            for (rr, f), d in store[name].items():
                if rr == r:
                    g[d["te"]] = gate(d["Pout"], pick_tau(d["Pin"], Y[d["tr"]], cost_matrix_cost))
            delayed.append(honest & (g != 0))
        D = np.mean(delayed, axis=0)            # per-case delay rate averaged over the 5 repeats

        def gap(sx):
            return D[honest & (sx == "FEMALE")].mean() - D[honest & (sx == "MALE")].mean()

        obs = gap(sex)
        perm = np.empty(10000)
        for b in range(10000):
            shuffled = pd.Series(rng.permutation(gsex.values), index=gsex.index)
            perm[b] = gap(shuffled.reindex(groups).values)
        res[name] = {"observed_gap": float(obs), "p_two_sided": float((np.abs(perm) >= abs(obs)).mean()),
                     "perm_95pct_abs_gap": float(np.percentile(np.abs(perm), 95))}
    save("permutation", res)


SEED_PERM = 20271127


if __name__ == "__main__":
    for name in sys.argv[1:]:
        globals()[name]()
