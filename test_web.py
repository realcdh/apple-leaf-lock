"""Headless check: both scenarios run, the district locks again when mosaic appears, and browser features match Python.
Usage: serve web/ on port 8765, then python3 test_web.py [screenshot folder]"""
import json, os, sys, tempfile, numpy as np, onnxruntime as ort
from PIL import Image
from playwright.sync_api import sync_playwright
from transformers import AutoImageProcessor
OUT = sys.argv[1] if len(sys.argv) > 1 else tempfile.mkdtemp(); shot = lambda g, n: g.screenshot(path=os.path.join(OUT, n), full_page=True)
p = AutoImageProcessor.from_pretrained("facebook/dinov2-small"); s = ort.InferenceSession("web/model/dinov2_int8.onnx")
with sync_playwright() as pw:
    b = pw.chromium.launch(); g = b.new_page(viewport={"width": 1280, "height": 900}); err = []; g.on("pageerror", lambda e: err.append(str(e))); g.on("console", lambda m: m.type == "error" and err.append(m.text))
    g.goto("http://localhost:8765/"); ready = lambda: g.wait_for_function("document.getElementById('st').textContent=='Ready.'", timeout=60000); ready()
    g.check("[name=sc][value=late]"); g.wait_for_function("document.getElementById('play').textContent.includes('15')"); ready()
    for i in range(9): g.click("#next"); g.wait_for_function(f"document.getElementById('gt').textContent.startsWith('Day {i+1},')", timeout=90000)
    print(g.inner_text("#gt"), "|", g.inner_text("#lk"), "|", g.inner_text("#st")); assert g.inner_text("#lk") == "District locked"; shot(g, "late.png")
    g.click("nav button[data-s=one]"); g.evaluate("window.__raw=true"); fs = json.load(open("web/samples/list.json"))
    for i, x in enumerate(fs):
        g.evaluate("window.__last=null"); g.locator("#smp button").nth(i).click(); g.wait_for_function("window.__last", timeout=120000); f = np.array(g.evaluate("Array.from(window.__last.X)"))
        q = s.run(None, {"pixel_values": p(images=Image.open("web/samples/" + x["f"]).convert("RGB"), return_tensors="np")["pixel_values"].astype("float32")})[0][0, 0]; c = float(q @ f / np.linalg.norm(q)); print(x["y"], "->", g.inner_text("#ores .ans"), round(c, 4)); assert c > .98
    shot(g, "one.png"); g.evaluate("window.__last=null"); g.check("[name=md][value='']"); g.wait_for_function("window.__last", timeout=60000); print("untrained:", g.inner_text("#ores .ans"))
    g.click("nav button[data-s=res]"); shot(g, "results.png"); g.set_viewport_size({"width": 390, "height": 800}); assert g.evaluate("document.documentElement.scrollWidth") <= 390; assert not err, err; print("ok"); b.close()
