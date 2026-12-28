"""The demo (web/core.js) and the analysis (simulate_by_disease.py) must make the same decisions from the same inputs.
Both real loops run on one made-up model: fixed class probabilities and photo-gate results per photo, the same random re-checks.
Compared day by day: open or locked, answers sent, wrong ones, photos sent to the expert, and answered/right counts per disease.
Not covered: feature extraction, the classifier and the two cut-offs of the photo gate. Usage: python3 check_demo_rules.py"""
import json, subprocess, sys, numpy as np
import simulate_by_disease as B

N = ["healthy", "alternaria", "mosaic", "scab", "rust", "black_rot"]; BASE = [0, 3, 4, 5]; DAYS = 30

def world(seed):
    """Disease 1 is often confused (stays closed), disease 2 appears on day 16 (two-photo rule), accuracy collapses near the end."""
    r = np.random.default_rng(seed); n = DAYS * 50; y = r.choice([0, 1, 3], n, p=[.45, .15, .4]); y[750:] = r.choice([0, 1, 2, 3, 4], n - 750, p=[.3, .15, .2, .3, .05])
    P = r.random((n, 6)) * .12; gate = r.random(n) < .93
    for i, c in enumerate(y):
        acc = .6 if c == 1 else .97
        if 1200 <= i < 1350: acc = .5
        P[i, c if r.random() < acc else r.choice([k for k in BASE if k != c])] += r.uniform(.5, 1)
    return y, P.round(6), gate, np.random.default_rng(seed).random(n).round(12)

class Model:
    def __init__(s, yl): s.k = sorted(set(BASE) | {N.index(v) for v in yl}, key=lambda i: N[i]); s.classes_ = np.array([N[i] for i in s.k])
    def predict_proba(s, ids): return P[ids][:, s.k]
def call(s, ids): q = s.m.predict_proba(ids); return s.m.classes_[q.argmax(1)], gate[ids].copy(), None, None
class Start: __call__ = call
class System:
    __call__ = call
    def __init__(s, XL, yL, seed):
        sent.append(XL.tolist()); s.m = Model(yL); s.td = s.tc = 0; s.yL = yL; s.cv = np.array([P[i, N.index(v)] for i, v in zip(XL, yL)])
def fit(XB, yB, XL, yL): sent.append(XL.tolist()); return Model(yL)

JS = """
import fs from "fs"; import { District, DIM } from "../web/core.js";
const w = JSON.parse(fs.readFileSync(0)), n = w.y.length, X = new Float32Array(n * DIM); for (let i = 0; i < n; i++) X[i * DIM] = i;
const model = yl => ({ m: { cl: [...new Set([...w.base, ...yl])] } });
const d = new District(null, X, w.y, w.rnd, model([]));
d.ask = (s, _, i) => { const p = Object.fromEntries(s.m.cl.map(c => [c, w.P[i][c]])), name = s.m.cl.reduce((a, c) => p[c] > p[a] ? c : a); return { name, p, pass: w.gate[i] }; };
d.build = (ref, XL, yL) => { const s = model(yL), n = {}; yL.forEach(c => n[c] = (n[c] ?? 0) + 1); if (yL.length >= 25 && Math.min(...Object.values(n)) >= 5) { s.cv = yL.map((c, j) => w.P[XL[j * DIM]][c]); s.cvY = yL; } return s; };
console.log(JSON.stringify([...Array(n / 50)].map(() => { const e = d.step(), ph = e.photos; return { open: e.wasOpen, after: e.open, answered: e.answered, wrong: e.wrong, sent: ph.filter(p => p.toExpert).map(p => p.i), held: ph.filter(p => p.pass && p.held !== undefined).length, raw: e.noLockWrong, to: ph.filter(p => p.toGrower).map(p => [w.y[p.i], p.ok]), why: e.why, ev: e.event }; })));
"""

total = dict(days=0, open=0, held=0, unlock=0, lock=0, two_photo=0)
for seed in range(16):
    y, P, gate, rnd = world(seed); sent = []
    names = np.array(N)[y].astype("<U16")
    B.T2.stream = lambda name, s: (np.arange(len(y)), names)
    B.S0, B.Start, B.System, B.fit = Start(), Start, System, fit; B.S0.m = Model([]); B.S0.td = B.S0.tc = 0
    B.XB, B.yB = np.zeros(0, int), np.zeros(0, "<U16")
    days, per = B.run(("made-up", True, seed))
    js = json.loads(subprocess.run(["node", "--input-type=module", "-e", JS], input=json.dumps(dict(y=y.tolist(), P=P.tolist(), gate=gate.tolist(), rnd=rnd.tolist(), base=BASE)), capture_output=True, text=True, check=True).stdout)
    prev = 0; jper = {}
    for d, (row, e, xl) in enumerate(zip(days, js, sent)):
        got = [e["answered"], e["wrong"], len(e["sent"]), float(e["open"]), e["raw"]]; want = [row[0], row[1], row[3], row[4], row[5]]
        assert got == want, f"seed {seed} day {d + 1}: demo {got}, analysis {want}"
        assert e["sent"] == xl[prev:], f"seed {seed} day {d + 1}: different photos sent to the expert"; prev = len(xl)
        for c, ok in e["to"]: q = jper.setdefault(N[c], [0, 0]); q[0] += 1; q[1] += ok
        total["days"] += 1; total["open"] += e["open"]; total["held"] += e["held"] * e["open"]; total["unlock"] += e["ev"] == "unlock"; total["lock"] += e["ev"] == "lock"; total["two_photo"] += e["why"] is not None
    assert jper == {c: v[:2] for c, v in per.items() if v[0]}, f"seed {seed}: per-disease counts differ\n{jper}\n{per}"
    print(f"seed {seed}: {len(js)} days agree")
assert all(total.values()), f"a rule was never exercised: {total}"
print("ok", total)
