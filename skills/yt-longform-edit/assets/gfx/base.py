import os,json
HERE=os.path.dirname(os.path.abspath(__file__))
# GSAP is not bundled (its licence is not MIT/OFL). Default: pinned CDN build. For offline renders, drop
# gsap.min.js into gfx/assets/ (curl -L -o assets/gsap.min.js <GSAP_CDN>) and it is used instead.
GSAP_CDN='https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js'
GSAP_SRC='../assets/gsap.min.js' if os.path.exists(os.path.join(HERE,'assets','gsap.min.js')) else GSAP_CDN
# Per-project text/config (product, chapters, contact email for the plug card, …) lives in gfx/project.json.
def project():
    p=os.path.join(HERE,'project.json')
    return json.load(open(p)) if os.path.exists(p) else {}
CSS=r"""
@font-face{font-family:'InstrSerif';src:url('../assets/InstrumentSerif-Regular.ttf')}
@font-face{font-family:'InstrSerif';font-style:italic;src:url('../assets/InstrumentSerif-Italic.ttf')}
@font-face{font-family:'Manr';src:url('../assets/Manrope.ttf');font-weight:200 800}
@font-face{font-family:'JBM';src:url('../assets/JBMono.ttf')}
@font-face{font-family:'Cav';src:url('../assets/Caveat.ttf');font-weight:400 700}
:root{--paper:#F5F3EC;--paper2:#E8E5DA;--ink:#1C211D;--muted:#737A72;--red:#2F5D46;--mustard:#C49A2C;--olive:#2F5D46;--hl:#E9D58A;--line:rgba(28,33,29,.14)}
html,body{margin:0;background:transparent;}
#root{position:relative;width:100%;height:100%;overflow:hidden;font-family:'Manr',sans-serif;color:var(--ink)}
.abs{position:absolute}
.paper{background-color:var(--paper);background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='300' height='300'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' seed='7'/><feColorMatrix values='0 0 0 0 .12  0 0 0 0 .1  0 0 0 0 .08  0 0 0 .09 0'/></filter><rect width='300' height='300' filter='url(%23n)'/></svg>");}
.gridp{background-color:var(--paper);background-image:linear-gradient(rgba(28,33,29,.055) 1.5px,transparent 1.5px),linear-gradient(90deg,rgba(28,33,29,.055) 1.5px,transparent 1.5px);background-size:48px 48px;background-position:-1px -1px}
.hlt{background:linear-gradient(transparent 55%,var(--hl) 55%,var(--hl) 92%,transparent 92%);padding:0 6px}
.card{border-radius:16px;box-shadow:0 28px 60px -18px rgba(0,0,0,.55),0 3px 10px rgba(0,0,0,.18);padding:34px 40px;box-sizing:border-box}
.tape{display:none;position:absolute;width:150px;height:38px;background:rgba(230,178,62,.72);top:-16px;left:50%;margin-left:-75px;transform:rotate(-3deg);box-shadow:0 1px 2px rgba(0,0,0,.12)}
.kicker{font-family:'Manr';font-weight:700;font-size:19px;letter-spacing:.2em;text-transform:uppercase;color:var(--muted)}
.serif{font-family:'InstrSerif';font-weight:400;letter-spacing:-.01em}
.serif em,.it{font-style:italic;color:var(--red)}
.mono{font-family:'JBM'}
.hand{font-family:'Cav';font-weight:600}
.chip{display:inline-block;background:var(--ink);color:var(--paper);font-family:'Manr';font-weight:700;font-size:22px;letter-spacing:.08em;text-transform:uppercase;padding:10px 18px;border-radius:999px}
.rule{height:2px;background:var(--ink);opacity:.85}
svg .mk{fill:none;stroke:var(--red);stroke-width:6;stroke-linecap:round;stroke-linejoin:round}
"""
def page(cid,dur,body,css='',js='',w=1920,h=1080):
    return f"""<!doctype html><html lang="en"><head><meta charset="UTF-8"/><meta name="viewport" content="width={w}, height={h}"/>
<script src="{GSAP_SRC}"></script><style>{CSS}{css}</style></head><body>
<div id="root" data-composition-id="{cid}" data-start="0" data-width="{w}" data-height="{h}" data-duration="{dur:.3f}" data-fps="60">
{body}
</div>
<script>
document.fonts.ready.then(()=>{{
const tl=gsap.timeline({{paused:true}});
{js}
window.__timelines["{cid}"]=tl;
if(window.__hfForceTimelineRebind) window.__hfForceTimelineRebind();
}});
</script></body></html>"""
def write(name,html):
    os.makedirs(os.path.join(HERE,'comps'),exist_ok=True); p=os.path.join(HERE,'comps',name+'.html')
    if not (os.path.exists(p) and open(p).read()==html): open(p,'w').write(html)
    return p
# hand-drawn ellipse path around a box (deterministic jitter)
import math,random
def scribble_ellipse(cx,cy,rx,ry,seed=1,turns=1.15):
    r=random.Random(seed); pts=[]; n=60
    for i in range(int(n*turns)+1):
        a=-2.2+2*math.pi*i/n; k=1+0.04*math.sin(i*0.7+seed)+r.uniform(-.012,.012)
        pts.append((cx+rx*k*math.cos(a), cy+ry*k*math.sin(a)+ (i/n)*6))
    return 'M'+' L'.join(f'{x:.1f},{y:.1f}' for x,y in pts)
def scribble_line(x0,y0,x1,y1,seed=1,wob=3):
    r=random.Random(seed); n=24; pts=[]
    for i in range(n+1):
        t=i/n; pts.append((x0+(x1-x0)*t, y0+(y1-y0)*t+math.sin(t*3.1+seed)*wob+r.uniform(-1,1)))
    return 'M'+' L'.join(f'{x:.1f},{y:.1f}' for x,y in pts)
