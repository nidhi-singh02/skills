"""Procedural SFX bed (whoosh/pop/stamp/scribble/cash), no samples needed. Low gains: accents, never music. Writes sfx.wav."""
import numpy as np, json, wave, sys
SR=48000; rng=np.random.default_rng(3)
def env(n,a,d): 
    t=np.arange(n)/SR; e=np.minimum(t/a,1)*np.exp(-np.maximum(t-a,0)/d); return e
def lp(x,cut):  # time-varying one-pole lowpass, cut array Hz
    y=np.zeros_like(x); s=0.0
    al=1-np.exp(-2*np.pi*np.asarray(cut)/SR)
    if np.ndim(al)==0: al=np.full(len(x),al)
    for i in range(len(x)): s+=al[i]*(x[i]-s); y[i]=s
    return y
def whoosh():
    n=int(0.7*SR); t=np.arange(n)/SR; x=rng.standard_normal(n)
    cut=300+5000*np.sin(np.pi*np.clip(t/0.7,0,1))**2
    y=lp(x,cut)-lp(x,cut*0.25); e=np.sin(np.pi*np.clip(t/0.7,0,1))**1.6
    return y*e*0.9
def pop():
    n=int(0.12*SR); t=np.arange(n)/SR; f=520*np.exp(-t*18)+260
    y=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*38); return y*0.8
def stamp():
    n=int(0.35*SR); t=np.arange(n)/SR
    y=np.sin(2*np.pi*85*t)*np.exp(-t*16)+0.5*lp(rng.standard_normal(n),1800)*np.exp(-t*45)
    return y*0.9
def scribble():
    n=int(0.6*SR); t=np.arange(n)/SR; x=rng.standard_normal(n)
    y=x-lp(x,2500); y=lp(y,7000); am=0.5+0.5*np.sin(2*np.pi*7*t)**2
    return y*am*np.sin(np.pi*t/0.6)*0.35
def cash():
    n=int(0.4*SR); t=np.arange(n)/SR
    y=(np.sin(2*np.pi*2093*t)+0.6*np.sin(2*np.pi*3136*t))*np.exp(-t*12)
    y2=np.zeros(n); k=int(0.07*SR); y2[k:]=y[:n-k]*0.8
    return (y*0.5+y2*0.5)*0.55
LIB={'whoosh':whoosh(),'pop':pop(),'stamp':stamp(),'scribble':scribble(),'cash':cash()}
GAIN={'whoosh':0.12,'pop':0.10,'stamp':0.18,'scribble':0.09,'cash':0.10}
m=json.load(open('gfx/manifest.json')); N=int((m['total']+1)*SR)
out=np.zeros(N)
for t,k in m['sfx']:
    s=LIB[k]*GAIN[k]; i=int(t*SR)
    if 0<=i<N: out[i:i+len(s)]+=s[:N-i]
st=np.stack([out,out],1); st=np.clip(st,-1,1)
w=wave.open('sfx.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st*32767).astype(np.int16).tobytes()); w.close()
print('sfx ok', len(m['sfx']))
