"""Stage 4, step 1: DINOv2-small features for AppleLeaf9 (14,582 photos), same preprocessing as Stage 3.
Usage: python3 extract_stage4.py"""
import io, csv, numpy as np, torch, pyarrow.parquet as pq
from PIL import Image, ImageOps
from transformers import AutoImageProcessor, AutoModel
N = ["alternaria", "brown_spot", "frogeye", "grey_spot", "healthy", "mosaic", "powdery_mildew", "rust", "scab"]
dev = "mps" if torch.backends.mps.is_available() else "cpu"
p = AutoImageProcessor.from_pretrained("facebook/dinov2-small"); m = AutoModel.from_pretrained("facebook/dinov2-small").eval().to(dev)
F, meta, buf = [], [], []
def flush():
    if buf:
        with torch.no_grad(): F.append(m(pixel_values=p(images=buf, return_tensors="pt")["pixel_values"].to(dev)).last_hidden_state[:, 0].cpu().numpy())
        buf.clear()
for k in range(3):
    j = 0
    for b in pq.ParquetFile(f"data/al9_{k}.parquet").iter_batches(256):
        for r in b.to_pylist():
            im = ImageOps.exif_transpose(Image.open(io.BytesIO(r["image"]["bytes"]))).convert("RGB"); w, h = im.size; im.thumbnail((640, 640))
            buf.append(im); meta.append((f"{k}_{j}", N[r["label"]], w, h, r["image"].get("path") or "")); j += 1
            if len(buf) == 64: flush()
flush(); np.savez_compressed("out/features_al9.npz", f2=np.concatenate(F))
csv.writer(open("out/images_al9.csv", "w", newline="")).writerows([("id", "cls", "w", "h", "path")] + meta); print(len(meta))
