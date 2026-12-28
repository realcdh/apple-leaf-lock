import { NAMES, CLASSES } from "./core.js"; import { prepare } from "./resize.js";
const $ = i => document.getElementById(i), W = new Worker("worker.js", { type: "module" }), nm = c => NAMES[CLASSES[c]], pct = v => Math.round(v * 100) + "%";
let truth, log = [], playing = false, busy = false, cur = null;
document.querySelectorAll("nav button").forEach(b => b.onclick = () => { document.querySelectorAll("nav button").forEach(q => { q.setAttribute("aria-selected", q === b); $(q.dataset.s).hidden = q !== b; }); });
const thumb = i => `background-image:url(data/day${String(Math.floor(i / 50)).padStart(2, "0")}.jpg);background-position:${(i % 10) / 9 * 100}% ${Math.floor(i % 50 / 10) / 4 * 100}%`;
const SRC = ["lab photo", "US orchard", "Kashmir"];
const refs = r => `<div class="refs">${r.map(([, w]) => !w ? "" : "kashmir" in w ? `<div style="${thumb(w.kashmir)}" title="Kashmir photo, expert label: ${nm(w.y)}"></div>` : `<div>${SRC[w.src]}</div>`).join("")}</div>`;
const why = (p, td, tc) => `<div class="chk"><span>${p.okDist ? "✓" : "✗"}</span><span>${p.okDist ? "Looks like" : "Does not look enough like"} its reference photos of this name <span class="small">(similarity ${p.dist.toFixed(2)}, needs ${td.toFixed(2)})</span></span><span>${p.okConf ? "✓" : "✗"}</span><span>${p.okConf ? "Confident enough" : "Not confident enough"} <span class="small">(${pct(p.conf)}, needs ${pct(tc)})</span></span></div>`;
function detail(k) {
  const e = log.at(-1), p = e.photos[k]; document.querySelectorAll(".ph").forEach((b, j) => b.setAttribute("aria-pressed", j === k));
  const head = p.toGrower ? nm(p.name) : e.wasOpen ? "I can’t tell" : "Waiting for the expert", sub = p.toGrower ? "The grower got this answer from the app." : e.wasOpen ? "The app refused, so the expert answered." : "The district was locked, so the grower got the expert’s answer.";
  $("det").innerHTML = `<h3>Photo ${k + 1}, day ${e.day}</h3><div class="ph" style="width:128px;${thumb(p.i)}"></div><p class="ans" style="margin-top:10px">${head}</p><p class="small">${sub}</p><p style="margin:8px 0 0">App’s own guess: <b>${nm(p.name)}</b><br>Plant pathologist’s label: <b>${nm(truth[p.i])}</b></p>${why(p, e.td, e.tc)}<div class="small">Closest reference photos for that guess</div>${refs(p.refs)}`;
}
function chart() {
  const w = 720, h = 190, n = 24; let a = 0, b = 0; const A = [[0, 0]], B = [[0, 0]]; log.forEach(e => { a += e.wrong; b += e.noLockWrong; A.push([e.day, a]); B.push([e.day, b]); });
  const M = Math.max(20, Math.ceil(b / 10) * 10), x = d => 34 + d / n * (w - 150), y = v => h - 24 - v / M * (h - 40), L = q => q.map(([d, v], i) => (i ? "L" : "M") + x(d).toFixed(1) + " " + y(v).toFixed(1)).join(""), bands = [];
  log.forEach(e => { if (e.wasOpen) bands.push(`<rect x="${x(e.day - 1)}" y="10" width="${x(1) - x(0) + .5}" height="${h - 34}" fill="#e3f1e8"/>`); });
  const last = log.length; $("chart").innerHTML = `<svg viewBox="0 0 ${w} ${h}" width="100%" role="img" aria-label="With the lock ${a} wrong answers, without it ${b}, after ${last} days">${bands.join("")}${[0, M / 2, M].map(v => `<line x1="34" x2="${x(n)}" y1="${y(v)}" y2="${y(v)}" stroke="#d5ddd8"/><text x="28" y="${y(v) + 4}" text-anchor="end">${v}</text>`).join("")}${[1, 6, 12, 18, 24].map(d => `<text x="${x(d)}" y="${h - 6}" text-anchor="middle">day ${d}</text>`).join("")}<path d="${L(B)}" fill="none" stroke="#b3261e" stroke-width="2.5" stroke-dasharray="6 4"/><path d="${L(A)}" fill="none" stroke="#1d5c3a" stroke-width="3"/>${last ? `<text x="${x(last) + 8}" y="${Math.min(y(b), y(a) - 14) + 4}" style="fill:#b3261e">never locked: ${b}</text><text x="${x(last) + 8}" y="${y(a) + 4}" style="fill:#1d5c3a">with lock: ${a}</text>` : ""}</svg>`;
}
function lock(e) {
  const o = e && e.open, r = e ? e.right : 0; $("lc").className = "card " + (o ? "yes" : "no"); $("lk").className = "lock " + (o ? "yes" : "no"); $("lk").textContent = o ? "District open" : "District locked";
  $("lt").textContent = o ? "The app answers photos that pass both checks. The expert still re-checks one answer in five." : "Every photo goes to the expert.";
  const c = o && e.chk ? e.chkRight : r, s = o && e.chk ? e.chk : e ? e.seen : 0; $("ms").style.width = (s ? c / (o ? s : Math.max(50, s)) * 100 : 0) + "%";
  $("tick").style.left = o ? "80%" : "90%"; $("mt").textContent = !e ? "0 of the last 50 right. 45 needed." : e.event === "unlock" ? `Opened today: ${r} of the last ${e.seen} right.` : o ? `${e.chkRight} of the last ${e.chk} re-checked answers right. Locks again below 80%.` : `${r} of the last ${e.seen} right. 45 of 50 needed.`;
}
function show(e, ms) {
  log.push(e); $("gt").textContent = `Day ${e.day}, ${e.wasOpen ? "app open" : "app locked"}`;
  $("grid").innerHTML = e.photos.map((p, k) => `<button class="ph ${p.toGrower ? p.ok ? "right" : "wrong" : "wait"}" style="${thumb(p.i)}" aria-label="Photo ${k + 1}: ${p.toGrower ? p.ok ? "app answered, right" : "app answered, wrong" : "expert answers"}"><i></i></button>`).join("");
  document.querySelectorAll("#grid .ph").forEach((b, k) => b.onclick = () => detail(k)); const s = k => log.reduce((a, q) => a + q[k], 0);
  $("n1").textContent = log.length * 50; $("n2").textContent = e.labels; $("n3").textContent = s("wrong"); $("n4").textContent = s("noLockWrong"); lock(e); chart();
  const w = e.photos.findIndex(p => p.toGrower && !p.ok), rf = e.photos.findIndex(p => !p.pass); detail(w >= 0 ? w : rf >= 0 ? rf : 0); $("st").textContent = `Retrained on ${e.labels} expert labels in ${(ms / 1000).toFixed(1)} s.` + (e.event === "unlock" ? " The district opens tomorrow." : e.event === "lock" ? " The district is locked again." : "");
}
function go() { busy = true; ["next", "play", "again"].forEach(i => $(i).disabled = i !== "play" || !playing); $("st").textContent = "Retraining on today’s expert labels…"; W.postMessage({ t: "day" }); }
$("next").onclick = go; $("play").onclick = () => { playing = !playing; $("play").textContent = playing ? "Pause" : "Play all 24 days"; if (playing && !busy) go(); }; $("again").onclick = () => W.postMessage({ t: "reset" });
const idle = () => { busy = false; const end = log.length >= 24; $("next").disabled = $("play").disabled = end; $("again").disabled = !log.length; if (end) { playing = false; $("play").textContent = "Play all 24 days"; } };
function blank() { log = []; $("grid").innerHTML = [...Array(50)].map((_, i) => `<div class="ph" style="${thumb(i)};cursor:default"></div>`).join(""); $("gt").textContent = "Day 1 is waiting"; ["n1", "n2", "n3", "n4"].forEach(i => $(i).textContent = 0); lock(null); chart(); $("det").innerHTML = `<h3>One photo</h3><p class="small">Pick any photo in the grid to see what the app thought and why.</p>`; idle(); }
W.onmessage = ({ data: m }) => {
  if (m.t === "ready") { truth = m.y; blank(); $("st").textContent = "Ready."; } if (m.t === "reset") { blank(); $("st").textContent = "Ready."; }
  if (m.t === "day") { show(m.e, m.ms); idle(); if (playing) setTimeout(go, 500); }
  if (m.t === "progress") $("ost").textContent = `Downloading the model, ${pct(m.v)}`;
  if (m.t === "error") { $("st").textContent = $("ost") ? "Something went wrong: " + m.v : m.v; if ($("ost")) $("ost").textContent = "Something went wrong: " + m.v; busy = false; idle(); }
  if (m.t === "photo") { const p = m.r, a = p.pass; window.__last = m; $("ores").innerHTML = `<h3>Result</h3><p class="ans" style="color:${a ? "var(--leaf)" : "var(--wait)"}">${a ? nm(p.name) : "I can’t tell"}</p><p class="small">${a ? m.open ? "The district is open, so the grower would get this answer." : "The photo passed both checks, but the district is still locked. The grower would wait for the expert." : "Retake it: one leaf filling the frame, in shade, in focus. The photo also goes to the expert."}</p>${cur ? `<p style="margin:8px 0 0">Plant pathologist’s label: <b>${NAMES[cur] ?? "not a leaf"}</b>${a && cur !== CLASSES[p.name] ? ". <span class=fail>The app is wrong here.</span>" : ""}</p>` : ""}${a ? "" : `<p style="margin:8px 0 0">Best guess, not shown to growers: ${nm(p.name)}</p>`}${why(p, m.td, m.tc)}<div class="small">Closest reference photos for that name</div>${refs(p.refs)}<p class="small" style="margin-top:10px">Model state: ${m.day ? `after day ${m.day} of the Kashmir run` : "before any Kashmir label"}. ${m.day ? "" : "Run some days in the first tab, then try the same photo again. "}${(m.ms / 1000).toFixed(1)} s on this device.</p><p class="small" id="ost"></p>`; }
};
async function photo(b, label) { cur = label ?? null; $("prev").src = URL.createObjectURL(b); $("prev").hidden = false; $("ores").innerHTML = `<h3>Result</h3><p class="small" id="ost">Checking…</p>`; try { const px = await prepare(b); W.postMessage({ t: "photo", px, raw: !!window.__raw }, [px.buffer]); } catch { $("ost").textContent = "This file could not be read as an image. Try a JPG or PNG."; } }
window.__photo = photo;
$("pick").onclick = () => $("file").click(); $("file").onchange = e => e.target.files[0] && photo(e.target.files[0]); const dp = $("drop"); dp.ondragover = e => { e.preventDefault(); dp.classList.add("over"); }; dp.ondragleave = () => dp.classList.remove("over"); dp.ondrop = e => { e.preventDefault(); dp.classList.remove("over"); e.dataTransfer.files[0] && photo(e.dataTransfer.files[0]); };
fetch("samples/list.json").then(r => r.json()).then(l => l.forEach(s => { const b = document.createElement("button"); b.style.backgroundImage = `url(samples/${s.f})`; b.title = b.ariaLabel = s.t; b.onclick = async () => photo(await (await fetch("samples/" + s.f)).blob(), s.y); $("smp").append(b); }));
fetch("results.html").then(r => r.text()).then(t => $("tables").innerHTML = t);
W.postMessage({ t: "init" });
