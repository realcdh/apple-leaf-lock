"""Third plan. Usage: python3 simulate_two_photo_rule.py <kashmir|china|us30|us10>"""
import json, sys, numpy as np
from multiprocessing import Pool
import simulate_district as D
from gate import *
X, ya, rep, wid, S0, XB, yB, Start = D.X, D.ya, D.rep, D.wid, D.S0, D.XB, D.yB, D.Start
def stream(name, s):
    if name in ("kashmir", "china"): return D.stream(name, s)
    r = np.random.default_rng(1000 + s); k = 15 if name == "us30" else 5
    old = r.permutation(rep[np.isin(ya[rep], ["rust", "scab"]) & (wid[rep] != 256)]); new = r.permutation(rep[np.isin(ya[rep], ["frogeye", "powdery_mildew"])]); q = list(old[:1000]); o = 1000
    for d in range(20): q += list(r.permutation(np.r_[new[d * k:(d + 1) * k], old[o:o + 50 - k]])); o += 50 - k
    q = np.array(q); return X[q], ya[q]
def run(a):
    name, mode, s = a; Z, y = stream(name, s); r = np.random.default_rng(s); XL, yL = Z[:0], y[:0]; S = S0; op = mode == "photo_gate"; hist, chk, days, fresh, per = [], [], [], {}, {}
    for d in range(len(Z) // 50):
        ix = np.arange(d * 50, d * 50 + 50); p, g, *_ = S(Z[ix]); ok = p == y[ix]; was = op
        if op:
            seen = ~g | (r.random(50) < .2); ans = g; chk += list(ok[g & seen])
            for c, v in zip(y[ix][ans], ok[ans]): e = per.setdefault(str(c), [0, 0]); e[0] += 1; e[1] += int(v)
        else: seen = np.ones(50, bool); ans = np.zeros(50, bool); hist += list(ok[g])
        days.append([ans.sum(), (ans & ~ok).sum(), (ans & ~ok & (p == "healthy")).sum(), seen.sum(), float(was), (g & ~ok).sum()])
        XL, yL = np.r_[XL, Z[ix][seen]], np.r_[yL, y[ix][seen]]; u, n = np.unique(yL, return_counts=True)
        if len(yL) >= 25 and n.min() >= 5: S = System(XL, yL, s)
        else: S = Start(); S.T, S.yT = np.r_[XB, XL], np.r_[yB, yL]; S.m = fit(XB, yB, XL, yL); S.td, S.tc = S0.td, S0.tc
        if mode == "photo_gate": continue
        cnt = dict(zip(u.tolist(), n.tolist()))
        if not op and len(hist) >= 50 and sum(hist[-50:]) >= 45: op, chk, fresh = True, [], cnt
        elif op:
            two = mode == "two_photo" and any(fresh.get(c, 0) < 5 and k - fresh.get(c, 0) >= 2 for c, k in cnt.items())
            if two or (len(chk) >= 20 and np.mean(chk[-50:]) < .8): op, hist = False, []
    return np.array(days, float), per
if __name__ == "__main__":
    a = sys.argv[1]; M = ("photo_gate", "lock", "two_photo"); jobs = [(a, b, s) for b in M for s in range(20, 30)]
    with Pool(4) as P: res = P.map(run, jobs, chunksize=1)
    out = {}
    for b in M:
        v = [r for (_, m, _), r in zip(jobs, res) if m == b]; T = np.array([x for x, _ in v]); N = T.shape[1] * 50; w = 100 * T[:, :, 1].sum(1) / N; l = 100 * T[:, -5:, 0].sum(1) / 250
        o = dict(wrong=w.tolist(), wrong_same_labels_no_lock=(100 * T[:, :, 5].sum(1) / N).tolist(), missed=(100 * T[:, :, 2].sum(1) / N).tolist(), share=(100 * T[:, :, 0].sum(1) / N).tolist(), share_last5=l.tolist(), wrong_last5=(100 * T[:, -5:, 1].sum(1) / 250).tolist(), labels=T[:, :, 3].sum(1).tolist(), daily_wrong=T[:, :, 1].mean(0).tolist(), open=T[:, :, 4].tolist())
        o["first_open"] = [int(np.argmax(x) + 1) if max(x) else None for x in o["open"]]; o["relocks"] = [int(sum(1 for i in range(1, len(x)) if x[i - 1] == 1 and x[i] == 0)) for x in o["open"]]
        if a[:2] == "us":
            o["wrong_after21"] = (100 * T[:, 20:, 1].sum(1) / (50 * (T.shape[1] - 20))).tolist(); o["first_locked_day_after_new"] = [next((d + 1 for d in range(21, 40) if x[d] == 0), None) if x[20] else 0 for x in o["open"]]
        pp = {}; [[pp.setdefault(c, [0, 0]).__setitem__(slice(None), [pp[c][0] + n, pp[c][1] + k]) for c, (n, k) in q.items()] for _, q in v]; o["per_disease_open"] = {c: [n, 100 * k / n] for c, (n, k) in pp.items()}
        out[b] = o; print(a, b, {k: (round(float(np.mean(x)), 1), round(max(x), 1)) for k, x in o.items() if k in ("wrong", "wrong_same_labels_no_lock", "share", "wrong_last5", "labels", "wrong_after21")}, "last5", round(l.mean(), 1), "orders<50", int((l < 50).sum()), "orders>10", int((w > 10).sum()), "relocks", o["relocks"], o.get("first_locked_day_after_new"), {c: round(x[1], 1) for c, x in o["per_disease_open"].items()}, flush=True)
    json.dump(out, open(f"out/two_photo_{a}.json", "w"), indent=1)
