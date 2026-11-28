"""Primary protocol: 5x5 grouped cross-validation. Saves, for every system and fold, the outer-fold probabilities
and the cross-fitted inner probabilities, so any cost model can re-select thresholds without refitting.

Output: cache/cv_store.npz (git-ignored) and results/cv_main.json.
"""
import json
import sys

import numpy as np

from common import CACHE, RESULTS, cost_matrix_cost
from models import DF, Y, all_systems, corrected_t, cross_fit, cv_splits, gate, metrics, pick_tau


def main(only=None):
    systems = all_systems()
    if only:
        systems = {k: v for k, v in systems.items() if k in only}
    store = {}
    folds = list(cv_splits())
    for name, s in systems.items():
        recs = []
        for r, f, tr, te in folds:
            Pin = cross_fit(s, tr, seed=r) if s.kind not in ("zero", "text_rule") else s.fit_predict(tr, tr)
            Pout = s.fit_predict(tr, te)
            recs.append((r, f, tr, te, Pin, Pout))
        store[name] = recs
        print("done", name, flush=True)
    # save raw store
    flat = {}
    for name, recs in store.items():
        for r, f, tr, te, Pin, Pout in recs:
            p = f"{name}|{r}|{f}"
            flat[p + "|tr"], flat[p + "|te"], flat[p + "|Pin"], flat[p + "|Pout"] = tr, te, Pin, Pout
    old = dict(np.load(CACHE / "cv_store.npz", allow_pickle=True)) if (CACHE / "cv_store.npz").exists() and only else {}
    old.update(flat)
    np.savez_compressed(CACHE / "cv_store.npz", **old)
    summarize()


def load_store():
    z = np.load(CACHE / "cv_store.npz", allow_pickle=True)
    store = {}
    for k in z.files:
        name, r, f, part = k.split("|")
        store.setdefault(name, {}).setdefault((int(r), int(f)), {})[part] = z[k]
    return store


def fold_results(store, name, cost_fn=cost_matrix_cost):
    out = []
    for (r, f), d in sorted(store[name].items()):
        tau = pick_tau(d["Pin"], Y[d["tr"]], cost_fn)
        g = gate(d["Pout"], tau)
        m = metrics(d["Pout"], Y[d["te"]], g, cost_fn)
        m["tau"] = float(tau)
        out.append(m)
    return out


def summarize():
    store = load_store()
    res = {"systems": {}, "diffs": {}}
    per = {}
    for name in store:
        fr = fold_results(store, name)
        per[name] = fr
        res["systems"][name] = {k: {"mean": float(np.nanmean([x[k] for x in fr])), "sd": float(np.nanstd([x[k] for x in fr]))}
                                for k in fr[0]}
    # escalate-all reference
    esc = []
    for (r, f), d in sorted(next(iter(store.values())).items()):
        yt = Y[d["te"]]
        esc.append(cost_matrix_cost(yt, np.full(len(yt), 2)).mean())
    res["systems"]["ESC"] = {"cost": {"mean": float(np.mean(esc)), "sd": float(np.std(esc))}}
    pairs = [("S-policy", b) for b in ("B4", "VLM", "B3", "B1", "B2", "S-generic", "S-zero", "TEXT-RULE")]
    pairs += [("VLM", "VLM-zero"), ("B4", "TEXT-RULE")]
    for a, b in pairs:
        if a in per and b in per:
            for k in ("acc", "cost", "macro_f1"):
                res["diffs"][f"{a} - {b} ({k})"] = corrected_t([x[k] - z[k] for x, z in zip(per[a], per[b])])
    for a in per:
        res["diffs"][f"{a} - ESC (cost)"] = corrected_t([x["cost"] - e for x, e in zip(per[a], esc)])
    # per-reason accuracy (pooled over folds of repeat 0)
    reasons = DF.primary_reason.values
    res["per_reason_acc_repeat0"] = {}
    for name in store:
        pred = np.full(len(DF), -1)
        for (r, f), d in store[name].items():
            if r == 0:
                pred[d["te"]] = d["Pout"].argmax(1)
        res["per_reason_acc_repeat0"][name] = {rs: float((pred[reasons == rs] == Y[reasons == rs]).mean())
                                               for rs in sorted(set(reasons))}
    (RESULTS / "cv_main.json").write_text(json.dumps(res, indent=2))
    order = sorted(res["systems"], key=lambda n: -res["systems"][n].get("acc", {"mean": -1})["mean"])
    for n in order:
        s = res["systems"][n]
        print(f"{n:10s} acc {s.get('acc', {}).get('mean', float('nan')):.3f}  F1 {s.get('macro_f1', {}).get('mean', float('nan')):.3f}  "
              f"cost {s['cost']['mean']:.3f}  ST {s.get('straight_through', {}).get('mean', float('nan')):.2f}  "
              f"ECE {s.get('ece', {}).get('mean', float('nan')):.3f}")
    for k, v in res["diffs"].items():
        print(f"  {k:32s} {v['mean']:+.3f} [{v['ci'][0]:+.3f}, {v['ci'][1]:+.3f}] p={v['p']:.3f}")


if __name__ == "__main__":
    main(sys.argv[1:] or None)
