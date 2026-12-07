# skills for content creators

![GitHub stars](https://img.shields.io/github/stars/nidhi-singh02/skills?style=flat-square)
![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)
![Agent Skills](https://img.shields.io/badge/agent-skills-8A2BE2?style=flat-square)

A collection of [Agent Skills](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview) that turn raw footage into finished, ready-to-post content. Usable by any agent that supports skills — Claude Code, Codex, Cursor, and more.

Built by a solo creator who got tired of manually editing every Short, article, and caption. These are the exact workflows I use for my own channel.

[Subscribe To My YouTube Channel](https://www.youtube.com/@NidhiSinghAttri?sub_confirmation=1)

## What you get

| Skill | What it does |
|-------|--------------|
| **[shorts-from-takes](skills/shorts-from-takes/)** | Combine any clips — takes, shots, or existing reels — into one finished vertical Short (1080×1920): trimmed, ordered, fit to vertical, with optional captions, title card, speed-up, and relight, plus helper scripts for clean cuts and verification. Hands off posting metadata and covers to the `shorts-metadata` and `shorts-cover` skills. |
| **[shorts-cover](skills/shorts-cover/)** | One vertical (1080×1920) cover for a Short or Reel built on a real photo: numbered smile-frame finder, a hand-made paper kit (official logo tucked behind the head, marker headline, real chart card with pen marks), notes on an alternative clean "glass" direction, taste rules for curiosity-gap headlines, and a review sheet with the 4:5 Instagram-grid crop and feed-size view. |
| **[video-to-articles](skills/video-to-articles/)** | Turn a recorded video (or its transcript) into a ready-to-post X Article pack, Medium article, or LinkedIn post — written in *your* voice (no house style), with a paste-ready HTML twin, a fresh cover image, a mechanical verifier, and a learning loop that compounds run over run. |
| **[longform-to-shorts](skills/longform-to-shorts/)** | Turn one finished long-form video (talking-head + screen-share) into several standalone vertical Shorts/Reels (1080×1920), one per topic — face zoom, screen zoom + slow-scroll, split-screen bubble, burned subtitles, hook, whoosh, pitch-preserved speed-up — plus per-clip YouTube + Instagram metadata. |
| **[shorts-metadata](skills/shorts-metadata/)** | Write paste-ready YouTube Shorts / Instagram Reels / TikTok / X copy for a finished Short — titles, descriptions, captions, hashtags, YouTube tags, pinned comments — that covers only what the video covers, never repeats the voiceover, and is built from your own cut lines in *your* voice, with an optional offer plug and a mechanical checker. |
| **[yt-thumbnail-longform](skills/yt-thumbnail-longform/)** | Design high-CTR long-form YouTube thumbnails (2560×1440) plus title options: researches what ranks for your keyword, mines your footage for an expressive face, cuts it out, and renders 3 warm, human-made variants side by side to pick and A/B test — with a verdict-leak check and publish rules for titles, descriptions, chapters and tags. |
| **[yt-longform-edit](skills/yt-longform-edit/)** | Turn raw long-form recordings (talking head + screen, multiple takes) into a finished, retention-focused YouTube upload — approved plan, retake and silence cuts, pitch-preserved speed-up, HyperFrames graphics and b-roll, voice polish, −14 LUFS, and a strict QA pass before delivery. |
| **[video-privacy-blur](skills/video-privacy-blur/)** | Hide emails, API keys, tokens, usernames and hostnames in a screen recording before you publish it — OCR detection with fast re-sampling around toasts and scrolls, an opaque cover that keeps your webcam bubble clear, near-lossless re-encode, and an independent leak scan of the output that never reports "clean" when OCR is failing. |

## Quickstart (30-second setup)

```bash
npx skills@latest add nidhi-singh02/skills
```

Pick the skills you want and which coding agents to install them on. Then just ask for the thing the skill does:

```
"cut a Short from these clips"
"turn this video into a Medium article"
```

It triggers automatically from its description. Each skill's own README covers prerequisites and usage.

## Why agent skills

Skills are the missing glue between "I have a workflow" and "my agent does it for me." Instead of re-explaining your process every session, you install it once and the agent knows how to do it. This repo is a working example of that pattern, built and tested in real production use (every Short on my channel went through these).

## Video walkthrough

[![Watch the shorts-from-takes installation and usage walkthrough](https://img.youtube.com/vi/bTORVA83vSI/maxresdefault.jpg)](https://youtu.be/bTORVA83vSI)

## Contributing

Skill frontmatter is validated against the [Agent Skills spec](https://agentskills.io/specification) on every pull request (`.github/workflows/validate-skills.yml`). Run the same check locally:

```bash
./scripts/validate_skills.sh
```

You can also wire it into your git pre-commit hook (one-time setup; Node is required for `npx`):

```bash
pip install pre-commit   # or: brew install pre-commit
pre-commit install
```

After that, the validator runs automatically whenever a `SKILL.md` is staged.

## License

MIT — see [LICENSE](LICENSE). Bundled fonts keep their own licenses, see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
