"""timing helpers for plan.py: T(base, src_t) -> output time; W(base, phrase, n=1, frac=0) -> output time of phrase start."""
import os,sys,json,re
HERE=os.path.dirname(os.path.abspath(__file__)); ED=os.path.dirname(HERE)
os.chdir(ED)
# Skill scripts dir: $YTLF_SCRIPTS (point it at this skill's scripts/), or a copy at edit/sc/.
_SC=os.environ.get('YTLF_SCRIPTS') or os.path.join(ED,'sc')
if not os.path.exists(os.path.join(_SC,'tl.py')): sys.exit('tm.py: set YTLF_SCRIPTS=<skill>/scripts or copy the skill scripts/ to edit/sc/')
sys.path[:0]=[_SC]
import tl
ISL=json.load(open(os.path.join(ED,'islands.json')))
def segs(base): return [e for e in tl.E if e['id']==base or e['id'].startswith(base+'_')]
def T(base,t):
    for e in segs(base):
        if e['start']-0.05<=t<=e['end']+0.05: return round(tl.at(e['id'],t),3)
    raise KeyError(f'{base}@{t}')
def S(base): return round(tl.seg_start(segs(base)[0]['id']),3)
def E(base): return round(tl.seg_end(segs(base)[-1]['id']),3)
def W(base,phrase,n=1):
    ph=phrase.lower(); c=0; ss=segs(base)
    src=ss[0]['src']
    rows=sorted([v for v in ISL.values() if v[0]==src],key=lambda v:v[1])
    for _,a,b,txt in rows:
        if not any(e['start']-0.1<=a<=e['end'] for e in ss): continue
        tx=txt.lower(); i=tx.find(ph)
        while i>=0:
            c+=1
            if c==n:
                t=a+(b-a)*(i/max(1,len(tx)))
                return T(base,min(max(t,ss[0]['start']),ss[-1]['end']))
            i=tx.find(ph,i+1)
    raise KeyError(f'{base}:{phrase}')
TOTAL=tl.TOTAL
