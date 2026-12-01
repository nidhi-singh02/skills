"""Speech islands + per-island whisper text. Run from edit/ after transcribe_local.py.
Why: whisper word offsets drift by seconds around long silences/retakes; cutting on them chops words.
Islands = energy runs (>=38 dB, gaps <0.28 s merged); each island is re-transcribed on its own, so text<->time is reliable.
Input: edl_src.py with SEGS=[(id, src, [[a,b],...], opts), ...] (rough ranges are fine) OR edl_draft ranges.
Output: islands.json {"<src>:<start>": [src, start, end, text]}. View: python3 isl_show.py B:328:430 C:78:102
Ranges are merged per source (+8 s before / +6 s after) so islands are never truncated at a range edge."""
import json,os,subprocess,sys,uuid
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from probe import env
from cfg import stem
sys.path.insert(0,os.getcwd()); from edl_src import SEGS
M=os.environ.get('WHISPER_MODEL') or os.path.expanduser('~/.cache/whisper-cpp/ggml-large-v3-turbo.bin')  # whisper.cpp model
def islands(k,a,b,th=38,mergegap=0.28,minlen=0.12):
    e=env(k); i0,i1=int(a*50),int(b*50); q=e[i0:i1]>=th; out=[]; j=0
    while j<len(q):
        if q[j]:
            s=j
            while j<len(q) and q[j]: j+=1
            out.append([(i0+s)/50,(i0+j)/50])
        else: j+=1
    m=[]
    for x in out:
        if m and x[0]-m[-1][1]<mergegap: m[-1][1]=x[1]
        else: m.append(x)
    return [x for x in m if x[1]-x[0]>=minlen]
def tx(job):
    k,a,b=job; os.makedirs('verify/isl',exist_ok=True); p=f'verify/isl/{k}_{a:.2f}_{uuid.uuid4().hex[:6]}.wav'
    subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{a-0.05:.2f}','-to',f'{b+0.08:.2f}','-i',f'audio16k/{stem(k)}.wav','-af','apad=pad_dur=0.6',p])
    r=subprocess.run(['whisper-cli','-m',M,'-f',p,'-l','en','-np','-nt','-mc','0'],capture_output=True,text=True)
    os.remove(p); return (k,a,b,r.stdout.strip().replace('\n',' '))
if __name__=='__main__':
    old=json.load(open('islands.json')) if os.path.exists('islands.json') else {}
    R={}
    for sid,k,rs,o in SEGS:
        for a,b in rs: R.setdefault(k,[]).append([a-8,b+6])
    cache={}; jobs=[]; seen=set()
    for k,rs in R.items():
        rs.sort(); mr=[]
        for a,b in rs:
            if mr and a<=mr[-1][1]: mr[-1][1]=max(mr[-1][1],b)
            else: mr.append([a,b])
        for ra,rb in mr:
            for a,b in islands(k,max(0,ra),rb):
                key=f'{k}:{a:.2f}'
                if key in old and abs(old[key][2]-b)<0.03: cache[key]=old[key]
                elif key not in seen: jobs.append((k,a,b)); seen.add(key)
    print('jobs',len(jobs),flush=True)
    with ThreadPoolExecutor(3) as ex:
        for i,(k,a,b,t) in enumerate(ex.map(tx,jobs)):
            cache[f'{k}:{a:.2f}']=[k,a,b,t]
            if i%25==0: json.dump(cache,open('islands.json','w'))
    json.dump(cache,open('islands.json','w')); print('done')
