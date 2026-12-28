"""Full-size samples for the single-photo tab: Kashmir photos outside the 1,200 used in the district run (CC BY 4.0), and one non-leaf image drawn here."""
import io, json, os, csv, numpy as np, pyarrow.parquet as pq
from PIL import Image, ImageOps, ImageDraw
from gate import *
O = "../web/samples"; os.makedirs(O, exist_ok=True); ids = np.array([r["id"] for r in csv.DictReader(open(f"{D3}/images_stage3.csv"))])
left = np.random.default_rng(1000).permutation(R)[1200:]; pick = [j for c in ("healthy", "alternaria", "mosaic") for j in left[cls[left] == c][:2]]; w = {ids[j]: j for j in pick}; k = 0; out = []
for b in pq.ParquetFile("../../분석_3단계/data/kashmir.parquet").iter_batches(256):
    for r in b.to_pylist():
        if str(k) in w:
            j = w[str(k)]; im = ImageOps.exif_transpose(Image.open(io.BytesIO(r["image"]["bytes"]))).convert("RGB"); im.thumbnail((640, 640)); f = f"{cls[j]}_{k}.jpg"; im.save(f"{O}/{f}", quality=92); out.append({"f": f, "y": str(cls[j]), "t": f"Kashmir photo, expert label: {cls[j]}"})
        k += 1
im = Image.new("RGB", (480, 480), "#8a5a34"); d = ImageDraw.Draw(im); [d.line((0, y, 480, y + 8), "#7a4d2b", 3) for y in range(0, 480, 26)]; d.ellipse((120, 110, 340, 330), "#f4f1ea"); d.ellipse((145, 135, 315, 305), "#3a2216"); d.arc((310, 160, 410, 270), 250, 110, "#f4f1ea", 22); im.save(f"{O}/cup.jpg", quality=90); out.append({"f": "cup.jpg", "y": "none", "t": "Drawing of a coffee cup, not a leaf"})
json.dump(out, open(f"{O}/list.json", "w"), indent=1); print(out)
