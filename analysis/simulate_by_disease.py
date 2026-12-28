"""Opening disease by disease, on top of the district lock and the two-photo rule.
A disease seen in the district stays closed until it has 30 local labels and the app got 18 of its last 20 expert-named photos right.
While it is closed, any photo the model gives a real chance of being that disease goes to the expert. The cut-off is set so that 9 of 10 labelled photos of the disease are caught.
Usage: python3 simulate_by_disease.py <kashmir|china|us30|us10> <first seed> <n seeds> [out.json]"""
import json, sys, numpy as np
from multiprocessing import Pool
import simulate_two_photo_rule as T2
from gate import *
S0, XB, yB, Start = T2.S0, T2.XB, T2.yB, T2.Start
NEED, LAST, RIGHT, CATCH, FALLBACK = 30, 20, 18, .10, .05
def run(a):
    name, by, s = a; Z, y = T2.stream(name, s); r = np.random.default_rng(s); XL, yL = Z[:0], y[:0]; S = S0; op = False; hist, chk, days, fresh, per, rec = [], [], [], {}, {}, {}
    for d in range(len(Z) // 50):
        ix = np.arange(d * 50, d * 50 + 50); p, g, *_ = S(Z[ix]); g = g.copy(); ok = p == y[ix]; was = op; raw = g.copy()
        if by and len(yL):
            P = S.m.predict_proba(Z[ix]); L = list(S.m.classes_); u, n = np.unique(yL, return_counts=True)
            for c, k in zip(u, n):
                h = rec.get(str(c), [])[-LAST:]
                if k >= NEED and len(h) >= LAST and sum(h) >= RIGHT: continue
                q = S.cv[S.yL == c] if hasattr(S, "cv") else []; cut = np.quantile(q, CATCH) if len(q) >= 5 else FALLBACK
                if c in L: g &= (P[:, L.index(c)] < cut)
        if op:
            seen = ~g | (r.random(50) < .2); ans = g; chk += list(ok[g & seen])
            for c, v in zip(y[ix], zip(ans, ok)): e = per.setdefault(str(c), [0, 0, 0]); e[2] += 1; e[0] += int(v[0]); e[1] += int(v[0] and v[1])
        else: seen = np.ones(50, bool); ans = np.zeros(50, bool); hist += list(ok[raw])
        for c, v, k, z in zip(y[ix], ok, seen, raw):
            if k and z: rec.setdefault(str(c), []).append(bool(v))
        days.append([ans.sum(), (ans & ~ok).sum(), (ans & ~ok & (p == "healthy")).sum(), seen.sum(), float(was), (raw & ~ok).sum()])
        XL, yL = np.r_[XL, Z[ix][seen]], np.r_[yL, y[ix][seen]]; u, n = np.unique(yL, return_counts=True)
        if len(yL) >= 25 and n.min() >= 5: S = System(XL, yL, s)
        else: S = Start(); S.T, S.yT = np.r_[XB, XL], np.r_[yB, yL]; S.m = fit(XB, yB, XL, yL); S.td, S.tc = S0.td, S0.tc
        cnt = dict(zip(u.tolist(), n.tolist()))
        if not op and len(hist) >= 50 and sum(hist[-50:]) >= 45: op, chk, fresh = True, [], cnt
        elif op and (any(fresh.get(c, 0) < 5 and k - fresh.get(c, 0) >= 2 for c, k in cnt.items()) or (len(chk) >= 20 and np.mean(chk[-50:]) < .8)): op, hist = False, []
    return np.array(days, float), per
def summary(res, name):
    T = np.array([x for x, _ in res]); N = T.shape[1] * 50; o = dict(wrong=(100 * T[:, :, 1].sum(1) / N).tolist(), missed=(100 * T[:, :, 2].sum(1) / N).tolist(), share_last5=(100 * T[:, -5:, 0].sum(1) / 250).tolist(), share=(100 * T[:, :, 0].sum(1) / N).tolist(), labels=T[:, :, 3].sum(1).tolist(), wrong_last5=(100 * T[:, -5:, 1].sum(1) / 250).tolist(), daily_wrong=T[:, :, 1].mean(0).tolist(), open=T[:, :, 4].tolist())
    if name[:2] == "us": o["wrong_after21"] = (100 * T[:, 20:, 1].sum(1) / (50 * (T.shape[1] - 20))).tolist()
    pp = {}
    for _, q in res:
        for c, v in q.items(): e = pp.setdefault(c, [0, 0, 0]); [e.__setitem__(i, e[i] + v[i]) for i in range(3)]
    o["per_disease_open"] = {c: dict(photos=v[2], answered=100 * v[0] / v[2], right=100 * v[1] / max(1, v[0]), wrong_per100=100 * (v[0] - v[1]) / v[2]) for c, v in pp.items()}; return o
if __name__ == "__main__":
    a, s0, n = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); jobs = [(a, b, s) for b in (False, True) for s in range(s0, s0 + n)]
    with Pool(4) as P: res = P.map(run, jobs, chunksize=1)
    out = {k: summary(res[i * n:(i + 1) * n], a) for i, k in enumerate(("two_photo", "by_disease"))}
    for k, o in out.items(): print(a, k, {q: (round(float(np.mean(v)), 1), round(max(v), 1)) for q, v in o.items() if q in ("wrong", "missed", "labels", "wrong_after21", "wrong_last5")}, "last5", round(np.mean(o["share_last5"]), 1), round(min(o["share_last5"]), 1), {c: {q: round(z, 1) for q, z in v.items()} for c, v in o["per_disease_open"].items()}, flush=True)
    if len(sys.argv) > 4: json.dump(out, open(sys.argv[4], "w"), indent=1)
