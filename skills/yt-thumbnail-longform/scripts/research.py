"""Competitive + reference research for a long-form thumbnail.
  python3 research.py --query "qwen 4" --ref @theo --ref @rileybrownai --out research/
Writes: search_<q>.txt (top 10 results: title|channel|views), suggest_<q>.txt (YouTube autocomplete),
        sheet_<channel>.jpg (latest 15 thumbnails with view counts) and sheet_search.jpg.
Read every sheet before designing. Look at: face expression, # of words, logo size, background contrast."""
import argparse,os,subprocess,json,urllib.parse,urllib.request
from PIL import Image,ImageDraw,ImageFont
ap=argparse.ArgumentParser(); ap.add_argument('--query',action='append',default=[]); ap.add_argument('--ref',action='append',default=[]); ap.add_argument('--out',default='research'); a=ap.parse_args()
os.makedirs(a.out,exist_ok=True)
try: F=ImageFont.truetype('/System/Library/Fonts/Menlo.ttc',16)   # macOS system font
except OSError: F=ImageFont.load_default()
def sheet(rows,name):
    S=Image.new('RGB',(1600,600),'white'); d=ImageDraw.Draw(S)
    for i,(vid,views,title) in enumerate(rows[:15]):
        p=f'{a.out}/{vid}.jpg'
        if not os.path.exists(p): subprocess.run(['curl','-sfL','-o',p,f'https://i.ytimg.com/vi/{vid}/mqdefault.jpg'])
        try: im=Image.open(p).resize((320,180))
        except Exception: continue
        x=(i%5)*320; y=(i//5)*200; S.paste(im,(x,y)); d.text((x+4,y+181),f'{int(views or 0)//1000}K',fill='black',font=F)
    S.save(f'{a.out}/{name}.jpg'); print('sheet',f'{a.out}/{name}.jpg')
def ytdlp(url,n):
    r=subprocess.run(['yt-dlp','--flat-playlist','--playlist-end',str(n),'--print','%(id)s|%(view_count)s|%(title)s|%(channel)s',url],capture_output=True,text=True).stdout
    return [l.split('|') for l in r.splitlines() if l.count('|')>=2]
for q in a.query:
    rows=ytdlp(f'ytsearch10:{q}',10); slug=q.replace(' ','_')
    open(f'{a.out}/search_{slug}.txt','w').write('\n'.join(f'{t} | {c} | {v} views' for i,v,t,*c in rows)); sheet([(r[0],r[1],r[2]) for r in rows],f'sheet_search_{slug}')
    sug=json.load(urllib.request.urlopen('https://suggestqueries.google.com/complete/search?client=firefox&ds=yt&q='+urllib.parse.quote(q)))[1]
    open(f'{a.out}/suggest_{slug}.txt','w').write('\n'.join(sug)); print(q,'suggest:',sug)
for h in a.ref:
    rows=ytdlp(f'https://www.youtube.com/{h}/videos',15); sheet([(r[0],r[1],r[2]) for r in rows],f'sheet_{h.strip("@")}')
