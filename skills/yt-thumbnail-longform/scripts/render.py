"""Render thumbnail HTML files at 2x (2560x1440) with headless Chrome and build a side-by-side preview.
  python3 render.py t_a.html t_b.html t_c.html --preview preview.png
Each html is 1280x720 CSS px and links ../assets/common.css (copy assets next to it or adjust).
Uses Google Chrome at its default macOS path; set CHROME=/path/to/chrome(ium) to override."""
import sys,os,subprocess,argparse
from PIL import Image
CH=os.environ.get('CHROME','/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')
ap=argparse.ArgumentParser(); ap.add_argument('html',nargs='+'); ap.add_argument('--preview',default='preview.png'); a=ap.parse_args()
ims=[]
for h in a.html:
    out=os.path.splitext(h)[0]+'.jpg'; png=out+'.png'
    subprocess.run([CH,'--headless=new','--disable-gpu','--hide-scrollbars','--allow-file-access-from-files','--force-device-scale-factor=2','--window-size=1280,720',f'--screenshot={os.path.abspath(png)}','file://'+os.path.abspath(h)],capture_output=True)
    im=Image.open(png).convert('RGB'); im.save(out,quality=95); os.remove(png); ims.append(im); print(out,im.size,os.path.getsize(out)//1024,'KB')
S=Image.new('RGB',(1300*len(ims)+20,760),(230,224,214))
for i,im in enumerate(ims): S.paste(im.resize((1280,720),Image.LANCZOS),(20+i*1300,20))
S.save(a.preview); print('preview',a.preview)
