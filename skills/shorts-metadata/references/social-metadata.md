# Social metadata playbook (per-platform algorithm)

Used by the `shorts-metadata` skill (its SKILL.md has the output contract and the checker).

Write `<edit>/social_metadata.md` with sections for each platform the creator wants. The
DURABLE rules are below; **trends move — web-search current best practices first** and
adjust counts/phrasing. Always tie titles/captions to the video's cold-open hook (every
platform now rewards retention/"quality CTR" — if the title overpromises vs the first 2s,
it gets demoted).

## YouTube (Shorts)
Algorithm: CTR + retention ("Quality CTR" — high click but low 15–30s retention is demoted).
- **Titles:** give 5 ranked options. ≤50 chars (≤45 is safer in the feed), DECLARATIVE (not questions), front-load,
  a number only when the video shows it and the official source states it. Formulas: number, curiosity gap, transformation, warning,
  year+action, versus. Keep `#Shorts` in the description, not the title.
- **Title ≠ description first line (REQUIRED):** show them side by side when reporting. Title = the promise
  (swipe-stopper); first line = the specifics/keywords for search, zero word-for-word overlap.
- **First line is the one that counts:** it is all that shows before "...more". One sentence, ≤100 chars,
  product name + what it is inside the first 70 (mobile cut), then the angle.
- **Description:** short (400-600 chars) and in the creator's voice, and it does NOT repeat what
  the creator says in the video (no recap, no reused voiceover lines). Line 1 as above, one or two
  sentences of the creator's take from cut takes, one link (the product's page when the video names it, else the page on
  screen; `[add link]` only when unknown), the optional offer line, comment question + follow line in the creator's phrasing,
  then exactly 5 hashtags (#Shorts first).
- **Tags:** ~20–25 comma-separated (minor signal now; relevance > volume).
- **Hashtags:** exactly 5 at the end of the description (`#Shorts` first). Also ALWAYS write a separate `YouTube Tags` block (~20 comma-separated) in social_metadata.md for the Studio Tags field.
- **Cover:** vertical 1080x1920 only. Write no thumbnail brief in the metadata file; just name the approved cover.

## Instagram (Reels)
Algorithm: SHARES (DM sends weighted 3–5× over likes) + saves + watch time. Captions/on-screen
text are crawled like search; hashtags are a weak signal.
- **Caption:** under 700 chars. Hook first line (different from the on-screen title — don't repeat it). 1–2
  sentences in the creator's voice that frame the video and carry the product name and category (that's the discovery
  signal), not a recap of what was said. CTAs target COMMENT + SAVE + SEND
  ("save this for later", "send to the friend who…"), then the optional offer line. No separate
  question or follow line; the follow CTA lives in the video end card and the YouTube description.
- **Hashtags:** exactly 5. Niche > broad. A 5-hashtag cap per post or Reel was
  reported from Dec 2025, counting caption AND comments together, so the pinned first comment
  carries no hashtags.
- **Add Topics:** set 2–3 native topics in the upload flow (2026 targeting).
- **Cover:** keep face + text in the CENTER safe zone (grid crops 4:5/1:1 — top ~15% /
  bottom ~20% get cut). Set a custom cover frame; don't let IG auto-pick.
- **Audio:** voiceover stays primary; optional trending track at ~5–10% under it.

## X (native video)
Algorithm: replies (author replying = the single biggest lever) > bookmarks (5× weight) >
reposts > likes. Upload NATIVE; <60s gets the biggest boost; 50%+ completion extends reach.
- **No links in the post body** — they cut reach 30–50%. Put links in the FIRST REPLY.
- **Post copy:** hook line + keyword-rich plain text (X ranks on semantics, not tags) +
  END ON A QUESTION to drive replies. Reply to everyone in the first 1–2 hrs. No
  engagement bait ("RT if…") — penalized.
- **Hashtags:** 0–1 only (multiple = −40%).
- **Cover/poster:** autoplays MUTED → first frame must stop the scroll; keep burned-in captions.
- Offer an optional 3–4 tweet THREAD version (more dwell time = more reach).

## TikTok (add when asked)
Algorithm: completion rate + rewatches + shares; on-screen text + caption keywords feed
search. Caption short + curiosity; 5 niche hashtags + one broad; hook in first 1s; native
trending sound low under the voice. Title/text overlay carries it (most watched with sound).
- **Caption:** ~320 chars. Only about the first 100 show in the feed, so the hook and the
  product name go there. Then the video's CTA (keyword only if the video has one), then the optional one-line offer plug with the contact.
- **Hashtags:** lowercase, 5 niche (the offer hashtag is one of them when the offer is on) + 1 broad (e.g. `#ai`), last line of the caption. The caption text itself keeps normal capitalisation.
- **Limits:** sources quote 2,200 or 4,000 chars for the caption (late 2026); irrelevant at
  this length.

## What the copy is made of (all platforms)
- **Cover only what the video covers.** Every claim, number, link and CTA in the copy is said or shown in the
  video. No extra specs, prices, speeds, caveats, roadmap or access options from the launch post,
  even when true. Put official material the video skips in Notes only.
- **Do not say the video again.** The facts come from the video; the words do
  not. Build it from lines the creator said in the raw takes that were cut (their words, new to the viewer), short. The
  checker's `--script` option fails any five-word run shared with the voiceover.
- **Keep the source's hedges:** "up to ~50%", "in their internal evaluation". Never round an
  official "up to ~50% fewer" into "half".
- **Offer plug (optional)** on every platform plus the offer tags in the YouTube tag
  field, only when the voice profile defines one: see the `shorts-metadata` SKILL.md, "Offer plug".
- **No bullets in a Short's YouTube description;** emoji lead-ins (💬 📌 📤 🤝) are for the Instagram CTA lines.

## Cross-platform reminders
- Each platform gets its OWN copy — don't paste the YouTube title into the Reel caption.
- Where a platform has both a title and a description/caption, the first line must differ
  from the title.
- Use the real link for every claim when the official source gives one; `[add link]` only when it is unknown.
- End the file with `## Sources`: facts first (official, with capture date), then the platform articles used.

## Accuracy gate before writing any platform copy
Fact-check every technical claim against official docs; remove anything unverified. Applies to YT, IG, X, TikTok. Wrong how-to info in a description is worse than none.
- A claim the creator makes on camera that the official source does not make stays out of the written copy, even if the creator says it has been confirmed. Offer it as a paste-ready line in Notes.
- When the take and the official source give different figures, the written copy uses the official one.
- Official pages that are JavaScript-rendered come back empty from a plain fetch. Use a capture saved earlier in the project (a headed-browser screenshot of the launch post) and cite it with its date; leave out figures that only the unloaded page could confirm.
- Platform "limits" online are mostly vendor blogs that contradict each other. Stay inside the smallest number and label the sources as vendor guidance.
