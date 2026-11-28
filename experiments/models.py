"""Systems, gate, metrics and statistics shared by every analysis (protocol: FROZEN_PROTOCOL.md)."""
import json

import numpy as np
import pandas as pd
from scipy import stats
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score, log_loss
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier

from common import CACHE, CONFIG, RESULTS, SEED, cost_matrix_cost, data_path, load_cases

QSETS = json.loads((RESULTS.parent / "question_sets.json").read_text())
ROUTES = ["auto_approve", "fraud_audit", "escalate_human"]
NUMERIC = ["claimed_repair_amount", "policy_deductible", "policy_annual_premium", "insured_age",
           "months_as_customer", "vehicle_year", "witnesses", "number_of_vehicles"]
GRID = np.round(np.arange(0, 1.0001, 0.05), 2)
C_GRID = [0.01, 0.1, 1, 10, 100]

DF = load_cases()
N = len(DF)
Y = DF["y"].values
G = DF["group"].values


# ---------------------------------------------------------------- features
def score_features(tag, qset="policy", drop_question=None):
    s = pd.read_json(RESULTS / f"scores_{tag}.jsonl", lines=True).set_index("case_id")
    cols = []
    for k, spec in QSETS[qset]["questions"].items():
        if k == drop_question:
            continue
        cols += [f"{k}:{r}" for r in ROUTES] if spec["type"] == "choice" else [k]
    X = s.reindex(DF.case_id)[cols]
    return X.values.astype(float), cols, X.notna().all(axis=1).values


def route_cols(qset):
    k = next(k for k, v in QSETS[qset]["questions"].items() if v["type"] == "choice")
    return [f"{k}:{r}" for r in ROUTES]


_CLIP = None


def clip_emb():
    global _CLIP
    if _CLIP is None:
        z = np.load(CACHE / "clip_v2.npz", allow_pickle=True)
        assert list(z["case_id"]) == list(DF.case_id)
        _CLIP = z["emb"]
    return _CLIP


def lr(C=10):
    return LogisticRegression(C=C, max_iter=20000, random_state=SEED)


def xgb():
    return XGBClassifier(n_estimators=200, max_depth=6, learning_rate=0.05, subsample=0.9, colsample_bytree=0.9,
                         random_state=SEED, eval_metric="mlogloss", n_jobs=4)


class System:
    """fit(train_idx) -> predict_proba(test_idx). `kind` is 'combiner', 'zero', 'B1'..'B4' or 'text_rule'."""

    def __init__(self, name, kind, X=None, C=10):
        self.name, self.kind, self.X, self.C = name, kind, X, C

    def fit_predict(self, tr, te, C=None):
        C = C or self.C
        if self.kind == "combiner":
            return lr(C).fit(self.X[tr], Y[tr]).predict_proba(self.X[te])
        if self.kind == "zero":
            P = self.X[te]
            return P / P.sum(1, keepdims=True)
        if self.kind == "text_rule":
            return self.X[te]
        if self.kind == "B1":
            tf = TfidfVectorizer(ngram_range=(1, 2)).fit(DF.claim_description.iloc[tr])
            return lr(10).fit(tf.transform(DF.claim_description.iloc[tr]), Y[tr]).predict_proba(
                tf.transform(DF.claim_description.iloc[te]))
        if self.kind == "B2":
            Xn = DF[NUMERIC].values.astype(float)
            return xgb().fit(Xn[tr], Y[tr]).predict_proba(Xn[te])
        if self.kind == "B3":
            E = clip_emb()
            return lr(10).fit(E[tr], Y[tr]).predict_proba(E[te])
        if self.kind == "B4":
            tf = TfidfVectorizer(ngram_range=(1, 2)).fit(DF.claim_description.iloc[tr])
            svd = TruncatedSVD(64, random_state=SEED).fit(tf.transform(DF.claim_description.iloc[tr]))
            Xn = DF[NUMERIC].values.astype(float)
            sc = StandardScaler().fit(Xn[tr])
            E = clip_emb()
            f = lambda ix: np.hstack([E[ix], svd.transform(tf.transform(DF.claim_description.iloc[ix])), sc.transform(Xn[ix])])
            return xgb().fit(f(tr), Y[tr]).predict_proba(f(te))
        raise ValueError(self.kind)


def text_rule_probs():
    """No-learning policy using only text and numbers: photo facts are assumed favourable (usable, compatible
    extent, matching side). Returns one-hot route probabilities. Exploratory baseline."""
    k = pd.read_csv(data_path(CONFIG["paths"]["claims_csv"]))
    a = CONFIG["amounts"]
    P = np.zeros((N, 3))
    for i, r in DF.iterrows():
        row = k.iloc[int(r.source_claim_row)]
        sev, it = row.incident_severity, row.incident_type
        ref = a["median_by_extent"][CONFIG["reference_extent_by_severity"][sev]]
        if it == "Vehicle Theft" or sev == "Total Loss":
            lab = 2
        elif r.claimed_repair_amount / ref > a["inflation_detect_ratio"]:
            lab = 1
        elif it == "Multi-vehicle Collision" and row.police_report_available == "?":
            lab = 2
        elif sev in ("Trivial Damage", "Minor Damage") and r.claimed_repair_amount <= a["fast_track_limit"]:
            lab = 0
        else:
            lab = 2
        P[i, lab] = 1.0
    return P


def all_systems():
    sysd = {}
    for name, tag, qset in [("S-policy", "d1_policy", "policy"), ("S-generic", "d1_generic", "generic"),
                            ("VLM", "vlm_policy", "policy")]:
        if (RESULTS / f"scores_{tag}.jsonl").exists():
            X, cols, ok = score_features(tag, qset)
            if ok.all():
                sysd[name] = System(name, "combiner", X)
                if name == "S-policy":
                    sysd["S-zero"] = System("S-zero", "zero", X[:, [cols.index(c) for c in route_cols(qset)]])
                if name == "VLM":
                    sysd["VLM-zero"] = System("VLM-zero", "zero", X[:, [cols.index(c) for c in route_cols(qset)]])
    for b in ("B1", "B2", "B3", "B4"):
        sysd[b] = System(b, b)
    sysd["TEXT-RULE"] = System("TEXT-RULE", "text_rule", text_rule_probs())
    return sysd


# ---------------------------------------------------------------- gate and metrics
def gate(P, tau):
    pred, conf = P.argmax(1), P.max(1)
    return np.where((pred != 2) & (conf >= tau), pred, 2)


def pick_tau(P, y, cost_fn):
    best = None
    for t in GRID:
        g = gate(P, t)
        key = (cost_fn(y, g).mean(), -np.mean(g != 2))
        if best is None or key < best[0]:
            best = (key, t)
    return best[1]


def cross_fit(system, tr, seed, inner=5):
    """Out-of-fold probabilities inside the training indices (grouped), for threshold selection."""
    out = np.zeros((len(tr), 3))
    sgk = StratifiedGroupKFold(inner, shuffle=True, random_state=seed)
    for a, b in sgk.split(tr, Y[tr], G[tr]):
        out[b] = system.fit_predict(tr[a], tr[b])
    return out


def ece(conf, correct, bins=10):
    e = 0.0
    edges = np.linspace(0, 1, bins + 1)
    for lo, hi in zip(edges[:-1], edges[1:]):
        m = (conf > lo) & (conf <= hi)
        if m.any():
            e += m.mean() * abs(conf[m].mean() - correct[m].mean())
    return e


def aurc(P, y):
    pred = P.argmax(1)
    auto = pred != 2
    if not auto.any():
        return float("nan")
    order = np.argsort(-P.max(1)[auto])
    err = (pred[auto] != y[auto])[order].astype(float)
    return float((np.cumsum(err) / np.arange(1, len(err) + 1)).mean())


def metrics(P, y, g, cost_fn=cost_matrix_cost):
    pred = P.argmax(1)
    return {"acc": float((pred == y).mean()), "macro_f1": float(f1_score(y, pred, average="macro")),
            "ece": float(ece(P.max(1), pred == y)),
            "brier": float(((P - np.eye(3)[y]) ** 2).sum(1).mean()), "aurc": aurc(P, y),
            "cost": float(cost_fn(y, g).mean()), "coverage": float(np.mean(g != 2)),
            "straight_through": float(np.mean(g == 0)), "audit_share": float(np.mean(g == 1)),
            "wrong_approvals": int(np.sum((g == 0) & (y != 0))),
            "wrongful_audits": int(np.sum((g == 1) & (y != 1)))}


def corrected_t(d, k=5, r=5):
    d = np.asarray(d, float)
    J = len(d)
    m, s2 = d.mean(), d.var(ddof=1)
    se = np.sqrt((1 / J + (1 / k) / (1 - 1 / k)) * s2)
    t = m / se if se > 0 else 0.0
    h = stats.t.ppf(0.975, J - 1) * se
    return {"mean": float(m), "ci": [float(m - h), float(m + h)], "p": float(2 * stats.t.sf(abs(t), J - 1))}


def group_bootstrap(values_fn, idx, n=5000, seed=SEED):
    """Bootstrap over claim groups: values_fn(index_array) -> scalar."""
    rng = np.random.default_rng(seed)
    groups = pd.Series(idx).groupby(G[idx]).apply(list)
    glist = list(groups.values)
    out = []
    for _ in range(n):
        pick = rng.integers(0, len(glist), len(glist))
        ix = np.concatenate([glist[j] for j in pick])
        out.append(values_fn(np.asarray(ix)))
    return np.percentile(out, [2.5, 97.5]).tolist()


def cv_splits(repeats=5, folds=5):
    for r in range(repeats):
        sgk = StratifiedGroupKFold(folds, shuffle=True, random_state=100 + r)
        for f, (tr, te) in enumerate(sgk.split(np.zeros(N), Y, G)):
            yield r, f, tr, te
