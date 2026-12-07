# video-privacy-blur

Give it a **screen recording** before you publish it and it hides the private text on screen:
emails, API keys, secret keys, tokens, OAuth URLs, usernames, hostnames, and any names you list.
It keeps the video quality and leaves your **webcam bubble** untouched.

- **OCR finds the text.** Frames are read at 5 fps, then re-read at 20 fps wherever something
  appears, vanishes or moves fast, so sliding toasts and drawers are caught frame by frame.
- **An opaque cover hides it.** The covered area becomes a flat colour field, not a soft blur,
  so no letter shapes survive. The webcam bubble is protected by its real rounded shape.
- **An independent scan of the output decides if it is safe.** `scan.py` OCRs the finished
  video again, every frame around each change, and fails on any leak. If OCR is silently
  failing, the scan reports INVALID instead of clean.

Quality: re-encoded at CRF 12, same resolution, frame rate and colour tags, audio copied.

> Written to be **driven by an AI agent** (Claude Code, Codex, Cursor…). The agent writes the
> rules, reviews every hit crop by eye, and tells you which stretches it could not check.

## How it works

```
VIDEO ──▶ detect.py ──▶ build_mask.py ──▶ apply_blur.py ──▶ scan.py ──▶ CLEAN / LEAKS / INVALID
          (OCR + rules)  (mask video,      (opaque cover,     (OCR the output,
                          bubble cut out)   CRF 12)            save hit crops)
```

## Prerequisites

- **ffmpeg** and **ffprobe** on PATH (`brew install ffmpeg`).
- **tesseract** on PATH (`brew install tesseract`).
- **Python 3** with `opencv-python-headless`, `numpy` and `pillow`:
  `pip install -r requirements.txt`, or run each script with
  `uv run --with opencv-python-headless --with numpy --with pillow python scripts/<name>.py`.

## Quickstart

**1. Ask your agent**, before you publish a recording:

```
"blur the API keys and emails in this screen recording before I post it"
"hide my username and hostname in demo.mp4, keep my webcam bubble clear"
```

**2. Or run it yourself.** Copy `rules.example.json` to `rules.json` and put your own name,
usernames, hostnames and client names in `literals`. Then:

```bash
python3 scripts/find_protect.py demo.mp4 --roi 900,0,1280,500 --every 0.1   # only if you have a webcam bubble
python3 scripts/detect.py demo.mp4 --rules rules.json --out work/boxes.json
python3 scripts/build_mask.py work/boxes.json --rules rules.json --out work/mask.mkv
python3 scripts/apply_blur.py demo.mp4 --mask work/mask.mkv --out demo_blurred.mp4
python3 scripts/scan.py demo_blurred.mp4 --rules rules.json --active work/mask_active.json \
  --boxes work/boxes.json --source demo.mp4 --save-hits work/hits
```

`scan.py` exits 0 when clean, 1 when it found sensitive text, 3 when the scan is invalid.
**Look at every crop in `work/hits`**: most are harmless OCR residue, but real key fragments
have hidden among them.

## Limits

- OCR cannot read very low-contrast text, text under a selection highlight, or text smaller
  than about 10 px. Skim those stretches yourself.
- Secrets spoken in the **audio** are not handled.
- Faces, licence plates and handwriting need manual boxes.
- No tool can promise zero leaks. The scan says what it covered and what it could not see.

## Files

- [`SKILL.md`](SKILL.md) — the workflow, red flags and common mistakes.
- [`reference.md`](reference.md) — rules file format, why each design choice exists, test evidence.
- [`rules.example.json`](rules.example.json) — starting rules file.
- [`scripts/detect.py`](scripts/detect.py) — find sensitive text (OCR + motion bridging + adaptive re-sampling).
- [`scripts/build_mask.py`](scripts/build_mask.py) — boxes to a mask video, protect regions cut out.
- [`scripts/apply_blur.py`](scripts/apply_blur.py) — opaque cover and near-lossless re-encode.
- [`scripts/scan.py`](scripts/scan.py) — independent leak scan of the output.
- [`scripts/find_protect.py`](scripts/find_protect.py) — measure a webcam bubble over time.
- [`scripts/common.py`](scripts/common.py) — default rules, OCR, frame streaming.

## License

MIT (see the repo root `LICENSE`).
