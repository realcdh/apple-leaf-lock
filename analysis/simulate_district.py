"""Second plan: district check + photo gate, day by day. Usage: python3 simulate_district.py [seeds]"""
import csv, json, sys, warnings, numpy as np
from multiprocessing import Pool
warnings.filterwarnings("ignore")
from gate import *
m = list(csv.DictReader(open("out/images_al9.csv"))); ya = np.array([r["cls"] for r in m]).astype("<U16"); X = nrm(np.load("out/features_al9.npz")["f2"]); wid = np.array([int(r["w"]) for r in m])
top = np.concatenate([(X[i:i + 2000] @ F.T).max(1) for i in range(0, len(X), 2000)]); keep = np.where(top <= .93)[0]
rep = np.concatenate([w[groups(X[w])] for w in (keep[ya[keep] == c] for c in np.unique(ya)) if len(w)])
XB, yB = F[base], cls[base]; us = np.where((src == "pp2020") & (cls != "multiple"))[0]
class Start:  # no local labels: cut-offs from US 2020 photos (they are in training, so leave-one-out / 5-fold)
    pass
def start():
    s = Start(); s.T, s.yT = XB, yB; s.m = LogisticRegression(C=30, max_iter=1000).fit(XB, yB); pos = np.searchsorted(base[160:] if False else base, us) if False else np.array([np.where(base == u)[0][0] for u in us])
    sim = F[us] @ XB.T; sim[np.arange(len(us)), pos] = -1; sim = np.where(cls[us][:, None] == yB[None], sim, -1); s.td = np.quantile(np.sort(sim, 1)[:, -5:].mean(1), .05); c = np.empty(len(us))
    for a, b in StratifiedKFold(5, shuffle=True, random_state=0).split(us, cls[us]):
        tr = np.setdiff1d(base, us[b]); P = LogisticRegression(C=30, max_iter=1000).fit(F[tr], cls[tr]); Q = P.predict_proba(F[us[b]]); L = list(P.classes_); c[b] = [Q[i, L.index(v)] for i, v in enumerate(cls[us[b]])]
    s.tc = np.quantile(c, .05); return s
Start.__call__ = System.__call__; S0 = start()
def stream(name, s):
    r = np.random.default_rng(1000 + s)
    if name == "kashmir": q = r.permutation(R)[:1200]; return F[q], cls[q]
    if name == "china": q = r.permutation(rep[(wid[rep] == 512) & np.isin(ya[rep], ["alternaria", "mosaic", "brown_spot", "grey_spot"])])[:1200]; return X[q], ya[q]
    old = r.permutation(rep[np.isin(ya[rep], ["rust", "scab"])]); new = r.permutation(rep[np.isin(ya[rep], ["frogeye", "powdery_mildew"])]); q = list(old[:1000]); o = 1000
    for d in range(20): k = np.r_[new[d * 15:(d + 1) * 15], old[o:o + 35]]; o += 35; q += list(r.permutation(k))
    q = np.array(q); return X[q], ya[q]
def run(a):
    name, mode, s = a; Z, y = stream(name, s); r = np.random.default_rng(s); XL, yL = Z[:0], y[:0]; S = S0; open_ = mode != "district"; hist, chk, days = [], [], []
    for d in range(len(Z) // 50):
        ix = np.arange(d * 50, d * 50 + 50); p, g, *_ = S(Z[ix]); ok = p == y[ix]
        if open_:
            seen = ~g | (r.random(50) < .2); ans = g; chk += list(ok[g & seen])
        else: seen = np.ones(50, bool); ans = np.zeros(50, bool); hist += list(ok[g])
        days.append([ans.sum(), (ans & ~ok).sum(), (ans & ~ok & (p == "healthy")).sum(), seen.sum(), float(open_)])
        if mode == "frozen": continue
        XL, yL = np.r_[XL, Z[ix][seen]], np.r_[yL, y[ix][seen]]; u, n = np.unique(yL, return_counts=True)
        if len(yL) >= 25 and n.min() >= 5: S = System(XL, yL, s)
        else:
            S = Start(); S.T, S.yT = np.r_[XB, XL], np.r_[yB, yL]; S.m = fit(XB, yB, XL, yL); S.td, S.tc = S0.td, S0.tc
        if mode == "district":
            if not open_ and len(hist) >= 50 and sum(hist[-50:]) >= 45: open_, chk = True, []
            elif open_ and len(chk) >= 20 and np.mean(chk[-50:]) < .8: open_, hist = False, []
    return np.array(days)
if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 10; jobs = [(a, b, s) for a in ("kashmir", "china", "us2021") for b in ("frozen", "photo_gate", "district") for s in range(n)]
    with Pool(8) as P: res = P.map(run, jobs, chunksize=1)
    out = {}
    for (a, b, s), v in zip(jobs, res): out.setdefault(a, {}).setdefault(b, []).append(v)
    rep_ = {}
    for a, e in out.items():
        for b, v in e.items():
            v = np.array(v); N = v.shape[1] * 50; w = 100 * v[:, :, 1].sum(1) / N; l5 = 100 * v[:, -5:, 0].sum(1) / 250; w5 = 100 * v[:, -5:, 1].sum(1) / 250
            un = [int(np.argmax(x[:, 4]) + 1) if x[:, 4].any() else None for x in v]
            q = dict(wrong_per100=[w.mean(), w.std(), w.max()], missed_per100=100 * v[:, :, 2].sum(1).mean() / N, app_share=100 * v[:, :, 0].sum(1).mean() / N, app_share_last5=[l5.mean(), l5.min()], wrong_last5_per100=w5.mean(), expert_labels=v[:, :, 3].sum(1).mean(), first_open_day=un, daily_wrong=v[:, :, 1].mean(0).tolist(), daily_answered=v[:, :, 0].mean(0).tolist(), daily_open=v[:, :, 4].mean(0).tolist())
            if a == "us2021" and b == "district": q["relock_after_new"] = [next((d - 19 for d in range(20, 40) if x[d, 4] == 0), None) for x in v]
            rep_.setdefault(a, {})[b] = q; print(a, b, {k: (np.round(z, 1).tolist() if not isinstance(z, list) or None not in z else z) for k, z in q.items() if not k.startswith("daily")}, flush=True)
    json.dump(rep_, open("out/district.json", "w"), indent=1)
