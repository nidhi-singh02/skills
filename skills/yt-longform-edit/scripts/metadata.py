"""Build youtube_metadata.md from the final cut (run from edit/, after the final render).
  python3 metadata.py meta.json --out "<upload folder>/youtube_metadata.md"
meta.json (all text written by you, following publish-rules.md):
{
 "video_file": "Name.mp4", "thumbnail": "Name_thumbnail.jpg", "thumbnail_b": "alt.jpg",
 "title": "...", "title_alts": ["...", "..."],
 "hook": "one-line description opener",
 "links": ["Work with me: {{YOUR_EMAIL}}", "Shell setup: https://gist...", "Launch post: https://..."]  # plain text, NO emoji on link lines,
 "chapters": [["seg:i1", "Intro"], ["seg:f1", "What is X?"], ["word:m6c:workspaces:-8", "Top up OpenRouter + API key"]],
 "hashtags": ["#A", "#B", "#C"], "tags": ["a", "b"],
 "pinned": "multi-line text", "community_launch": "...", "community_poll": "...",
 "whatsapp_tech": "...", "whatsapp_friends": "...",
 "publish": "4:30 PM local", "cards": "...", "end_screen": "...", "captions": "Name_captions_en.srt",
 "category": "Science & Technology", "language": "English"   # optional
}
Chapter refs: "seg:<id>" = segment start; "word:<seg>:<word>[:<offset_s>]" = word time + offset; "t:<seconds>".
Times come from tl (the real cut), so they never drift. Validates YouTube chapter rules and fails loudly.
Then run verdict_check.py on the output."""
import sys,os,json,argparse
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import tl
ap=argparse.ArgumentParser(); ap.add_argument('meta'); ap.add_argument('--out',required=True); a=ap.parse_args()
M=json.load(open(a.meta))
def ref(r):
    k,*v=r.split(':')
    if k=='seg': return tl.seg_start(v[0])
    if k=='word': return tl.w(v[0],v[1])+(float(v[2]) if len(v)>2 else 0)
    if k=='t': return float(v[0])
    raise ValueError(r)
ch=[(max(0.0,ref(r)),n) for r,n in M['chapters']]
fmt=lambda t: f"{int(t//3600)}:{int(t%3600//60):02d}:{int(t%60):02d}" if t>=3600 else f"{int(t//60)}:{int(t%60):02d}"
err=[]
if not ch or ch[0][0]>0.5: err.append('first chapter must be at 0:00')
ch[0]=(0.0,ch[0][1])
for i,(t,n) in enumerate(ch):
    end=ch[i+1][0] if i+1<len(ch) else tl.TOTAL
    if end-t<10: err.append(f'chapter "{n}" at {fmt(t)} is {end-t:.1f}s (<10s)')
    if i and t<=ch[i-1][0]: err.append(f'chapter "{n}" not ascending')
    if len(n.split())>6: err.append(f'chapter "{n}" too long (>6 words; keep 1–5)')
if len(ch)<3: err.append('YouTube needs ≥3 chapters')
if len(ch)>16: err.append(f'{len(ch)} chapters: too many (content-based list: aim 8–15)')
if len(M.get('hashtags',[]))!=3: err.append('use exactly 3 hashtags (only 3 show above the title)')
tags=', '.join(M.get('tags',[]))
if len(tags)>500: err.append(f'tags {len(tags)} chars > 500')
if len(M['title'])>60: err.append(f'title {len(M["title"])} chars (>58 truncates on mobile)')
if err: print('FAIL:\n - '+'\n - '.join(err)); sys.exit(1)
chap='\n'.join(f'{fmt(t)} {n}' for t,n in ch)
desc='\n\n'.join([M['hook'],'\n'.join(M.get('links',[])),chap,' '.join(M['hashtags'])])
g=lambda k,d='': M.get(k,d)
_T=[M['title']]+[t for t in M.get('title_alts',[]) if t!=M['title']]
titles='\n'.join(f"{i+1}. **{t}** ⭐ main pick ({len(t)} chars)" if i==0 else f"{i+1}. {t} ({len(t)} chars)" for i,t in enumerate(_T))
out=f"""# YouTube metadata: {g('video_file')} ({fmt(tl.TOTAL)})

## Title
{titles}

## Description
{desc}

## Pinned comment
{g('pinned')}
(Comments can't be scheduled and are closed on scheduled videos: post + pin from the app right at publish.)

## Tags
{tags}

## Upload settings
- Thumbnail: `{g('thumbnail')}`{(' (A/B test vs `'+g('thumbnail_b')+'`)') if g('thumbnail_b') else ''}
- Category: {g('category','Science & Technology')} · Video language: {g('language','English')} · Captions: English → upload `{g('captions')}` if auto-captions misspell names
- Publish: {g('publish')}
- Cards: {g('cards','one card per linked video')}
- End screen: {g('end_screen')}

## Community tab
**Launch post** (schedule at publish, thumbnail as image)

{g('community_launch')}

**Poll** (~24h later)

{g('community_poll')}

## WhatsApp
**Tech / AI groups**

{g('whatsapp_tech')}

**Friends / family / founders**

{g('whatsapp_friends')}

Tips: youtu.be link on its own line; stagger groups; paste, don't forward.
"""
open(a.out,'w').write(out); print('wrote',a.out); print(chap)
