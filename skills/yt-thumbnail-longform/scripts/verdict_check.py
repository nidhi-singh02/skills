"""Verdict-leak check (the #1 rule: never reveal or hint at the outcome before the video does).
  python3 verdict_check.py youtube_metadata.md [thumb_a.html thumb_b.html ...] [--hook hook_transcript.txt] [--extra "word,word"]
Scans: title, description (esp. line 1), chapter names, pinned comment, community launch post, thumbnail text,
and the hook transcript (first ~15 s of the video). Flags verdict words, price/cost reveals in titles/thumbnails,
and the literal word "verdict" in titles. Exit 1 on any hit. Review each hit; some are fine in context (e.g. the
"Verdict" chapter label, a "$??" placeholder) — say so explicitly instead of ignoring them."""
import sys,re,argparse,html
ap=argparse.ArgumentParser(); ap.add_argument('meta'); ap.add_argument('thumbs',nargs='*'); ap.add_argument('--hook'); ap.add_argument('--extra',default=''); a=ap.parse_args()
NEG=r"hype|overhyped|not worth|worth it\b(?!\?)|waste|wasted|disappoint\w*|fail\w*|broken|still broken|unusable|not usable|not postable|can'?t post|cannot post|useless|bad(ly)?|worse|worst|terrible|garbage|scam|flop|beats|crushes|destroys|winner|loser|best model|0 usable|nothing (works|shippable|perfect)|\d+ versions? later|gave up|stopped|not fixed|not good|not something i can \w+|couldn'?t|can'?t use|wouldn'?t use|not (ready|there yet)|spent too much"
POS=r"amazing|insane|perfect|nailed|flawless|game.?changer|it works|worked|success\w*"
extra='|'.join(re.escape(w.strip()) for w in a.extra.split(',') if w.strip())
PAT=re.compile(rf"\b({NEG}|{POS}{('|'+extra) if extra else ''})\b",re.I)
PRICE=re.compile(r"\$\s?\d[\d.,]*|\b\d+(\.\d+)? dollars\b",re.I)
txt=open(a.meta).read()
def section(name):
    m=re.search(rf"^## {name}[^\n]*\n(.*?)(?=^## |\Z)",txt,re.S|re.M); return m.group(1) if m else ''
hits=[]
def scan(label,s,price=False,verdict_word=False):
    for ln in s.splitlines():
        if not ln.strip(): continue
        for m in PAT.finditer(ln): hits.append((label,m.group(0),ln.strip()[:110]))
        if price:
            for m in PRICE.finditer(ln): hits.append((label,m.group(0)+' (price reveal)',ln.strip()[:110]))
        if verdict_word and re.search(r'\bverdict\b',ln,re.I): hits.append((label,'"verdict" (use honest take/review)',ln.strip()[:110]))
title=section('Title'); desc=section('Description'); pinned=section('Pinned comment')
scan('TITLE',title,price=True,verdict_word=True)
lines=[l for l in desc.splitlines() if l.strip()]
if lines: scan('DESC line 1',lines[0],price=True)
chap=[l for l in lines if re.match(r'^\d+:\d\d',l)]
for l in chap:
    if re.search(r'\bverdict\b',l,re.I): continue   # neutral label is fine
    scan('CHAPTER',l)
scan('PINNED',pinned,price=True)
cm=re.search(r"\*\*Launch post\*\*.*?\n(.*?)(?=\*\*Poll|\Z)",section('Community tab'),re.S)
if cm: scan('COMMUNITY launch',cm.group(1),price=True)
for t in a.thumbs:
    s=re.sub(r'<style.*?</style>|<script.*?</script>','',open(t).read(),flags=re.S); s=html.unescape(re.sub(r'<[^>]+>',' ',s))
    s=s.replace('$??','')
    scan(f'THUMB {t}',s,price=True)
if a.hook: scan('HOOK (first 15s)',open(a.hook).read(),price=True)
if hits:
    print(f'{len(hits)} possible verdict leaks:')
    for l,w,c in hits: print(f' - [{l}] "{w}"  ← {c}')
    sys.exit(1)
print('no verdict leaks found in title / description line 1 / chapters / pinned / community / thumbnails / hook')
