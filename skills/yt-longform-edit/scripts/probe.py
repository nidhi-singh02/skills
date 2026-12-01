"""Decision-time inspection tools (run from edit/).
  python3 probe.py words B 45 140          # words with times + gap markers ‖0.8s‖
  python3 probe.py edge B 1370.15 1466.4   # ±0.8s loudness bar + nearby words at each time (snap cuts to the ' ' gaps)
  python3 probe.py gaps B 1003 1013        # silences >=0.45s in a source range
  python3 probe.py hear B:1003.35:1007.8 C:194.85:197   # re-transcribe exact clips: confirms a cut sounds complete
  python3 probe.py where 6:29 8:13         # output mm:ss -> segment + source time + nearby words"""
import sys,os,json,wave,subprocess,numpy as np
sys.path.insert(0,os.path.dirname(__file__)); from cfg import C,stem
M=os.environ.get('WHISPER_MODEL') or os.path.expanduser('~/.cache/whisper-cpp/ggml-large-v3-turbo.bin')  # whisper.cpp model
_a={}
def audio(k):
    if k not in _a:
        w=wave.open(f'audio16k/{stem(k)}.wav'); _a[k]=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)
    return _a[k]
def env(k):
    a=audio(k); n=len(a)//320; return 20*np.log10(np.sqrt((a[:n*320].reshape(n,320)**2).mean(1)+1))  # 50/s
def wl(k): return json.load(open(f'wcpp/{stem(k)}.json'))['transcription']
def cmd_words(k,a,b):
    a,b=float(a),float(b); out=[];prev=None
    for s in wl(k):
        t=s['text'].strip(); s0=s['offsets']['from']/1000; s1=s['offsets']['to']/1000
        if not t or s1<a or s0>b: continue
        if prev is not None and s0-prev>0.35: out.append(f'\n  ‖{s0-prev:.1f}s‖ ')
        out.append(f'{t}[{s0:.2f}]'); prev=s1
    print(' '.join(out))
def cmd_edge(k,*ts):
    x=audio(k); W=wl(k)
    for t in map(float,ts):
        s=''
        for i in range(-40,41):
            u=t+i*0.02; seg=x[int(u*16000):int(u*16000)+320]; db=20*np.log10(np.sqrt((seg**2).mean()+1)); s+=' .:-=+*#%@'[min(9,int(db/7))]
        ws=[f"{q['text'].strip()}@{q['offsets']['from']/1000:.2f}" for q in W if abs(q['offsets']['from']/1000-t)<1.6 and q['text'].strip()]
        print(f'{t:8.2f} [{s[:40]}|{s[40:]}]  {" ".join(ws)}')
def gaps(k,a,b,th=38,minlen=0.45):
    e=env(k); i0,i1=int(a*50),int(b*50); q=e[i0:i1]<th; out=[];j=0
    while j<len(q):
        if q[j]:
            s=j
            while j<len(q) and q[j]: j+=1
            if (j-s)/50>=minlen and s>0 and j<len(q): out.append(((i0+s)/50,(i0+j)/50))
        else: j+=1
    return out
def cmd_gaps(k,a,b): print([(round(x,2),round(y,2),round(y-x,2)) for x,y in gaps(k,float(a),float(b))])
def cmd_hear(*specs):
    os.makedirs('verify/hear',exist_ok=True)
    for sp in specs:
        k,a,b=sp.split(':'); p=f'verify/hear/{k}_{a}.wav'
        subprocess.run(['ffmpeg','-v','error','-y','-ss',a,'-to',b,'-i',f'audio16k/{stem(k)}.wav','-af','apad=pad_dur=0.6',p])
        r=subprocess.run(['whisper-cli','-m',M,'-f',p,'-l','en','-np','-nt','-mc','0'],capture_output=True,text=True)
        print(sp,'|',r.stdout.strip().replace('\n',' '))
def cmd_where(*ts):
    import tl
    for a in ts:
        m,s=a.split(':'); T=int(m)*60+float(s); r=tl.inv(T)
        if not r: print(a,'past end'); continue
        sid,st=r; e=tl.SEG[sid]
        ws=[f"{w}@{int(tl.at(sid,t)//60)}:{tl.at(sid,t)%60:04.1f}" for w,t in tl.words(e['src']) if e['start']<=t<=e['end'] and abs(tl.at(sid,t)-T)<6]
        print(f"{a} -> {sid} src {e['src']}@{st:.2f}\n   {' '.join(ws)}")
if __name__=='__main__':
    c=sys.argv[1]; globals()['cmd_'+c](*sys.argv[2:])
