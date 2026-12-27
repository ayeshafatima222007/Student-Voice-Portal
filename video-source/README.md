# Source of the demo video

The film is a web page with its own clock. A script asks for every frame, one by one, and FFmpeg turns them into a video. The portal pages in it are real recordings of the real portal, filled with made-up data.

| Folder | What is in it |
|---|---|
| `src/narration.json` | The words of the narrator, and the pauses |
| `src/film.js` | The eleven scenes |
| `src/engine.js` | Text reveals, the moving camera and the cursor |
| `footage/` | The recordings of the portal, with the cursor path |
| `scripts/` | Recording, voice, music, checking and rendering |

## Render it again

The `footage/` folder (126 MB) is too large for this repository. Ask the team for the full source ZIP, or record the portal again (see below).

You need Node.js, Python 3.12, Google Chrome (or Chromium) and FFmpeg.

```bash
npm install
pip install playwright pillow numpy scipy soundfile kokoro-onnx
export CHROME=/path/to/chrome

npm run serve                        # keep this open, use a second terminal for the rest
mkdir -p out
python scripts/narration.py          # the voice and the timeline
python scripts/dump.py               # the sound cues and captions.srt
python scripts/music.py              # the music, the effects and the mix
python scripts/render.py out/film.mp4
```

`narration.py` needs `kokoro-v1.0.onnx` and `voices-v1.0.bin` from the [kokoro-onnx releases](https://github.com/thewh1teagle/kokoro-onnx/releases) in a folder named `kokoro`. To look at single frames, use `python scripts/stills.py look.jpg 12 45.5 90`.

## Record the portal again

Only needed when the portal's pages change. Use a throwaway MySQL server on port 3310: `seed_demo.py` deletes and recreates `complaint_db` there. **Never use a real database.** Start the backend against it (`DB_PORT=3310`) and the pages on port 5500, then run `seed_demo.py` (with `SCHEMA=` the path of `backend/schema.sql`), `prepare_demo.py`, and `record.py public story data admin1 admin2`.

## Credits

- Voice: Kokoro (Apache 2.0), a computer voice.
- Music and sound effects: original, made by `scripts/music.py`.
- Animation: GSAP. Font: Inter (SIL Open Font License).
- Campus drawings and logo: from this project.
