---
name: yt-thumbnail-longform
description: >-
  Design high-CTR YouTube thumbnails (16:9, 1280×720 rendered at 2560×1440) for long-form videos,
  plus matching title options. Researches top-ranking videos for the search term and reference
  creators (e.g. Theo @theo, Riley Brown @rileybrownai), finds an expressive face frame in the
  creator's own footage, cuts it out, and renders 3 HTML variants side by side for the user to pick
  and A/B test. Use whenever the user asks for a YouTube thumbnail, cover, or "which thumbnail gets
  more clicks/CTR" for a horizontal/long-form video, wants to redo or rate one, or asks how to rank a
  video in search. Works alone or as the thumbnail step of a long-form edit pipeline. For vertical
  Shorts/Reels covers use a Shorts cover skill instead.
license: MIT
compatibility: Requires macOS (Apple Vision via swiftc for the face cutout, Google Chrome for headless rendering), Python 3 with Pillow, ffmpeg, yt-dlp, and curl.
---

# Long-form YouTube thumbnail

Learned on real uploads where several rounds of thumbnails were rejected before one shipped. The
rules below are a tested house style, not generic advice. Treat them as strong defaults; the
creator can override any of them.

Example of an approved result (a Qwen 4 Max video): flat tomato-red background; top-left, the Qwen
logo → a bold cream arrow → a film-clapper icon (product → task); below it the stacked question
"Can it / edit?" in heavy Manrope (first line cream, second line dark ink); on the right, a large
cutout of the creator's face with a curious, eyebrows-up "wait, what?" expression. That is the
`templates/logo_question.html` layout.

## Hard rules
1. **Never reveal the verdict** in the thumbnail or title (or first description line, pinned comment, chapter names). Examples that failed review: "0 usable", "still broken", crossed-out versions, "badly?", "hype", "not postable", "6 versions later…". Use the product + the task + an open question.
2. **Product prominent**: official logo (lobehub `@lobehub/icons-static-svg` on jsdelivr: `icons/<name>-color.svg`) + the exact name people search (e.g. "Qwen 4 Max"). Logos are fetched at render time, not bundled; respect each brand's logo guidelines.
3. **Colors**: warm flat backgrounds — tomato `#D9432A`, mustard `#E9B949`, cream `#F1E9DA`; ink `#2a2520`; cream text `#F6EEDF`. **No black/blue "AI" look**, no tape strips. The logo's own brand colors are fine.
4. Must look human-made: no glow-gradient slop, no stock sparkles, simple shadows only.
5. Deliver **3 variants in one preview image**, then let the creator pick. Offer A/B (YouTube "Test & compare", up to 3, judged by watch-time share).

## What drives CTR (from studying Theo + Riley Brown)
- **Face expression is #1.** Both always use a strong reaction (shocked, wide eyes, curious "wait, what?"). A calm smile is the weakest option. Prefer a curious/surprised frame from the creator's own footage over a nicer-but-smiling photo — expression beats sharpness at feed size.
- **Big product logo** (or two logos with an arrow: product → task icon).
- **0–3 bold words** in a heavy sans (Manrope 800, tight tracking), or the model name. No sentences.
- Face large, one side; text/logos on the other; high contrast; readable at 320 px wide.
- Stand out from the search results: if competitors are dark + all-caps "IS OUT!", go warm + one question.
- Title and thumbnail complement, never repeat: title says what happened ("I made X edit my video"), thumbnail asks the question ("Can it edit?").

## Setup (once)
- `scripts/cutout.py` compiles the Apple Vision helper on first run. To build it yourself: `swiftc -O scripts/seg.swift -o scripts/seg` (needs Xcode Command Line Tools).
- `scripts/render.py` uses Google Chrome at its default macOS path; set `CHROME=/path/to/chrome` to use another Chromium binary.
- Paths below are relative to this skill's directory.

## Process
1. **Research** (5 min): `python3 scripts/research.py --query "<main search term>" --query "<product> <angle>" --ref @theo --ref @rileybrownai --out research/`. Read every sheet + `suggest_*.txt` (YouTube autocomplete = what people actually search). Note competitor style to differ from, and the keyword for the title.
2. **Face**: use a photo only if the creator offers one; otherwise mine the footage: `python3 scripts/face_frames.py raw.mov <start:end ranges of talking-head> --out faces/`, read the sheets, pick the most curious/surprised frame, extract full-res ±0.4 s and choose the best.
   The macOS Photo Booth library is privacy-protected — ask the creator to drag the file into the project if needed.
3. **Cutout**: `python3 scripts/cutout.py face.jpg face_cut.png --box x0,y0,x1,y1` (add `--sticker` for a white-border cutout). Check on a colored bg; zero alpha on chair/background remnants.
4. **Build 3 variants** from `templates/`. Templates link `../assets/common.css`, so lay out a work dir like this and fill every `{{…}}` placeholder (the value after `:` is the default):
   ```bash
   mkdir -p thumb/variants && cp -R <skill>/assets thumb/assets
   cp <skill>/templates/logo_question.html thumb/variants/v1.html   # etc.
   ```
   - `logo_question.html` — logo → task icon + 2–3 word question (the winning pattern)
   - `receipt_mystery.html` — product + receipt "TOTAL $??" (when cost is part of the story)
   - `two_words.html` — giant logo + two words ("One job.")
   Vary the background color across variants. Keep ~60 px margins; nothing important in the bottom-right 200×80 (timestamp overlay).
5. **Render**: `python3 scripts/render.py v1.html v2.html v3.html --preview preview.png`, open the preview and look at it yourself first, also shrunk to 320 px and 168 px wide (feed/sidebar size). Check for: letters or stacked lines merging (keep letter-spacing ≥ -0.01em and line-height ≥ 1.0 on stacked bold words; "Can it / edit?" collided at -0.04em / 0.86 in review), overlapping text, words wrapping badly, low-contrast text on the shirt, cutout artifacts. Run `python3 scripts/verdict_check.py <metadata.md> v1.html v2.html v3.html` (catches verdict words and price reveals in thumbnail text). Fix, re-render, then show the creator.
6. **Titles**: suggest 6–8 title options together with the thumbnails, as a **numbered list** (1 = main pick, in bold with ⭐), each title on its own line. Character count, angle and thumbnail pairing come after the list. Rules are in `references/publish-rules.md` → "Always suggest multiple titles".
7. **Final**: copy the chosen one as `<Name>_thumbnail.jpg` (2560×1440, <2 MB) next to the upload files and update the metadata file.

Comparison thumbnails (an Inkling 2 Mini comparison taught this): real stills of both outputs, cropped to the same scale and equally "busy", with a neutral VS badge between them. No arrow or gaze pointing at one side, because that hints at the winner.

## Publish rules
Title, description, chapters, hashtags, tags, pinned comment, cards, captions, community tab, group-chat promo and publish time all follow **`references/publish-rules.md`** (single source; edit rules there). Run `scripts/verdict_check.py` before showing anything to the creator.
