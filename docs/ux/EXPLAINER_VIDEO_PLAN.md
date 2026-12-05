# Explainer video with sound: what we can produce here, and the capture plan (preparation only)

Status: preparation for the project manager and the owner. No video is made yet; about.html and the old video are untouched. The storyboard comes first (Web Content Editor, then the owner).

## 1. Voice: what really works in this sandbox (tested 5 Dec 2026)
Rules I held to: package registries and public release downloads only; no paid service, no key, no third-party service at run time. Everything below runs offline on this machine (4 CPU cores, no GPU).

| Option | How it was installed | Works? | Speed on 4 cores (6-second line) | Realistic quality (I cannot hear audio; this is from the model type, and the owner must listen) | Licence |
|---|---|---|---|---|---|
| espeak-ng | `apt install espeak-ng` (Ubuntu mirror) | Yes | instant | Robotic. Fine for a test, not for a public film | GPL-3.0 (software; the audio it makes is not restricted) |
| Piper voices through sherpa-onnx | `pip install sherpa-onnx==1.12.40` (newer 2.0.x builds cannot phonemise these models) plus the voice archives from the sherpa-onnx GitHub release assets | Yes | lessac 19x and alba 20x real time, ryan (high) 4x | Natural enough for a clear read, slightly flat and even in rhythm | lessac: Blizzard 2013 licence (its page is not reachable from here, so I could not read the terms: check before use); ryan: CC BY-NC-SA 4.0 (non-commercial, share-alike, attribution: avoid for a public page); alba (British): CC BY 4.0 (attribution only) |
| Kokoro v0.19 (82 million parameters) through sherpa-onnx | same package, archive from the same GitHub release | Yes, 11 voices; I made 3 (af_sarah, am_adam, bf_emma) | about 2 to 3x real time (a 90-second narration takes about 40 seconds) | The most natural of the free options I could run: smoother intonation than Piper; still constant in tone, no emotion, no breathing. Acronyms and codes (NIH, R01, PAR-25-079, Grants.gov) will need a respelling list and a listen | Apache-2.0 (the LICENSE file is in the archive); the model's training-data statement lives on a host I cannot reach |

What did NOT work: huggingface.co is blocked (so any model hosted only there, including the Piper voice library and the Kokoro v1.0 multilingual files from that host, is out); sherpa-onnx 2.0.3 produced no audio for these models until I used 1.12.40. Not tested: other engines named in the sherpa-onnx API (Matcha, Kitten, Pocket, Supertonic), Kokoro v1.0 from GitHub (larger), any paid or hosted voice (excluded by the rule).

Recommendation to try first: Kokoro, voices af_sarah, am_adam or bf_emma; second choice Piper alba (needs a credit line). Eight 6-second samples were sent to the owner, named `voice-<engine>-<voice>.mp3`. The finished page should say "Narrated with a synthetic voice" in the transcript (a plain disclosure), and a human voice could replace it later without changing the plan.

## 2. Capture plan (recorded example only)
- Source: the static pages (`python3 -m http.server -d public`), recorded view, so no engine, no model call, no spend, no `/api/` request. The label bar ("Recorded example. A real run made on...") is in frame on purpose.
- Format: 1920x1080, device scale 1, 30 frames per second. Deterministic frame-by-frame capture, not screen recording: a script sets the scroll position and the cursor for each frame from an easing curve and saves a PNG (measured: about 62 ms a frame, so a 90-second film of 2,700 frames takes about 3 minutes to capture). This gives perfectly smooth scrolling and an exact match to the narration timing.
- Cursor: a small arrow drawn by an overlay injected only during capture (never in the site), with a soft ring on each click; moves along curved paths with easing; hides when idle.
- Scenes (about 90 seconds; times are targets and follow the narration length):
  1. Problem, 8 s: Home hero, the real result card on the right.
  2. Describe the researcher, 12 s: the Find funding front door. The "Use the example researcher" button exists only on live pages (branch feat/ux-example-researcher, not merged yet), so this one scene is captured from the fake zero-cost engine in open mode (empty form, click the example button, fields fill, cursor goes to Find). No fake results are ever shown; the next scene cuts to the recorded results.
  3. Results, 20 s: the recorded Results page: coverage line, one card, its summary, "Needs verification", Your check.
  4. Evidence, 12 s: open Evidence (the quote) and "How this fit was calculated" (the rubric, not the model).
  5. Calendar, 10 s: the Calendar tab view of the recording (deadlines counted from the recording date).
  6. Review, 12 s: the draft marked DRAFT, tick the confirmation box, "Test mode, nothing is sent".
  7. Close, 6 s: "AI proposes. A person decides." with the logo.
- Content rules: only the recorded example (fictional researcher); no email address in frame (do not scroll to the footer); no percentages; no cost, model-spend or timing figures; no real person's name.
- Narration: written per scene by the Web Content Editor; each scene is synthesised on its own, its length measured, and the scene's capture length set to the narration length plus 0.6 s, so audio and picture cannot drift. No music (no licence questions).
- Captions: a `.vtt` file with one cue per sentence (times from the measured narration), and a burned-in version made with ffmpeg's subtitle filter (libass is available here): white text on a dark translucent bar, at least 36 px at 1080p, at most two lines. The page uses the `.vtt` track; the burned-in file is for places that cannot show tracks.
- Encode: H.264 (libx264, yuv420p, `-movflags +faststart`) with AAC 128 kb/s; UI footage compresses well: crf about 26 with a 1.2 Mb/s ceiling gives about 13 MB for 90 seconds including sound; target under 15 MB, check with ffprobe. Poster: a clean frame of the Results scene as `poster.jpg`.
- About page player: native `<video controls preload="metadata" poster>` with `<track kind="captions" srclang="en" default>`; NO autoplay (so no sound without a click, and no motion without a click); a visible text transcript below the player (always visible, not hidden in a collapsed box) with the synthetic-voice note; works from our own origin only (the policy then needs `media-src 'self'`); no inline script or style; reduced-motion safe because nothing starts by itself. The old placeholder video, its custom button and its "Describe this video" text are replaced.
- Tests I would run: the page at 320, 1280 and 1920 px with axe; keyboard (play, pause, captions, volume, transcript); file size, duration and codecs with ffprobe; caption timing against the audio; a frame check that no footer, email or number from the forbidden list appears (text search of the captions plus a visual look at a frame every 5 seconds); the CSP scan.

## 3. What I need from you
The approved storyboard (scene text), the owner's choice of voice after listening, the order of merges (the example-researcher branch must be merged or the capture is made from its branch), and the word to touch about.html (the Web Content Editor is editing it).
