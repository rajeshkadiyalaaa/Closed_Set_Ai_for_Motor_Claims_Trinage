"""Exploratory (after the first internal review, REV-17): how does the decision model respond to claimed amounts that rise continuously
through the policy's 2.5x threshold? Takes 60 approvable claims with clear photographs (fixed seed), sets the claimed amount
to f x the reference cost of the reported severity for f in FACTORS, and scores each variant with Decision 1 (policy
questions). Raw responses cached under cache/amount_sweep/; results in results/posthoc_amount_sweep.json."""
import json
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from api_scoring import DECISION_URL, decision_body, parse_decision, post
from common import CACHE, RESULTS, api_key
from models import DF, Y, cost_matrix_cost, gate, lr, score_features

FACTORS = [1.0, 1.5, 2.0, 2.25, 2.5, 2.75, 3.0, 3.5]
rng = np.random.default_rng(2027)
pool = np.where((DF.primary_reason == "eligible_fast_track") & (DF.photo_quality == "clear"))[0]
pick = np.sort(rng.choice(pool, 60, replace=False))
key = api_key()
cdir = CACHE / "amount_sweep"; cdir.mkdir(parents=True, exist_ok=True)


def run(job):
    i, f = job
    row = DF.iloc[i].copy()
    row["claimed_repair_amount"] = int(round(f * row.amount_basis, -1))
    fp = cdir / f"{row.case_id}_{f}.json"
    if fp.exists():
        return i, f, json.loads(fp.read_text())
    resp, _ = post(DECISION_URL, decision_body(row, "policy", "none", "dataset"), key)
    fp.write_text(json.dumps(resp))
    return i, f, resp


jobs = [(i, f) for i in pick for f in FACTORS]
with ThreadPoolExecutor(4) as ex:
    out = list(ex.map(run, jobs))

X0, cols, _ = score_features("d1_policy")
comb = lr(10).fit(X0, Y)
tau = 0.90                                  # mean tau selected across the 25 CV folds (cv_main.json)
rows = {f: [] for f in FACTORS}
for i, f, resp in out:
    feats = parse_decision(resp, "policy")
    x = np.array([[feats[c] for c in cols]])
    P = comb.predict_proba(x)[0]
    rows[f].append({"p5": feats["p5_amount_consistent"], "pred": int(P.argmax()), "gated": int(gate(P[None], tau)[0])})
res = {"note": "exploratory; 60 approvable clear-photo claims; amount = f x reference cost of reported severity; policy "
               "audits above 2.5x. Combiner fitted on all 1,000 original cases; tau = 0.90.", "n_claims": int(len(pick)),
       "by_factor": {}}
for f in FACTORS:
    r = rows[f]
    res["by_factor"][str(f)] = {"mean_p_amount_consistent": float(np.mean([x["p5"] for x in r])),
                                "share_predicted_audit": float(np.mean([x["pred"] == 1 for x in r])),
                                "share_gated_audit": float(np.mean([x["gated"] == 1 for x in r])),
                                "share_gated_approve": float(np.mean([x["gated"] == 0 for x in r]))}
(RESULTS / "posthoc_amount_sweep.json").write_text(json.dumps(res, indent=2))
print(json.dumps(res, indent=1))
