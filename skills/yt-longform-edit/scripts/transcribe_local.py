"""Word-level transcription with whisper.cpp (large-v3-turbo, Metal). Use when ElevenLabs Scribe is unavailable.
Writes audio16k/<stem>.wav, wcpp/<stem>.json (raw), transcripts/<stem>.json (Scribe-like words list).
Usage: python3 transcribe_local.py            (all sources in config.json)"""
import os,json,subprocess,sys
sys.path.insert(0,os.path.dirname(__file__)); from cfg import C,src_path,stem
M=os.environ.get('WHISPER_MODEL') or os.path.expanduser('~/.cache/whisper-cpp/ggml-large-v3-turbo.bin')  # whisper.cpp model
if not os.path.exists(M):
    os.makedirs(os.path.dirname(M),exist_ok=True)
    subprocess.run(['curl','-sL','-o',M,'https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-large-v3-turbo.bin'],check=True)
for d in ('audio16k','wcpp','transcripts'): os.makedirs(d,exist_ok=True)
for k in C()['sources']:
    s=stem(k); wav=f'audio16k/{s}.wav'; js=f'wcpp/{s}.json'
    if not os.path.exists(wav): subprocess.run(['ffmpeg','-v','error','-y','-i',src_path(k),'-vn','-ac','1','-ar','16000','-c:a','pcm_s16le',wav],check=True)
    if not os.path.exists(js):
        # -mc 0 = no cross-window context; prevents the hallucination loops ("I'll wait for it to cook" x100)
        subprocess.run(['whisper-cli','-m',M,'-f',wav,'-l','en','-ml','1','-sow','-oj','-of',js[:-5],'--dtw','large.v3.turbo','-t','8','-mc','0','-et','2.0','-lpt','-0.8'],capture_output=True)
    d=json.load(open(js)); words=[]
    for seg in d['transcription']:
        t=seg['text'].strip()
        if not t: continue
        a=seg['offsets']['from']/1000; b=seg['offsets']['to']/1000
        if b-a>1.0: a=b-(0.6 if len(t)<8 else 0.9)
        if words and words[-1]['end']<a: words.append({'type':'spacing','text':' ','start':words[-1]['end'],'end':a,'speaker_id':'S0'})
        words.append({'type':'word','text':t,'start':round(a,3),'end':round(b,3),'speaker_id':'S0'})
    json.dump({'words':words},open(f'transcripts/{s}.json','w')); print(k,s,len(words))
