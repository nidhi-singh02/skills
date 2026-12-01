"""Person cutout with Apple Vision (macOS). Compiles seg.swift once (or run: swiftc -O seg.swift -o seg).
  python3 cutout.py face.jpg out.png [--box x0,y0,x1,y1] [--sticker]
--box crops first (keep head+shoulders). --sticker adds a 20px off-white border (Riley/Theo sticker look).
Then INSPECT the result on a colored bg: chair/background remnants near the shoulders are common —
remove them by zeroing alpha in a region (numpy) and re-check."""
import sys,os,subprocess,argparse
from PIL import Image,ImageFilter,ImageEnhance
H=os.path.dirname(os.path.abspath(__file__)); B=os.path.join(H,'seg')
if not os.path.exists(B): subprocess.run(['swiftc','-O',os.path.join(H,'seg.swift'),'-o',B],check=True)
ap=argparse.ArgumentParser(); ap.add_argument('inp'); ap.add_argument('out'); ap.add_argument('--box'); ap.add_argument('--sticker',action='store_true'); a=ap.parse_args()
m=a.out+'.mask.png'; subprocess.run([B,a.inp,m],check=True)
s=Image.open(a.inp).convert('RGB'); k=Image.open(m).convert('L')
if a.box: bx=tuple(map(int,a.box.split(','))); s=s.crop(bx); k=k.crop(bx)
s=ImageEnhance.Contrast(s).enhance(1.07); s=ImageEnhance.Color(s).enhance(1.06); s=ImageEnhance.Sharpness(s).enhance(1.25)
c=s.copy(); c.putalpha(k.filter(ImageFilter.GaussianBlur(1.2)))
if a.sticker:
    pad=60; big=Image.new('L',(c.width+2*pad,c.height+2*pad),0); big.paste(k.point(lambda v:255 if v>100 else 0),(pad,pad))
    d=big.filter(ImageFilter.MaxFilter(41)).filter(ImageFilter.GaussianBlur(2)).point(lambda v:255 if v>128 else 0).filter(ImageFilter.GaussianBlur(1))
    st=Image.new('RGBA',big.size,(250,246,238,0)); st.putalpha(d); p=Image.new('RGBA',big.size,(0,0,0,0)); p.paste(c,(pad,pad),c); c=Image.alpha_composite(st,p)
c.save(a.out); os.remove(m); print(a.out,c.size)
