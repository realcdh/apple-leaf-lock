"""Stage 4 tests A, B, C on AppleLeaf9 (plan: test_plan.md, committed before scoring). Usage: python3 test_new_place.py"""
import csv, json, warnings, numpy as np
warnings.filterwarnings("ignore")
from gate import *
m = list(csv.DictReader(open("out/images_al9.csv"))); y = np.array([r["cls"] for r in m]).astype("<U16"); X = nrm(np.load("out/features_al9.npz")["f2"])
top = np.concatenate([(X[i:i + 2000] @ F.T).max(1) for i in range(0, len(X), 2000)]); keep = np.where(top <= .93)[0]
rep = np.concatenate([w[groups(X[w])] for w in (keep[y[keep] == c] for c in np.unique(y)) if len(w)])
out = {"files": len(X), "after_dropping_copies_of_training": len(keep), "distinct": len(rep), "by_class": {c: [int((y == c).sum()), int((y[keep] == c).sum()), int((y[rep] == c).sum())] for c in np.unique(y)}}
print(out, flush=True)
KN = ["healthy", "alternaria", "mosaic", "rust", "scab"]; NW = ["brown_spot", "grey_spot", "frogeye", "powdery_mildew"]
sysm = [System(F[local(s)], cls[local(s)], s) for s in range(10)]
A = {}
for name, ix in [("all_known", rep[np.isin(y[rep], KN)])] + [(c, rep[y[rep] == c]) for c in KN]:
    if not len(ix): continue
    g, n = [], []
    for S in sysm:
        p, a, *_ = S(X[ix]); g.append(score(p, y[ix], a)); n.append(score(p, y[ix], np.ones(len(ix), bool)))
    A[name] = {"n": len(ix), "gate": avg(g), "no_gate": avg(n)}
B = {}
for c in NW:
    ix = rep[y[rep] == c]; v = []
    for S in sysm:
        p, a, d, q = S(X[ix]); v.append(dict(answered=100 * a.mean(), distance_only=100 * (d >= S.td).mean(), confidence_only=100 * (q >= S.tc).mean(), named=100 * ((p != "healthy") & a).mean(), called_healthy=100 * ((p == "healthy") & a).mean()))
    B[c] = {"n": len(ix), **avg(v)}
C = {}
kt = lambda s: np.random.default_rng(s).permutation(R)[:len(R) // 2]
for c in NW + ["alternaria", "mosaic"]:
    ix = rep[y[rep] == c]; C[c] = {"n": len(ix)}
    for k in (0, 5, 10, 20, 50):
        r1, r2 = [], []
        for s in range(10):
            q = np.random.default_rng(100 + s).permutation(ix); te = q[50:]; L = local(s); XL = np.r_[F[L], X[q[:k]]]; yL = np.r_[cls[L], y[q[:k]]]
            if len(te) < 20: continue
            S = System(XL, yL, s); p, a, *_ = S(X[te]); r1.append(score(p, y[te], a)); t = kt(s); p, a, *_ = S(F[t]); r2.append(score(p, cls[t], a))
        if r1: C[c][k] = {"new": avg(r1), "kashmir_known": avg(r2)}
out.update(A=A, B=B, C=C); json.dump(out, open("out/new_place.json", "w"), indent=1)
f = lambda d: {k: round(v[0], 1) for k, v in d.items() if isinstance(v, list)}
print("A"); [print(" ", k, v["n"], "gate", f(v["gate"]), "\n      none", f(v["no_gate"])) for k, v in A.items()]
print("B"); [print(" ", k, v["n"], f(v)) for k, v in B.items()]
print("C"); [print(" ", c, k, "new", f(v["new"]), "| known", f(v["kashmir_known"])) for c, d in C.items() for k, v in d.items() if k != "n"]
