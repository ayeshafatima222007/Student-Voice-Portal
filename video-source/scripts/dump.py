"""Write what the film page knows: the sound cues, and the captions as an .srt file."""
import json, os
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.environ.get("CHROME", "/opt/pw-browsers/chromium-1243/chrome-linux64/chrome"), args=["--no-sandbox"]); g = b.new_page()
    g.goto("http://127.0.0.1:5600/src/index.html"); g.evaluate("ready"); sfx, cues, d = g.evaluate("[window.sfx, cues, duration]")
json.dump(sorted(sfx, key=lambda s: s["t"]), open(f"{ROOT}/src/sfx.json", "w"))
ts = lambda t: f"{int(t//3600):02}:{int(t%3600//60):02}:{int(t%60):02},{int(round(t%1*1000))%1000:03}"
open(f"{ROOT}/captions.srt", "w").write("\n".join(f"{i}\n{ts(c['start'])} --> {ts(c['end'])}\n{c['text']}\n" for i, c in enumerate(cues, 1)))
print(len(sfx), "sounds", len(cues), "captions", d)
