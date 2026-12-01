"""Match a voice to a reference YouTube video's tonal balance.
  yt-dlp -f bestaudio -x --audio-format wav -o voice_ref/ref.%(ext)s <url>
  python3 voice_match.py voice_ref/ref.wav segs/voice_raw.wav   -> voice_ref/chain.txt (ffmpeg -af chain, pre-loudnorm)
Compares long-term average spectrum (speech frames only, 1/3-oct bands, normalised at 1 kHz), builds a firequalizer
(clamped ±8 dB; never boosts bands the mic didn't capture by more than +5) + de-esser + 2-stage compression.
Then make 20s A/B previews (current vs enhanced vs stronger) with the same picture and let the creator choose before the full render."""
import numpy as np,wave,subprocess,sys,os
def load(p,a=0,dur=None):
    t='voice_ref/_m.wav'; os.makedirs('voice_ref',exist_ok=True)
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(a)]+(['-t',str(dur)] if dur else [])+['-i',p,'-ac','1','-ar','48000','-c:a','pcm_s16le',t])
    w=wave.open(t); return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float64)/32768
B=[63,100,160,250,400,630,1000,1600,2500,4000,6300,10000,14000]
def ltas(x):
    n=4096;h=2048;win=np.hanning(n); fr=np.array([x[i:i+n]*win for i in range(0,len(x)-n,h)])
    rms=np.sqrt((fr**2).mean(1)); fr=fr[rms>np.percentile(rms,50)]
    P=(np.abs(np.fft.rfft(fr,axis=1))**2).mean(0); f=np.fft.rfftfreq(n,1/48000)
    d=np.array([10*np.log10(P[(f>=b/1.26)&(f<b*1.26)].mean()+1e-20) for b in B]); return d-d[B.index(1000)]
ref=ltas(load(sys.argv[1],120,300)); ours=ltas(load(sys.argv[2],30,300))
g=np.clip(ref-ours,-8,8); g[0]=min(g[0],2); g[1]=min(g[1],5); g[-2]=min(g[-2],5); g[-1]=min(g[-1],3)
print('ref ',np.round(ref).tolist()); print('ours',np.round(ours).tolist()); print('gain',np.round(g,1).tolist())
eq="firequalizer=gain_entry='"+';'.join(f'entry({b},{x:.1f})' for b,x in zip(B,g))+"'"
open('voice_ref/chain.txt','w').write(f"highpass=f=70,{eq},deesser=i=0.4:m=0.5:f=0.5,acompressor=threshold=-24dB:ratio=3:attack=5:release=120:makeup=2,acompressor=threshold=-12dB:ratio=6:attack=1:release=60")
print('wrote voice_ref/chain.txt')
