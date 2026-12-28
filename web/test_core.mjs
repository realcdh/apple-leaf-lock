// node test_core.mjs : runs the 24-day Kashmir district with the browser code; compare with analysis/check_web.py
import fs from "fs"; import { decode, build, District, lateMosaic } from "./core.js";
const meta = JSON.parse(fs.readFileSync("data/refs.json")), b = fs.readFileSync("data/features.bin"), D = decode(b.buffer.slice(b.byteOffset, b.byteOffset + b.length), meta);
let t = Date.now(); const S = build(D.ref, new Float32Array(0), [], null, null); console.log("start", Date.now() - t, "ms td", S.td.toFixed(4), "tc", S.tc.toFixed(4));
const d = new District(D.ref, D.X, D.y, meta.check_random, S, process.argv[2] ? lateMosaic(D.y) : null); const nd = d.order.length / 50; let w = 0, nl = 0, a = 0;
for (let i = 0; i < nd; i++) { t = Date.now(); const e = d.step(); w += e.wrong; nl += e.noLockWrong; a += e.answered; console.log(e.day, e.wasOpen ? "open" : "locked", e.event ?? "", e.why ?? "", `right ${e.right}/${e.seen}`, "answered", e.answered, "wrong", e.wrong, "noLockWrong", e.noLockWrong, "labels", e.labels, Date.now() - t, "ms"); }
console.log("wrong/100", (w * 2 / nd).toFixed(2), "no lock", (nl * 2 / nd).toFixed(2), "app share", (a * 2 / nd).toFixed(1));
