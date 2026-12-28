"""Data for the web demo, computed with the same int8 model the browser runs: reference features (laboratory, US, Kashmir), Kashmir thumbnails (CC BY 4.0).
Only Kashmir photos are redistributed; laboratory and US photos are used as features only. Usage: python3 export_web.py"""
import csv, io, json, os, sys, numpy as np, onnxruntime as ort, pyarrow.parquet as pq
from PIL import Image, ImageOps
from transformers import AutoImageProcessor
from gate import *
O = "../web/data"; os.makedirs(O, exist_ok=True); B1 = "../../분석"; D = "../../분석_3단계/data"
p = AutoImageProcessor.from_pretrained("facebook/dinov2-small"); o = ort.SessionOptions(); o.intra_op_num_threads = 8; sess = ort.InferenceSession("../web/model/dinov2_int8.onnx", o)
ids = np.array([r["id"] for r in csv.DictReader(open(f"{D3}/images_stage3.csv"))]); need = {("kashmir", ids[i]): i for i in R}; need.update({(src[i], ids[i]): i for i in base})
def photos():
    for s in ("kashmir", "pp2020"):
        k = 0
        for b in pq.ParquetFile(f"{D}/{s}.parquet").iter_batches(256):
            for r in b.to_pylist():
                if (s, str(k)) in need: yield need[(s, str(k))], r["image"]["bytes"]
                k += 1
    pa = {r["idx"]: r["path"] for r in csv.DictReader(open(f"{B1}/out/images.csv", encoding="utf-8"))}
    for (s, i), j in need.items():
        if s == "plantvillage": yield j, open(os.path.join(B1, pa[i]), "rb").read()
G, big = {}, {}
for j, by in photos():
    im = ImageOps.exif_transpose(Image.open(io.BytesIO(by))).convert("RGB"); im.thumbnail((640, 640)); G[j] = sess.run(None, {"pixel_values": p(images=im, return_tensors="np")["pixel_values"].astype("float32")})[0][0, 0]
    if src[j] == "kashmir": t = ImageOps.fit(im, (96, 96)); big[j] = (t, im)
order = np.r_[base, np.random.default_rng(1000).permutation(R)[:1200]]; assert all(j in G for j in order)
X = nrm(np.array([G[j] for j in order])); print("int8 vs PyTorch cosine", np.percentile((X * F[order]).sum(1), [0, 5, 50]))
sc = 32767 / np.abs(X).max(); (X * sc).round().astype("<i2").tofile(f"{O}/features.bin")
N = ["healthy", "alternaria", "mosaic", "scab", "rust", "black_rot"]; json.dump({"dim": 384, "scale": float(1 / sc), "n_base": len(base), "classes": N, "check_random": np.random.default_rng(0).random(1200).round(6).tolist(), "y": [N.index(c) for c in cls[order]], "src": [["plantvillage", "pp2020", "kashmir"].index(s) for s in src[order]]}, open(f"{O}/refs.json", "w"))
K = order[len(base):]
for d in range(24):
    s = Image.new("RGB", (960, 480))
    for i, j in enumerate(K[d * 50:d * 50 + 50]): s.paste(big[j][0], (i % 10 * 96, i // 10 * 96))
    s.save(f"{O}/day{d:02d}.jpg", quality=72)
np.savez_compressed("out/features_int8.npz", X=X, order=order)
