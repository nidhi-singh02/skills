# Creator voice profile (template)

This file is a **fill-in template**. Replace every `{{...}}` placeholder with your own details and
delete the guidance lines you no longer need. The `shorts-metadata` skill reads it before writing
titles, descriptions and captions, so the copy sounds like you and closes with your own offer.

While placeholders remain, the skill treats the profile as unfilled: it asks for two or three of
your own posts or raw takes, infers the voice from them, and leaves the offer plug out.

Update this file whenever you correct the tone of a draft. One line per correction is enough.

## How to build it from your raw takes

1. Collect the transcripts of 5 to 10 of your own videos, raw takes included (not the polished cut).
2. Read them out loud. Note the openers, connectors and verdicts you repeat without thinking.
3. Note what you never say: words that feel like an ad or a press release to you.
4. Note how you end a video: the follow line, the comment prompt, the sign-off.
5. Fill in the sections below with those exact phrases, spelled the way you say them. Do not polish
   them: "unpolished but yours" is the point.

## Voice

- Person and stance: {{e.g. plain first-person builder / teacher / reviewer}}
- Proof style: {{e.g. concrete numbers over adjectives: "10 minutes", "$20", "3 tools, 1 afternoon"}}
- Promise style: {{e.g. proof before promise: say what was built, with what, how long}}
- Sentence shape: {{e.g. short sentences, contractions, no corporate phrasing}}
- Emoji: {{e.g. one emoji max per line; allowed: 👀 👇}}
- How you address the viewer: {{e.g. "you" / "you guys" / "folks"}}

## Banned words (hype you never use)

{{e.g. revolutionary, game-changer, insane, mind-blowing, unbelievable, crazy}}

The checker already fails a handful of common hype words; list any extra ones you dislike here.

## Phrases you actually use (for recognising your lines, not for decorating new ones)

- Openers and connectors: {{"...", "..."}}
- Verdicts: {{"...", "..."}}
- Follow line: {{YOUR_FOLLOW_LINE}} (e.g. "Follow for more <topic>.") Keep your own wording as it is,
  even if it is not textbook English.
- Comment prompt: {{YOUR_COMMENT_PROMPT}} (e.g. "Let me know in the comments ...")

These phrases help spot your lines in a transcript. A sentence written from scratch with one of
your connectors stuck on the front still reads as AI generated. Use your actual sentences from
the takes.

## Title formulas (YouTube, 50 characters or fewer)

{{2 or 3 patterns that are yours, e.g. `I made <thing> with <tool> in <time>` /
`Stop paying $X for <thing>` / `My exact playbook for <outcome>`}}

No clickbait the video cannot pay off. "I made / I tried / I tested" forms are only for videos that
show the build or the test; for a news or launch recap, lead with the product and the number.

## CTA conventions

- The CTA keyword (if any) matches the on-screen card and the spoken word. No keyword in the
  video means no keyword CTA in the copy.
- Where your follow CTA lives: {{e.g. end card + YouTube description}}
- Auto-DM on a keyword: {{yes / no}}, and only when the CTA promises to send something.

## Offer (optional)

Leave this whole section as placeholders if you do not want an offer line. The skill then writes no
offer line, no offer tags and no offer hashtag.

- Offer line (one sentence, the topic clause gets tailored per video): {{YOUR_OFFER_LINE}}
  (e.g. "I help <audience> with <service>")
- Short offer (TikTok): {{YOUR_SHORT_OFFER}} (e.g. "<Service> for <audience>")
- Contact call to action: {{YOUR_CONTACT_CTA}} (e.g. "Email me at {{YOUR_EMAIL}}" or "Book a call: {{YOUR_BOOKING_LINK}}")
- Email: {{YOUR_EMAIL}}
- Booking link: {{YOUR_BOOKING_LINK}}

Settings the checker reads (`check_metadata.py --profile`). Keep the `key: value` format:

offer_hashtag: {{YOUR_OFFER_HASHTAG}}
offer_tags: {{YOUR_OFFER_TAGS}}

`offer_hashtag` is one hashtag, e.g. `#<YourService>`; it goes among the YouTube five and the
Instagram five, and lowercase among the TikTok six. `offer_tags` is a comma-separated list of four
to six search phrases for your service; they go in the YouTube tag field just before `shorts`.

## Description (YouTube Shorts)

Short (400 to 600 characters), in your voice, and never a repeat of what you say in the video. No
recap, no reused voiceover lines or sign-off. Frame the video instead: the angle, the stakes,
what is still open.

1. Line 1 is the most important line: it is all that shows before "...more". One sentence, 100
   characters or fewer, product name + what it is (the category word people search, e.g. "AI video
   editor") inside the first 70 (mobile cuts there), then one of your cut lines. Not the title
   reworded, not a story.
2. Your take: one or two short sentences lifted from your raw takes (lines that did not make the
   final cut), barely edited. See "Where your sentences come from" below.
3. One link (`[add link]` if unknown), then the offer line if the Offer section is filled in.
4. `Comment "KEYWORD" and I'll send you <thing>.` only when the video asks for that keyword.
5. A question to drive comments, then your follow line, then exactly 5 hashtags (#Shorts first).
   Then a separate **YouTube Tags** block for the Studio Tags field.

## Where your sentences come from

The most common failure is copy that is written from scratch with your connectors pasted on. An
illustrative rejected draft (product and lines invented for this example):

```
<Product>: your raw takes go in, your finished cut comes out

Honestly, this one feels big to me. Editing is where creative trust really gets tested.
```

What reads as AI there: a slogan with a colon and two balanced halves, a neat saying ("editing is
where trust gets tested"), an opinion the creator never voiced, and a signature connector stuck on
the front of a sentence the creator would not say.

The fix: take your lines from the raw takes that did not make the final cut. They are your words,
and the viewer has not heard them. Read every take's transcript, list the sentences that are not in
the final voiceover, and build line 1 and your take from those, changing as little as possible.

Allowed edits: take one clause of a longer sentence, swap "this" or "it" for the product name, fix a
grammar slip, drop a false start or a clause that fails the fact rule. Reactions and hopes ("this
genuinely surprised me", "I hope the mobile version comes soon") are usable as they are; a cut line that states
a product fact still has to pass the fact sheet.

The shape of a good description (fill with your own cut lines, not these):

```
<Product>: <category>. <one of your cut lines, lightly trimmed>

<another cut line: a reaction or a hope>

https://<official product page>

{{YOUR_OFFER_LINE}}, including <topic clause>. {{YOUR_CONTACT_CTA}}

<a question about the video's topic>? {{YOUR_COMMENT_PROMPT}}
{{YOUR_FOLLOW_LINE}}

#Shorts #<Topic> #<Tool> #<Product> {{YOUR_OFFER_HASHTAG}}
```

In Notes, list each cut line used and the take it came from.

When no cut line fits (one take, nothing left over), write one plain sentence the way you type:
short, direct, no saying, no balanced halves. Then say in Notes that the line is not yours.

## TikTok caption

Hook sentence with the product name and the headline number -> the video's CTA
(`Comment "KEYWORD" for <thing>.` only when the video has that keyword) -> optional
`{{YOUR_SHORT_OFFER}}: {{YOUR_EMAIL}}` -> lowercase hashtags.

## Instagram caption

Under 700 characters. Hook line (the $ or time claim + one 👀) -> 1 or 2 sentences in your voice
that frame the video and carry the product name and category, not a recap -> three emoji-bullet
CTAs (💬 comment KEYWORD if the video has one, else answer a question about the video; 📌 save;
📤 send to a friend) -> optional 🤝 offer line -> exactly 5 hashtags. Pin a first comment
restating the keyword or question (no hashtags in it).

## Always

- The copy covers only what the video covers. Nothing from the launch post that the video does not
  say or show.
- Confirm model and product names with the creator before posting; flag any name you are unsure of
  in Notes.
- Research current platform rules (web search) before writing; cite sources at the bottom of
  social_metadata.md.

## Accuracy rule (hard)

Never put unverified or invented technical claims in a description or caption. Verify against
official docs first, cite sources in the Notes block of social_metadata.md, and never present
guesses as the creator's personal habits. Example of the failure: a description that tells viewers
to "turn a setting off to see X" when the docs say X is shown with a keyboard shortcut and the
setting left on. Wrong how-to info in a description is worse than none.

## Tone corrections log

Add one line each time you correct a draft's tone, e.g. `- <date>: too salesy; cut the slogan line`.

- {{...}}
