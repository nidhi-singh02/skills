---
name: shorts-cover
description: >-
  Use when asked for a cover or thumbnail for a vertical short-form video (YouTube Short,
  Instagram Reel, TikTok), to pick a smile frame, to rate or improve an existing cover, or
  when a cover draft has been called fake, templated or "AI generated". Typical asks: "create
  YT thumbnail for shorts", "make a cover", "show me smile frames", "how would you rate this
  thumbnail", "add a curiosity gap".
license: MIT
compatibility: Requires Python 3 with pillow and numpy, plus ffmpeg/ffprobe for smile frames. The hand-made kit uses the macOS Marker Felt font (or SHORTS_COVER_MARKER_FONT) and segment.swift needs macOS Vision (swiftc). logo.py needs resvg-py. cover_kit.py reuses fonts from shorts-from-takes.
---

# Shorts cover

One vertical cover (1080x1920) for a finished Short or Reel.

**Core principle:** a real photo with real things on it. Every element is either real
(your photo in your own room, the official logo, an official chart, screenshot or product
output) or visibly made by a person. Anything that looks generated (gradient backdrops,
drawn metaphors, fake UI, a re-lit or cut-out face) gets rejected as "AI generated".

`<edit>` means the project's `edit` folder. `<skill>` means this skill's folder.
Run every command below from `<edit>/thumbnail`, and run the Python ones as
`uv run --with pillow --with numpy python <script> ...` so pillow and numpy are present.
The main editing skill is `shorts-from-takes`; posting copy follows its
`references/social-metadata.md`.

## Style directions

There is no single house style. Taste moves: a style that won one month was called stale
the next. Two directions have each been accepted in testing:

| Direction | What is on it | How to build |
|---|---|---|
| **Hand-made paper** | Untouched room photo; official logo as a big die-cut sticker tucked behind the head; hand-cut paper headline strip with marker lettering; a paper note with an arrow; a real chart crop with pen marks | `handmade_kit.py` + `cover_example.py` (the Build steps below) |
| **Clean dark glass** | Untouched photo; one opaque, rounded, dark pill holding the headline (no tilt, no gradient scrim); a real product-output frame (what the product actually made) in a rounded card; the official logo with a name chip beside it; a calm smile with eyes on the lens | Compose with PIL: `cover_kit.py`'s `sticker()` at angle 0 with a dark fill is the pill, `framed()` is the rounded card. Same smile, matte, grid and review helpers as below |

The hand-made paper style was later rejected as stale in favour of the glass direction, so
do not default to either. **First round: three genuinely different concepts** (different
direction, headline angle or proof, not three colourways of one layout). After the creator
picks one, narrow: two or three options that differ in one thing.

## What has been rejected, and what replaces it

| Rejected in testing | Use instead |
|---|---|
| Tilted sticker boxes, gradient scrims (`cover_kit.py`'s `standard_cover`) | Hand-cut paper and marker lettering, or one flat opaque pill (glass) |
| Purple or blue gradient backdrop, spotlight glow | The untouched room photo from the take |
| The creator cut out with a white outline on a flat colour | The untouched photo. Cut-out only if the creator asks |
| A tape strip on a paper note | The note with no tape |
| Drawn metaphors (coin stacks for "tokens") | A real crop of the official chart, screenshot or product output, with pen marks if marked at all |
| A small logo badge | The official logo, big (about 400px behind the head, or a logo plus name chip) |
| A palette picked by taste | Colours sampled from the product's logo, plus one contrasting pen colour |
| Six styles in one round, or three near-identical options | Round one: three different concepts. Later rounds: two or three options that differ in one thing |

## Build (hand-made paper)

1. **Collect.** The takes of the approved video. The official logo as a transparent PNG
   (look in `<edit>/assets` first; otherwise fetch it with `uv run --with resvg-py python <skill>/scripts/logo.py <official.svg url> ../assets/logo.png`; a logo is never redrawn, and check the brand's usage guidelines).
   One proof image from an official source, usually already in `<edit>/assets` from the reel.
   The video's most original point, from the approved script.
2. **Smile sheet.** `<skill>/scripts/smile_sheet.py smiles <take.MOV> --start S --end E --step 0.12 --max 60`
   over the seconds where the creator smiles (the sign-off, the CTA). It writes full-size frames
   `smiles/s_NN.png` and `smiles/smiles_sheet.png`. The sheet's tiles are too small to judge
   eyes, so make close-ups: `<skill>/scripts/handmade_kit.py faces smiles/faces.png --box x0,y0,x1,y1 smiles/s_*.png`
   (the box is the head, in frame pixels, read from the grid in step 4). Pick an open smile
   with eyes on the lens, not mid-blink or mid-word, and give the creator the frame number so
   they can swap it.
3. **Matte.** `swiftc -O <skill>/scripts/segment.swift -o segment`, then
   `./segment smiles/s_NN.png smiles/m_NN.png` (macOS Vision). It is used only to tuck the
   logo behind the head.
4. **Read coordinates.** `<skill>/scripts/handmade_kit.py grid <image> <out.png> [--crop x0,y0,x1,y1] [--step 100]`
   draws a numbered grid; crop in and use a 100px step to read a point precisely. From the
   frame, read the face centre (the point between nose and mouth). From the proof image, read
   the crop box, the row that says what the image shows (its legend, or its title when the
   legend is no help), and what to mark:
   - line chart: the point that wins and the point it beats (small ring under each, arrow between);
   - bar chart or table: the centre of the two numbers to compare (one wide ring round both, no arrow).
5. **Compose.** Copy `<skill>/scripts/cover_example.py` to `build_cover.py`. Edit `CONFIG`
   (what is on the cover; the shipped values are placeholders) and, when the shot or the proof
   image differs from the example, `LAYOUT` (where each piece sits). Run it with
   `SHORTS_COVER_KIT=<skill>/scripts` set so it can import `handmade_kit`.
6. **Check.** Open `review_<out>.png` (full size, the centre 4:5 Instagram crop, phone-feed
   size) and go through the flaw checklist below. Fix and rebuild before showing anything.
   Heed any `WARNING: crop ... runs off the photo` line: it means a black band in the cover.
7. **Show.** Open the cover for the creator. Say what is on it, which frame was used, and the
   trade-offs.

Every later change is built to a new filename (change `out` in `CONFIG`) and shown as a
before/after: `<skill>/scripts/handmade_kit.py review <sheet.png> <old.png> <new.png>`. The
previous version is never overwritten.

## Layout that was accepted (hand-made paper)

All numbers are in 1080x1920 space and are the defaults in `cover_example.py`.

| Element | Where |
|---|---|
| Photo | Untouched, zoom about 1.24, face centre 42% down |
| Logo | 400px, centre (806, 432), tilted 9°, behind the head. Its top edge may poke above the 4:5 crop |
| Product name tag | Dark paper, left of the logo, y about 424 |
| Headline strip | Full width, y 1058 to 1232, tilted -1.2°, brand colour with white lettering |
| Note | Bottom left, 418 x 292 at (20, 1296), with an arrow into the proof card |
| Proof card | Bottom right, 592 wide at (464, 1250), tilted 3.5°, its own legend row kept |

Six pieces at most, counting logo, tag, strip, note and card; a ring, strike or arrow belongs
to the piece it marks. All lettering and the proof card sit between y 285 and y 1635, the
part the Instagram grid shows. The bottom 285px stays empty for the platform's own text and
buttons. The same safe zone applies to the glass direction.

When a hand or the mic sits where the strip goes, lift the person in the frame (lower
`face_y`) and move the strip down a little, until the kit warns that the crop runs off the
photo. A strip across a wrist is acceptable; across fingers, mic or face is not.

## Headline

The headline opens a question that the video answers.

| Pattern | Example | Paid off by |
|---|---|---|
| Strike the number everyone quotes, hand off to the proof | "COST PER TOKEN" struck, "LOOK HERE INSTEAD", arrow to the chart | The video's own argument |
| A result that sounds too good, reason withheld | "HIGHER SCORE. HALF THE TOKENS. HOW?" | The chart section |
| The claim as a question | "HALF THE TOKENS?" | The chart section |
| The product's own pitch, doubted | "YOUR NEW AI TEAMMATE?" | The launch-post beat |

- Three words or fewer per line, all caps, no trailing full stop.
- Strike a way of looking at it that the video argues against (a metric, a question). Never
  strike a statement the video asserts: struck text reads as "this is false".
- The video has to pay it off. "I TESTED" goes on a cover only when the video is a test.
- Every number on the cover comes from the official source, with its hedge ("~50%").
- The product name is readable at feed size through the tag or name chip. The chart legend does not count.
- Stating the result outright ("~50% FEWER TOKENS", the number ringed) is the safer fallback
  for a broad audience. Offer it as the alternative, not as the default.

## Flaw checklist for the review sheet

| Look for | Fix |
|---|---|
| A ring or circle cut off by the frame edge | Keep it 20px or more inside |
| Pen marks hiding a chart label or number | Line chart: small ring just under the point (`mark_dy`). Bars or tables: one wide ring round the numbers |
| A proof card that does not say what it shows | Keep the image's own legend or title row on the card |
| A card, pill or strip crossing fingers, the mic, eyes or mouth | Move or narrow it |
| Struck-through words that cannot be read at feed size | One thin stroke, low through the letters (`strike` `low`, `rise`) |
| A black band at an edge of the photo | The crop ran off the source frame: raise `face_y` or lower `zoom` |
| Headline unreadable in the 180px feed view | Fewer words, larger lettering |
| Lettering or the proof card outside the 4:5 crop | Move it inside y 285 to 1635 |
| More than six pieces | Drop the one that repeats another |

## When asked "how would you rate it?"

Answer with, in this order: one score out of 10; what works; three to five named flaws; the
fixes available without the creator; an offer to build them. Score the same way every round
across hook, honesty to the video, legibility at feed size, composition, and whether it looks
real. When what remains is a trade-off or needs the creator (their own handwriting, a
different expression), say that the layout is done and stop moving pieces. The tap-through
rate is the real score.

## Hand-offs

- Posting metadata: titles must not repeat the cover's words; the title gives the half of
  the story the cover leaves out.
- Whether YouTube accepts an uploaded image for a Short is unconfirmed. Design for the
  Instagram 4:5 crop. If the approved video is in the project, also give the timestamp of its
  title frame as the frame to pick when upload is not offered.

## Files

- `scripts/handmade_kit.py`: paper, marker lettering, pen marks, logo-behind-head, proof card; `grid`, `faces` and `review` helpers.
- `scripts/cover_example.py`: a worked hand-made cover as `CONFIG` (placeholder content) and `LAYOUT` blocks plus a short `build()`.
- `scripts/smile_sheet.py`, `scripts/logo.py`, `scripts/segment.swift`: smile frames, official logo, person matte (build with `swiftc -O segment.swift -o segment`).
- `scripts/cover_kit.py`: clean sticker primitives. Its tilted-sticker `standard_cover` was rejected twice and is kept for reference; `sticker()` and `framed()` are a starting point for the glass direction.
