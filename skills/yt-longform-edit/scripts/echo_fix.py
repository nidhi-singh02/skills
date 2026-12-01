"""Replace speaker-echo audio while a previously rendered video plays back on screen.
When the creator plays a clip on their laptop while recording, the mic hears speaker + room (echo ~100-200ms).
If the clean file exists, align it to the room recording by cross-correlation and splice it in.
  python3 echo_fix.py C clean.mp4 597.2:614.2 693.5:707 ...   -> writes audio_fix/<C>_patched.wav
Then set config.json "audio_patch": {"C": "audio_fix/C_patched.wav"}.
Check for echo first:  python3 echo_fix.py --detect C 600 608   (autocorr peak 0.1-0.25 at 120-200ms = echo)"""
import sys,os,wave,subprocess,numpy as np
sys.path.insert(0,os.path.dirname(__file__)); from cfg import src_path
os.makedirs('audio_fix',exist_ok=True); os.makedirs('verify',exist_ok=True)
def load(path,sr,ch):
    p=f'verify/_tmp_{abs(hash((path,sr,ch)))}.wav'
    if not os.path.exists(p): subprocess.run(['ffmpeg','-v','error','-y','-i',path,'-vn','-ac',str(ch),'-ar',str(sr),'-c:a','pcm_s16le',p],check=True)
    w=wave.open(p); return np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,ch).astype(np.float32)
if sys.argv[1]=='--detect':
    k,a,b=sys.argv[2],float(sys.argv[3]),float(sys.argv[4]); x=load(src_path(k),8000,1)[int(a*8000):int(b*8000),0]; x-=x.mean()
    f=np.fft.rfft(x,2*len(x)); ac=np.fft.irfft(f*np.conj(f))[:len(x)]; ac/=ac[0]
    s=ac[240:4800]; i=int(np.argmax(s)); print(f'peak {round((i+240)/8):.0f} ms  r={s[i]:.2f}'); sys.exit()
k,clean=sys.argv[1],sys.argv[2]; SR=48000
C=load(src_path(k),SR,2); R=load(clean,SR,2); c8=C[::6,0]; r8=R[::6,0]; out=C.copy(); fd=int(0.04*SR)
for spec in sys.argv[3:]:
    a,b=map(float,spec.split(':')); x=c8[int(a*8000):int(b*8000)]
    N=1<<int(np.ceil(np.log2(len(r8)+len(x)))); cc=np.fft.irfft(np.fft.rfft(r8,N)*np.conj(np.fft.rfft(x,N)),N)[:len(r8)]
    j=int(np.argmax(cc)); seg=r8[j:j+len(x)]; score=np.dot(seg,x)/np.sqrt(np.dot(seg,seg)*np.dot(x,x)+1)
    off=j/8000-a; print(spec,'offset',round(off,3),'match',round(score,2), '(<0.7: wrong window/clip — narrow it)')
    i0,i1=int(a*SR),int(b*SR); j0=int((a+off)*SR); cl=R[j0:j0+(i1-i0)]; cl=cl*(C[i0:i1].std()/(cl.std()+1e-6)*0.92)
    ramp=np.ones(i1-i0); ramp[:fd]=np.linspace(0,1,fd); ramp[-fd:]=np.linspace(1,0,fd)
    out[i0:i1]=C[i0:i1]*(1-ramp[:,None])+cl*ramp[:,None]
w=wave.open(f'audio_fix/{k}_patched.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.clip(out,-32768,32767).astype(np.int16).tobytes()); w.close(); print('wrote',f'audio_fix/{k}_patched.wav')
