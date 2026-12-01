"""Find expressive face frames in the creator's own footage (expression > sharpness for CTR).
  python3 face_frames.py raw.mov 1475:1560 1670:1740 --crop 900:900:550:60 --out faces/
--crop is ffmpeg w:h:x:y around the face in your framing (default suits a 1920x1080 talking head).
Makes faces/sheet_N.jpg (200px tiles named <start>_<n>; tile n = start + (n-1)*1.5 s). Pick a curious /
surprised / skeptical frame (eyebrows up, mouth open, looking slightly off-camera). Then:
  ffmpeg -ss <t> -i raw.mov -frames:v 1 -q:v 1 face.jpg  and try ±0.4s around it."""
import sys,os,glob,subprocess,argparse
from PIL import Image,ImageDraw,ImageFont
ap=argparse.ArgumentParser(); ap.add_argument('video'); ap.add_argument('ranges',nargs='+'); ap.add_argument('--crop',default='900:900:510:60'); ap.add_argument('--out',default='faces'); a=ap.parse_args()
os.makedirs(a.out,exist_ok=True)
for r in a.ranges:
    s,e=r.split(':'); subprocess.run(['ffmpeg','-v','error','-ss',s,'-to',e,'-i',a.video,'-vf',f'fps=1/1.5,crop={a.crop},scale=200:200',f'{a.out}/{s}_%03d.jpg'])
fs=sorted(glob.glob(f'{a.out}/*_*.jpg'))
try: F=ImageFont.truetype('/System/Library/Fonts/Menlo.ttc',12)   # macOS system font
except OSError: F=ImageFont.load_default()
for k in range(0,len(fs),80):
    S=Image.new('RGB',(2000,215*8),'white'); d=ImageDraw.Draw(S)
    for i,f in enumerate(fs[k:k+80]):
        S.paste(Image.open(f),((i%10)*200,(i//10)*215)); d.text(((i%10)*200+2,(i//10)*215+200),os.path.basename(f)[:-4],fill='black',font=F)
    S.save(f'{a.out}/sheet_{k//80}.jpg',quality=80); print(f'{a.out}/sheet_{k//80}.jpg')
