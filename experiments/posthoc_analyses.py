"""Post hoc analyses added after the first internal review (items REV-1..REV-14). All are post hoc and computed from cached model outputs
(cache/cv_store.npz, cache/cv_store_b4t.npz); no new model calls. Usage: python posthoc_analyses.py <name> [...]
names: gated, coverage, calibration, econ2, reasons2, sexgap, b4cf, holm"""
import json
import sys

import numpy as np
import pandas as pd
from scipy import stats
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score, log_loss

from common import CACHE, CONFIG, RESULTS, cost_matrix_cost
from models import DF, N, Y, corrected_t, gate, pick_tau, ece
from run_cross_validation import load_store

REASON = DF.primary_reason.values
PHOTO_REASONS = ["photo_unusable", "severity_overclaim", "angle_mismatch", "scope_review"]
PHOTO = np.isin(REASON, PHOTO_REASONS)
MAIN = ["S-policy", "B4", "VLM", "TEXT-RULE"]


def save(name, obj):
    (RESULTS / f"posthoc_{name}.json").write_text(json.dumps(obj, indent=2, default=float))
    print(json.dumps(obj, indent=1, default=float)[:4000])


def full_store():
    st = load_store()
    for p in sorted(CACHE.glob("cv_store_b4t_part*.npz")):
        z = np.load(p, allow_pickle=True)
        for k in z.files:
            name, r, f, part = k.split("|")
            st.setdefault(name, {}).setdefault((int(r), int(f)), {})[part] = z[k]
    return st


def se_corrected(d, k=5):
    d = np.asarray(d, float)
    return np.sqrt((1 / len(d) + (1 / k) / (1 - 1 / k)) * d.var(ddof=1))


def tost(d, margin):
    d = np.asarray(d, float); m, se, df = d.mean(), se_corrected(d), len(d) - 1
    p1 = stats.t.sf((m + margin) / se, df); p2 = stats.t.sf((margin - m) / se, df)
    h = stats.t.ppf(0.95, df) * se
    return {"margin": margin, "mean": float(m), "ci90": [float(m - h), float(m + h)], "p_tost": float(max(p1, p2))}


def f1m(y, p):
    labs = sorted(set(y))
    return float(f1_score(y, p, labels=labs, average="macro", zero_division=0))


# ---------------------------------------------------------------- REV-1/2/3 gated metrics, strata, equivalence
def gated():
    st = full_store()
    names = [n for n in MAIN + ["B4T"] if n in st]
    per = {n: [] for n in names}
    for n in names:
        for (r, f), d in sorted(st[n].items()):
            te, tr = d["te"], d["tr"]
            y, P = Y[te], d["Pout"]
            tau = pick_tau(d["Pin"], Y[tr], cost_matrix_cost)
            g, pred = gate(P, tau), P.argmax(1)
            ph = PHOTO[te]
            per[n].append({
                "acc_ungated": float((pred == y).mean()), "f1_ungated": f1m(y, pred),
                "acc_gated": float((g == y).mean()), "f1_gated": f1m(y, g),
                "straight_through": float((g == 0).mean()),
                "approval_precision": float((y[g == 0] == 0).mean()) if (g == 0).any() else np.nan,
                "photo_acc": float((pred[ph] == y[ph]).mean()), "photo_f1": f1m(y[ph], pred[ph]),
                "text_acc": float((pred[~ph] == y[~ph]).mean()), "text_f1": f1m(y[~ph], pred[~ph]),
                "photo_acc_gated": float((g[ph] == y[ph]).mean()), "text_acc_gated": float((g[~ph] == y[~ph]).mean())})
    res = {"note": "post hoc (round-1 review). Gated = decision after the confidence gate (referral counts as correct only "
                   "for refer-class claims). Photo stratum = reasons 1,4,5,7 (n=210); text stratum = the other 790.",
           "n_photo": int(PHOTO.sum()), "systems": {}, "diffs": {}, "tost": {}, "fold_diffs_acc_S_minus_B4": []}
    for n in names:
        keys = per[n][0].keys()
        res["systems"][n] = {k: float(np.nanmean([x[k] for x in per[n]])) for k in keys}
    for a, b in [("S-policy", "B4"), ("S-policy", "B4T"), ("S-policy", "VLM"), ("S-policy", "TEXT-RULE"), ("B4", "TEXT-RULE")]:
        if a in per and b in per:
            for k in ("acc_ungated", "acc_gated", "f1_gated", "photo_acc", "photo_f1", "text_acc", "text_f1", "approval_precision"):
                res["diffs"][f"{a} - {b} ({k})"] = corrected_t([x[k] - z[k] for x, z in zip(per[a], per[b])])
    d_un = [x["acc_ungated"] - z["acc_ungated"] for x, z in zip(per["S-policy"], per["B4"])]
    d_g = [x["acc_gated"] - z["acc_gated"] for x, z in zip(per["S-policy"], per["B4"])]
    res["fold_diffs_acc_S_minus_B4"] = d_un
    for m in (0.03, 0.05):
        res["tost"][f"ungated_margin_{m}"] = tost(d_un, m)
        res["tost"][f"gated_margin_{m}"] = tost(d_g, m)
    save("gated", res)


# ---------------------------------------------------------------- REV-4 risk-coverage and matched straight-through
def coverage():
    st = full_store()
    names = [n for n in ["S-policy", "B4", "B4T", "VLM"] if n in st]
    grid = np.round(np.arange(0.05, 0.451, 0.05), 2)
    curves, matched = {}, {n: {s: [] for s in grid} for n in names}
    for n in names:
        rows = []
        for (r, f), d in sorted(st[n].items()):
            y, P = Y[d["te"]], d["Pout"]
            cand = np.where(P.argmax(1) == 0)[0]
            order = cand[np.argsort(-P[cand, 0])]
            wrong = np.cumsum(y[order] != 0)
            for s in grid:
                k = int(round(s * len(y)))
                matched[n][s].append(np.nan if k > len(order) or k == 0 else wrong[k - 1] / len(y) * 100)
        curves[n] = {str(s): float(np.nanmean(matched[n][s])) for s in grid}
    res = {"note": "post hoc. Approvals ranked by approval probability among predicted approvals; wrong approvals per 100 "
                   "claims when exactly s of claims are approved (s = straight-through share).", "curves": curves, "diffs": {}}
    for b in [x for x in ("B4", "B4T", "VLM") if x in names]:
        for s in grid:
            a_, b_ = np.array(matched["S-policy"][s]), np.array(matched[b][s])
            ok = ~np.isnan(a_) & ~np.isnan(b_)
            if ok.sum() >= 20:
                res["diffs"][f"S-policy - {b} @ST={s}"] = {**corrected_t(a_[ok] - b_[ok]), "n_folds": int(ok.sum())}
    save("coverage", res)


# ---------------------------------------------------------------- REV-5 calibration on equal footing
def recalibrate(Pin, ytr, Pout):
    L = lambda P: np.log(np.clip(P, 1e-6, 1))
    m = LogisticRegression(C=1.0, max_iter=5000).fit(L(Pin), ytr)
    return m.predict_proba(L(Pin)), m.predict_proba(L(Pout))


def calibration():
    st = full_store()
    names = [n for n in ["S-policy", "B4", "B4T", "VLM"] if n in st]
    per = {}
    for n in names:
        for mode in ("raw", "recal"):
            rows = []
            for (r, f), d in sorted(st[n].items()):
                Pin, Pout, ytr, y = d["Pin"], d["Pout"], Y[d["tr"]], Y[d["te"]]
                if mode == "recal":
                    Pin, Pout = recalibrate(Pin, ytr, Pout)
                tau = pick_tau(Pin, ytr, cost_matrix_cost)
                g, pred = gate(Pout, tau), Pout.argmax(1)
                rows.append({"acc": float((pred == y).mean()), "ece": float(ece(Pout.max(1), pred == y)),
                             "brier": float(((Pout - np.eye(3)[y]) ** 2).sum(1).mean()),
                             "logloss": float(log_loss(y, np.clip(Pout, 1e-6, 1), labels=[0, 1, 2])),
                             "cost": float(cost_matrix_cost(y, g).mean()), "straight_through": float((g == 0).mean()),
                             "wrong_approvals": int(((g == 0) & (y != 0)).sum())})
            per[(n, mode)] = rows
    res = {"note": "post hoc. 'recal' = multinomial logistic recalibration of log-probabilities fitted on each fold's "
                   "cross-fitted training predictions (Pin), applied to the outer fold. ECE: 10 equal-width bins, top-label.",
           "systems": {}, "diffs": {}}
    for (n, mode), rows in per.items():
        res["systems"][f"{n} [{mode}]"] = {k: float(np.mean([x[k] for x in rows])) for k in rows[0]}
    for b in [x for x in ("B4", "B4T", "VLM") if x in names]:
        for mode in ("raw", "recal"):
            for k in ("ece", "brier", "logloss", "cost", "acc"):
                res["diffs"][f"S-policy - {b} [{mode}] ({k})"] = corrected_t(
                    [x[k] - z[k] for x, z in zip(per[("S-policy", mode)], per[(b, mode)])])
    save("calibration", res)


# ---------------------------------------------------------------- REV-6 economics v2
def overpayment():
    """Money at stake if a non-approvable claim is approved. Audit-class: the excess over the reference cost of the
    damage the photograph supports (side mismatch: the whole amount). Refer-class: phi x claimed amount (assumption)."""
    a = CONFIG["amounts"]; med = a["median_by_extent"]
    k = pd.read_csv(RESULTS.parent.parent / "Orginal_Datasets" / "insurance_claims.csv")
    out = np.zeros(N)
    for i, r in DF.iterrows():
        sev = k.iloc[int(r.source_claim_row)].incident_severity
        amt = r.claimed_repair_amount
        rs = r.primary_reason
        if rs == "amount_inflated":
            out[i] = amt - med[CONFIG["reference_extent_by_severity"][sev]]
        elif rs == "severity_overclaim":
            out[i] = max(amt - med["localized"], 0)
        elif rs == "angle_mismatch":
            out[i] = amt
        else:
            out[i] = amt
    return out


def make_cost(c_fa, h, delay=0.0, miss=0.0, wa="fixed", weights=None, cfa_vec=None):
    """Handling model v2. approve: c_fa if wrong. audit: 2h + surcharge if approvable (+delay); catches non-approvable.
    refer: h (+delay if approvable) + miss*c_fa if non-approvable (reviewer misses it). wa: surcharge 'fixed' (=4) or
    'prop' (=2h). weights: per-class prevalence weights. cfa_vec: per-case wrong-approval cost (money variant)."""
    w = None if weights is None else np.asarray(weights, float)

    def fn(y, g, idx=None):
        cf = c_fa if cfa_vec is None else cfa_vec[idx]
        c = np.zeros(len(y), float)
        appr, aud, ref = g == 0, g == 1, g == 2
        c[appr & (y != 0)] = (cf if np.isscalar(cf) else cf[appr & (y != 0)])
        c[aud] = 2 * h
        c[aud & (y == 0)] += (4.0 if wa == "fixed" else 2 * h) + delay
        c[ref] = h
        c[ref & (y == 0)] += delay
        if miss:
            mm = ref & (y != 0)
            c[mm] += miss * (cf if np.isscalar(cf) else cf[mm])
        return c * (1.0 if w is None else w[y])
    return fn


def _tau_cost(fn, P, y, idx):
    best = None
    from models import GRID
    for t in GRID:
        g = gate(P, t)
        key = (fn(y, g, idx).mean(), -np.mean(g != 2))
        if best is None or key < best[0]:
            best = (key, t)
    return best[1]


def econ_cell(st, names, fn):
    out = {}
    for n in names:
        sav, cost = [], []
        for (r, f), d in sorted(st[n].items()):
            tr, te = d["tr"], d["te"]
            tau = _tau_cost(fn, d["Pin"], Y[tr], tr)
            g = gate(d["Pout"], tau)
            c = fn(Y[te], g, te).mean()
            esc = fn(Y[te], np.full(len(te), 2), te).mean()
            sav.append((esc - c) / esc); cost.append(c)
        out[n] = sav
    return out


def econ2():
    st = full_store()
    names = [n for n in ["S-policy", "B4", "B4T", "VLM", "TEXT-RULE"] if n in st]
    prev = {"benchmark": None, "mix_70_10_20": [0.70 / 0.50, 0.10 / 0.15, 0.20 / 0.35],
            "mix_80_5_15": [0.80 / 0.50, 0.05 / 0.15, 0.15 / 0.35]}
    variants = {"base": {}, "delay_0.5h": {"delay": "0.5h"}, "miss_0.1": {"miss": 0.1}, "miss_0.2": {"miss": 0.2},
                "delay+miss0.1": {"delay": "0.5h", "miss": 0.1}, "surcharge_prop": {"wa": "prop"}}
    res = {"note": "post hoc. Savings are shares of the refer-everything cost under the same variant; paired differences use "
                   "the corrected resampled t-test over 25 folds; tau is re-selected per fold on cross-fitted training "
                   "predictions under the variant's cost.", "cells": []}
    for vname, v in variants.items():
        for pname, wts in prev.items():
            if pname != "benchmark" and vname not in ("base", "delay+miss0.1"):
                continue
            for c_fa in (5, 10, 20, 30, 50):
                for h in (0.25, 0.5, 1.0, 2.0):
                    kw = dict(v)
                    if kw.get("delay") == "0.5h":
                        kw["delay"] = 0.5 * h
                    fn = make_cost(c_fa, h, weights=wts, **kw)
                    sav = econ_cell(st, names, fn)
                    cell = {"variant": vname, "prevalence": pname, "c_fa": c_fa, "h": h, "ratio": c_fa / h}
                    for n in names:
                        cell[n] = corrected_t(sav[n])
                    for b in [x for x in ("B4", "B4T", "VLM", "TEXT-RULE") if x in names]:
                        cell[f"S-policy - {b}"] = corrected_t(np.array(sav["S-policy"]) - np.array(sav[b]))
                    res["cells"].append(cell)
            print("done", vname, pname, flush=True)
    # money variant: wrong-approval cost = money at stake; h in US$
    op = overpayment()
    aud = Y == 1
    res["money"] = {"mean_overpayment_audit_class": float(op[aud].mean()),
                    "median_claimed_amount_refer_class": float(np.median(DF.claimed_repair_amount.values[Y == 2])),
                    "cells": []}
    for phi in (0.5, 1.0):
        vec = np.where(Y == 2, phi * DF.claimed_repair_amount.values, op)
        for h in (100, 200, 400, 800):
            fn = make_cost(None, h, cfa_vec=vec)
            sav = econ_cell(st, names, fn)
            cell = {"phi_refer_class": phi, "h_usd": h}
            for n in names:
                cell[n] = corrected_t(sav[n])
            for b in [x for x in ("B4", "B4T", "VLM", "TEXT-RULE") if x in names]:
                cell[f"S-policy - {b}"] = corrected_t(np.array(sav["S-policy"]) - np.array(sav[b]))
            res["money"]["cells"].append(cell)
    save("econ2", res)


# ---------------------------------------------------------------- REV-9 reason codes on routed claims
REASON_Q = {"photo_unusable": ("p1_photo_usable", -1), "theft_or_total_loss": ("p7_theft_or_total_loss", +1),
            "severity_overclaim": ("p2_severity_consistent", -1), "angle_mismatch": ("p4_side_matches", -1),
            "amount_inflated": ("p5_amount_consistent", -1), "scope_review": ("p3_more_damage_than_reported", +1),
            "liability_unclear": ("p6_liability_unclear", +1)}
CODE_ROUTE = {"photo_unusable": 2, "theft_or_total_loss": 2, "severity_overclaim": 1, "angle_mismatch": 1,
              "amount_inflated": 1, "scope_review": 2, "liability_unclear": 2}


def gated_repeat0(name, st):
    g = np.full(N, -1)
    for (r, f), d in st[name].items():
        if r == 0:
            g[d["te"]] = gate(d["Pout"], pick_tau(d["Pin"], Y[d["tr"]], cost_matrix_cost))
    return g


def reasons2():
    st = full_store()
    s = pd.read_json(RESULTS / "scores_d1_policy.jsonl", lines=True).set_index("case_id").reindex(DF.case_id)
    V = np.column_stack([s[q].values if sign > 0 else 1 - s[q].values for q, sign in REASON_Q.values()])
    names = list(REASON_Q)
    code = np.array(names)[V.argmax(1)]
    true = pd.Series(REASON).replace({"theft_unverifiable": "theft_or_total_loss", "total_loss_valuation": "theft_or_total_loss"}).values
    g = gated_repeat0("S-policy", st)
    implied = np.array([CODE_ROUTE[c] for c in code])
    audited = g == 1
    referred = g == 2
    res = {"note": "post hoc, decision model, first CV repeat, after the gate",
           "n_audited": int(audited.sum()),
           "code_correct_among_audited": float((code[audited] == true[audited]).mean()),
           "audited_true_audit_class": int((audited & (Y == 1)).sum()),
           "code_correct_among_correct_audits": float((code[audited & (Y == 1)] == true[audited & (Y == 1)]).mean()),
           "n_referred": int(referred.sum()),
           "referred_approvable": int((referred & (Y == 0)).sum()),
           "referred_approvable_with_trigger_code": float(np.isin(code[referred & (Y == 0)], names).mean()),
           "route_vs_code_disagree_nonapprove": float((implied[g != 0] != g[g != 0]).mean()),
           "code_max_score_referred_approvable_median": float(np.median(V.max(1)[referred & (Y == 0)])),
           "code_max_score_trigger_cases_median": float(np.median(V.max(1)[np.isin(true, names)]))}
    save("reasons2", res)


# ---------------------------------------------------------------- REV-14 sex-gap trace and hybrid gap
def sexgap():
    import statsmodels.formula.api as smf
    st = load_store()
    sex = DF.source_insured_sex.values
    honest = Y == 0
    from models import score_features
    X, cols, _ = score_features("d1_policy")
    D = []
    for r in range(5):
        g = np.full(N, -1)
        for (rr, f), d in st["S-policy"].items():
            if rr == r:
                g[d["te"]] = gate(d["Pout"], pick_tau(d["Pin"], Y[d["tr"]], cost_matrix_cost))
        D.append((g != 0).astype(float))
    delay = np.mean(D, axis=0)
    df = pd.DataFrame(X, columns=[c.replace(":", "_") for c in cols])
    df["delay"] = delay; df["male"] = (sex == "MALE").astype(int); df["mild"] = (DF.photo_quality.values == "mild").astype(int)
    df["extent"] = DF.get("visible_extent", pd.Series(["na"] * N)).values if "visible_extent" in DF else "na"
    h = df[honest].copy()
    base = smf.ols("delay ~ male", h).fit()
    res = {"note": "post hoc trace of the exploratory sex gap (decision model, delay averaged over 5 repeats, approvable claims)",
           "gap_unadjusted": float(-base.params["male"]), "adjusted_one_at_a_time": {}, "answer_means_by_sex": {}}
    for c in [x for x in h.columns if x.startswith("p") and "route" not in x] + ["mild"]:
        m = smf.ols(f"delay ~ male + Q('{c}')", h).fit()
        res["adjusted_one_at_a_time"][c] = float(-m.params["male"])
        res["answer_means_by_sex"][c] = {"female": float(h.loc[h.male == 0, c].mean()), "male": float(h.loc[h.male == 1, c].mean())}
    allp = [x for x in h.columns if x.startswith("p") and "route" not in x]
    m = smf.ols("delay ~ male + " + " + ".join(f"Q('{c}')" for c in allp), h).fit()
    res["gap_adjusted_all_7_checks"] = float(-m.params["male"])
    save("sexgap", res)


# ---------------------------------------------------------------- REV-12 Holm over the four primary CV contrasts
def holm():
    cv = json.loads((RESULTS / "cv_main.json").read_text())["diffs"]
    fam = ["S-policy - B4 (acc)", "S-policy - VLM (acc)", "S-policy - B3 (acc)", "S-policy - B1 (acc)"]
    ps = np.array([cv[k]["p"] for k in fam])
    order = np.argsort(ps); adj = np.empty(4); run = 0
    for rank, i in enumerate(order):
        run = max(run, (4 - rank) * ps[i]); adj[i] = min(run, 1)
    save("holm", {"note": "post hoc: the frozen confirmatory family (declared for the fixed split) applied to the CV contrasts",
                  "family": {k: {"p": float(p), "holm_p": float(a)} for k, p, a in zip(fam, ps, adj)}})



# ---------------------------------------------------------------- REV-13 photo-degradation counterfactual for B4
def b4cf():
    import torch
    from PIL import Image
    from transformers import CLIPModel, CLIPProcessor
    from common import data_path
    from models import System, clip_emb
    import models
    mild = np.where(DF.photo_quality.values == "mild")[0]
    dev = "mps" if torch.backends.mps.is_available() else "cpu"
    cm = CLIPModel.from_pretrained("openai/clip-vit-base-patch32").to(dev).eval()
    proc = CLIPProcessor.from_pretrained("openai/clip-vit-base-patch32")
    embs = []
    with torch.no_grad():
        for i in range(0, len(mild), 32):
            ims = [Image.open(data_path(CONFIG["paths"]["cardd_coco_dir"]) / DF.cardd_subset[j] / DF.cardd_file[j]).convert("RGB")
                   for j in mild[i:i + 32]]
            o = cm.get_image_features(**proc(images=ims, return_tensors="pt").to(dev))
            o = o if isinstance(o, torch.Tensor) else o.pooler_output
            embs.append(torch.nn.functional.normalize(o, dim=-1).cpu().numpy())
    Ec = np.vstack(embs)
    st = load_store()
    E0 = clip_emb().copy()
    gd, gc = np.full(N, -1), np.full(N, -1)
    for (r, f), d in sorted(st["B4"].items()):
        if r != 0:
            continue
        tr, te = d["tr"], d["te"]
        tau = pick_tau(d["Pin"], Y[tr], cost_matrix_cost)
        tm = np.intersect1d(te, mild)
        s = System("B4", "B4")
        models._CLIP = E0
        Pd = s.fit_predict(tr, tm)
        E1 = E0.copy(); E1[mild] = Ec
        models._CLIP = E1
        Pc = s.fit_predict(tr, tm)          # same training data (training rows unchanged: mild rows in te only)
        models._CLIP = E0
        gd[tm], gc[tm] = gate(Pd, tau), gate(Pc, tau)
    m = mild
    flip = gd[m] != gc[m]
    lab = {0: "A", 1: "R", 2: "E"}
    res = {"note": "post hoc; B4 refitted per first-repeat fold (same training data), mild cases scored with degraded vs clear "
                   "source photo; gated with the fold's tau", "n": int(len(m)), "gated_flips": int(flip.sum()),
           "flip_rate": float(flip.mean()),
           "flips": pd.Series([f"{lab[a]}->{lab[b]}" for a, b in zip(gc[m][flip], gd[m][flip])]).value_counts().to_dict(),
           "clear_correct_in_flips": int((gc[m][flip] == Y[m][flip]).sum()),
           "gated_correct_clear": float((gc[m] == Y[m]).mean()), "gated_correct_degraded": float((gd[m] == Y[m]).mean())}
    save("b4cf", res)


# ---------------------------------------------------------------- REV-14 sex gap for the rules + decision-model hybrid
def sexgap_hybrid():
    from sklearn.model_selection import StratifiedGroupKFold
    from frozen_analyses import _paperwork, _hybrid_probs
    from models import all_systems, cv_splits, G
    forced, eligible = _paperwork()
    s = all_systems()["S-policy"]
    sex = DF.source_insured_sex.values; honest = Y == 0
    D = np.zeros((5, N))
    for r, f, tr, te in cv_splits():
        Pin = np.zeros((len(tr), 3))
        for a_, b_ in StratifiedGroupKFold(5, shuffle=True, random_state=r).split(tr, Y[tr], G[tr]):
            Pin[b_] = _hybrid_probs(s, tr[a_], tr[b_], forced, eligible)
        g = gate(_hybrid_probs(s, tr, te, forced, eligible), pick_tau(Pin, Y[tr], cost_matrix_cost))
        D[r, te] = (g != 0)
    gaps = [D[r][honest & (sex == "FEMALE")].mean() - D[r][honest & (sex == "MALE")].mean() for r in range(5)]
    save("sexgap_hybrid", {"note": "post hoc: delay gap (women minus men) among approvable claims, rules + decision model",
                           "gap_by_repeat": gaps, "mean": float(np.mean(gaps))})


# ---------------------------------------------------------------- REV-13 photo-degradation counterfactual for the VLM
def vlmcf():
    from models import score_features, lr
    X, cols, _ = score_features("vlm_policy")
    cf = pd.read_json(RESULTS / "scores_vlm_policy_clearcf.jsonl", lines=True).set_index("case_id")
    st = load_store()
    mild = np.where(DF.photo_quality.values == "mild")[0]
    gd, gc = np.full(N, -1), np.full(N, -1)
    for (r, f), d in sorted(st["VLM"].items()):
        if r != 0:
            continue
        tr, te = d["tr"], d["te"]
        tau = pick_tau(d["Pin"], Y[tr], cost_matrix_cost)
        tm = np.intersect1d(te, mild)
        m = lr(10).fit(X[tr], Y[tr])
        gd[tm] = gate(m.predict_proba(X[tm]), tau)
        gc[tm] = gate(m.predict_proba(cf.loc[DF.case_id.values[tm], cols].values), tau)
    flip = gd[mild] != gc[mild]
    lab = {0: "A", 1: "R", 2: "E"}
    save("vlmcf", {"note": "post hoc; VLM answers on degraded vs clear source photo, first-repeat combiner and tau",
                   "n": int(len(mild)), "gated_flips": int(flip.sum()), "flip_rate": float(flip.mean()),
                   "flips": pd.Series([f"{lab[a]}->{lab[b]}" for a, b in zip(gc[mild][flip], gd[mild][flip])]).value_counts().to_dict(),
                   "clear_correct_in_flips": int((gc[mild][flip] == Y[mild][flip]).sum())})


# ---------------------------------------------------------------- round 2, N1: three-way strata (approvable / paperwork trigger / photo trigger)
PAPER_REASONS = ["theft_unverifiable", "total_loss_valuation", "amount_inflated", "liability_unclear"]
GROUPS3 = {"approvable": REASON == "eligible_fast_track", "appraisal": REASON == "appraisal_required",
           "paperwork_trigger": np.isin(REASON, PAPER_REASONS), "photo_trigger": PHOTO}


def strata3():
    st = full_store()
    names = [n for n in MAIN + ["B4T"] if n in st]
    per = {n: [] for n in names}
    for n in names:
        for (r, f), d in sorted(st[n].items()):
            te, tr = d["te"], d["tr"]
            y, P = Y[te], d["Pout"]
            pred = P.argmax(1)
            g = gate(P, pick_tau(d["Pin"], Y[tr], cost_matrix_cost))
            row = {}
            for k, m in GROUPS3.items():
                mk = m[te]
                row[f"{k}_acc"] = float((pred[mk] == y[mk]).mean())
                row[f"{k}_acc_gated"] = float((g[mk] == y[mk]).mean())
            for rr in PAPER_REASONS + ["appraisal_required"]:
                mk = REASON[te] == rr
                row[f"{rr}_acc"] = float((pred[mk] == y[mk]).mean()) if mk.any() else np.nan
            ma = GROUPS3["approvable"][te]
            for c, lab in enumerate(("approve", "audit", "refer")):
                row[f"approvable_pred_{lab}"] = float((pred[ma] == c).mean())
            per[n].append(row)
    res = {"note": "post hoc (round-2 review, N1). Strata by true reason: approvable (reason 9, n=500); paperwork trigger "
                   "(theft, total loss, inflated amount, liability; n=195); appraisal (no trigger, fast-track conditions not met; n=95); "
                   "photo trigger (reasons 1,4,5,7; n=210). Gated stratum accuracies mostly reflect each group's class mix "
                   "(a referral is correct for refer-class claims) and are descriptive only.",
           "n": {k: int(m.sum()) for k, m in GROUPS3.items()}, "systems": {}, "diffs": {}}
    for n in names:
        res["systems"][n] = {k: float(np.nanmean([x[k] for x in per[n]])) for k in per[n][0]}
    for a, b in [("S-policy", "B4"), ("S-policy", "B4T"), ("S-policy", "VLM"), ("S-policy", "TEXT-RULE")]:
        if a in per and b in per:
            for k in [f"{g}_acc" for g in GROUPS3] + [f"{g}_acc_gated" for g in GROUPS3]:
                res["diffs"][f"{a} - {b} ({k})"] = corrected_t([x[k] - z[k] for x, z in zip(per[a], per[b])])
    save("strata3", res)


def reasons3():
    """Round 2 (REV-9): audit accuracy and code accuracy by true reason, pooled over all five repeats after the gate."""
    st = full_store()
    s = pd.read_json(RESULTS / "scores_d1_policy.jsonl", lines=True).set_index("case_id").reindex(DF.case_id)
    V = np.column_stack([s[q].values if sign > 0 else 1 - s[q].values for q, sign in REASON_Q.values()])
    code = np.array(list(REASON_Q))[V.argmax(1)]
    true = pd.Series(REASON).replace({"theft_unverifiable": "theft_or_total_loss", "total_loss_valuation": "theft_or_total_loss"}).values
    rows = []
    for (r, f), d in st["S-policy"].items():
        te = d["te"]
        g = gate(d["Pout"], pick_tau(d["Pin"], Y[d["tr"]], cost_matrix_cost))
        for i, gi in zip(te, g):
            rows.append((r, i, gi))
    R = pd.DataFrame(rows, columns=["rep", "i", "g"])
    R["true"] = true[R.i]; R["code"] = code[R.i]; R["y"] = Y[R.i]
    A = R[R.g == 1]
    by = pd.DataFrame({t: {"audited": int(len(x)), "audit_correct": int((x.y == 1).sum()),
                           "code_correct": int((x.code == t).sum())} for t, x in A.groupby("true")}).T
    save("reasons3", {"note": "post hoc; decision model after the gate, all five CV repeats pooled (each claim once per repeat)",
                      "n_audited_total": int(len(A)), "audit_precision": float((A.y == 1).mean()),
                      "code_correct_among_audited": float((A.code == A.true).mean()),
                      "by_true_reason": by.astype(int).to_dict(orient="index")})


def fixeddiag():
    """Round 2 (REV-3): why the fixed split differs from CV. Compares the fixed-split test result with the CV predictions
    for the same 200 test claims, and plots the 25 fold-level differences against the fixed split."""
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    st = full_store()
    TE = np.where(DF.split.values == "test")[0]
    z = np.load(CACHE / "fixed_test_probs.npz")
    out = {"note": "post hoc, descriptive", "fixed_split": {}, "cv_on_fixed_test_cases": {}, "strata_fixed": {}}
    for n in ("S-policy", "B4", "B4T", "VLM"):
        if n in z.files:
            p = z[n].argmax(1); out["fixed_split"][n] = float((p == Y[TE]).mean())
            out["strata_fixed"][n] = {k: float((p[m[TE]] == Y[TE][m[TE]]).mean()) for k, m in GROUPS3.items()}
        if n in st:
            acc = [((d["Pout"].argmax(1) == Y[d["te"]])[np.isin(d["te"], TE)]).mean() for d in st[n].values()]
            out["cv_on_fixed_test_cases"][n] = float(np.mean(acc))
    fd = json.loads((RESULTS / "posthoc_gated.json").read_text())["fold_diffs_acc_S_minus_B4"]
    out["fold_diffs"] = fd
    fx = (out["fixed_split"]["S-policy"] - out["fixed_split"]["B4"]) * 100
    fig, ax = plt.subplots(figsize=(5.2, 2.4))
    d = np.sort(np.array(fd) * 100)
    ax.scatter(d, np.zeros_like(d) + np.random.default_rng(0).uniform(-0.15, 0.15, len(d)), s=22, color="#4C72B0",
               label="25 cross-validation folds")
    cvx = (out["cv_on_fixed_test_cases"]["S-policy"] - out["cv_on_fixed_test_cases"]["B4"]) * 100
    ax.scatter([fx], [0], marker="D", s=40, color="#C44E52", label="Fixed split (trained on 600)")
    ax.scatter([cvx], [0], marker="^", s=46, color="#DD8452", label="CV models, same 200 test claims")
    ax.axvline(0, color="0.6", lw=0.8); ax.axvline(np.mean(d), color="#4C72B0", lw=0.8, ls="--")
    ax.set_yticks([]); ax.set_ylim(-0.4, 1.1); ax.set_xlabel("Accuracy difference, decision model minus B4 (points)", fontsize=8); ax.tick_params(labelsize=8)
    for sp in ("left", "top", "right"): ax.spines[sp].set_visible(False)
    ax.legend(frameon=False, fontsize=7, loc="upper right", ncol=1)
    fig.tight_layout()
    for ext in ("pdf", "png"):
        fig.savefig(RESULTS.parent / "figures" / f"figA1_fold_diffs.{ext}", dpi=300)
    save("fixeddiag", out)


def figA2():
    """Round 2 (REV-4): risk-coverage plot, wrong approvals per 100 claims against the straight-through share."""
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    cov = json.loads((RESULTS / "posthoc_coverage.json").read_text())["curves"]
    sty = {"S-policy": ("Decision model", "#2a78d6", "o", "-"), "B4": ("B4", "#1baf7a", "D", "--"),
           "B4T": ("B4, tuned", "#0f6b4a", "s", ":"), "VLM": ("Generative VLM", "#6250d6", "v", "-.")}
    fig, ax = plt.subplots(figsize=(4.4, 2.8))
    for n, cur in cov.items():
        lab, c, m, ls = sty[n]
        x = [100 * float(k) for k in cur]; y = list(cur.values())
        ax.plot(x, y, color=c, marker=m, ms=3.5, lw=1.2, ls=ls, label=lab)
    ax.set_xlabel("Claims approved without a person (%)", fontsize=8)
    ax.set_ylabel("Wrong approvals per 100 claims", fontsize=8)
    ax.tick_params(labelsize=8); ax.grid(True, color="#e6e5e0", lw=0.5); ax.set_axisbelow(True)
    for sp in ("top", "right"): ax.spines[sp].set_visible(False)
    ax.legend(frameon=False, fontsize=7)
    fig.tight_layout()
    for ext in ("pdf", "png"):
        fig.savefig(RESULTS.parent / "figures" / f"figA2_risk_coverage.{ext}", dpi=300)


def perreason_b4t():
    """Round 2 (REV-5): per-reason accuracy before the gate for B4-tuned, pooled over the five folds of repeat 0."""
    st = full_store()
    pred = np.full(N, -1)
    for (r, f), d in st["B4T"].items():
        if r == 0:
            pred[d["te"]] = d["Pout"].argmax(1)
    save("perreason_b4t", {rr: float((pred[REASON == rr] == Y[REASON == rr]).mean()) for rr in np.unique(REASON)})


def wa_by_repeat():
    """Round 2 (REV-10): wrong approvals after the gate per CV repeat (sum over its five folds)."""
    st = full_store()
    out = {}
    for n in ("S-policy", "B4", "B4T", "VLM"):
        tot = np.zeros(5, int)
        for (r, f), d in st[n].items():
            g = gate(d["Pout"], pick_tau(d["Pin"], Y[d["tr"]], cost_matrix_cost))
            tot[r] += int(((g == 0) & (Y[d["te"]] != 0)).sum())
        out[n] = tot.tolist()
    save("wa_by_repeat", out)


if __name__ == "__main__":
    for name in sys.argv[1:]:
        globals()[name]()
