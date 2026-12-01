# Publish rules (single source of truth)
Used by this skill and by any long-form edit pipeline that calls it (e.g. a `yt-longform-edit` skill). Edit rules HERE only.

Placeholders to fill with your own details: `{{YOUR_CONSULTING_LINE}}` (e.g. "Work with me: {{YOUR_EMAIL}}") and `{{YOUR_EMAIL}}`. Leave the plug out entirely if you don't offer one.

### YouTube title rules (tested on a Qwen 4 Max upload)
- **Format:** `<Product>: <personal first-person hook> (<value promise>)`. Example: `Qwen 4 Max: I made it edit my video (setup + honest take)`.
- **Sentence case like Theo:** only proper names capitalized ("I made it edit my video", not "I Made It Edit My Video").
- **Product keyword first**, followed by a colon (it's what people search).
- **Personal and specific hook** ("I made it edit my video"), not generic "I tested X" (competitors already use that).
- **Bracketed value promise, Riley Brown style:** say what the viewer gets. "setup" / "full setup" when there's a walkthrough, "live" when tested live, "honest take" or "review" for the opinion.
- **Never reveal or hint at the verdict.** Don't use the word "verdict" either; use "honest take" or "review".
- **Keep it ≤ ~55–58 characters** so it shows in full on mobile.
- **No tool names** (e.g. "Claude Code") in the title unless the creator asks for them.
- **Always suggest multiple titles.** Write them only after reading the full final-cut transcript, so the angles come from what the video actually shows. Give **6–8 options**, each with:
  - its **character count** (check with code; flag anything over 58)
  - the **angle** it plays: comparison vs a known model, personal test / "I made it…", setup / how-to, curiosity question, time or effort ("24 hours"), story / news hook ("America's local model")
  - **which thumbnail it pairs with**: title and thumbnail must complement, never repeat each other

  Mark one **main pick**, plus one alternative to use if the thumbnail A/B test is run. All options follow the rules above (product first, sentence case, no verdict).
- **Format:** list the titles as a **numbered list**, one title per line, with #1 = the main pick in bold and marked ⭐. Use this both in chat and in the metadata file; no inline "Alternates: a · b · c" line. When the reasoning (angle, character count, thumbnail pairing) is shown in chat, give it after the clean numbered list, not mixed into it. If your pipeline keeps a `meta.json`, `title` = the main pick and `title_alts` = the rest in order, and the metadata file's `## Title` section reads `1. **title** ⭐ main pick (N chars)`, `2. title (N chars)`, and so on.
- Description (Theo-lean): one-line hook (keyword + live/setup), plug + links, ~8–10 short chapters taken from the content (setup/how-to sections get their own), 3 hashtags. Nothing else.
- **Keep the description short.** The hook is 2–3 sentences at most, in the creator's voice. Then one `{{YOUR_CONSULTING_LINE}}` line (optional), 3–5 plain links (no "Links from the video" heading), the chapters and the hashtags. No extra paragraphs or subscribe blurb.
- **Write the description in the creator's own voice.** First person, reusing their real phrases from the transcript (for example how they describe their testing approach, like "I test things live instead of trusting benchmarks", or their usual comment ask, like "Let me know in the comments how your experience with X has been"). Keep the product keyword in line 1, and no verdict.
- **No emoji on links.** Link lines, any links heading and the consulting/email line are plain text (`Ollama model page: https://…`), with no 💼 🔗 🦙 🧪 or similar in front. In `meta.json` → `links`, never prefix an emoji.

### Pinned comment rules
- Open with an **easy-reply question** + a reason to answer ("What's one task you'd hand to X? I'll test the best one next 👇"). No verdict.
- Add **copy-paste value** if the video has a setup: put the config in a **public GitHub gist** (ask first; `gh gist create --public`) and link it; keep the comment short (comments collapse after a few lines). Read the config **from the footage frame** (extract and transcribe it, never from memory), replace secrets with `<your … key>`, include every line shown (empty-key lines, model overrides, exact model id), wrap env vars in a subshell function `name() ( export …; cmd "$@" )` so they don't leak into the terminal, test it with a stub (`zsh -n` + call it), then add the gist link to the description too. Comment = question, gist link, walkthrough timestamps.
- Then a related video link + `{{YOUR_CONSULTING_LINE}}` (optional).
- YouTube cards: **one card per linked video**. Don't reuse the same video twice ("Multiple cards cannot reference the same video"); use a playlist or another video for a second card. The end screen is separate and can repeat it.

### Launch promo (write into the metadata file every time)
- **Community tab**: (1) launch post scheduled at publish time with the thumbnail as image: hook (no verdict) + what they'll get (setup / cost / honest take) + link + gist; (2) poll ~24h later: "Before you watch, guess…" with 4 options covering every outcome (don't hint which is right) + link.
- **Group chats (WhatsApp, Telegram, Discord…)**: write it the way the creator would actually text a group, in their own voice. No "New video:" announcement header and no press-release bullet list. Open with the hook as a normal sentence ("Everyone's saying X is as good as Y, so I tested it myself"), then 1–2 casual lines about what happened, the link, and a question. Two versions: tech groups (SHORT: 1–2 sentences in the creator's own words from the transcript + link; no bullets, no multi-paragraph recap) and friends/family/peers (2 lines + ask to like/comment). Tips: youtu.be link on its own line, stagger groups, paste don't forward, ask a question in tech groups.
- **Pinned comment**: YouTube can't schedule comments and comments are closed on scheduled videos. Remind the creator to post + pin from the app right at publish.
- **Publish time**: read the channel's "When your viewers are on YouTube" chart (YouTube Studio → Analytics → Audience); publish 1–2 h before the darkest band (e.g. 4:30 PM for a 6–10 PM peak). For launch-window topics, publish ASAP over the "best day".


### Chapters
- Taken from the CONTENT, not only the chapter cards: every how-to / setup / tutorial section gets its own chapter, named by the task ("Top up OpenRouter + API key", "Shell setup for Claude Code").
- Theo-lean: about 8–10 chapters, 1–5 words each, neutral names (no "money burn", "hours not minutes"); a plain "Verdict" label is fine.
- YouTube rules: first at 0:00, at least 3, each at least 10 s. Check all of this before publishing (a metadata script can automate it).

### Search ranking
Title keyword first; keyword in description line 1; corrected captions if auto-captions misspell the product (upload SRT, language plain "English"); 3 hashtags (only first 3 show); ~15–20 accurate tags (~300–400 chars, don't pad to 500 or add unrelated popular terms); publish in launch window; first-hour sharing; CTR + watch time decide the rest. Be honest that top-5 for a crowded head term isn't guaranteed — target the niche angle first.

### Verdict leak check
Run `python3 scripts/verdict_check.py` (in this skill's directory) on the metadata file (+ thumbnail HTML + hook transcript) before showing anything. Fix every hit.
