# shorts-cover

Give it a finished vertical **Short or Reel** and its raw takes, and it helps you make **one
cover** (1080×1920) that looks like a real photo with real things on it, not a template:

- **Smile-frame finder** — samples your takes, drops blurry frames, and writes a numbered
  contact sheet plus big face close-ups so you can judge eyes and smile
- **Hand-made paper kit** — your untouched photo, the official logo as a die-cut sticker
  tucked *behind* your head, a hand-cut paper headline strip with marker lettering, a note
  with an arrow, and a real crop of the official chart with pen rings
- **Alternative directions** — a clean dark "glass" look (opaque pill headline, real
  product-output frame in a rounded card, logo + name chip), and a rule to open with three
  genuinely different concepts before narrowing
- **Taste rules** — what was rejected in testing and what replaced it, curiosity-gap headline
  patterns, and a flaw checklist
- **Review sheet** — every round shown full size, in the centre 4:5 Instagram-grid crop, and
  at phone-feed size, with before/after comparisons

> This skill is written to be **driven by an AI agent** (Claude Code): it gives the agent the
> taste rules and the tools, and the agent does the judgment work (which frame, which
> headline, where each piece sits) with you. The scripts are plain Python you can also run
> by hand.

## How it works

```
takes ──▶ smile_sheet.py ──▶ pick a frame ──▶ segment (matte) ──▶ grid: read face + chart points
                                                                         │
                       review_<out>.png ◀── build_cover.py (CONFIG + LAYOUT) ◀┘
```

`handmade_kit.py` is the library (paper, lettering, pen marks, logo-behind-head, proof card,
and the `grid` / `faces` / `review` helpers). `cover_example.py` is a worked cover you copy
and edit: `CONFIG` says what is on it, `LAYOUT` says where.

## Prerequisites

- **Python 3 + `pillow` + `numpy`.** Easiest is [`uv`](https://docs.astral.sh/uv/):
  `uv run --with pillow --with numpy python …`.
- **`ffmpeg` + `ffprobe`** on your PATH for the smile sheet — `brew install ffmpeg`.
- **macOS** for two pieces: the **Marker Felt** system font used for lettering (elsewhere,
  set `SHORTS_COVER_MARKER_FONT` to any marker-style font you may use) and
  **`segment.swift`**, the person matte via Apple Vision. Build it once:
  `swiftc -O scripts/segment.swift -o segment`.
- **`resvg-py`** only for fetching an official SVG logo: `uv run --with resvg-py python scripts/logo.py …`.
- **`shorts-from-takes`** installed alongside, only if you use `cover_kit.py` (it reuses that
  skill's Anton and Montserrat fonts; or set `SHORTS_COVER_FONTS`).

## Quickstart

Work in your project's `edit/thumbnail` folder; `<skill>` is this skill's folder.

```bash
# 1. numbered smile frames from the sign-off of a take
uv run --with pillow --with numpy python <skill>/scripts/smile_sheet.py smiles take.MOV --start 40 --end 46 --step 0.12 --max 60

# 2. person matte for the frame you picked
swiftc -O <skill>/scripts/segment.swift -o segment && ./segment smiles/s_03.png smiles/m_03.png

# 3. read the face centre and the chart points off a numbered grid
uv run --with pillow --with numpy python <skill>/scripts/handmade_kit.py grid smiles/s_03.png grid.png

# 4. copy the example, edit CONFIG / LAYOUT, build
cp <skill>/scripts/cover_example.py build_cover.py
SHORTS_COVER_KIT=<skill>/scripts uv run --with pillow --with numpy python build_cover.py
```

Each build writes `thumbnail_vN.png` and `review_thumbnail_vN.png`. Bump `out` every round;
earlier versions are never overwritten.

## The style is defaults, not laws

The layout numbers in `cover_example.py` come from one accepted cover, and the hand-made
style itself was later called stale in favour of the cleaner glass look. Treat both as
starting points. The rules that held across every round: an untouched real photo, the
official logo, real proof (chart, screenshot or product output), a headline the video pays
off, and everything inside the 4:5 grid crop.

## License

- Skill code & docs: **MIT** (see the repo root `LICENSE`).
- No fonts, logos or photos are bundled. Marker Felt is a macOS system font; `cover_kit.py`
  borrows the SIL OFL fonts shipped with `shorts-from-takes`. Logos you fetch belong to their
  owners — follow each brand's usage guidelines.
