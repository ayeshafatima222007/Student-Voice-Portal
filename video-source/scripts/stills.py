"""Save single frames of the film to look at: stills.py out.jpg 1.5 20 33 ..."""
import sys, io, os
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright
CHROME = os.environ.get("CHROME", "/opt/pw-browsers/chromium-1243/chrome-linux64/chrome")
out, times = sys.argv[1], [float(x) for x in sys.argv[2:]]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox"]); g = b.new_page(viewport={"width": 1920, "height": 1080})
    g.on("console", lambda m: print("console:", m.text)); g.on("pageerror", lambda e: print("ERROR", e))
    g.goto("http://127.0.0.1:5600/src/index.html"); g.evaluate("ready")
    ims = []
    for t in times:
        g.evaluate(f"seek({t})"); im = Image.open(io.BytesIO(g.screenshot(type="jpeg", quality=92))); im.load()
        if len(times) > 1: im = im.resize((800, 450), Image.LANCZOS)
        ImageDraw.Draw(im).text((8, 6), f"{t:.1f}", fill="red"); ims.append(im)
cols = 1 if len(ims) == 1 else 3; w, h = ims[0].size
o = Image.new("RGB", (w * cols + 6 * (cols - 1), (h + 6) * -(-len(ims) // cols)), "red")
for i, im in enumerate(ims): o.paste(im, ((i % cols) * (w + 6), (i // cols) * (h + 6)))
o.save(out, quality=88)
