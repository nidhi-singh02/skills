# yt-longform-edit

Give it the **raw recordings** of a long-form YouTube video — talking head plus screen
recordings, multiple takes, long pauses — and it turns them into a finished, retention-focused
upload (1920×1080), with a plan you approve first and a strict QA pass before it calls anything
done:

- **Restructures for retention** — hook that opens a loop (never reveals the verdict), chapters,
  re-hook lines before reveals, plug after the first value chapter, single-take outro
- **Cuts retakes and dead air** — one take per line, edges snapped into real gaps, internal
  silences trimmed, every cut re-transcribed to check it still reads as a full sentence
- **Speeds up the voice** without pitch change (default 1.2×), alternating 1.0/1.1 zoom on
  talking-head jump cuts so they look like a second camera, fast-forward chips for silent gameplay
- **Warm editorial graphics** rendered with HyperFrames — chapter cards with a progress rail, spec
  and list cards, bar charts, receipts, spend/version HUD, hand-drawn circles, browser b-roll,
  full-screen "cutaway" diagrams that keep the face bubble visible, consulting/sponsor plug card
- **Voice polish** — DeepFilterNet denoise, optional EQ match to a reference creator (A/B previews),
  echo fix for clips played back on speakers, procedural SFX accents, −14 LUFS master
- **QA** — re-transcribes the output and flags repeated phrases, dangling sentences, silences,
  echo, black/frozen frames, A/V drift and overlay duration mismatches, plus contact sheets
  every 2 s to read by eye
- **Thumbnail + metadata hand-off** to the `yt-thumbnail-longform` skill (install it from this
  repo): chapters timed from the real cut, title/description/pinned comment with no spoilers

It was built on a real 81-min → 19.5-min edit and refined on a 96-min → 20.5-min edit with
~60 graphics. The taste rules it carries (palette, no music, hook that never reveals the result,
never cover what's on screen) are **defaults learned on those edits** — change them freely.

> Like the other skills here, this is written to be **driven by an AI agent** (Claude Code): the
> agent reads the transcripts, proposes the cut, builds the graphics plan and runs the scripts —
> with you approving the plan and reviewing each version.

## How it works

```
raw .mov/.mp4 ─▶ transcribe ─▶ plan + storyboard ─▶ edl_src.py ─▶ build_edl.py ─▶ edl.json
                 (Scribe or     (HTML, you approve)  (keep-ranges)  (gaps, zooms)
                  whisper.cpp)
gfx/plan.py ─▶ manifest.json ─▶ render_all.py (HyperFrames → VP9 alpha webm)
render_segs.py (cuts, speed, zoom, blur, overlays) ─▶ sfx.py ─▶ assemble.py ─▶ <Name>_v1.mp4
qa.py (transcript flags + sheets) ─▶ fix ─▶ thumbnail + metadata.py ─▶ youtube_metadata.md
```

Everything runs from `<videos_dir>/edit/`; sources are never modified, and each render is a
new `_vN.mp4`.

## Prerequisites

- **`ffmpeg` + `ffprobe`** with libvpx (VP9 alpha) — `brew install ffmpeg` or
  [ffmpeg.org/download](https://ffmpeg.org/download.html).
- **Python 3 + `numpy` + `pillow`** — `pip install -r requirements.txt`, or
  `uv run --with numpy --with pillow python …`.
- **Transcription** — either:
  - **ElevenLabs Scribe** via [`video-use`](https://github.com/browser-use/video-use) helpers
    (add `ELEVENLABS_API_KEY` to its `.env`; the free tier includes credits), or
  - **whisper.cpp** locally: `brew install whisper-cpp` (provides `whisper-cli`). The
    `large-v3-turbo` model downloads to `~/.cache/whisper-cpp/` on first run; point
    `WHISPER_MODEL` at another ggml file to override. The probe/islands/QA tools always use
    whisper.cpp, so install it even if you transcribe with Scribe.
- **HyperFrames** for graphics — Node.js 18+; the scripts call `npx --yes hyperframes render`.
  GSAP loads from a pinned CDN URL
  (`https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js`); to render offline, download it to
  `edit/gfx/assets/gsap.min.js` and it is picked up automatically.
- **DeepFilterNet** (optional, voice denoise) — `pip install deepfilternet torch torchaudio`.
- **yt-dlp** (optional) — only to fetch a reference creator's audio for `voice_match.py`.
- **Headless Chrome** (optional) — `chrome-headless-shell` for tall website screenshots used as
  b-roll.

## Usage

Install the skill (see the Quickstart in the repo root README), then hand the agent your raw files:

```
"edit these raw recordings into a final YouTube video"
"long form edit of ~/videos/my-test/*.mov — cut the retakes, speed my voice up, add graphics"
"make this more retentive and add b-roll; plug card should say {{YOUR_EMAIL}}"
"/watch my v2 and fix it: 6:29 the card covers the chart, 8:13 there's a repeated sentence"
```

What the agent will do, in order (details in [`SKILL.md`](SKILL.md)):

1. **Setup** — `ffprobe` sources, write `edit/config.json` (`sources`, `speed`, `fps`),
   transcribe, build speech islands (`islands.py`) for reliable word timing.
2. **Plan** — a local HTML plan + storyboard with palette options; nothing is cut until you approve.
3. **Cut** — keep-ranges in `edit/edl_src.py` → `build_edl.py` → `edl.json`.
4. **Graphics** — copy `assets/gfx/` to `edit/gfx/`, fill `gfx/project.json` from
   [`project.example.json`](assets/gfx/project.example.json) (product, chapters, plug text and
   **your** `contact_email`), write `gfx/plan.py`, preview ~20 overlays on real frames, then
   `render_all.py`. `tm.py` finds the skill scripts via `YTLF_SCRIPTS=<skill>/scripts` (or a copy
   at `edit/sc/`).
5. **Render** — `render_segs.py` → `sfx.py` → `assemble.py ../<Name>_v1.mp4`.
6. **QA** — `qa.py ../<Name>_v1.mp4`, act on every flag, read every sheet
   ([`references/qa.md`](references/qa.md)).
7. **Thumbnail + metadata** — via the `yt-thumbnail-longform` skill and `metadata.py`.

## The house style is defaults, not laws

- Speed 1.2×, palette "Forest & Brass" (tokens in [`assets/gfx/base.py`](assets/gfx/base.py)),
  serif + handwritten type, no tape strips, no music, low-gain SFX, −14 LUFS.
- Retention and no-spoiler rules: [`references/retention.md`](references/retention.md).
- Component list and timing patterns: [`references/graphics.md`](references/graphics.md).
- The plug card's text and contact come from `project.json` — the shipped value is the
  placeholder `{{YOUR_EMAIL}}`.

## Fonts & license

- Bundled fonts in `assets/gfx/assets/` — **[Instrument Serif](https://fonts.google.com/specimen/Instrument+Serif)**,
  **[Manrope](https://fonts.google.com/specimen/Manrope)**,
  **[JetBrains Mono](https://fonts.google.com/specimen/JetBrains+Mono)** and
  **[Caveat](https://fonts.google.com/specimen/Caveat)** — are under the **SIL Open Font License
  1.1** (licenses in `assets/font-licenses/`).
- GSAP is **not** bundled; it is loaded from the jsDelivr CDN under its own license.
- Skill code & docs: **MIT** (see the repo root `LICENSE`).
