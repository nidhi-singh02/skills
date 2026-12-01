"""DeepFilterNet3 denoise (pip install deepfilternet torchaudio; shim below handles new torchaudio). Usage: dfn.py in.wav(48k) out.wav [atten_db=24]"""
import sys,types,wave,numpy as np
m=types.ModuleType('torchaudio.backend'); c=types.ModuleType('torchaudio.backend.common'); c.AudioMetaData=object
sys.modules['torchaudio.backend']=m; sys.modules['torchaudio.backend.common']=c
import torch
from df.enhance import enhance, init_df
inp,out,atten=sys.argv[1],sys.argv[2],float(sys.argv[3]) if len(sys.argv)>3 else 100
model,state,_=init_df()
w=wave.open(inp); ch=w.getnchannels(); sr=w.getframerate(); x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
x=x.reshape(-1,ch).mean(1); assert sr==state.sr(), (sr,state.sr())
y=enhance(model,state,torch.from_numpy(x)[None],atten_lim_db=atten)[0].numpy()
o=wave.open(out,'wb'); o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr); o.writeframes((np.clip(y,-1,1)*32767).astype(np.int16).tobytes()); o.close(); print('ok',len(y)/sr)
