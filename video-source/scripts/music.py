"""Original music, sound effects and the final mix. Everything here is made with numpy, so there is nothing to license."""
import json, os
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SR = 48000
TL = json.load(open(f"{ROOT}/src/timeline.json")); SFX = json.load(open(f"{ROOT}/src/sfx.json")); rng = np.random.default_rng(7)
N = int((TL["duration"] + .5) * SR); S = {k: v["start"] for k, v in TL["scenes"].items()}; E = {k: v["end"] for k, v in TL["scenes"].items()}
filt = lambda x, f, kind="low", o=2: sosfilt(butter(o, f, kind, fs=SR, output="sos"), x, axis=0)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
bus = {k: np.zeros((N, 2), np.float32) for k in ("pad", "keys", "bass", "drum", "fx")}
def put(b, x, t, g=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N or i < 0: return
    if x.ndim == 1: x = np.stack([x * np.cos((pan + 1) * np.pi / 4), x * np.sin((pan + 1) * np.pi / 4)], 1) * 1.2
    x = x[: N - i]; bus[b][i:i + len(x)] += (x * g).astype(np.float32)
curve = lambda pts, t: float(np.interp(t, *zip(*pts)))

# ---- music: 92 beats a minute, D major
BEAT = 60 / 92; BAR = 4 * BEAT
chords = [([50, 57, 62, 66, 69, 73], 38), ([47, 54, 62, 66, 69, 74], 35), ([43, 55, 59, 62, 66, 71], 31), ([45, 57, 61, 64, 69, 71], 33)]   # Dmaj7, Bm7, Gmaj7, A(add9)
dark = [chords[1], chords[2]]
def pad_note(m, d):
    t = np.arange(int(d * SR)) / SR; out = np.zeros((len(t), 2))
    for ch in (0, 1):
        for det in (-.05, .04, .0):
            f = hz(m + det * (1 if ch else -1)); ph = rng.random() * 6.28
            out[:, ch] += sum(np.sin(2 * np.pi * f * k * t + ph * k) / k ** 1.9 for k in range(1, 6))
    env = np.clip(t / 1.1, 0, 1) ** 1.5 * np.clip((d - t) / 1.4, 0, 1) ** 1.5
    return out * env[:, None] / 3
_keys = {}
def key_note(m):
    if m not in _keys:
        t = np.arange(int(2.6 * SR)) / SR; f = hz(m)
        x = sum(a * np.sin(2 * np.pi * f * k * (1 + .0003 * k * k) * t) * np.exp(-t * (1.5 + k * 1.3)) for k, a in ((1, 1), (2, .38), (3, .16), (4, .07), (5, .03)))
        x += filt(rng.normal(size=len(t)), 1800) * np.exp(-t * 90) * .05
        _keys[m] = x * np.clip(t / .006, 0, 1) * np.clip((2.6 - t) / .3, 0, 1)
    return _keys[m]
def kick():
    t = np.arange(int(.4 * SR)) / SR; return np.sin(2 * np.pi * (46 * t + 34 * (1 - np.exp(-t * 28)) / 28 * 2)) * np.exp(-t * 10) * np.clip(t / .003, 0, 1)
def shaker():
    t = np.arange(int(.09 * SR)) / SR; return filt(rng.normal(size=len(t)), 6500, "high") * np.exp(-t * 55) * np.clip(t / .008, 0, 1)
def rim():
    t = np.arange(int(.12 * SR)) / SR; return (np.sin(2 * np.pi * 820 * t) * .5 + filt(rng.normal(size=len(t)), [900, 3800], "band")) * np.exp(-t * 60)
a, b = S["student"], S["team"]
arp = [(0, 0), (4, .35), (S["problem"], .3), (a, .5), (S["routing"], .75), (S["super"], .85), (S["rules"], .45), (S["tech"], .7), (S["brand"], .55), (b, .6), (TL["duration"] - 6, .5), (TL["duration"] - 3, 0)]
beat = [(0, 0), (a - .1, 0), (a + .1, .35), (S["routing"], .6), (S["super"], .95), (E["analytics"] - .1, .95), (E["analytics"], 0), (S["tech"] - .1, 0), (S["tech"], .6), (S["brand"] - .1, .6), (S["brand"], 0), (N / SR, 0)]
bas = [(0, 0), (S["problem"], .25), (a, .8), (S["super"], 1), (S["rules"], .5), (S["tech"], .8), (S["brand"], .6), (TL["duration"] - 5, .6), (TL["duration"] - 3, 0)]
last = TL["duration"] - 5.2; t, i = 0.0, 0
order = [0, 2, 4, 3, 5, 4, 2, 3]
while t < last:
    pr = S["problem"] - 1 < t < S["student"] - 2
    notes, root = (dark if pr else chords)[i % (2 if pr else 4)]
    for j, m in enumerate(notes): put("pad", pad_note(m, BAR + 1.3), t, .17 if j else .22)
    g = curve(bas, t)
    if g > .05:
        tt = np.arange(int(BAR * SR)) / SR; f = hz(root)
        put("bass", (np.sin(2 * np.pi * f * tt) + .25 * np.sin(4 * np.pi * f * tt)) * np.clip(tt / .03, 0, 1) * np.clip((BAR - tt) / .25, 0, 1) * (.6 + .4 * np.exp(-tt * 1.4)), t, .30 * g)
    for q in range(8):
        tq = t + q * BEAT / 2; g = curve(arp, tq)
        if tq < last and g > .04 and (g > .4 or q in (0, 3, 6)):
            put("keys", key_note(notes[order[(q + i) % 8 if i % 2 else q] % 6] + 12), tq, .19 * g * (1 if q % 4 == 0 else .72), [-.35, .3, -.1, .42, -.45, .15, .35, -.2][q])
        g = curve(beat, tq)
        if g > .02:
            if q in (0, 5): put("drum", kick(), tq, .42 * g)
            if q in (2, 6): put("drum", rim(), tq, .055 * g, .2)
            put("drum", shaker(), tq, .05 * g * (1 if q % 2 else .55), -.3)
    t += BAR; i += 1
# the last chord, left to ring
for j, m in enumerate([38, 50, 57, 62, 66, 69, 74]):
    put("pad", pad_note(m, 5.0), last, .22); put("keys", key_note(m + (12 if j else 0)), last + j * .07, .26, (j - 3) / 6)

# ---- sound effects
def whoosh():
    n = int(.75 * SR); t = np.arange(n) / n; x = rng.normal(size=(n, 2)); lo, hi = filt(x, 700), filt(x, [900, 4200], "band", 1)
    return (lo * (1 - t)[:, None] + hi * t[:, None] * .7) * (np.sin(np.pi * t ** .8) ** 2.4)[:, None]
def click():
    t = np.arange(int(.05 * SR)) / SR; return np.sin(2 * np.pi * 1900 * t) * np.exp(-t * 210) + filt(rng.normal(size=len(t)), 3000, "high") * np.exp(-t * 330) * .5
def keytap():
    t = np.arange(int(.035 * SR)) / SR; return filt(rng.normal(size=len(t)), [1300, 5200], "band", 1) * np.exp(-t * 260)
def tick():
    t = np.arange(int(.35 * SR)) / SR; return (np.sin(2 * np.pi * hz(86) * t) + .4 * np.sin(2 * np.pi * hz(93) * t)) * np.exp(-t * 20) * np.clip(t / .002, 0, 1)
def notify():
    t = np.arange(int(.9 * SR)) / SR; f = lambda m, d: np.where(t > d, np.sin(2 * np.pi * hz(m) * (t - d)) * np.exp(-(t - d) * 7), 0) * np.clip((t - d) / .004, 0, 1); return f(81, 0) + f(86, .12)
def impact():
    t = np.arange(int(2.2 * SR)) / SR; return np.sin(2 * np.pi * (41 * t + 3 * (1 - np.exp(-t * 9)))) * np.exp(-t * 2.6) * np.clip(t / .01, 0, 1) + filt(rng.normal(size=len(t)), 260) * np.exp(-t * 7) * .8
made = {"whoosh": (whoosh, .15), "click": (click, .16), "key": (keytap, .10), "tick": (tick, .055), "notify": (notify, .13), "impact": (impact, .30)}
for s in SFX: f, g = made[s["name"]]; put("fx", f(), s["t"], g * s["gain"], 0)

# ---- the room, the voice and the mix
def room(sec, bright):
    n = int(sec * SR); t = np.arange(n) / SR; ir = filt(rng.normal(size=(n, 2)), bright) * np.exp(-t * 6.2 / sec)[:, None]; return ir / np.sqrt((ir ** 2).sum(0))
hall = room(2.8, 5200)
wet = lambda x, k: x + k * np.stack([fftconvolve(x[:, c], hall[:, c])[:N] for c in (0, 1)], 1)
music = wet(filt(bus["pad"], 2600), .35) * .62 + wet(bus["keys"], .55) + bus["bass"] + wet(bus["drum"], .10)
music = filt(music, 28, "high"); fx = wet(bus["fx"], .22)
voice = np.zeros(N)
for l in TL["lines"].values():
    x, sr = sf.read(f"{ROOT}/audio/lines/{l['file']}.wav"); x = resample_poly(x, 2, 1); x *= .115 / np.sqrt((x[np.abs(x) > .01] ** 2).mean()); i = int(l["start"] * SR); voice[i:i + len(x)] += x
voice = filt(voice, 75, "high"); voice += .22 * filt(voice, [2500, 7000], "band", 1)
env = np.sqrt(np.maximum(filt(voice ** 2, 9, o=1), 0)); voice *= 1 / np.maximum(1, (env / .13)) ** .45            # a gentle compressor
near = room(.35, 6000); v2 = np.stack([voice + .05 * fftconvolve(voice, near[:, c])[:N] for c in (0, 1)], 1)
talk = np.clip(filt((np.convolve(np.abs(voice), np.ones(2400) / 2400, "same") > .006).astype(float), 2.2, o=1), 0, 1)
fade = np.interp(np.arange(N) / SR, [0, .8, TL["duration"] - 2.2, TL["duration"] - .1], [0, 1, 1, 0])[:, None]
music *= .34 / (np.sqrt((music[int(S["super"] * SR):int(E["analytics"] * SR)] ** 2).mean()) * 5.2)
mix = v2 + (music * (1 - .52 * talk)[:, None] + fx * .9) * fade
mix = np.tanh(mix * 1.15) / 1.15
sf.write(f"{ROOT}/audio/mix.wav", mix[: int(TL["duration"] * SR)], SR, subtype="PCM_24")
db = lambda x: round(20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9), 1)
sp = talk > .9; print("voice", db(v2[sp]), "music under voice", db((music * (1 - .52 * talk)[:, None])[sp]), "music alone", db(music[talk < .1]), "fx peak", round(float(np.abs(fx).max()), 2), "peak", round(float(np.abs(mix).max()), 2))
for k in S: i, j = int(S[k] * SR), int(E[k] * SR); print(k, "music", db(music[i:j]), "mix", db(mix[i:j]))
