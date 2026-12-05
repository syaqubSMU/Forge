#!/usr/bin/env python3
"""Step 3: assemble the film from out/timeline.json, out/sentences/*.wav and out/frames/sNN/*.png.

  python3 assemble.py [--out out] [--crf 26]

Makes, in out/final/: forge-signal-explainer.mp4 (H.264 + AAC, faststart, cross-fades between scenes), forge-signal-explainer.vtt
(one cue per sentence, times from the measured speech), poster.jpg and transcript.txt. Re-encodes at a higher crf until the mp4
is under 14.5 MB. Needs ffmpeg and ffprobe (libx264, aac, libass is not needed: captions are a separate track).
"""
import argparse, json, pathlib, subprocess, textwrap, wave, os
import numpy as np

here = pathlib.Path(__file__).resolve().parent
ap = argparse.ArgumentParser(); ap.add_argument("--out", default="out"); ap.add_argument("--crf", type=int, default=26); ap.add_argument("--fps", type=int, default=0)
a = ap.parse_args()
out = pathlib.Path(a.out); fin = out / "final"; fin.mkdir(parents=True, exist_ok=True)
cfg = json.loads((here / "scenes.json").read_text()); tl = json.loads((out / "timeline.json").read_text())
FPS, XF = (a.fps or cfg["fps"]), cfg["crossfade_s"]
sh = lambda cmd: subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

# 1. one clip per scene (visually lossless intermediate)
clips = []
for sc in tl["scenes"]:
    d = out / "frames" / ("s%02d" % sc["id"]); clip = out / ("clip%02d.mp4" % sc["id"])
    sh(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(d / "%05d.png"), "-c:v", "libx264", "-preset", "fast",
        "-crf", "16", "-pix_fmt", "yuv420p", str(clip)])
    clips.append(clip)

# 2. cross-fade chain; transition k starts at the absolute start of scene k
inputs = []; [inputs.extend(["-i", str(c)]) for c in clips]
if len(clips) == 1:
    fg = "[0:v]null[vout]"
else:
    parts, prev = [], "[0:v]"
    for k in range(1, len(clips)):
        lab = "[v%d]" % k if k < len(clips) - 1 else "[vout]"
        parts.append("%s[%d:v]xfade=transition=fade:duration=%s:offset=%s%s" % (prev, k, XF, tl["scenes"][k]["start"], lab)); prev = lab
    fg = ";".join(parts)

# 3. narration track: sentences at their start times
SR = tl["sample_rate"]; total = tl["total"]
buf = np.zeros(int((total + 0.5) * SR), dtype=np.float32)
for sc in tl["scenes"]:
    for s in sc["sentences"]:
        w = wave.open(s["file"], "rb"); x = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float32) / 32768; w.close()
        i = int(s["start"] * SR); buf[i:i + len(x)] += x[: len(buf) - i]
peak = float(np.max(np.abs(buf)) or 1); buf = buf / peak * 0.8
nar = out / "narration.wav"
w = wave.open(str(nar), "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((buf * 32767).astype("<i2").tobytes()); w.close()

# 4. final encode, retried at a higher crf until under the size ceiling
mp4 = fin / "forge-signal-explainer.mp4"; crf = a.crf
while True:
    sh(["ffmpeg", "-y", "-loglevel", "error"] + inputs + ["-i", str(nar), "-filter_complex", fg, "-map", "[vout]", "-map", "%d:a" % len(clips),
        "-c:v", "libx264", "-preset", "slow", "-crf", str(crf), "-maxrate", "1300k", "-bufsize", "2600k", "-pix_fmt", "yuv420p", "-r", str(FPS),
        "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "128k", "-ar", "44100", "-movflags", "+faststart", "-t", str(total), str(mp4)])
    size = mp4.stat().st_size
    if size <= 14.5e6 or crf >= 34: break
    crf += 2

# 5. captions (.vtt), transcript, poster
def ts(t):
    m, s = divmod(t, 60); return "%02d:%06.3f" % (int(m), s)
lines = ["WEBVTT", ""]; n = 0; transcript = []
for sc in tl["scenes"]:
    transcript.append("Scene %d (%d to %d s). %s" % (sc["id"], round(sc["start"]), round(sc["end"]), " ".join(s["text"] for s in sc["sentences"])))
    for k, s in enumerate(sc["sentences"]):
        n += 1; end = min(s["end"] + 0.15, sc["sentences"][k + 1]["start"] - 0.02) if k + 1 < len(sc["sentences"]) else s["end"] + 0.25
        text = "\n".join(textwrap.wrap(s["text"], 42 if len(s["text"]) <= 42 else (len(s["text"]) // 2 + 8)))   # one line, or two balanced lines
        lines += [str(n), "%s --> %s" % (ts(s["start"]), ts(end)), text, ""]
(fin / "forge-signal-explainer.vtt").write_text("\n".join(lines), encoding="utf-8")
(fin / "transcript.txt").write_text("\n\n".join(transcript) + "\n", encoding="utf-8")
sc4 = [s for s in tl["scenes"] if s["id"] == 4][0]
sh(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(sc4["start"] + sc4["dur"] * 0.62), "-i", str(mp4), "-frames:v", "1", "-vf", "scale=1280:-1", "-q:v", "4", str(fin / "poster.jpg")])

info = json.loads(sh(["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(mp4)]).stdout)
print("final: %s | %.1f s | %.1f MB | crf %d | streams: %s" % (mp4, float(info["format"]["duration"]), mp4.stat().st_size / 1e6, crf,
      ", ".join("%s %s" % (s["codec_type"], s["codec_name"]) for s in info["streams"])))
print("captions: %d cues | poster: %d KB" % (n, (fin / "poster.jpg").stat().st_size // 1024))
