// The gate, the classifier and the district rule. Same definitions as analysis/gate.py, analysis/simulate_district.py
// and analysis/simulate_by_disease.py (the final rule, checked by analysis/check_demo_rules.py).
export const DIM = 384, C = 30, W = 3;
export const CLASSES = ["healthy", "alternaria", "mosaic", "scab", "rust", "black_rot"];
export const NAMES = { healthy: "Looks healthy", alternaria: "Alternaria leaf blotch", mosaic: "Apple mosaic", scab: "Apple scab", rust: "Cedar apple rust", black_rot: "Black rot" };
const dot = (a, i, b, j, n) => { let s = 0; for (let k = 0; k < n; k++) s += a[i + k] * b[j + k]; return s; };
// Weighted multinomial logistic regression, L2 on weights only, L-BFGS (as scikit-learn's default solver)
export function fit(X, y, w, K, init, maxIter = 300) {
  const n = y.length, P = K * (DIM + 1), th = init && init.length === P ? Float64Array.from(init) : new Float64Array(P), z = new Float64Array(K);
  const f = (t, g) => {
    g.fill(0); let L = 0;
    for (let i = 0; i < n; i++) {
      let m = -1e99; for (let c = 0; c < K; c++) { z[c] = dot(t, c * (DIM + 1), X, i * DIM, DIM) + t[c * (DIM + 1) + DIM]; if (z[c] > m) m = z[c]; }
      let s = 0; for (let c = 0; c < K; c++) s += (z[c] = Math.exp(z[c] - m)); L -= C * w[i] * Math.log(z[y[i]] / s);
      for (let c = 0; c < K; c++) { const e = C * w[i] * (z[c] / s - (c === y[i] ? 1 : 0)); if (Math.abs(e) < 1e-9) continue; const o = c * (DIM + 1), x = i * DIM; for (let k = 0; k < DIM; k++) g[o + k] += e * X[x + k]; g[o + DIM] += e; }
    }
    for (let c = 0; c < K; c++) for (let k = 0, o = c * (DIM + 1); k < DIM; k++) { L += t[o + k] * t[o + k] / 2; g[o + k] += t[o + k]; }
    return L;
  };
  let g = new Float64Array(P), L = f(th, g); const S = [], Y = [], R = [];
  for (let it = 0; it < maxIter; it++) {
    let gm = 0; for (const v of g) gm = Math.max(gm, Math.abs(v)); if (gm < 2e-2) break;
    const d = g.map(v => -v), a = [];
    for (let j = S.length - 1; j >= 0; j--) { a[j] = R[j] * dot(S[j], 0, d, 0, P); for (let k = 0; k < P; k++) d[k] -= a[j] * Y[j][k]; }
    const l = S.length - 1, h = l >= 0 ? 1 / (R[l] * dot(Y[l], 0, Y[l], 0, P)) : 1 / Math.sqrt(dot(g, 0, g, 0, P)); for (let k = 0; k < P; k++) d[k] *= h;
    for (let j = 0; j < S.length; j++) { const b = R[j] * dot(Y[j], 0, d, 0, P); for (let k = 0; k < P; k++) d[k] += S[j][k] * (a[j] - b); }
    const gd = dot(g, 0, d, 0, P); let st = 1, t2, g2 = new Float64Array(P), L2;
    for (let q = 0; q < 25; q++) { t2 = th.map((v, k) => v + st * d[k]); L2 = f(t2, g2); if (L2 <= L + 1e-4 * st * gd) break; st /= 2; }
    if (!(L2 < L)) break;
    const s = t2.map((v, k) => v - th[k]), yy = g2.map((v, k) => v - g[k]), sy = dot(s, 0, yy, 0, P);
    if (sy > 1e-12) { S.push(s); Y.push(yy); R.push(1 / sy); if (S.length > 10) { S.shift(); Y.shift(); R.shift(); } }
    const dl = L - L2; th.set(t2); g = g2; L = L2; if (dl < 1e-7 * Math.abs(L)) break;
  }
  return th;
}
export function probs(m, X, i) { const z = m.cl.map((_, c) => dot(m.th, c * (DIM + 1), X, i * DIM, DIM) + m.th[c * (DIM + 1) + DIM]), M = Math.max(...z), e = z.map(v => Math.exp(v - M)), s = e.reduce((a, b) => a + b); return e.map(v => v / s); }
export function train(X, y, w, warm, it) {
  const cl = [...new Set(y)].sort((a, b) => a - b); let init = null;
  if (warm) { init = new Float64Array(cl.length * (DIM + 1)); cl.forEach((c, j) => { const o = warm.cl.indexOf(c); if (o >= 0) init.set(warm.th.subarray(o * (DIM + 1), (o + 1) * (DIM + 1)), j * (DIM + 1)); }); }
  return { cl, th: fit(X, Int32Array.from(y, c => cl.indexOf(c)), w, cl.length, init, it) };
}
export const quantile = (v, q) => { const s = Float64Array.from(v).sort(), p = (s.length - 1) * q, i = Math.floor(p); return s[i] + (p - i) * ((s[i + 1] ?? s[i]) - s[i]); };
// mean similarity to the 5 closest reference photos carrying the predicted name
export function near(X, i, name, T, yT, skip = -1, k = 5) {
  const b = []; for (let j = 0; j < yT.length; j++) { if (yT[j] !== name || j === skip) continue; const s = dot(X, i * DIM, T, j * DIM, DIM); if (b.length < k) { b.push([s, j]); b.sort((a, c) => c[0] - a[0]); } else if (s > b[k - 1][0]) { b[k - 1] = [s, j]; b.sort((a, c) => c[0] - a[0]); } }
  while (b.length < k) b.push([-1, -1]); return { d: b.reduce((a, c) => a + c[0], 0) / k, refs: b };
}
export const rows = (X, ix) => { const o = new Float32Array(ix.length * DIM); ix.forEach((i, j) => o.set(X.subarray(i * DIM, (i + 1) * DIM), j * DIM)); return o; };
const cat = (a, b) => { const o = new Float32Array(a.length + b.length); o.set(a); o.set(b, a.length); return o; };
function folds(y, k = 5) { const n = {}, f = new Int32Array(y.length); y.forEach((c, i) => { n[c] = (n[c] ?? 0) + 1; f[i] = (n[c] - 1 + c) % k; }); return f; }
// System: reference photos + local labels → classifier and both cut-offs. start = cut-offs from the US photos when a class has < 5 local labels.
export function build(ref, XL, yL, start, warm) {
  const nb = ref.y.length, T = cat(ref.X, XL), yT = [...ref.y, ...yL], w = new Float64Array(yT.length).fill(1).fill(W, nb), m = train(T, yT, w, warm), s = { m, T, yT, nb };
  const n = {}; yL.forEach(c => n[c] = (n[c] ?? 0) + 1); const own = yL.length >= 25 && Math.min(...Object.values(n)) >= 5;
  if (!own && start) return { ...s, td: start.td, tc: start.tc, own: false };
  const cal = own ? yL.map((_, i) => nb + i) : ref.us; s.td = quantile(cal.map(i => near(T, i, yT[i], T, yT, i).d), .05);
  const f = folds(cal.map(i => yT[i])), c = [], cy = [];
  for (let k = 0; k < 5; k++) { const out = new Set(cal.filter((_, j) => f[j] === k)), tr = [...yT.keys()].filter(i => !out.has(i)), q = train(rows(T, tr), tr.map(i => yT[i]), Float64Array.from(tr, i => w[i]), m, 60); for (const i of out) { const o = q.cl.indexOf(yT[i]); cy.push(yT[i]); c.push(o < 0 ? 0 : probs(q, T, i)[o]); } }
  s.tc = quantile(c, .05); s.own = own; if (own) { s.cv = c; s.cvY = cy; } return s;
}
export function ask(s, X, i) { const p = probs(s.m, X, i), c = p.indexOf(Math.max(...p)), name = s.m.cl[c], r = near(X, i, name, s.T, s.yT); return { name, p: Object.fromEntries(s.m.cl.map((v, j) => [v, p[j]])), conf: p[c], dist: r.d, refs: r.refs, okDist: r.d >= s.td, okConf: p[c] >= s.tc, pass: r.d >= s.td && p[c] >= s.tc }; }
// District rule: unlock at 45 of the last 50 recorded answers right; after unlocking check 20 %; lock again below 80 % of the last 50 checked (at least 20).
export const RULE = { need: 45, of: 50, check: .2, relock: .8, min: 20, twoOf: 5, labels: 30, last: 20, right: 18, catch: .1, fallback: .05 };
const tally = v => v.reduce((n, c) => (n[c] = (n[c] ?? 0) + 1, n), {});
// Opening disease by disease: every disease the expert has named here stays closed until it has 30 local labels and 18 of its
// last 20 gate-passing, expert-named photos were right. While closed, a photo with p >= cut of being it goes to the expert.
export function closedDiseases(sys, count, rec) {
  return Object.keys(count).map(Number).flatMap(c => {
    const h = (rec[c] ?? []).slice(-RULE.last), right = h.filter(Boolean).length; if (count[c] >= RULE.labels && h.length >= RULE.last && right >= RULE.right) return [];
    const q = sys.cv ? sys.cv.filter((_, i) => sys.cvY[i] === c) : [];
    return [{ c, labels: count[c], seen: h.length, right, cut: q.length >= 5 ? quantile(q, RULE.catch) : RULE.fallback }];
  });
}
// Second scenario: mosaic is held back for 8 days, then makes up 15 of every 50 photos.
export function lateMosaic(y) { const M = [], O = []; y.forEach((c, i) => (c === 2 ? M : O).push(i)); const o = O.slice(0, 400); let s = 7; const r = n => (s = (s * 16807) % 2147483647) % n; for (let d = 0; d < 7; d++) { const t = [...M.slice(d * 15, d * 15 + 15), ...O.slice(400 + d * 35, 435 + d * 35)]; for (let i = t.length - 1; i > 0; i--) { const j = r(i + 1); [t[i], t[j]] = [t[j], t[i]]; } o.push(...t); } return o; }
export class District {
  constructor(ref, X, y, rnd, start, order) { Object.assign(this, { ref, X, y, rnd, start, order: order ?? y.map((_, i) => i), ask, build, rec: {}, fresh: {}, sys: start, open: false, hist: [], chk: [], L: [], day: 0, r: 0, log: [] }); }
  step() {
    const d = this.day, ix = this.order.slice(d * 50, d * 50 + 50), closed = closedDiseases(this.sys, tally(this.L.map(i => this.y[i])), this.rec), wasOpen = this.open;
    const ph = ix.map(i => {
      const a = this.ask(this.sys, this.X, i), ok = a.name === this.y[i], held = closed.filter(x => a.p[x.c] >= x.cut).sort((u, v) => a.p[v.c] - a.p[u.c])[0]?.c, send = a.pass && held === undefined;
      let toExpert = true, toGrower = false; if (this.open) { const c = this.rnd[this.r++] < RULE.check; toGrower = send; toExpert = !send || c; }
      return { i, ...a, ok, held, toExpert, toGrower };
    });
    // the district count uses the photo gate alone; re-checks count only answers the app actually sent
    if (wasOpen) ph.forEach(p => p.toGrower && p.toExpert && this.chk.push(p.ok)); else ph.forEach(p => p.pass && this.hist.push(p.ok));
    ph.forEach(p => p.toExpert && p.pass && (this.rec[this.y[p.i]] ??= []).push(p.ok));
    ph.forEach(p => p.toExpert && this.L.push(p.i)); this.sys = this.build(this.ref, rows(this.X, this.L), this.L.map(i => this.y[i]), this.start, this.sys.m);
    const last = this.hist.slice(-50), right = last.filter(Boolean).length, cl = this.chk.slice(-50), cnt = tally(this.L.map(i => this.y[i])); let event = null, why = null;
    const nw = Object.keys(cnt).filter(c => (this.fresh[c] ?? 0) < RULE.twoOf && cnt[c] - (this.fresh[c] ?? 0) >= 2);
    if (!this.open && last.length >= 50 && right >= RULE.need) { this.open = true; this.chk = []; this.fresh = cnt; event = "unlock"; } else if (this.open && nw.length) { this.open = false; this.hist = []; event = "lock"; why = +nw[0]; } else if (this.open && cl.length >= RULE.min && cl.filter(Boolean).length / cl.length < RULE.relock) { this.open = false; this.hist = []; event = "lock"; }
    this.day++; const e = { day: this.day, wasOpen, open: this.open, event, why, right, seen: last.length, chk: cl.length, chkRight: cl.filter(Boolean).length, labels: this.L.length, closed: closedDiseases(this.sys, cnt, this.rec), answered: ph.filter(p => p.toGrower).length, wrong: ph.filter(p => p.toGrower && !p.ok).length, noLockWrong: ph.filter(p => p.pass && !p.ok).length, photos: ph }; this.log.push(e); return e;
  }
}
export function decode(buf, meta) { const q = new Int16Array(buf), X = Float32Array.from(q, v => v * meta.scale), nb = meta.n_base; return { ref: { X: X.subarray(0, nb * DIM), y: meta.y.slice(0, nb), us: [...Array(nb).keys()].filter(i => meta.src[i] === 1) }, X: X.subarray(nb * DIM), y: meta.y.slice(nb) }; }
