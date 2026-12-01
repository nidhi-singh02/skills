import json,subprocess,os,sys,time
from concurrent.futures import ThreadPoolExecutor
m=json.load(open('manifest.json')); os.makedirs('out',exist_ok=True)  # run from edit/gfx/
names=sys.argv[1].split(',') if len(sys.argv)>1 and sys.argv[1] else [o['name'] for o in m['overlays']]
force='-f' in sys.argv
def run(n):
    src=f'comps/{n}.html'; out=f'out/{n}.mov'; wb=f'out/{n}.webm'
    if not force and os.path.exists(wb) and os.path.getmtime(wb)>os.path.getmtime(src): return n,'skip',0
    t=time.time()
    r=subprocess.run(['npx','--yes','hyperframes','render','.','-c',src,'--format','mov','-o',out,'--quiet','-w','4'],capture_output=True,text=True)
    ok=r.returncode==0 and os.path.exists(out)
    if ok:
        c=subprocess.run(['ffmpeg','-v','error','-y','-i',out,'-c:v','libvpx-vp9','-pix_fmt','yuva420p','-crf','18','-b:v','0','-deadline','good','-cpu-used','4','-row-mt','1','-auto-alt-ref','0',wb]); ok=c.returncode==0; os.remove(out)
    if not ok: open(f'out/{n}.err','w').write(r.stdout[-4000:]+r.stderr[-4000:])
    return n,'ok' if ok else 'FAIL',round(time.time()-t)
with ThreadPoolExecutor(4) as ex:
    for res in ex.map(run,names): print(*res,flush=True)

# DURATION CHECK: a killed/timed-out render can leave a short webm that silently drops the overlay mid-way
bad=[]
for o in m['overlays']:
    wb=f"out/{o['name']}.webm"
    d=subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',wb],capture_output=True,text=True).stdout.strip()
    if not d or abs(float(d)-o['dur'])>0.1: bad.append((o['name'],d,o['dur']))
print('DURATION MISMATCH (delete these webm and re-run):',bad) if bad else print('all overlay durations ok')
