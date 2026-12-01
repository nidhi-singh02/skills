#!/usr/bin/env python3
"""Mechanical checks for a short-form social_metadata.md (see ../SKILL.md, "Output contract").
usage: python3 check_metadata.py <edit>/social_metadata.md [--script <edit>/vo_script.txt]
           [--cover "<text on the cover>"] [--profile <skill>/references/voice-profile.md]
           [--offer-hashtag "#YourService"] [--offer-tags "tag one, tag two, ..."]
--cover is every word written on the cover: a title that shares a content word with it repeats the thumbnail.
--script is the final cut's voiceover as plain text: the copy must not say the video again, so any
five-word run shared between it and a description or caption is a FAIL.
--profile reads the optional offer settings (`offer_hashtag:` and `offer_tags:` lines) from the
voice profile. --offer-hashtag / --offer-tags override it. With no offer settings (or only
{{placeholders}}), the offer plug is treated as off and its checks are skipped.
Exit code 1 if any FAIL. WARN lines are judgement calls to look at, not failures."""
import re, sys

HYPE = ["revolutionary", "game-changer", "game changer", "insane", "mind-blowing", "mind blowing", "unbelievable", "crazy"]
CONTACT = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+|https?://\S+")
fails = 0

def say(level, msg):
    global fails
    if level == "FAIL": fails += 1
    print(f"{level:4s} {msg}")

def check(ok, msg, level="FAIL"):
    say("ok" if ok else level, msg)

def section(text, name):
    m = re.search(rf"^## {name}.*?$(.*?)(?=^## |\Z)", text, re.S | re.M | re.I)
    return m.group(1) if m else None

def blocks(sec): return [b.strip() for b in re.findall(r"```[^\n]*\n(.*?)```", sec, re.S)]
def tags_of(t): return re.findall(r"(?<!\w)#[A-Za-z]\w*", t)      # "#1 spot" is not a hashtag
def words(t): return re.findall(r"[a-z0-9$%.~']+", t.lower())
def ngrams(t, n=4): w = words(t); return {" ".join(w[i:i + n]) for i in range(len(w) - n + 1)}

def plain(t): return re.findall(r"[a-z0-9$%']+", t.lower().replace("\u2019", "'"))
def runs(t, n=5): w = plain(t); return {" ".join(w[i:i + n]) for i in range(len(w) - n + 1)}

def no_voiceover(label, copy, script):
    """The viewer has just heard the video: the copy frames it, it does not repeat it."""
    if script is None: return
    shared = sorted(runs(copy) & runs(script))
    check(not shared, f"{label}: no five-word run from the voiceover {shared[:4] or ''}")

def setting(text, key):
    """`key: value` line from the voice profile; unset when missing or still a {{placeholder}}."""
    m = re.search(rf"^\s*[-*]?\s*`?{key}`?\s*:\s*(.+?)\s*$", text, re.M)
    v = m.group(1).strip("` ") if m else ""
    return None if not v or "{{" in v else v

def offer_settings(profile_path, hashtag, tags):
    text = open(profile_path, encoding="utf-8").read() if profile_path else ""
    hashtag = hashtag or setting(text, "offer_hashtag")
    tags = tags or setting(text, "offer_tags")
    if hashtag and not hashtag.startswith("#"): hashtag = "#" + hashtag
    tag_list = [t.strip().lower() for t in tags.split(",") if t.strip()] if tags else []
    return hashtag, tag_list

STOP = {"this", "that", "with", "your", "from", "have", "what", "when", "will", "just", "they", "their", "here", "into", "than", "then", "agent", "agents"}
def stems(t): return {re.sub(r"(ing|es|s)$", "", w) for w in plain(t) if len(w) >= 4 and w not in STOP}

def main(path, script_path=None, cover=None, offer_hashtag=None, offer_tags=()):
    text = open(path, encoding="utf-8").read()
    offer = bool(offer_hashtag or offer_tags)
    if offer: say("ok", f"offer plug on (hashtag {offer_hashtag or '-'}, {len(offer_tags)} offer tags)")
    else: say("ok", "offer plug off (no offer settings given): offer checks skipped")
    script = open(script_path, encoding="utf-8").read() if script_path else None
    if script is None: say("WARN", "no --script given: not checked whether the copy repeats the voiceover")
    for h in HYPE:
        check(h not in text.lower(), f"no hype word '{h}'")
    check(re.search(r"^## Notes", text, re.M) is not None, "has a Notes section")
    check(re.search(r"^## Sources", text, re.M) is not None, "has a Sources section")
    key = re.findall(r'Comment "([^"]+)"', text)
    if key: check(len(set(k.upper() for k in key)) == 1 and len(key) >= 3, f"one CTA keyword used on every platform ({sorted(set(key))})")
    else: say("ok", "no comment-keyword CTA (fine when the video has none)")
    for p in ["couldn't fit", "could not fit", "what i left out", "bonus:"]:
        check(p not in text.lower().split("## notes")[0], f"no '{p}' extras section: the copy covers only what the video covers")

    yt = section(text, "YouTube")
    if yt is None: say("FAIL", "YouTube section missing")
    else:
        titles = re.findall(r"^\d+\.\s+`([^`]+)`", yt, re.M)
        check(3 <= len(titles) <= 6, f"YouTube: {len(titles)} title options (want 5)")
        if cover is None: say("WARN", "no --cover given: not checked whether a title repeats the cover text")
        for t in titles:
            if cover is not None:
                dup = sorted(stems(t) & stems(cover))
                check(not dup, f"title shares no word with the cover {dup or ''}: {t}")
            check(len(t) <= 50, f"YouTube title {len(t)} chars (limit 50): {t}")
            check(not tags_of(t) and not t.rstrip().endswith("?"), f"  title has no hashtag and is not a question: {t}")
        b = blocks(yt)
        desc = next((x for x in b if "\n" in x), None); tagb = next((x for x in b if "\n" not in x and x.count(",") >= 8), None)
        if desc is None: say("FAIL", "YouTube description code block missing")
        else:
            h = tags_of(desc)
            check(len(desc) <= 700, f"YouTube description {len(desc)} chars (a Short wants 400-600, limit 700)")
            if len(desc) < 300: say("WARN", "  YouTube description under 300 chars; is the take (or the offer line) missing?")
            check(not re.search(r"in this video", desc, re.I) and not re.search(r"^\s*[-*\u2022] ", desc, re.M), "no 'In this video' list or bullets in a Short's description")
            links = re.findall(r"https?://\S+", desc)
            max_links = 2 if offer else 1     # the offer contact may be a booking link
            check(len(links) <= max_links, f"at most {max_links} link(s) in the YouTube description ({len(links)})")
            no_voiceover("YouTube description", desc, script)
            check(len(h) == 5, f"YouTube description has exactly 5 hashtags ({len(h)}: {' '.join(h)})")
            check(bool(h) and h[0].lower() == "#shorts", "first hashtag is #Shorts")
            if offer_hashtag: check(any(x.lower() == offer_hashtag.lower() for x in h), f"offer hashtag {offer_hashtag} among the five")
            if offer: check(re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", desc) is not None or len(links) >= 2, "offer line with a contact (email or booking link)")
            if key: check('Comment "' in desc, "keyword CTA in the description")
            check(re.search(r"follow|subscribe", desc, re.I) is not None, "follow line in the description")
            check("?" in desc, "a comment question in the description", level="WARN")
            first = desc.split("\n")[0]
            check(len(first) <= 100, f"first line {len(first)} chars (limit 100; it is all that shows before '...more'): {first}")
            product = (tagb or "").split(",")[0].split()[0].lower() if tagb else ""
            if product: check(product in first[:70].lower(), f"product name '{product}' inside the first 70 chars of line 1", level="WARN")
            clash = [t for t in titles if ngrams(first) & ngrams(t)]
            check(not clash, f"first line shares no 4-word run with a title {clash or ''}")
            emoji_led = [l for l in desc.split("\n") if l[:1] and ord(l[0]) > 0x2190]
            check(not emoji_led, f"no emoji-led lines in the YouTube description {emoji_led or ''}")
        if tagb is None: say("FAIL", "YouTube Tags code block missing")
        else:
            tl = [t.strip() for t in tagb.split(",") if t.strip()]
            check(len(tagb) <= 480, f"YouTube tags {len(tagb)} chars (limit 480)")
            check(18 <= len(tl) <= 26, f"YouTube tags count {len(tl)} (want 20-25)")
            check("#" not in tagb, "no # in the tags field")
            if offer_tags:
                missing = [c for c in offer_tags if c not in [t.lower() for t in tl]]
                check(not missing, f"all {len(offer_tags)} offer tags present {missing or ''}")
            check(tl[-1].lower() == "shorts", "last tag is 'shorts'")

    ig = section(text, "Instagram")
    if ig is None: say("FAIL", "Instagram section missing")
    else:
        b = blocks(ig)
        if not b: say("FAIL", "Instagram caption code block missing")
        else:
            cap = b[0]; h = tags_of(cap)
            check(len(cap) <= 2200, f"Instagram caption {len(cap)} chars")
            if len(cap) > 700: say("WARN", "  Instagram caption over 700 chars; frame the video, do not recap it")
            no_voiceover("Instagram caption", cap, script)
            check(len(h) == 5, f"Instagram caption has exactly 5 hashtags ({len(h)})")
            check(all(e in cap for e in "💬📌📤"), "comment / save / send CTA lines")
            if offer: check("\U0001F91D" in cap, "\U0001F91D offer line in the caption")
            if offer_hashtag: check(any(x.lower() == offer_hashtag.lower() for x in h), f"offer hashtag {offer_hashtag} among the Instagram hashtags")
            if yt and blocks(yt): check(cap.split("\n")[0] != blocks(yt)[0].split("\n")[0], "hook differs from the YouTube first line")
        fc = re.search(r"First comment.*?(?=\n\*\*Upload|\n#|\Z)", ig, re.I | re.S)
        check(fc is not None and not tags_of(fc.group(0)), "first comment present and has no hashtags")

    tk = section(text, "TikTok")
    if tk is None: say("WARN", "TikTok section missing (fine if not asked for)")
    else:
        b = blocks(tk)
        if not b: say("FAIL", "TikTok caption code block missing")
        else:
            cap = b[0]; h = tags_of(cap)
            check(len(cap) <= 2200, f"TikTok caption {len(cap)} chars")
            if len(cap) > 400: say("WARN", "  TikTok caption over 400 chars; shorter usually reads better")
            no_voiceover("TikTok caption", cap, script)
            check(4 <= len(h) <= 6, f"TikTok hashtags {len(h)} (want 6)")
            if offer_hashtag: check(offer_hashtag.lower() in h, f"{offer_hashtag.lower()} among the TikTok hashtags")
            check(all(x == x.lower() for x in h), "TikTok hashtags lowercase")
            if offer: check(CONTACT.search(cap) is not None, "offer plug with a contact in the TikTok caption")
    print("\nRESULT:", "FAIL" if fails else "PASS", f"({fails} failing)")
    return 1 if fails else 0

if __name__ == "__main__":
    a = sys.argv[1:]; opt = {"--script": None, "--cover": None, "--profile": None, "--offer-hashtag": None, "--offer-tags": None}
    for k in opt:
        if k in a:
            i = a.index(k)
            if i + 1 >= len(a): sys.exit(__doc__)
            opt[k] = a[i + 1]; del a[i:i + 2]
    if len(a) != 1: sys.exit(__doc__)
    oh, ot = offer_settings(opt["--profile"], opt["--offer-hashtag"], opt["--offer-tags"])
    sys.exit(main(a[0], opt["--script"], opt["--cover"], oh, ot))
