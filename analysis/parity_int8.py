"""Browser model (int8 ONNX) vs the PyTorch model used in the tests: same features, same answers? 400 Kashmir + AppleLeaf9 photos."""
import io, json, numpy as np, onnxruntime as ort, pyarrow.parquet as pq
from PIL import Image, ImageOps
from transformers import AutoImageProcessor
from gate import *
import sys
p = AutoImageProcessor.from_pretrained("facebook/dinov2-small"); print(p)
z = np.load("out/features_al9.npz")["f2"]
rows = []; k = 0
for b in pq.ParquetFile("../../분석_4단계/data/al9_0.parquet").iter_batches(256):
    for r in b.to_pylist():
        if k % 12 == 0: rows.append((k, r["image"]["bytes"]))
        k += 1
    if k > 2400: break
S = System(F[local(0)], cls[local(0)], 0)
for f in ("dinov2_int8", "dinov2_fp32"):
    o = ort.InferenceSession(f"../web/model/{f}.onnx"); 
    if f == "dinov2_int8": print([ (i.name, i.shape) for i in o.get_inputs()], [(i.name, i.shape) for i in o.get_outputs()])
    G = []
    for i, by in rows:
        im = ImageOps.exif_transpose(Image.open(io.BytesIO(by))).convert("RGB"); im.thumbnail((640, 640))
        G.append(o.run(None, {o.get_inputs()[0].name: p(images=im, return_tensors="np")["pixel_values"].astype("float32")})[0][0, 0])
    G = nrm(np.array(G)); T = nrm(z[[i for i, _ in rows]]); a, b = S(G), S(T)
    print(f, len(G), "cos", np.round(np.percentile((G * T).sum(1), [0, 5, 50]), 4), "same name", (a[0] == b[0]).mean(), "same gate", (a[1] == b[1]).mean())
