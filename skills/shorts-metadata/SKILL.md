---
name: shorts-metadata
description: >-
  Use when asked for posting metadata for a short-form vertical video (YouTube Short,
  Instagram Reel, TikTok, X native video): titles, descriptions, captions, hashtags, YouTube
  tags, pinned comments, an optional offer or consulting plug, or a social_metadata.md file.
  Typical asks: "create YT, IG, TikTok metadata", "write the description and tags for this
  short", "add my consulting plug", usually right after a Short or Reel is rendered.
license: MIT
compatibility: Requires Python 3 (standard library only) for the bundled checker; web search access is recommended to confirm current platform limits.
---

# Shorts metadata

Write paste-ready posting copy for one short-form video, one file, every platform asked for.

**Core principle:** each platform gets its own copy, and the copy covers only what the video
covers: every claim, number and CTA in it is said or shown in the video, every link goes to a
page the video shows or to the product it names, and every number also matches the official
source. YouTube tags follow the same fact rule. Nothing the video does not cover goes in, however
true or useful (no extra specs, prices, speeds, caveats, roadmap, access options or comparisons).
Material the video leaves out goes, at most, in Notes for the creator to decide.

**What every description and caption is** (all platforms):

| | Rule |
|---|---|
| Facts | Only what the video says or shows, matched to the official source. |
| Words | Not the voiceover again: the viewer has just heard it. The checker fails any five-word run shared with the script. |
| Content | What the viewer has not heard yet: the angle, the hope, the reaction the creator voiced in a take that was cut. Not a recap. |
| Voice | The creator's own sentences. Line 1 and the creator's take are lifted from the raw takes, from lines that did not make the final cut, edited as little as possible. Sentences written for the creator read as AI generated, however many of their phrases are pasted on (`references/voice-profile.md`, "Where your sentences come from"). |
| First line | The line that shows before "...more". It carries the product name and what it is, then the angle, and makes sense on its own. |
| Length | Short. YouTube description 400 to 600 characters; Instagram caption under 700. |

This file is the contract. Where `references/` says something different, this file wins.
`<edit>` below means the project's `edit` folder (or the project folder if there is none).

Not for long-form uploads (chapters, 16:9 thumbnails).

## Before writing: collect these

| Need | Where it comes from |
|---|---|
| Final video file and duration | the render the creator approved |
| What is said on camera | the transcript or the approved script. Save the final cut's voiceover as plain text in `<edit>/vo_script.txt`; the checker reads it |
| The creator's own unused lines | every raw take's transcript (`<edit>/transcripts/`). List the sentences that are not in the final voiceover: line 1 and the creator's take are built from these |
| The video's own CTA | what is spoken or on screen (follow, a question, a comment keyword). Use a comment-keyword CTA only when the video has one |
| Every word on the cover | the approved vertical cover: headline, chips, proof text. The titles must not repeat them |
| Official source for every number | launch post, blog, docs, changelog |
| Voice, offer line, contact | `references/voice-profile.md` (a template until the creator fills it in) |
| Per-platform rules | `references/social-metadata.md` |

**Voice profile not filled in?** If `references/voice-profile.md` still contains `{{...}}`
placeholders, ask the creator for two or three of their own posts or raw takes and infer the voice
from those. Leave the offer plug out entirely (do not invent an offer, email or link) and say so
in Notes.

## Steps

1. Read `references/voice-profile.md` and `references/social-metadata.md`.
2. Build the fact sheet (next section). Do this before drafting any copy.
3. Web-search current limits once per platform. Vendor blogs disagree with each other, so
   stay inside the smallest hard limit quoted and cite what was used. Display cut-offs
   ("about 40 characters shown in the feed") decide what goes first, not what is allowed.
4. Write `<edit>/social_metadata.md` to the output contract below.
5. Run the checker that sits next to this file, and fix every FAIL:
   ```
   python3 <this skill's folder>/scripts/check_metadata.py <edit>/social_metadata.md \
     --script <edit>/vo_script.txt --cover "<all text on the cover>" \
     --profile <this skill's folder>/references/voice-profile.md
   ```
   `--profile` reads the offer settings (hashtag, YouTube tags) from the voice profile; when
   they are unset, the offer checks are skipped. `--offer-hashtag` and `--offer-tags` override it.
6. Report the file path, the recommended title next to the description's first line (both
   with character counts), the description and caption lengths, and the list of things
   to confirm. When working locally on macOS, also run `open` on the file.

## Fact sheet: sort every claim

Sort every claim the copy could use. Start from the transcript and the on-screen text, not from the official page.

| Bucket | Rule |
|---|---|
| Said or shown in the video, and in the official source | Usable. Keep the source's own hedges ("up to ~50%", "internal evaluation"). |
| In the official source, not in the video | Out of the copy, even when it is true and interesting. List it in Notes under "not covered in the video" so the creator can add it on purpose. |
| Said on camera, absent from the official source | Out of the written copy, even when the creator says it is true. Put a paste-ready line in Notes so adding it takes one paste. |
| On camera says X, official says Y | Written copy uses the official figure. The video itself is now wrong, so say so on the line under the header, and give a paste-ready correction for the pinned comment. Re-cutting is the creator's call. |
| On camera says it wider or narrower than the official source ("every export is 4K" against "4K exports on paid plans"; an integration the docs do not name) | Written copy uses wording that is true under both ("exports up to 4K"). The official wording and a paste-ready correction go in Notes. |
| Shown only inside third-party footage the video plays (amounts in the product's own demo) | Usable in a comment question or hook as what the demo shows. Not in titles. |

If the official page will not load (JavaScript-rendered pages return an empty shell), use a
screenshot or capture saved earlier in the project and name it, with its date, in Sources.
Leave out any figure that can be checked only against a page that did not load.

Never write a guess as the creator's own habit or opinion ("the clearest example I've seen").
A first-person line is one the creator said in a raw take. Notes lists each line used and the take
it came from. If no cut line fits, write one plain sentence without "I" and say in Notes that it
is not the creator's. The "I made / I tried / I tested" formulas in the voice profile apply only
when the video shows that happening.

## Output contract for `social_metadata.md`

The file has these parts, in this order.

**Header.** Video file, duration, cover file, the video's CTA, and one line stating the rule used
(the copy covers only what this video covers; name the video's main points). If the video states a
figure the official source contradicts, the next line says so and points to Notes.

**YouTube Shorts**
- *Title options:* five, numbered, each in backticks with its character count, declarative,
  50 characters or fewer. A title gives the half of the story the cover leaves out and
  shares no content word with the cover's text, synonyms included (cover "AI EDITS FOR YOU?" +
  title "This AI edits your videos for you" repeats the thumbnail; "Raw takes in, finished cut
  out" pairs with it). Cover and title are read together, so they work as two beats.
  Option 1 is marked recommended. A number goes in a title only if the official source states it
  and the video says or shows the same figure.
- *Description* in one code block, 400 to 600 characters, made of these parts in this order
  (short, in the creator's voice, never what was said in the video, first line matters most):
  1. **Line 1.** One sentence, 100 characters or fewer. The product name and what it is (the
     category word people search: payments, video editor, coding model) sit inside the first 70
     (mobile cuts there), then one of the creator's cut take lines. Draft three and
     keep the one that still works with everything below it cut off. No four-word run shared
     with any title.
  2. The creator's take: one or two short sentences from their cut take lines (the Content and
     Voice rows above).
  3. One link on its own line: the product's official page when the video names the product,
     otherwise the page shown on screen. Real URL; `[add link]` only when unknown.
  4. Only when the video asks for a comment keyword: `Comment "KEYWORD" and I'll <thing>.`
  5. *Optional:* the offer line, one sentence (see "Offer plug").
  6. One question that invites a comment, then a follow line in the creator's phrasing.
  7. Exactly five hashtags: `#Shorts` first; the offer hashtag among them when the offer is on.
- *YouTube Tags* in one code block on a single line: 20 to 25 comma-separated, 480 characters or fewer.
  Order: product names and spellings, comparisons, concepts, broad terms, the offer tags (when
  the offer is on), then `shorts`.
- *Pinned comment:* the video's CTA (the keyword if it has one, else a question about the video's
  topic) plus one link the video shows (the launch post, when the description already carries the
  product page), in backticks on the same line as its label `**Pinned comment:**`.

**Instagram Reels**
- *Caption* in one code block, under 700 characters: a hook line different from the YouTube
  title and first line (one 👀 allowed); one or two sentences built from the creator's cut take
  lines (different ones from the YouTube description) that carry the search keywords (product
  name, category); three CTA lines starting 💬 📌 📤 (comment the keyword if the video has one,
  else answer a question about the video; save; send), an optional 🤝 offer line, exactly five
  hashtags (the offer hashtag among them when the offer is on). No separate question or follow line.
- *First comment:* restates the keyword or the question, in backticks on the same line as its label
  `**First comment:**`. No hashtags: caption and comments share one cap.
- *Upload settings:* custom cover; the two or three Topics nearest the subject from the list
  the app offers. Suggest auto-DM on the keyword only when the CTA promises to send something.

**TikTok**
- *Caption* in one code block: about 320 characters. In order: the hook with the product
  name inside the first 100, the headline number the video states, with its hedge, the video's
  CTA, an optional one-line offer plug with the contact, then six lowercase hashtags (five niche,
  the offer hashtag being one of them when the offer is on, plus one broad). When it will not
  fit, drop specs and pricing first.
- *Upload settings:* cover choice.

**X** only when asked: see the playbook.

**Notes (confirm before posting).** On-camera claims left out, each with its paste-ready
line; figures where the take and the official source differ; official material the video does
not cover (one line each, not written into the copy); links to click-test; which contact
was used for the offer (or that the offer was left out); where the follow CTA lives.

**Sources.** Facts first (official, with capture date), then platform guidance (say when it
is vendor blogs rather than official docs).

## Offer plug (optional)

Some creators close every post with a one-line offer: consulting, a newsletter, a course, a
booking link. It is driven entirely by the "Offer" section of `references/voice-profile.md`.
When that section is unfilled, the offer is off: no offer line, no offer tags, no offer hashtag.
Never invent an offer, email or link.

When it is on, tailor only the topic clause to the video; keep the rest of the creator's line.
The contact comes from the voice profile and is named in Notes so the creator can swap it.

- YouTube: `{{YOUR_OFFER_LINE}}, including <topic clause>. {{YOUR_CONTACT_CTA}}`
  (for example "I help teams with <service>, including <topic clause>. Email me at {{YOUR_EMAIL}}")
- Instagram: `🤝 {{YOUR_OFFER_LINE}}. DM me or {{YOUR_CONTACT_CTA}}`
- TikTok: `{{YOUR_SHORT_OFFER}}: {{YOUR_EMAIL}}` (or `{{YOUR_BOOKING_LINK}}`)
- Offer tags (YouTube tag field, just before `shorts`): the list in the voice profile, usually
  four to six search phrases for the service.
- Offer hashtag: the one in the voice profile (lowercase on TikTok).

## Short-form specifics

- A Short's description has no chapters, timestamps, bullets or `In this video:` list.
- `#Shorts` goes in the description, never the title.
- Emoji lead-ins belong to the Instagram CTA lines only.
- The title must be paid off in the first seconds: no "I tested" on a recap, no number the video never shows.
- Vertical cover only. Do not write a 16:9 thumbnail brief.

## Common mistakes

| Mistake | Fix |
|---|---|
| Line 1 names the product but not what it does (a video editor with no "video editor" in line 1) | Product name, then the category word, then the creator's cut line |
| Title says what the cover already says, in the same words or in synonyms | Give the title the other half: the safeguard, the twist, the creator's cut line. Run the checker with `--cover` |
| Description first line repeats the title | Line 1 = product name and what it is in the first 70 characters, then the angle |
| Line 1 runs past 100 characters, or opens on a general sentence with the product name late | Product first, then the cut line: `<Product>: AI video editor. I did not expect the cuts to land on the beat` |
| Sentences written for the creator: a slogan with two balanced halves, a neat saying, one of the creator's signature connectors pasted on the front | Lift the creator's own lines from the cut takes and barely edit them |
| Instagram caption recaps the video in three sentences | One or two framing sentences that carry the product name and category |
| Copy adds facts the video does not cover (specs, prices, speeds, caveats, roadmap, extra links) | Cut them. Every claim must be said or shown in the video; list the rest in Notes |
| A comment-keyword CTA the video never asks for | Use the video's own CTA (follow, a question) |
| Description or caption retells the video (recap, timeline, the creator's own on-camera lines or sign-off, the transcript reworded) | Use what the viewer has not heard: lines from the cut takes. Run the checker with `--script` |
| Long YouTube description on a Short (bullets, link list, long offer paragraph) | 400-600 characters: line 1, the creator's take, one link, optional offer line, question + follow, 5 hashtags |
| "Half the tokens" for an official "up to ~50%" | Keep the official hedge |
| Hashtags in the Instagram first comment | Remove them; the cap is shared |
| One caption pasted to every platform | Write each platform its own hook |
| Hype words (insane, game-changer, revolutionary) | Plain numbers instead |
| A new email, booking link or offer invented | Use the voice-profile contact, flag it in Notes; no profile offer means no offer line |
