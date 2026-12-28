"""Headless check: the page runs, the district opens, and browser preprocessing + inference match Python."""
import json, sys, io, glob, numpy as np
from playwright.sync_api import sync_playwright
sys.path.insert(0, "analysis")
import onnxruntime as ort; from PIL import Image; from transformers import AutoImageProcessor
p = AutoImageProcessor.from_pretrained("facebook/dinov2-small"); s = ort.InferenceSession("web/model/dinov2_int8.onnx"); U = "http://localhost:8765/"
with sync_playwright() as pw:
    b = pw.chromium.launch(); g = b.new_page(viewport={"width": 1280, "height": 900}); err = []; g.on("pageerror", lambda e: err.append(str(e))); g.on("console", lambda m: m.type == "error" and err.append(m.text))
    g.goto(U); g.wait_for_function("document.getElementById('st').textContent=='Ready.'", timeout=60000); g.screenshot(path="/private/tmp/claude-501/s/424163641438/scratchpad/nv0.png")
    for i in range(int(sys.argv[1]) if len(sys.argv) > 1 else 6):
        g.click("#next"); g.wait_for_function(f"document.getElementById('gt').textContent.startsWith('Day {i+1},')", timeout=60000); print(g.inner_text("#gt"), "|", g.inner_text("#mt"), "|", g.inner_text("#st"))
    g.screenshot(path="/private/tmp/claude-501/s/424163641438/scratchpad/nv1.png", full_page=True); g.click("nav button[data-s=one]"); g.evaluate("window.__raw=true"); n = g.locator("#smp button").count()
    fs = [x["f"] for x in json.load(open("web/samples/list.json"))]
    for i in range(n):
        g.evaluate("window.__last=null"); g.locator("#smp button").nth(i).click(); g.wait_for_function("window.__last", timeout=90000); x = np.array(list(g.evaluate("Array.from(window.__last.X)")))
        im = Image.open("web/samples/" + fs[i]).convert("RGB"); f = s.run(None, {"pixel_values": p(images=im, return_tensors="np")["pixel_values"].astype("float32")})[0][0, 0]; f /= np.linalg.norm(f); print(fs[i], g.inner_text("#ores .ans"), "cos", round(float(f @ x), 4))
        if i == 0: g.screenshot(path="/private/tmp/claude-501/s/424163641438/scratchpad/nv2.png", full_page=True)
    g.click("nav button[data-s=res]"); g.screenshot(path="/private/tmp/claude-501/s/424163641438/scratchpad/nv3.png", full_page=True); g.set_viewport_size({"width": 390, "height": 800}); g.click("nav button[data-s=run]"); g.screenshot(path="/private/tmp/claude-501/s/424163641438/scratchpad/nv4.png", full_page=True); print("overflow", g.evaluate("document.documentElement.scrollWidth"), "errors", err); b.close()
