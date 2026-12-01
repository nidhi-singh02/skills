"""preview.py name:offset ... -> verify/prev/<name>.jpg composite of overlay frame over source frame at that output time"""
import sys,os,json,subprocess
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from tm import *
os.chdir(HERE); os.makedirs('out',exist_ok=True)
m={o['name']:o for o in json.load(open('manifest.json'))['overlays']}
SRC=json.load(open('../config.json'))['sources']
os.makedirs('../verify/prev',exist_ok=True)
for spec in sys.argv[1:]:
    n,off=spec.split(':'); off=float(off); o=m[n]
    if not os.path.exists(f'out/{n}.webm'):
        subprocess.run(['npx','--yes','hyperframes','render','.','-c',f'comps/{n}.html','--format','mov','-o',f'out/{n}.mov','--quiet','-w','4'],capture_output=True)
        subprocess.run(['ffmpeg','-v','error','-y','-i',f'out/{n}.mov','-c:v','libvpx-vp9','-pix_fmt','yuva420p','-crf','18','-b:v','0','-deadline','good','-cpu-used','4','-row-mt','1','-auto-alt-ref','0',f'out/{n}.webm']); os.remove(f'out/{n}.mov')
    T0=o['start']+off; sid,st=tl.inv(T0); e=tl.SEG[sid]
    src=os.path.join('..',SRC[e['src']])
    subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{st:.3f}','-i',src,'-c:v','libvpx-vp9','-ss',f'{off:.3f}','-i',f'out/{n}.webm','-filter_complex','[0:v][1:v]overlay=format=auto,scale=960:-1','-frames:v','1',f'../verify/prev/{n}_{off}.jpg'])
    print(n,off,'->',sid,round(st,2))
