"""Speak every line of narration.json with Kokoro (open source voice), and write the timeline.
Each line keeps its own file, so changing one line does not change the others."""
import json, os, sys, hashlib
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL = os.environ.get("KOKORO_DIR", f"{ROOT}/kokoro")
VOICE, SPEED, RATE = "af_heart", 0.94, 24000

film = json.load(open(f"{ROOT}/src/narration.json"))
kokoro = None
os.makedirs(f"{ROOT}/audio/lines", exist_ok=True)

def speak(text):
    global kokoro
    key = hashlib.md5(f"{VOICE}{SPEED}{text}".encode()).hexdigest()[:10]
    path = f"{ROOT}/audio/lines/{key}.wav"
    if not os.path.exists(path):
        kokoro = kokoro or Kokoro(f"{MODEL}/kokoro-v1.0.onnx", f"{MODEL}/voices-v1.0.bin")
        s, _ = kokoro.create(text, voice=VOICE, speed=SPEED, lang="en-us")
        loud = np.where(np.abs(s) > 0.008)[0]              # trim the silence at both ends
        s = s[max(0, loud[0] - 700): loud[-1] + 2400]
        s[-1200:] *= np.linspace(1, 0, 1200)
        sf.write(path, s, RATE)
    s, _ = sf.read(path)
    return key, len(s) / RATE

t, scenes, lines = 0.0, {}, {}
for scene in film["scenes"]:
    start = t
    t += scene["before"]
    for line in scene["lines"]:
        t += line.get("wait", 0)
        key, length = speak(line.get("say", line["text"]))
        lines[line["id"]] = {"start": round(t, 3), "end": round(t + length, 3), "text": line["text"], "file": key}
        t += length + line.get("gap", 0.45)
    t = max(t + scene["after"], start + scene.get("min", 0))
    scenes[scene["id"]] = {"start": round(start, 3), "end": round(t, 3), "title": scene["title"]}
out = {"duration": round(t, 3), "scenes": scenes, "lines": lines}
json.dump(out, open(f"{ROOT}/src/timeline.json", "w"), indent=1)
for k, s in scenes.items(): print(f"{k:10} {s['start']:7.2f} {s['end']:7.2f}  {s['end']-s['start']:.1f}")
print("total", t)
