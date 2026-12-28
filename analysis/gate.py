"""The Stage 3 system as a small library: frozen DINOv2-small features, logistic head, two-check gate. Nothing here was changed for Stage 4."""
import csv, os, numpy as np
from scipy.sparse.csgraph import connected_components
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold
H = os.path.dirname(os.path.abspath(__file__))
D3 = os.environ.get("STAGE3_OUT", os.path.join(H, "stage3_out"))
nrm = lambda a: a / np.linalg.norm(a, axis=1, keepdims=True)
_m = list(csv.DictReader(open(f"{D3}/images_stage3.csv")))
src = np.array([r["source"] for r in _m]); cls = np.array([r["cls"] for r in _m]).astype("<U16"); F = nrm(np.load(f"{D3}/features_stage3.npz")["f2"])
base = np.r_[np.where(src == "plantvillage")[0], np.where((src == "pp2020") & (cls != "multiple"))[0]]
def groups(X, t=.93):
    """One photo per group of near-duplicates (similarity > t), the most central one."""
    S = X @ X.T; np.fill_diagonal(S, 0); n, g = connected_components(S > t); o = []
    for i in range(n):
        w = np.where(g == i)[0]; o.append(w[S[np.ix_(w, w)].sum(1).argmax()])
    return np.array(o)
_k = np.where(src == "kashmir")[0]; R = _k[groups(F[_k])]
W = 3.0
def fit(XB, yB, XL, yL): return LogisticRegression(C=30, max_iter=1000).fit(np.r_[XB, XL], np.r_[yB, yL], sample_weight=np.r_[np.ones(len(XB)), np.full(len(XL), W)])
def near(X, lab, T, yT, loo_from=None):
    """Mean similarity to the 5 closest reference photos of the predicted class. loo_from: index in T where X itself starts."""
    s = X @ T.T
    if loo_from is not None: s[np.arange(len(X)), loo_from + np.arange(len(X))] = -1
    s = np.where(np.asarray(lab)[:, None] == yT[None], s, -1); return np.sort(s, 1)[:, -5:].mean(1)
class System:
    """Local labels XL, yL set both cut-offs at the level 95% of them pass."""
    def __init__(s, XL, yL, seed, XB=None, yB=None, q=.05):
        s.XB = F[base] if XB is None else XB; s.yB = cls[base] if yB is None else yB
        s.T = np.r_[s.XB, XL]; s.yT = np.r_[s.yB, yL]; s.m = fit(s.XB, s.yB, XL, yL)
        s.td = np.quantile(near(XL, yL, s.T, s.yT, len(s.XB)), q); c = np.empty(len(yL))
        for a, b in StratifiedKFold(5, shuffle=True, random_state=seed).split(XL, yL):
            P = fit(s.XB, s.yB, XL[a], yL[a]); Q = P.predict_proba(XL[b]); L = list(P.classes_); c[b] = [Q[i, L.index(v)] if v in L else 0 for i, v in enumerate(yL[b])]
        s.tc = np.quantile(c, q); s.cv, s.yL = c, yL   # cross-validated confidence in the true name, used by the disease check
    def __call__(s, X):
        P = s.m.predict_proba(X); p = s.m.classes_[P.argmax(1)]; d = near(X, p, s.T, s.yT)
        return p, (d >= s.td) & (P.max(1) >= s.tc), d, P.max(1)
def local(seed, n=100): return np.random.default_rng(seed).permutation(R)[len(R) // 2:][:n]
def score(p, y, a):
    ok = p == y
    return dict(answered=100 * a.mean(), acc_answered=100 * ok[a].mean() if a.any() else float("nan"), right_per100=100 * (ok & a).mean(),
                wrong_per100=100 * (~ok & (p != "healthy") & a).mean(), missed_per100=100 * ((p == "healthy") & (y != "healthy") & a).mean())
def avg(rows): return {k: [float(np.nanmean([r[k] for r in rows])), float(np.nanstd([r[k] for r in rows]))] for k in rows[0]}
