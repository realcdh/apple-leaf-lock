import { decode, build, ask, District, rows, lateMosaic, DIM } from "./core.js";
import * as ort from "./vendor/ort.wasm.min.mjs";
ort.env.wasm.wasmPaths = new URL("./vendor/", import.meta.url).href; ort.env.wasm.numThreads = 1;
let D, meta, start, dist, sess, full; const N0 = 400;
const slim = p => ({ i: p.i, name: p.name, conf: p.conf, dist: p.dist, okDist: p.okDist, okConf: p.okConf, pass: p.pass, held: p.held, ok: p.ok, toExpert: p.toExpert, toGrower: p.toGrower, refs: p.refs });
const where = (s, j, L = dist.L) => j < 0 ? null : j < s.nb ? { src: meta.src[j], y: s.yT[j] } : { kashmir: L[j - s.nb], y: s.yT[j] };
async function model() {
  if (sess) return; const r = await fetch("model/dinov2_int8.onnx"), n = 24427763, rd = r.body.getReader(), b = new Uint8Array(n); let o = 0;
  for (;;) { const { done, value } = await rd.read(); if (done) break; b.set(value, o); o += value.length; postMessage({ t: "progress", v: o / n }); }
  sess = await ort.InferenceSession.create(b, { executionProviders: ["wasm"] });
}
const reset = late => { dist = new District(D.ref, D.X, D.y, meta.check_random, start, late ? lateMosaic(D.y) : null); };
onmessage = async ({ data: m }) => {
  try {
    if (m.t === "init") { meta = await (await fetch("data/refs.json")).json(); D = decode(await (await fetch("data/features.bin")).arrayBuffer(), meta); start = build(D.ref, new Float32Array(0), [], null, null); reset(); postMessage({ t: "ready", y: D.y }); }
    if (m.t === "reset") { reset(m.late); postMessage({ t: "reset", days: dist.order.length / 50 }); }
    if (m.t === "day") { const s = dist.sys, a = performance.now(), e = dist.step(); postMessage({ t: "day", e: { ...e, td: s.td, tc: s.tc, photos: e.photos.map(p => ({ ...slim(p), refs: p.refs.map(([v, j]) => [v, where(s, j)]) })) }, ms: performance.now() - a }); }
    if (m.t === "photo") { await model(); const a = performance.now(), o = await sess.run({ pixel_values: new ort.Tensor("float32", m.px, [1, 3, 224, 224]) }), h = o.last_hidden_state.data.slice(0, 384); let n = 0; for (const v of h) n += v * v; n = Math.sqrt(n); const X = Float32Array.from(h, v => v / n), tr = m.trained, s = tr ? (full ??= build(D.ref, D.X.slice(0, N0 * DIM), D.y.slice(0, N0), start, start.m)) : start, L = [...Array(N0).keys()], r = ask(s, X, 0); postMessage({ t: "photo", id: m.id, X: m.raw ? X : undefined, r: { ...slim(r), refs: r.refs.map(([v, j]) => [v, where(s, j, L)]) }, td: s.td, tc: s.tc, trained: tr, ms: performance.now() - a }); }
  } catch (e) { postMessage({ t: "error", v: String(e && e.message || e) }); }
};
