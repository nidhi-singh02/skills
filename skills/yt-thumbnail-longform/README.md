# yt-thumbnail-longform

Design **high-CTR YouTube thumbnails** (16:9, 1280×720 rendered at 2560×1440) for long-form
videos, plus matching title options. It researches what already ranks for your search term,
mines your own footage for an expressive face frame, cuts it out, and renders **3 variants side
by side** so you can pick one and A/B test it:

- **Competitive research** — top 10 search results + YouTube autocomplete for your keyword, and
  contact sheets of reference creators' latest thumbnails (e.g. Theo, Riley Brown) with view counts
- **Face mining** — contact sheets of your talking-head footage so you can pick the most curious /
  surprised frame (expression beats sharpness at feed size)
- **Person cutout** — Apple Vision segmentation, optional white "sticker" border
- **3 HTML templates** — logo → task icon + short question, cost "receipt" mystery, giant logo +
  two words — in a warm, flat, human-made palette (no dark "AI" glow look)
- **Headless render** at 2x + a side-by-side preview image
- **Verdict-leak check** — flags titles, thumbnails, descriptions, chapters and pinned comments
  that give away the outcome before the video does
- **Publish rules** — titles, description, chapters, tags, pinned comment, community post,
  group-chat promo and publish time in [`references/publish-rules.md`](references/publish-rules.md)

> This skill is written to be **driven by an AI agent** (Claude Code): the agent runs the
> scripts, reads the contact sheets, fills the templates and checks the renders, then shows you
> the 3 variants. The scripts are plain Python you can also run by hand.

## How it works

```
search term ──▶ research.py ──▶ face_frames.py ──▶ cutout.py ──▶ templates/*.html ──▶ render.py ──▶ preview.png
               (what ranks)     (pick a face)      (cut it out)   (3 variants)         (2560×1440)   + verdict_check.py
```

## Prerequisites

- **macOS** — the face cutout uses Apple's Vision framework. `cutout.py` compiles the helper on
  first run; to build it yourself: `swiftc -O scripts/seg.swift -o scripts/seg` (needs Xcode
  Command Line Tools: `xcode-select --install`).
- **Google Chrome** for headless rendering. Set `CHROME=/path/to/chrome` to use another
  Chromium-based binary.
- **Python 3 + Pillow** — `pip install pillow`, or run with `uv run --with pillow python …`.
- **`ffmpeg`** (face frames) and **`yt-dlp`** + **`curl`** (research) on your PATH —
  `brew install ffmpeg yt-dlp`.
- **Internet access** at render time for product logos (loaded from the
  [lobehub icons](https://github.com/lobehub/lobe-icons) CDN; nothing is bundled).

## Usage

Ask the agent in plain language:

```
"make a YouTube thumbnail for this video"
"design 3 thumbnail options for my Qwen 4 Max video and suggest titles"
"which of these thumbnails will get more clicks?"
"rate this thumbnail and redo it"
"how do I rank this video in search?"
```

Or run the steps by hand (from this skill's directory):

```bash
python3 scripts/research.py --query "qwen 4 max" --ref @theo --ref @rileybrownai --out research/
python3 scripts/face_frames.py raw.mov 120:180 600:660 --out faces/
python3 scripts/cutout.py face.jpg face_cut.png --box 300,0,1500,1080 --sticker
# copy assets/ next to your work folder, fill the {{…}} placeholders in templates/*.html, then:
python3 scripts/render.py thumb/variants/v1.html thumb/variants/v2.html thumb/variants/v3.html --preview preview.png
python3 scripts/verdict_check.py youtube_metadata.md thumb/variants/*.html
```

See [`SKILL.md`](SKILL.md) for the full process and the taste rules.

## Make it yours

The palette, fonts and rules are defaults learned on real uploads, not laws. Change the colors in
the templates, swap fonts in `assets/common.css`, and fill the `{{YOUR_CONSULTING_LINE}}` /
`{{YOUR_EMAIL}}` placeholders in `references/publish-rules.md` (or delete the plug).

## Fonts & license

- Bundled fonts — **[Manrope](https://fonts.google.com/specimen/Manrope)**,
  **[JetBrains Mono](https://fonts.google.com/specimen/JetBrains+Mono)**,
  **[Instrument Serif](https://fonts.google.com/specimen/Instrument+Serif)** and
  **[Caveat](https://fonts.google.com/specimen/Caveat)** — are under the **SIL Open Font
  License 1.1** (licenses in `assets/font-licenses/`).
- Product logos are trademarks of their owners and are fetched at render time, not bundled.
- Skill code & docs: **MIT** (see the repo root `LICENSE`).
