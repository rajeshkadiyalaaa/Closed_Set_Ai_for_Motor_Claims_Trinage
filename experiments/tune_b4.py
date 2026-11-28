"""REV-5: B4 (CLIP + TF-IDF/SVD + figures -> XGBoost) with nested grouped hyperparameter tuning.
For every outer CV fold, an inner grouped 3-fold search over a small grid picks the configuration with the lowest
log loss; the inner out-of-fold probabilities of the chosen configuration are kept as Pin (for tau selection).
Writes cache/cv_store_b4t.npz with the same layout as cv_store.npz (system name 'B4T')."""
import itertools, json
import numpy as np
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import log_loss
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier
from common import CACHE, RESULTS, SEED
from models import DF, G, NUMERIC, Y, clip_emb, cv_splits

GRID = [dict(max_depth=d, n_estimators=n, learning_rate=lrn, min_child_weight=m)
        for d, n, lrn, m in [(3, 300, 0.05, 1), (6, 200, 0.05, 1), (4, 300, 0.05, 5)]]
import sys
WORKER, NWORK = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (0, 1)

def feats(tr, te):
    tf = TfidfVectorizer(ngram_range=(1, 2)).fit(DF.claim_description.iloc[tr])
    svd = TruncatedSVD(64, random_state=SEED).fit(tf.transform(DF.claim_description.iloc[tr]))
    Xn = DF[NUMERIC].values.astype(float); sc = StandardScaler().fit(Xn[tr]); E = clip_emb()
    f = lambda ix: np.hstack([E[ix], svd.transform(tf.transform(DF.claim_description.iloc[ix])), sc.transform(Xn[ix])])
    return f(tr), f(te)

def fitpred(cfg, tr, te):
    a, b = feats(tr, te)
    m = XGBClassifier(subsample=0.9, colsample_bytree=0.9, random_state=SEED, eval_metric="mlogloss", n_jobs=2, **cfg)
    return m.fit(a, Y[tr]).predict_proba(b)

flat, chosen = {}, []
for j, (r, f, tr, te) in enumerate(cv_splits()):
    if j % NWORK != WORKER:
        continue
    sgk = StratifiedGroupKFold(3, shuffle=True, random_state=r)
    oof = {i: np.zeros((len(tr), 3)) for i in range(len(GRID))}
    for a, b in sgk.split(tr, Y[tr], G[tr]):
        for i, cfg in enumerate(GRID):
            oof[i][b] = fitpred(cfg, tr[a], tr[b])
    best = min(range(len(GRID)), key=lambda i: log_loss(Y[tr], oof[i], labels=[0, 1, 2]))
    chosen.append(best)
    p = f"B4T|{r}|{f}"
    flat[p + "|tr"], flat[p + "|te"], flat[p + "|Pin"], flat[p + "|Pout"] = tr, te, oof[best], fitpred(GRID[best], tr, te)
    print(r, f, "chose", GRID[best], flush=True)
np.savez_compressed(CACHE / f"cv_store_b4t_part{WORKER}.npz", **flat)
(RESULTS / f"b4_tuning_part{WORKER}.json").write_text(json.dumps({"grid": GRID, "chosen_index": chosen}, indent=1))
print("done")
