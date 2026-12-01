# Graphics system (assets/gfx)

base.py: `page(cid,dur,body,css,js)` HyperFrames standalone page (fonts InstrSerif/Manr/JBM/Cav, tokens --paper #F3EDE2, --ink #1F1C18, --red #DE4A2C, --mustard #E6B23E, --olive). Paper grain. `.tape` is display:none (tape strips looked cheap on a real edit; re-enable in base.py if you want them).
GSAP comes from a pinned CDN URL (`GSAP_CDN` in base.py); drop `gsap.min.js` into `gfx/assets/` to render offline.
comps.py components (all take name, dur, …, write comps/<name>.html, return dur):
- chapter(num,title,sub) full-screen card with chapter index
- title_card() hook title ("I gave X one job…" + hand line)
- note(x,y,w,html,hand=,size=) paper card; chip(x,y,text,dark=) pill; stamp(x,y,text,rot,size) red rubber stamp
- circle_note(cx,cy,rx,ry,label,lx,ly,arrow=) hand-drawn circle + label
- list_card(x,y,w,kicker,title,items[(t,html,'dot'|'x'|'ok')],cols=) items reveal on word times
- bar_card(...) animated bar chart; icon_grid(items[(t,icon,label)]); moe(...) param grid
- plug(t_ind,t_email) consulting/sponsor card (kicker, title, `plug_tags` chips and `contact_email` from project.json); flow(...) 3-node diagram; effort(...) mapping table
- prompt_card(lines); lower_third(kick,title,sub); hud(events[(t,field,value)],hide) spend/version/run ticker
- eta(items) crossed-out ETAs; flaws(items) accumulating review chips; receipt(lines,total_t); quote(html,sub) bottom banner
- loop(...) v5→v6→v7; end_card(t_sub,t_week) (tagline = project.json `end_tagline`); broll(clip,x,y,w,h,label) framed video clip (clips/<file> cut from source via manifest 'clips'); vs_strip(items) bottom strip
All video-specific text (product, chapter list, title card, flow nodes, receipt, plug card + contact email) comes from `gfx/project.json`; see `project.example.json`. Never hardcode a project's numbers or anyone's contact details in comps.py / ink.py.

plan.py pattern:
```python
import sys,os,json; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE,os.environ.get('YTLF_SCRIPTS') or os.path.join(HERE,'..','sc')]  # skill scripts/ (env var or copy at edit/sc/)
os.chdir(os.path.dirname(HERE))  # tl.py reads edl.json/config.json from edit/
import tl; from comps import *
OV=[];SFX=[];CLIPS=[]
def add(name,start,fn,*a,sfx=None,**k):
    d=fn(name,*a,**k); OV.append(dict(name=name,start=round(start,3),dur=round(d,3)))
    if sfx: SFX.append((start+(sfx[1] or 0),sfx[0]))
b=tl.seg_start('f1')+2.7
add('f_spec',b,list_card,tl.seg_end('f1')-b,40,120,600,'Spec sheet','Model X',[(tl.w('f1','million')-b,'<b>1M</b> context','dot')])
json.dump(dict(overlays=OV,sfx=sorted(SFX),clips=CLIPS,total=tl.TOTAL),open(os.path.join(HERE,'manifest.json'),'w'))
```
Times inside a component are relative to its start. Card in-anim ~0.55s: start a card ≈0.6s before the first payoff word. Keep cards off the face bubble and off the content being discussed. Visual check: render one frame of overlay over base frame before the full render.

Zoom moves (config.json "zoom"): list of [t0,t1,z0,z1,cx0,cy0,cx1,cy1] seg-relative seconds, source-pixel centers. Ease in ~1s, hold, ease out ~0.7s before seg end. Face segs: alternate 1.0/1.12 static punch for cut variety.

## ink.py (built on an Inkling 2 Mini vs Qwen comparison edit; palette-token based, reusable)
All write comps/<name>.html and return dur; colours come from base.py tokens (--red = accent, --mustard = second colour, --hl = highlighter).
- chapter(num,title,sub) — graph-paper card, big italic number, hand-drawn underline, **progress rail of all chapters** (from project.json `chapters`, else the CHAPTERS default in ink.py) so viewers see what's coming
- title_card() — "Same prompt. New model." style A-vs-B cards + "?" (edit text inside for each video)
- lower(kick,title,sub,x,y) — name lower third
- browser(img,url,x,y,w,h,s0,s1,rot,zoom) — website b-roll in a paper browser frame, scrolling page image (assets/pages/*.jpg, 1440 wide)
- cutaway(hole,inner_html,inner_js) — full paper cutaway with a rounded **window for the face bubble** (HOLE_BR / HOLE_TM measured for browser and terminal recordings on one setup; re-measure per project)
  - loop_diagram, prompt_stack, ctx_bar, cache_diagram, reasons, harness, skills_folder, prompt_quote, three_sites — built on cutaway (diagrams for architecture, prompt size, context window, cache, recap list, harness compare, folder trick, big prompt quote, 3 websites)
- spec(x,y,w,kick,title,rows[(t,label,value)],note) — list card, rows tick in on words
- circles(items[(t,cx,cy,rx,ry)],label,lx,ly,t_label) — hand-drawn circles on a chart/number
- chips(items[(t,x,y,text,style)]) — pill chips (styles '', g, b, p); used for running scorecards and "▶▶ 3×" fast-forward tags
- handnote(x,y,text) — Caveat note on a paper scrap
- counter(x,y,kick,t0,t1,v1,unit,sub) — number that counts up (e.g. "103 s to first answer")
- photo(img,x,y,w,h,crop,cap,circ) — still from footage as a photo card (+ optional circles)
- clipcard(clip,x,y,w,h,cap) — framed video clip (gfx/clips/*.mp4) e.g. side-by-side gameplay of two models
- plug(t_email,x,y) — consulting/sponsor card (text + `contact_email` from project.json, placeholder `{{YOUR_EMAIL}}`); tag(...) — small "Experiment 01" lab tag; endcard(t_sub) — "Don't trust the chart. Test it yourself." + subscribe
- preview.py name:offset … — renders the overlay and composites one frame over the real source frame → verify/prev/ (do this for ~20 overlays before the full render)
