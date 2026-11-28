"""Post hoc, after the second internal review (N5): score the exploratory amount sweep against the policy's correct route for each variant.
Reads only the cached responses in cache/amount_sweep/ written by amount_sweep.py; makes no model calls.
Correct route (Table 1): amount > 2.5 x reference cost -> audit (trigger 6); else amount <= US$10,000 and
>= deductible + US$200 -> approve (reason 9); else refer for appraisal (reason 10). The 60 claims are approvable with
clear photographs, so no other trigger applies."""
import json

import numpy as np

from api_scoring import parse_decision
from common import CACHE, RESULTS
from models import DF, Y, gate, lr, score_features

FACTORS = [1.0, 1.5, 2.0, 2.25, 2.5, 2.75, 3.0, 3.5]
rng = np.random.default_rng(2027)
pool = np.where((DF.primary_reason == "eligible_fast_track") & (DF.photo_quality == "clear"))[0]
pick = np.sort(rng.choice(pool, 60, replace=False))
X0, cols, _ = score_features("d1_policy")
comb = lr(10).fit(X0, Y)
tau = 0.90


def correct_route(amount, ref, ded):
    if amount > 2.5 * ref:
        return 1
    return 0 if (amount <= 10000 and amount >= ded + 200) else 2


res = {"note": "exploratory; correct route per claim and factor from Table 1; gated decision of the decision model "
               "(combiner fitted on all 1,000 cases, tau = 0.90); cached responses only", "by_factor": {}}
for f in FACTORS:
    rows = []
    for i in pick:
        row = DF.iloc[i]
        amt = int(round(f * row.amount_basis, -1))
        resp = json.loads((CACHE / "amount_sweep" / f"{row.case_id}_{f}.json").read_text())
        feats = parse_decision(resp, "policy")
        P = comb.predict_proba(np.array([[feats[c] for c in cols]]))
        g = int(gate(P, tau)[0])
        rows.append((correct_route(amt, row.amount_basis, row.policy_deductible), g, int(row.amount_basis)))
    r = np.array(rows)
    out = {"share_correct_route": {lab: float((r[:, 0] == k).mean()) for k, lab in enumerate(("approve", "audit", "refer"))},
           "share_decided": {lab: float((r[:, 1] == k).mean()) for k, lab in enumerate(("approve", "audit", "refer"))},
           "accuracy_after_gate": float((r[:, 0] == r[:, 1]).mean())}
    for k, lab in enumerate(("approve", "audit", "refer")):
        m = r[:, 0] == k
        if m.any():
            out[f"when_correct_is_{lab}"] = {"n": int(m.sum()), **{d: float((r[m, 1] == j).mean())
                                                                  for j, d in enumerate(("approved", "audited", "referred"))}}
    res["by_factor"][str(f)] = out
(RESULTS / "posthoc_amount_sweep_scored.json").write_text(json.dumps(res, indent=2))
for f, o in res["by_factor"].items():
    print(f, {k: v for k, v in o.items() if k.startswith("when") or k == "accuracy_after_gate"})
