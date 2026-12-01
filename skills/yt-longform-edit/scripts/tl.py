"""Output-timeline model. edl.json = list of {id, src, start, end, cuts?:[[a,b],...]} in source seconds.
Output time = concat of all segments at config speed, frame-accurate. Helpers:
  w(seg, word, n=1)  -> output time of nth word starting with `word` inside seg
  at(seg, src_t)     -> output time of a source time
  seg_start/seg_end  -> output bounds"""
import json,re,os,sys
sys.path.insert(0,os.path.dirname(__file__)); from cfg import C,stem
SPEED=C().get('speed',1.0); FPS=C().get('fps',60)
E=json.load(open('edl.json'))
def frames(s): return round(s*FPS)
off=0; SEG={}
for e in E:
    parts=[]; a=e['start']
    for c0,c1 in sorted(e.get('cuts',[])): parts.append([a,c0]); a=c1
    parts.append([a,e['end']]); e['parts']=[]; n=0; e['spd']=e.get('speed',SPEED)
    for p0,p1 in parts:
        k=frames((p1-p0)/e['spd']); e['parts'].append((p0,p1,n,k)); n+=k
    e['nf']=n; e['off']=off/FPS; e['dur']=n/FPS; SEG[e['id']]=e; off+=n
TOTAL=off/FPS
_w={}
def words(src):
    if src not in _w:
        d=json.load(open(f'wcpp/{stem(src)}.json'))['transcription']
        _w[src]=[(re.sub(r'[^a-z0-9.$%]','',x['text'].lower()),x['offsets']['from']/1000) for x in d if x['text'].strip()]
    return _w[src]
def at(seg,t):
    e=SEG[seg]
    for p0,p1,n0,k in e['parts']:
        if t<p1 or (p0,p1)==tuple(e['parts'][-1][:2]): return e['off']+n0/FPS+max(0,t-p0)/e['spd']
    return e['off']+e['dur']
def inv(T):
    """output time -> (seg, source time)"""
    for e in E:
        if e['off']<=T<e['off']+e['dur']:
            r=T-e['off']
            for p0,p1,n0,k in e['parts']:
                if n0/FPS<=r<(n0+k)/FPS: return e['id'],p0+(r-n0/FPS)*e['spd']
def w(seg,word,n=1,bias=0.0):
    e=SEG[seg]; c=0
    for t,ts in words(e['src']):
        if e['start']-0.2<=ts<=e['end'] and t.startswith(word.lower()) and not any(a<=ts<b for a,b in e.get('cuts',[])):
            c+=1
            if c==n: return round(at(seg,ts)+bias,3)
    raise KeyError(f'{seg}:{word}#{n}')
def seg_start(s): return SEG[s]['off']
def seg_end(s): return SEG[s]['off']+SEG[s]['dur']
