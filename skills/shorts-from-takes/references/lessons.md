# Lessons: things that cost a re-render

Each rule cost at least one re-render in a real edit. Apply these up front. Helper scripts live in `scripts/`.

## Cuts and audio
1. **Snap every cut into real silence** (`snap_cuts.py snap <src> <t>`, 10ms RMS). Word timestamps are ±50ms; a cut on a soft consonant makes short sentences sound clipped.
2. **Use ~8ms audio fades**, not 30ms. Long fades eat consonants at cut edges.
3. **Check for mic dropouts before picking takes** (`snap_cuts.py dropout <src>`). A word can be silent even though the lips move (hand over the mic). Transcribe too: if a CTA keyword is missing from every take, splice it from another take and back it with an on-screen card.
4. **A take that starts as the mic reconnects** has a clipped first word; don't start a segment there.
5. **Level per segment** (`snap_cuts.py levels`, then the segment `gain`). Global loudnorm can't fix imbalance between segments. Finish with 2-pass loudnorm (-14 LUFS, true peak -1).
6. **No SFX by default.** Stock whooshes tend to get rejected. If you do add one, trim it to under a second: a long "whoosh" sample can be continuous noise that makes the voice seem to drop several dB.
7. **Speed per segment:** talking heads can take ~1.2x (atempo keeps pitch); screen recordings and motion clips stay at native speed.

## Verification
8. **Re-transcribe at 1x** (`verify_1x.py`). Speech-to-text often misreads sped-up audio, so a "wrong" word at 1.2x may be fine, and a right-looking one can hide a clipped word.
9. **Frame check** (`frame_check.py final.mp4 timeline.json out/`): frames at every cut and the first/last 2s. Look for captions over the face, title/UI overlap, clipped logos, frozen frames.
10. **Watch the whole render** (frames + transcript, e.g. with a video-watching skill) before showing it to anyone.

## Visuals
11. **Virtual camera** (`camera.py`) for landscape screen recordings: keyframed pan/zoom over a blurred fill keeps UI readable in 9:16. Check each keyframe so headlines and UI labels aren't cropped.
12. **Transition at every cut**, especially between screen footage and a talking head (xfade 0.25-0.5s: smoothleft, zoomin, slideup, smoothup, slidedown).
13. **Avoid a frozen or silent face at the end.** End on a logo or end screen under the CTA.
14. **Captions** (`overlay_kit.py`): keep them off the face and in the lower third (pill at y≈1330), with colours from the video's palette. Clamp each cue's end to the next cue's start minus ~0.04s, or two cues draw at once.
15. **Titles over UI need a dark gradient scrim.** Pick title colours from the video's palette.
16. **CTA card:** slide the card in, slam the keyword in on the *spoken* word, then show the "+ follow" prompt.
17. **Fonts:** Poppins ExtraBold for overlay captions/titles, Anton for big text. Missing glyphs (arrows etc.) in a font: draw the shape by hand.
18. Frame extraction at the exact end timestamp fails; use end - 0.5s. Dump frames as PNG (mjpeg rejects non-full-range video).

## Workflow
19. **Get the script approved before rendering.** Restructure for retention: hook first, payoff, CTA last.
20. **Check the seams for repeated words** across joined segments.
21. **Offer visual options** (caption styles, covers) as a sheet and let the creator choose.
22. **After the video is approved:** cover with the `shorts-cover` skill, then posting copy with the `shorts-metadata` skill.

## Illustrating tips and concepts
23. **Real examples, not mock graphics.** Stylised word-cards and fake animations (made-up bar charts, fake waveform players) read as odd and not useful. What lands is real working examples: answer ONE shared question in each format being compared (a chat answer, a diagram, an interactive HTML page with a cursor using it, a 3Blue1Brown-style manim clip). Build pages with a `window.render(t)` hook and capture them deterministically with Playwright at 2x; show them in one consistent bordered window below the chin, with a virtual-camera zoom so text is readable on a phone.
24. **Show the actual source page** (e.g. the real post on X) rather than a recreated card. Headless browsers often get a 403 on x.com; a headed browser works logged out. Zoom onto the stat being spoken and ring it on the word.
25. **Keep on-screen text minimal** beyond subtitles: title, source page, small tip tabs, CTA keyword, end card.
