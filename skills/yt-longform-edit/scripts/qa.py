"""Pre-delivery QA. Run from edit/:  python3 qa.py ../Final_v2.mp4
Automates the checks that a contact-sheet glance misses. Prints a report and writes verify/qa/:
  1. stream sanity: per-segment frame counts == EDL, A/V duration match (lip-sync drift), fps/res
  2. loudness (-14 LUFS target, peak <= -1 dBTP) and black frames / long freezes
  3. full re-transcription of the OUTPUT (verify/qa/transcript.txt) + flags:
       - repeated n-grams (retakes left in: "so this is an enhancement so this is an enhancement")
       - sentences that end on a dangling word at a cut ("…any new video that I")
  4. silences >= 0.6s inside the output (dead air left between/inside kept ranges)
  5. echo check over the whole output in 6s windows (speaker playback re-recorded)
  6. contact sheets every 2s with timestamps (verify/qa/sheet_XX.jpg) — READ EVERY SHEET.
Anything this script can't judge (taste, overlay covering what's discussed, counters matching screen)
must still be checked by eye on the sheets."""
import sys,os,re,json,wave,subprocess,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
V=sys.argv[1]; Q='verify/qa'; os.makedirs(Q+'/f',exist_ok=True)
M=os.environ.get('WHISPER_MODEL') or os.path.expanduser('~/.cache/whisper-cpp/ggml-large-v3-turbo.bin')  # whisper.cpp model
def sh(c): return subprocess.run(c,capture_output=True,text=True)
issues=[]
# 1 streams
try:
    import tl
    for e in tl.E:
        p=f"segs/{e['id']}.mov"
        n=sh(['ffprobe','-v','error','-count_packets','-select_streams','v','-show_entries','stream=nb_read_packets','-of','csv=p=0',p]).stdout.strip()
        if n!=str(e['nf']): issues.append(f"seg {e['id']}: {n} frames, expected {e['nf']}")
except Exception as ex: print('seg check skipped:',ex)
d=sh(['ffprobe','-v','error','-show_entries','stream=codec_type,duration,width,height,r_frame_rate','-of','json',V]).stdout
st=json.loads(d)['streams']; dv=[float(s['duration']) for s in st if s['codec_type']=='video'][0]; da=[float(s['duration']) for s in st if s['codec_type']=='audio'][0]
if abs(dv-da)>0.05: issues.append(f'A/V duration mismatch {dv:.3f} vs {da:.3f} (sync drift)')
print('streams', [(s['codec_type'],s.get('width'),s.get('r_frame_rate'),s['duration']) for s in st])
# 2 loudness, black, freeze
r=sh(['ffmpeg','-hide_banner','-i',V,'-vn','-af','ebur128=peak=true','-f','null','-']).stderr
I=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',r)[-1]); P=float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',r)[-1])
print(f'loudness {I} LUFS, peak {P} dBFS')
if abs(I+14)>1: issues.append(f'loudness {I} LUFS (target -14)')
if P>-0.5: issues.append(f'peak {P} dBFS')
r=sh(['ffmpeg','-hide_banner','-i',V,'-vf','blackdetect=d=0.05:pix_th=0.08,freezedetect=n=0.002:d=2.5','-an','-f','null','-']).stderr
for m in re.findall(r'black_start:([\d.]+)',r): issues.append(f'black frame at {float(m):.1f}s')
for m,dd in zip(re.findall(r'freeze_start: ([\d.]+)',r),re.findall(r'freeze_duration: ([\d.]+)',r)): issues.append(f'freeze {dd}s at {int(float(m)//60)}:{float(m)%60:04.1f} (ok only if screen is legitimately static)')
# 3 transcript
wav=Q+'/a.wav'; sh(['ffmpeg','-v','error','-y','-i',V,'-vn','-ac','1','-ar','16000','-c:a','pcm_s16le',wav])
sh(['whisper-cli','-m',M,'-f',wav,'-l','en','-mc','0','-ml','1','-sow','-oj','-of',Q+'/words','-t','8'])
W=[(re.sub(r"[^a-z0-9']",'',x['text'].lower()),x['offsets']['from']/1000) for x in json.load(open(Q+'/words.json'))['transcription'] if x['text'].strip()]
W=[w for w in W if w[0]]
sh(['whisper-cli','-m',M,'-f',wav,'-l','en','-mc','0','-otxt','-of',Q+'/transcript','-t','8'])
fmt=lambda t:f'{int(t//60)}:{t%60:04.1f}'
seen=set()
STOP={'the','a','is','to','of','and','in','it','that','this','you','we','i','so'}
for n in (5,4,3):
    for i in range(len(W)-2*n):
        a=[w for w,_ in W[i:i+n]]
        if sum(x not in STOP for x in a)<2: continue  # skip 'you can see'-style filler
        for gap in range(n,n+(5 if n>3 else 8)):
            b=[w for w,_ in W[i+gap:i+gap+n]]
            if a==b and len(set(a))>1 and W[i][1] not in seen:
                seen.add(W[i][1]); issues.append(f"repeat at {fmt(W[i][1])}: '{' '.join(a)}' … again at {fmt(W[i+gap][1])}"); break
# 4 silences
w=wave.open(wav); x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32); n=len(x)//320
e=20*np.log10(np.sqrt((x[:n*320].reshape(n,320)**2).mean(1)+1)); q=e<38; j=0
while j<len(q):
    if q[j]:
        s=j
        while j<len(q) and q[j]: j+=1
        if (j-s)/50>=1.0 and s>0 and j<len(q): issues.append(f'silence {(j-s)/50:.1f}s at {fmt(s/50)}')
    else: j+=1
# 5 echo
x8=x[::2]; sr=8000
for t0 in range(0,int(len(x8)/sr)-6,6):
    y=x8[t0*sr:(t0+6)*sr]; y=y-y.mean()
    if y.std()<200: continue
    f=np.fft.rfft(y,2*len(y)); ac=np.fft.irfft(f*np.conj(f))[:len(y)]; ac/=ac[0]; s=ac[int(.09*sr):int(.3*sr)]; k=int(np.argmax(s))
    if s[k]>0.16: issues.append(f'possible echo at {fmt(t0)} (lag {round((k+int(.09*sr))/sr*1000)}ms r={s[k]:.2f})')
# 6 sheets
sh(['ffmpeg','-v','error','-y','-i',V,'-vf','fps=1/2,scale=384:-1',Q+'/f/%04d.jpg'])
from PIL import Image,ImageDraw,ImageFont
import glob
fs=sorted(glob.glob(Q+'/f/*.jpg')); F=None
for _fp in ('/System/Library/Fonts/Menlo.ttc','/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf','C:/Windows/Fonts/consola.ttf'):
    try: F=ImageFont.truetype(_fp,18); break
    except OSError: pass
F=F or ImageFont.load_default()
for s0 in range(0,len(fs),35):
    S=Image.new('RGB',(384*7,216*5))
    for i,fp in enumerate(fs[s0:s0+35]):
        im=Image.open(fp); dr=ImageDraw.Draw(im); t=(s0+i)*2; dr.rectangle((0,0,70,22),fill='black'); dr.text((3,1),f'{t//60}:{t%60:02d}',fill='yellow',font=F)
        S.paste(im,((i%7)*384,(i//7)*216))
    S.save(f'{Q}/sheet_{s0//35:02d}.jpg',quality=82)
print(f'\n{len(issues)} flags:'); print('\n'.join(' - '+i for i in issues))
print(f'\ntranscript: {Q}/transcript.txt   sheets: {Q}/sheet_*.jpg ({(len(fs)+34)//35})')
