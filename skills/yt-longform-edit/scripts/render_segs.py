"""Per-segment render: source parts (with internal cuts) -> speed -> blur -> zoom -> overlays -> lossless-ish H.264 + PCM.
Run from edit/. Needs edl.json, config.json, gfx/manifest.json (overlays) and gfx/out/<name>.webm (VP9 alpha).
  J=5 python3 render_segs.py            # all (skips existing)
  python3 render_segs.py i1,f9b -f      # force selected
Always verify afterwards: frame count of each seg == tl nf (qa.py does this)."""
import sys,os,json,subprocess
sys.path.insert(0,os.path.dirname(__file__)); import tl
from cfg import C,src_path
from concurrent.futures import ThreadPoolExecutor
CF=C(); OVS=json.load(open('gfx/manifest.json'))['overlays'] if os.path.exists('gfx/manifest.json') else []
FC=tuple(CF.get('face_center',[960,540])); ZOOM={}
for i,s in enumerate(CF.get('face_segments',[])):
    if s in tl.SEG: z=1.0 if i%2==0 else 1.12; ZOOM[s]=[(0,tl.SEG[s]['dur'],z,z,*FC,*FC)]
for s,word,z in CF.get('punch',[]):
    if s not in tl.SEG: continue
    t=tl.w(s,word)-tl.seg_start(s); d=tl.SEG[s]['dur']; b=ZOOM.get(s,[(0,d,1.0,1.0,*FC,*FC)])[0][2]
    ZOOM[s]=[(0,t,b,b,*FC,*FC),(t,t+0.001,b,z,*FC,*FC),(t+0.001,d,z,z,*FC,*FC)]
for s,mv in CF.get('zoom',{}).items(): ZOOM[s]=[tuple(m) for m in mv]
BLUR=CF.get('blur',{}); PATCH=CF.get('audio_patch',{})
def ease(p): return f"if(lt({p},0.5),4*pow({p},3),1-pow(-2*{p}+2,3)/2)"
def zexpr(mv,a,b):
    ex=f"{mv[0][a]}"
    for m in mv:
        if m[b]!=m[a]: ex+=f"+({m[b]}-{m[a]})*({ease(f'clip((on/{tl.FPS}-{m[0]})/{max(m[1]-m[0],0.001)},0,1)')})"
    return ex
def vchain(seg,label):
    parts=[]
    for k,(x,y,w,h) in enumerate(BLUR.get(seg,[])):
        parts.append(f"[{label}]split[bA{k}][bB{k}];[bB{k}]crop={w}:{h}:{x}:{y},boxblur=luma_radius=12:luma_power=4:chroma_radius=6:chroma_power=4[bC{k}];[bA{k}][bC{k}]overlay={x}:{y}[vb{k}]"); label=f'vb{k}'
    mv=ZOOM.get(seg)
    if mv:
        static=all(m[2]==m[3] and m[4]==m[6] and m[5]==m[7] for m in mv) and len({m[2] for m in mv})==1
        if static and mv[0][2]!=1.0:
            z=mv[0][2]; W=2*round(960*z); H=2*round(540*z)
            x=min(max(round(mv[0][4]*z-960),0),W-1920); y=min(max(round(mv[0][5]*z-540),0),H-1080)
            parts.append(f"[{label}]scale={W}:{H}:flags=lanczos,crop=1920:1080:{x}:{y}[vz]"); label='vz'
        elif not static:  # animated: zoompan on 4K upscale (scale/crop with eval=frame produced broken output)
            parts.append(f"[{label}]scale=3840:2160:flags=lanczos,zoompan=z='{zexpr(mv,2,3)}':x='clip(2*({zexpr(mv,4,6)})-iw/zoom/2,0,iw-iw/zoom)':y='clip(2*({zexpr(mv,5,7)})-ih/zoom/2,0,ih-ih/zoom)':d=1:s=1920x1080:fps={tl.FPS}[vz]"); label='vz'
    return parts,label
ORDER=lambda o:(0 if o['name'].startswith('hud') else 2 if o['name'].startswith(('ch','title')) else 1)
def render(e):
    out=f"segs/{e['id']}.mov"
    if os.path.exists(out) and '-f' not in sys.argv: return e['id'],'skip'
    off=e['off']; dur=e['nf']/tl.FPS; P=e['parts']
    ovs=sorted([o for o in OVS if o['start']<off+dur and o['start']+o['dur']>off],key=ORDER)
    cmd=['ffmpeg','-v','error','-y']; pre=[]
    for i,(p0,p1,n0,k) in enumerate(P):
        cmd+=['-ss',f"{p0:.3f}",'-t',f"{p1-p0+0.15:.3f}",'-i',src_path(e['src'])]
        cmd+=['-ss',f"{p0:.3f}",'-t',f"{p1-p0+0.15:.3f}",'-i',PATCH.get(e['src'],src_path(e['src']))]
        d=k/tl.FPS; fd=0.03 if len(P)==1 else 0.015
        SP=e['spd']; pre.append(f"[{2*i}:v]setpts=(PTS-STARTPTS)/{SP},fps={tl.FPS},trim=end_frame={k},setpts=PTS-STARTPTS[pv{i}]")
        pre.append(f"[{2*i+1}:a]aresample=48000,atempo={SP},{'volume=0,' if e.get('mute') else ''}apad,atrim=0:{d:.4f},asetpts=PTS-STARTPTS,afade=t=in:st=0:d={fd},afade=t=out:st={d-fd:.4f}:d={fd}[pa{i}]")
    pre.append(''.join(f"[pv{i}][pa{i}]" for i in range(len(P)))+f"concat=n={len(P)}:v=1:a=1[vcat][acat]")
    NB=2*len(P)
    for o in ovs: cmd+=['-c:v','libvpx-vp9','-ss',f"{max(0,off-o['start']):.4f}",'-i',f"gfx/out/{o['name']}.webm"]  # libvpx decoder keeps alpha
    parts,label=vchain(e['id'],'vcat'); parts=pre+parts
    for k,o in enumerate(ovs):
        parts.append(f"[{k+NB}:v]setpts=PTS-STARTPTS+{max(0,o['start']-off):.4f}/TB[o{k}];[{label}][o{k}]overlay=eof_action=pass:format=auto[ov{k}]"); label=f'ov{k}'
    parts.append(f"[{label}]format=yuv420p[vout]")
    parts.append(f"[acat]apad,atrim=0:{dur:.5f},afade=t=in:st=0:d=0.03,afade=t=out:st={dur-0.03:.4f}:d=0.03[aout]")
    cmd+=['-filter_complex',';'.join(parts),'-map','[vout]','-map','[aout]','-frames:v',str(e['nf']),'-c:v','libx264','-crf','15','-preset','medium','-pix_fmt','yuv420p','-r',str(tl.FPS),'-g','120','-c:a','pcm_s16le','-ar','48000','-ac','2',out]
    r=subprocess.run(cmd,capture_output=True,text=True)
    if r.returncode: open(out+'.err','w').write(' '.join(cmd)+'\n'+r.stderr); return e['id'],'FAIL'
    return e['id'],'ok'
if __name__=='__main__':
    os.makedirs('segs',exist_ok=True)
    only=[a for a in sys.argv[1:] if not a.startswith('-')]
    todo=[e for e in tl.E if not only or e['id'] in only[0].split(',')]
    with ThreadPoolExecutor(int(os.environ.get('J','4'))) as ex:
        for r in ex.map(render,todo): print(*r,flush=True)
