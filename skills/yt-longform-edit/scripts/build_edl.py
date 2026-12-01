"""edl_src.py -> edl.json (+ face-cut zooms into config.json). Run from edit/.
edl_src.py:
  SEGS=[("h1","A",[[185.18,200.24],[202.88,205.48]],{}),          # keep-ranges = island start/end (source s)
        ("e2m1","B",[[2912.6,2926.1]],{"mute":1,"speed":3,"raw":1}),  # silent gameplay fast-forward (raw: no silence cuts)
        ("m5","C",[[314.4,382.1]],{"maxgap":1.2})]                   # gameplay with talk: keep pauses up to 1.2 s
  FACE=["h1","s1",...]   # talking-head ids: each keep-range becomes its own segment (<id>_<i>) and zoom alternates 1.0/1.1
Edges: start-0.08, end+0.14; between ranges keep 0.12 s air; inside ranges silences >= maxgap (0.45) are cut.
Per-segment "speed"/"mute" are honoured by tl.py and render_segs.py (default speed = config speed)."""
import json,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from probe import gaps
sys.path.insert(0,os.getcwd()); import edl_src
SEGS=edl_src.SEGS; FACE=getattr(edl_src,'FACE',[])
PRE,POST,AIR=0.08,0.14,0.12
SS=[]
for sid,k,R,o in SEGS:
    if sid in FACE and len(R)>1 and not o.get('raw'):
        for i,r in enumerate(R): SS.append((f'{sid}_{i}',k,[r],o))
    else: SS.append((sid,k,R,o))
out=[]
for sid,k,R,o in SS:
    if o.get('raw'): e=dict(id=sid,src=k,start=R[0][0],end=R[-1][1])
    else:
        cuts=[]
        for i in range(len(R)-1):
            a=R[i][1]+AIR; b=R[i+1][0]-0.06
            if b-a>0.04: cuts.append([round(a,3),round(b,3)])
        mg=o.get('maxgap',0.45)
        for a,b in R:
            for g0,g1 in gaps(k,a,b,minlen=mg):
                keep=0.10 if mg<0.5 else 0.35; c0,c1=g0+keep,g1-keep*0.8
                if c1-c0>0.08: cuts.append([round(c0,3),round(c1,3)])
        e=dict(id=sid,src=k,start=round(R[0][0]-PRE,3),end=round(R[-1][1]+POST,3),cuts=sorted(cuts))
    for kk in ('speed','mute','maxgap'):
        if kk in o: e[kk]=o[kk]
    out.append(e)
json.dump(out,open('edl.json','w'),indent=0)
cfg=json.load(open('config.json')); spd=cfg.get('speed',1.2); Z={}; n=0; tot=0
for e in out:
    dur=(e['end']-e['start']-sum(b-a for a,b in e.get('cuts',[])))/e.get('speed',spd); tot+=dur
    if e['id'].split('_')[0] in FACE:
        z=1.0 if n%2==0 else 1.1; n+=1
        if z!=1.0: Z[e['id']]=[[0,round(dur+1,2),z,z,960,430,960,430]]
cfg['zoom']={k:v for k,v in cfg.get('zoom',{}).items() if k.split('_')[0] not in FACE}; cfg['zoom'].update(Z)
json.dump(cfg,open('config.json','w'),indent=1)
print(len(out),'segs; total %.1f min'%(tot/60))
