// Pillow-style antialiased bicubic resize, then the DINOv2 preprocessing (short side 256, centre 224, ImageNet normalisation)
const cub = x => { x = Math.abs(x); const a = -.5; return x < 1 ? ((a + 2) * x - (a + 3)) * x * x + 1 : x < 2 ? (((x - 5) * x + 8) * x - 4) * a : 0; };
function kern(n, m) { const s = n / m, f = Math.max(s, 1), out = []; for (let i = 0; i < m; i++) { const c = (i + .5) * s, lo = Math.max(0, Math.trunc(c - 2 * f + .5)), hi = Math.min(n, Math.trunc(c + 2 * f + .5)), w = []; let t = 0; for (let j = lo; j < hi; j++) { const v = cub((j - c + .5) / f); w.push(v); t += v; } out.push([lo, w.map(v => v / t)]); } return out; }
const clip = v => v < 0 ? 0 : v > 255 ? 255 : Math.round(v);
export function resize(p, w, h, W, H) {
  const kx = kern(w, W), ky = kern(h, H), a = new Uint8ClampedArray(W * h * 3), b = new Uint8ClampedArray(W * H * 3);
  for (let y = 0; y < h; y++) for (let x = 0; x < W; x++) { const [lo, k] = kx[x]; for (let c = 0; c < 3; c++) { let s = 0; for (let j = 0; j < k.length; j++) s += k[j] * p[(y * w + lo + j) * 3 + c]; a[(y * W + x) * 3 + c] = clip(s); } }
  for (let y = 0; y < H; y++) { const [lo, k] = ky[y]; for (let x = 0; x < W; x++) for (let c = 0; c < 3; c++) { let s = 0; for (let j = 0; j < k.length; j++) s += k[j] * a[((lo + j) * W + x) * 3 + c]; b[(y * W + x) * 3 + c] = clip(s); } }
  return b;
}
export async function prepare(blob) {
  const im = await createImageBitmap(blob), cv = new OffscreenCanvas(im.width, im.height), cx = cv.getContext("2d", { willReadFrequently: true }); cx.drawImage(im, 0, 0);
  const d = cx.getImageData(0, 0, im.width, im.height).data; let w = im.width, h = im.height, p = new Uint8ClampedArray(w * h * 3); for (let i = 0, j = 0; i < d.length; i += 4) { p[j++] = d[i]; p[j++] = d[i + 1]; p[j++] = d[i + 2]; }
  if (Math.max(w, h) > 640) { const r = 640 / Math.max(w, h), W = Math.max(1, Math.round(w * r)), H = Math.max(1, Math.round(h * r)); p = resize(p, w, h, W, H); w = W; h = H; }
  const r = 256 / Math.min(w, h), W = w <= h ? 256 : Math.trunc(256 * w / h), H = w <= h ? Math.trunc(256 * h / w) : 256; p = resize(p, w, h, W, H);
  const x0 = Math.trunc((W - 224) / 2), y0 = Math.trunc((H - 224) / 2), M = [.485, .456, .406], S = [.229, .224, .225], o = new Float32Array(3 * 224 * 224);
  for (let y = 0; y < 224; y++) for (let x = 0; x < 224; x++) for (let c = 0; c < 3; c++) o[c * 50176 + y * 224 + x] = (p[((y + y0) * W + x + x0) * 3 + c] / 255 - M[c]) / S[c];
  return o;
}
