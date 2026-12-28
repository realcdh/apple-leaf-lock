"""Test 2 at 50 labels with stricter near-duplicate groups. Usage: python3 strict_groups.py"""
import json, simulate_district as D
from gate import *
o = {}
for t in (.93, .90, .88):
    for c in ("alternaria", "mosaic", "brown_spot", "grey_spot", "frogeye", "powdery_mildew"):
        w = D.keep[D.ya[D.keep] == c]; ix = w[groups(D.X[w], t)]; v = []
        for s in range(10):
            q = np.random.default_rng(100 + s).permutation(ix); te = q[50:]
            if len(te) < 20: break
            L = local(s); p, a, *_ = System(np.r_[F[L], D.X[q[:50]]], np.r_[cls[L], D.ya[q[:50]]], s)(D.X[te]); v.append(score(p, D.ya[te], a))
        o.setdefault(str(t), {})[c] = [len(ix), avg(v)["acc_answered"][0] if v else None]
    print(t, {c: (n, a and round(a, 1)) for c, (n, a) in o[str(t)].items()}, flush=True)
json.dump(o, open("out/strict_groups.json", "w"), indent=1)
