# Explainer video pipeline (preparation; about.html is NOT touched by any of this)

Everything runs on this machine from the RECORDED example pages: no engine, no model call, no paid or third-party service.
Inputs: `narration.txt` (the owner-approved narration), `scenes.json` (windows, captions, address), `visuals.json` (text version).

```
# 0. static server for the recorded pages (from the repository root)
python3 -m http.server 8766 -d public &
# 1. speech and timeline (python with sherpa-onnx 1.12.40 and the Kokoro v0.19 files; voice 3 = af_sarah, 5 = am_adam, 7 = bf_emma)
KOKORO_DIR=/path/to/kokoro-en-v0_19 python3 tts.py --voice 3 --out out
# 2. screen footage, 1920x1080 at 30 fps (about 3 minutes); --fps 10 gives a quick draft; --only 4 redoes one scene
node capture.js --out out
# 3. film, captions, poster, transcript (an mp4 under 14.5 MB; retries at a higher crf if needed)
python3 assemble.py --out out        # add --fps 10 for a draft capture
# 4. the About section with the player and the visible text version (not applied automatically)
python3 make_section.py --out out [--credit "Voice: ..."]
```
Outputs in `out/final/`: `forge-signal-explainer.mp4`, `.vtt`, `poster.jpg` (copy as `assets/forge-signal-explainer-poster.jpg`), `transcript.txt`, `explainer-section.html`.

When the owner approves: copy the mp4, vtt and poster into `public/signal/assets/`, replace the `<section id="explainer">` block in `about.html` with `explainer-section.html`, replace `heroVideo()` in `app.js` with `player/heroVideo.js` (no autoplay), delete the old `forge-signal-explainer.mp4` and its poster only if the owner agrees, and run the release checks (axe, keyboard, CSP scan, file size).

Decisions that change the output without code: the voice (`--voice`), speed (`--speed`), `show_contact_on_end_card` and the address in `scenes.json`, and any narration edit (re-run all steps; re-listen to acronyms and codes; `pronounce.json` holds respellings).
