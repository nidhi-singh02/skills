"""Concat segments (stream copy) -> voice chain (HPF, light denoise, presence, de-ess, gentle comp) -> 2-pass loudnorm -14 LUFS -> mix SFX -> mux.
Never re-encodes video."""
import sys,os,json,subprocess,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import tl
# usage: python3 assemble.py ../Final_v1.mp4   (needs segs/*.mov, sfx.wav optional)
out=sys.argv[1]
if not os.path.exists('sfx.wav'):
    subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-i','anullsrc=r=48000:cl=stereo','-t',str(tl.TOTAL+1),'sfx.wav'],check=True)
with open('segs/list.txt','w') as f:
    for e in tl.E: f.write(f"file '{os.path.abspath('segs/'+e['id']+'.mov')}'\n")
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','segs/list.txt','-c','copy','segs/concat.mov'],check=True)
subprocess.run(['ffmpeg','-v','error','-y','-i','segs/concat.mov','-vn','-c:a','pcm_s16le','segs/voice_raw.wav'],check=True)
VOICE="highpass=f=75,afftdn=nf=-50:nr=5,equalizer=f=220:t=q:w=1.1:g=-2,equalizer=f=3200:t=q:w=1.4:g=2.5,highshelf=f=9500:g=1.5,deesser=i=0.35,acompressor=threshold=-22dB:ratio=2.5:attack=8:release=140:makeup=1.5"
SRCV='segs/voice_raw.wav'
if os.path.exists('voice_ref/chain.txt'):   # matched voice chain picked in the A/B preview (see voice_match.py); DeepFilterNet first
    VOICE=open('voice_ref/chain.txt').read().strip()
    subprocess.run(['ffmpeg','-v','error','-y','-i','segs/voice_raw.wav','-ac','1','-ar','48000','segs/voice_mono.wav'],check=True)
    _d=os.path.join(os.path.dirname(os.path.abspath(__file__)),'dfn.py')
    subprocess.run([sys.executable,_d,'segs/voice_mono.wav','segs/voice_dfn.wav',os.environ.get('DFN_ATTEN','18')],check=True); SRCV='segs/voice_dfn.wav'
r=subprocess.run(['ffmpeg','-hide_banner','-y','-i',SRCV,'-af',VOICE+',loudnorm=I=-14:TP=-1.5:LRA=8:print_format=json','-f','null','-'],capture_output=True,text=True)
j=json.loads(re.findall(r'\{[^{}]*\}',r.stderr)[-1])
LN=f"loudnorm=I=-14:TP=-1.5:LRA=8:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true"
fc=f"[0:a]{VOICE},{LN},aresample=48000[v];[1:a]volume=1.0[s];[v][s]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.89:level=false[a]"
subprocess.run(['ffmpeg','-v','error','-y','-i',SRCV,'-i','sfx.wav','-filter_complex',fc,'-map','[a]','-c:a','pcm_s16le','segs/master.wav'],check=True)
subprocess.run(['ffmpeg','-v','error','-y','-i','segs/concat.mov','-i','segs/master.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','320k','-movflags','+faststart','-shortest',out],check=True)
print('done',out)
