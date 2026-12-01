# shorts-metadata

Give it a finished **vertical Short** (and its transcripts) and it writes the copy to post it —
one paste-ready `social_metadata.md` with each platform's own titles, descriptions, captions,
hashtags and tags:

- **YouTube Shorts** — five ranked titles (≤50 chars) that don't repeat the cover, a 400–600
  character description whose first line carries the product and category, 5 hashtags, a
  20–25 phrase **Tags** block, and a pinned comment
- **Instagram Reels** — a different hook, comment / save / send CTAs, exactly 5 hashtags, a
  hashtag-free first comment, and upload settings (Topics, cover)
- **TikTok** — a ~320 character caption with the hook in the first 100, plus 6 lowercase hashtags
- **X** (when asked) — native-video post copy, links in the first reply
- **Notes + Sources** — every claim left out, every figure that disagrees with the official
  source, and the sources used

The value is in the **rules**, not the template:

- **Only what the video covers.** Every claim, number, link and CTA is said or shown in the
  video and matched to the official source (with its hedges). Anything else goes to Notes for
  you to decide.
- **Don't say the video again.** The viewer has just heard the voiceover, so the copy frames it
  instead. A bundled checker fails any five-word run shared with the script.
- **Your voice, from your own cut lines.** Line 1 and "your take" are lifted from raw takes that
  didn't make the final cut — your words, new to the viewer — instead of sentences written for
  you, which read as AI generated.
- **Optional offer plug.** If you sell something (consulting, a course, a newsletter), fill in the
  Offer section of the voice profile and every platform gets a one-line plug, offer tags and an
  offer hashtag. Leave it blank and there is no plug.

> Written to be **driven by an AI agent** (Claude Code, Codex, Cursor…). The agent does the
> judgment work — fact sheet, picking your cut lines, per-platform hooks — and the checker
> catches the mechanical mistakes.

## How it works

```
final Short + transcripts ──▶ fact sheet ──▶ per-platform copy ──▶ check_metadata.py ──▶ social_metadata.md
 (+ cover text, launch post)   (said? sourced?)  (your cut lines)     (lengths, repeats,      (+ Notes, Sources)
                                                                       hashtags, tags)
```

## Prerequisites

- **Python 3** (standard library only) for the checker.
- **Transcripts** of the final cut and of the raw takes — any speech-to-text works. In this
  repo, [`shorts-from-takes`](../shorts-from-takes/) and
  [`longform-to-shorts`](../longform-to-shorts/) already produce them.
- **Web search** (recommended) so the agent can confirm current platform limits and the
  official source for every number.

## Quickstart

**1. Fill in your voice profile** — [`references/voice-profile.md`](references/voice-profile.md)
is a template. Replace the `{{...}}` placeholders with your own phrases, banned words, title
formulas, CTA conventions and (optionally) your offer: `{{YOUR_OFFER_LINE}}`, `{{YOUR_EMAIL}}`,
`{{YOUR_BOOKING_LINK}}`, `offer_hashtag`, `offer_tags`. Unfilled, the skill asks for 2–3 of your
posts and skips the offer.

**2. Ask your agent**, right after a Short is rendered:

```
"create YT, IG and TikTok metadata for this short"
"write the description and tags for this short, add my consulting plug"
```

**3. The agent writes** `<edit>/social_metadata.md` and runs the checker:

```bash
python3 scripts/check_metadata.py <edit>/social_metadata.md \
  --script <edit>/vo_script.txt \
  --cover "<all text on the cover>" \
  --profile references/voice-profile.md
```

`--script` is the final voiceover as plain text, `--cover` every word on the cover. Offer
settings come from `--profile`, or pass `--offer-hashtag "#YourService"` and
`--offer-tags "tag one, tag two"` directly. Exit code 1 means at least one FAIL; WARN lines are
judgment calls.

**4. Read the Notes** — claims left out, figures to confirm, links to click-test — then paste.

## Files

- [`SKILL.md`](SKILL.md) — the contract: fact sheet, output format, offer plug, common mistakes.
- [`references/social-metadata.md`](references/social-metadata.md) — per-platform algorithm notes
  (YouTube Shorts, Instagram Reels, X, TikTok). Trends move; the agent web-searches current rules first.
- [`references/voice-profile.md`](references/voice-profile.md) — your voice profile (template).
- [`scripts/check_metadata.py`](scripts/check_metadata.py) — mechanical checks: lengths, title vs
  cover, title vs first line, voiceover repeats, hashtag counts, tags, offer plug.

## License

MIT (see the repo root `LICENSE`).
