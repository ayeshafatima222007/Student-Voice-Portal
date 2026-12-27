"""Render the film frame by frame with several browsers at once, then add the sound.
render.py master.mp4            the whole film
render.py part.mp4 60 75        only these seconds"""
import subprocess, sys, os, json, time
from concurrent.futures import ProcessPoolExecutor
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); FPS, WORKERS = 30, 4
CHROME = os.environ.get("CHROME", "/opt/pw-browsers/chromium-1243/chrome-linux64/chrome")

def part(job):
    i, a, b = job; out = f"{ROOT}/out/part{i:03}.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-c:v", "mjpeg", "-r", str(FPS), "-i", "-", "-vf", "scale=in_range=full:in_color_matrix=bt601:out_range=tv:out_color_matrix=bt709,format=yuv420p",
        "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-threads", "1", "-r", str(FPS), "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", out], stdin=subprocess.PIPE)
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox"]); g = br.new_page(viewport={"width": 1920, "height": 1080})
        g.goto("http://127.0.0.1:5600/src/index.html"); g.evaluate("ready"); cdp = g.context.new_cdp_session(g)
        import base64
        for f in range(a, b):
            g.evaluate(f"seek({f / FPS})")
            ff.stdin.write(base64.b64decode(cdp.send("Page.captureScreenshot", {"format": "jpeg", "quality": 95, "optimizeForSpeed": True})["data"]))
    ff.stdin.close(); assert ff.wait() == 0
    return out

if __name__ == "__main__":
    dur = json.load(open(f"{ROOT}/src/timeline.json"))["duration"]; os.makedirs(f"{ROOT}/out", exist_ok=True)
    out = sys.argv[1]; a, b = (float(sys.argv[2]), float(sys.argv[3])) if len(sys.argv) > 3 else (0, dur)
    A, B = int(a * FPS), int(b * FPS); step = max(30, min(180, (B - A) // WORKERS + 1)); t = time.time()
    jobs = [(i, f, min(B, f + step)) for i, f in enumerate(range(A, B, step))]
    with ProcessPoolExecutor(WORKERS) as ex: parts = list(ex.map(part, jobs))
    open(f"{ROOT}/out/list.txt", "w").write("".join(f"file '{p}'\n" for p in parts))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{ROOT}/out/list.txt", "-ss", str(a), "-t", str((B - A) / FPS), "-i", f"{ROOT}/audio/mix.wav",
        "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True)
    print(B - A, "frames", round(time.time() - t), "s", os.path.getsize(out) // 1024, "KB")
