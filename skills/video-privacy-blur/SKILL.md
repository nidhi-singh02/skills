---
name: video-privacy-blur
description: Use when a screen recording, tutorial or demo video is about to be published and may show emails, API keys, secret keys, tokens, OAuth URLs, usernames, hostnames or other private text that must be hidden without lowering video quality or covering a webcam bubble.
---

# Video privacy blur

## Overview
OCR finds the sensitive text, an **opaque** cover hides it, and an **independent scan of the output** decides if it is safe. A blur is not done until `scan.py` exits 0 or every remaining hit has been looked at and explained. Never report "clean" from a scan whose OCR may be silently failing.

Needs: `ffmpeg`, `tesseract`, and `python3` with `opencv-python-headless numpy pillow`. Scripts are in this folder's `scripts/`; run them as `python3 scripts/<name>.py`. Keep work files out of `/tmp/...` paths (use `/private/tmp/...` or your project folder).

## When to use
- Screen recordings with account pages, terminals, logs, config files, dashboards, URLs with tokens
- A webcam bubble must stay untouched
- NOT for faces/licence plates/handwriting (OCR can't see them) or secrets spoken in the audio

## Workflow
1. **Rules.** Copy `rules.example.json`. Put in `literals` the user's name, usernames, hostnames, IPs, client/repo names; ask the user what else counts as private. To add patterns or labels use `extra_patterns` / `extra_line_triggers` (never `patterns`/`line_triggers`, which replace the defaults). Add a label (e.g. `AWS_SECRET_ACCESS_KEY`) only when a secret follows it; use `literals` for names. Broad triggers (`ssh`, `user=`) cover a whole line plus 700 px and smear the demo.
2. **Webcam bubble?** `find_protect.py VIDEO --roi x0,y0,x1,y1 --every 0.1`, put its `protect` entry in rules, open the debug sheet and confirm the red boxes. If the recorder zooms, the bubble moves, so keyframes are required.
3. `detect.py VIDEO --rules rules.json --out work/boxes.json` (5 fps, then re-reads at 20 fps wherever something appears, vanishes or moves fast)
4. `build_mask.py work/boxes.json --rules rules.json --out work/mask.mkv`
5. `apply_blur.py VIDEO --mask work/mask.mkv --out out.mp4` (CRF 12, audio copied)
6. `scan.py out.mp4 --rules rules.json --active work/mask_active.json --boxes work/boxes.json --source VIDEO --save-hits work/hits`
   Exit 0 clean, 1 hits, 3 scan invalid (never clean).
7. **Review every hit crop in `work/hits`.** Real text (a key tail, an email) -> fix rules/detect and redo. Mangled OCR residue of the cover or of harmless text -> add a regex to `allow` and rescan. Never wave hits through unseen.
8. Look at the frames around every toast, drawer, zoom, scroll start and highlight yourself, and tell the user which stretches to skim: OCR cannot read text behind a selection highlight or partly cut off.

## Red flags - stop
| Thought | Reality |
|---|---|
| "0 hits, so it's clean" | Check how many frames returned zero OCR words. `scan.py` exits 3 if too many. |
| "A Gaussian/box blur is enough" | Text structure survives soft blurs. Use the opaque cover. |
| "I checked every 4th frame" | Leaks last 3-5 frames (slide-in toasts). Scan every frame near changes. |
| "Cut a rectangle around the bubble" | It uncovers text near it. Use the bubble's real rounded shape. |
| "ffmpeg maskedmerge with a gray mask" | Leaks ~8% of the original. `apply_blur.py` uses alphamerge. |
| "Match each OCR word with a regex" | Emails/labels split across words. Rules run on rebuilt lines (`common.py`). |
| "Blank a strip of the frame to be safe" | Text entering from an edge is already handled (`--edge-margin`); a permanent strip ruins the video. |
| "The label rule will catch it" | OCR garbles labels (`AWS`, `"SECRET,`, `KEY=`). The long-mixed-key rule covers the value itself. |
| "Hits left are probably junk" | Look at the crops. Two real key fragments hid among them in testing. |
| "Run another scan meanwhile" | Overlapping scans corrupt each other. The lock refuses. |

Never promise zero leaks. State what the scan covered and what it cannot see.

## Common mistakes
- Passing tesseract a path starting with `/tmp/` (silently empty OCR on macOS). The scripts pipe images on stdin; keep that.
- Covering too much: broad triggers, big `pad_x/pad_y`, or sampling only at 5 fps; check that harmless lines stay readable.
- Blurring the bubble because a box overlaps it: always define `protect`.
- Re-encoding at low quality: keep CRF 12-14, same resolution and fps.

Details, measured numbers and the rule format: `reference.md`.
