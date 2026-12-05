#!/usr/bin/env python3
"""Step 1: speech and timeline. Run with the python that has sherpa-onnx installed (1.12.40 works, 2.0.x does not for these models).

  KOKORO_DIR=/path/to/kokoro-en-v0_19 python3 tts.py [--voice 3] [--out out] [--narration narration.txt]

Kokoro v0.19 voice ids used in the samples: 3 = af_sarah, 5 = am_adam, 7 = bf_emma.
Writes out/sentences/NN.wav (one file per sentence), and out/timeline.json: for every scene its start and end in seconds,
its sentences with their start and end, and the caption text. Scene length = max(storyboard window, lead + speech + tail).
"""
import argparse, json, os, re, wave, pathlib
import numpy as np
import sherpa_onnx

here = pathlib.Path(__file__).resolve().parent
ap = argparse.ArgumentParser()
ap.add_argument("--voice", type=int, default=3)
ap.add_argument("--speed", type=float, default=1.0)
ap.add_argument("--out", default="out")
ap.add_argument("--narration", default=str(here / "narration.txt"))
a = ap.parse_args()
cfg = json.loads((here / "scenes.json").read_text())
pron = json.loads((here / "pronounce.json").read_text())["replace"]
out = pathlib.Path(a.out); (out / "sentences").mkdir(parents=True, exist_ok=True)

# narration.txt: blocks "[Scene N, a-b s]" followed by the text
scenes_txt = {}
cur = None
for line in pathlib.Path(a.narration).read_text().splitlines():
    m = re.match(r"\[Scene (\d+),", line)
    if m:
        cur = int(m.group(1)); scenes_txt[cur] = ""
    elif cur and line.strip():
        scenes_txt[cur] += (" " if scenes_txt[cur] else "") + line.strip()

def sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]

def spoken(s):
    for k, v in pron:
        s = re.sub(r"\b%s\b" % re.escape(k), v, s)
    return s

kd = os.environ["KOKORO_DIR"]
tts = sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(
    kokoro=sherpa_onnx.OfflineTtsKokoroModelConfig(model=f"{kd}/model.onnx", voices=f"{kd}/voices.bin", tokens=f"{kd}/tokens.txt", data_dir=f"{kd}/espeak-ng-data"),
    num_threads=4, provider="cpu")))

SR = None
timeline = {"voice": a.voice, "scenes": []}
t = 0.0
n = 0
for sc in cfg["scenes"]:
    sid = sc["id"]
    sents = sentences(scenes_txt.get(sid, ""))
    items, speech = [], 0.0
    for s in sents:
        n += 1
        g = tts.generate(spoken(s), sid=a.voice, speed=a.speed)
        x = np.clip(np.array(g.samples, dtype=np.float32), -1, 1)
        if len(x) == 0:
            raise SystemExit("no audio for: " + s)
        SR = g.sample_rate
        f = out / "sentences" / ("%02d.wav" % n)
        w = wave.open(str(f), "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype("<i2").tobytes()); w.close()
        d = len(x) / SR
        items.append({"text": s, "file": str(f), "dur": d})
        speech += d + cfg["sentence_gap_s"]
    speech = max(0.0, speech - cfg["sentence_gap_s"])
    target = sc["target"][1] - sc["target"][0]
    need = cfg["lead_s"] + speech + cfg["tail_s"] + (sc.get("end_card_s", 0.0))
    dur = max(target, need)
    cur_t = t + cfg["lead_s"]
    for it in items:
        it["start"] = round(cur_t, 3); it["end"] = round(cur_t + it["dur"], 3)
        cur_t += it["dur"] + cfg["sentence_gap_s"]
    timeline["scenes"].append({"id": sid, "page": sc["page"], "caption": sc["caption"], "start": round(t, 3), "end": round(t + dur, 3),
                               "dur": round(dur, 3), "end_card_s": sc.get("end_card_s", 0.0), "sentences": items})
    t += dur
timeline["total"] = round(t, 3); timeline["sample_rate"] = SR
(out / "timeline.json").write_text(json.dumps(timeline, indent=1))
print("scenes:", len(timeline["scenes"]), "| total %.1f s | speech sample rate %d" % (t, SR))
for s in timeline["scenes"]:
    print("  scene %d: %.1f to %.1f s (%.1f s, window %s)" % (s["id"], s["start"], s["end"], s["dur"], [c for c in cfg["scenes"] if c["id"] == s["id"]][0]["target"]))
