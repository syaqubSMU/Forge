#!/usr/bin/env python3
"""Step 4: write the replacement About "Video overview" section (player + visible text version) from out/timeline.json.

  python3 make_section.py [--out out] [--credit ""]

Result: out/final/explainer-section.html. It is NOT applied to about.html by this script. Rules it follows: start paused (no autoplay,
WCAG 1.4.2), native controls, a captions track, a text version that is always visible (not in a collapsed box), a plain note that the
voice is synthetic, no inline script or style (CSP). --credit adds a credit line (needed for a CC BY voice such as Piper alba; Kokoro
v0.19 is Apache-2.0 and needs none).
"""
import argparse, html, json, pathlib
here = pathlib.Path(__file__).resolve().parent
ap = argparse.ArgumentParser(); ap.add_argument("--out", default="out"); ap.add_argument("--credit", default="")
a = ap.parse_args()
out = pathlib.Path(a.out); tl = json.loads((out / "timeline.json").read_text()); vis = json.loads((here / "visuals.json").read_text())
items = []
for sc in tl["scenes"]:
    said = " ".join(s["text"] for s in sc["sentences"])
    items.append("   <li><strong>%d to %d seconds.</strong> %s <span class=\"hint\">On screen: %s</span></li>" % (round(sc["start"]), round(sc["end"]), html.escape(said), html.escape(vis[str(sc["id"])])))
credit = (" " + html.escape(a.credit)) if a.credit else ""
dur = round(tl["total"])
sec = f'''<section id="explainer" aria-labelledby="explainer-h">
 <div class="sec-head"><p class="eyebrow">Video overview</p><h2 id="explainer-h">A short video: what SIGNAL does</h2>
 <p>About {dur} seconds, with sound and captions. It uses the recorded example. Press Play to start it; it does not start by itself.</p></div>
 <figure class="hero-video">
  <video id="hv" controls playsinline preload="metadata" poster="assets/forge-signal-explainer-poster.jpg" aria-describedby="vtext">
   <source src="assets/forge-signal-explainer.mp4" type="video/mp4">
   <track kind="captions" src="assets/forge-signal-explainer.vtt" srclang="en" label="English" default>
   Your browser cannot play this video. The text version below says the same thing.
  </video>
 </figure>
 <div class="card mt2" id="vtext">
  <h3>Text version of the video</h3>
  <p class="hint">Narrated with a synthetic voice.{credit} Nothing in the video is needed to use SIGNAL. This is what it says and shows, in order:</p>
  <ol class="rule-list mt1">
{chr(10).join(items)}
  </ol>
 </div>
 <div class="btn-row mt2"><a class="btn" href="https://forge-signal.onrender.com/">Open the live app</a><a class="btn ghost" href="results.html">See the recorded example</a></div>
 <p class="hint mt1">The live app may take up to a minute to wake up the first time.</p>
</section>
'''
(out / "final").mkdir(parents=True, exist_ok=True)
(out / "final" / "explainer-section.html").write_text(sec, encoding="utf-8")
print("wrote", out / "final" / "explainer-section.html", "(%d scenes)" % len(items))
