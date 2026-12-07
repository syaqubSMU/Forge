# Swapping the new video into About (one change)

Prepared by the web content editor, 5 Dec 2026. Nothing here is merged; the video does not exist yet.

1. Replace the whole explainer section of `public/signal/about.html` with `about-video-section.html` (the comment at the top says how).
2. Add three files to `public/signal/assets/`: the MP4 (H.264/AAC), a poster JPG from scene 1, and the final `.vtt` (draft in `captions.vtt`). Change the three file names in the block if UI/UX names them differently.
3. Pick one variant of the bracketed choice after the owner answers: `[VOICE: A or B]` (own recording or synthetic voice). Delete the other, and delete the brackets themselves. The link and logo are decided (link and logo, no contact line, no email).
4. The "On this page" list already has the entry "Video overview" pointing to `#explainer`, so it needs no change.
5. No app.js change is needed. The block has `id="ov"` and no pause button with `id="vb"`, so the page script never starts the video; it starts paused and the native controls give play, pause, volume, seek and captions.
6. Re-time `.vtt` to the final audio and re-copy the transcript if any narration changes.

Tested with the old MP4 and poster as stand-ins and the draft `.vtt`: on all 7 pages, no `/api` calls, axe 0 at 320 and 1280 px, no console errors; the video is paused on load, has controls, and one captions track showing. The only forbidden-word hits are "percentage" in "never a percentage" and "accuracy" in "No accuracy has been measured" (denials).

Vision-video cut 5 Dec: about 30 seconds, 4 scenes, 74 spoken words; the text version has four lines. No email address or contact line appears anywhere in the block.
