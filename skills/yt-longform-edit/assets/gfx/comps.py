from base import *
import json,os
# Per-project text lives in gfx/project.json (next to plan.py). Nothing video-specific is hardcoded here.
_PJ=os.path.join(os.path.dirname(os.path.abspath(__file__)),'project.json')
P=dict(product='Product X', series_tag='PRODUCT X · REAL-WORLD TEST',
       chapters=[['01','Intro'],['02','The setup'],['03','The cost'],['04','The process'],['05','The result'],['06','The bill'],['07','Verdict']],
       title_l1='I gave <span class="it">Product X</span>', title_l2='one job: ', title_l2_ul='do the task.', title_hand='was it worth it?',
       flow=[['Claude Code','the harness',['skills','MCP servers']],['OpenRouter','API gateway',['$10 credits']],['Product X','high reasoning effort',[]]],
       effort_label='Product X runs',
       receipt_title='One task', receipt_sub='edited by model · via gateway', receipt_total='$0.00', receipt_note='final cost',
       # plug card (consulting / sponsor) — set these in project.json; never hardcode contact details here
       plug_kicker='Work with me', plug_title='Not sure where AI fits in <span class="it">your</span> business?',
       plug_tags=[], contact_email='{{YOUR_EMAIL}}', plug_note="drop me an email — link's in the description too",
       end_tagline='New videos every week.')
if os.path.exists(_PJ): P.update(json.load(open(_PJ)))

CH_LIST=[tuple(c) for c in P['chapters']]
ENTER="back.out(1.5)"
def card_js(sel,t_in,t_out,dy=26,rot=2):
    return (f"tl.fromTo('{sel}',{{opacity:0,y:{dy},rotation:'+={rot}'}},{{opacity:1,y:0,rotation:'-={rot}',duration:.55,ease:'{ENTER}'}},{t_in:.3f});"
            f"tl.to('{sel}',{{opacity:0,y:-18,duration:.35,ease:'power2.in'}},{t_out:.3f});")
def pop(sel,t,dur=.4,frm='{opacity:0,y:14}'):
    return f"tl.fromTo('{sel}',{frm},{{opacity:1,y:0,duration:{dur},ease:'power3.out'}},{t:.3f});"

# ---------- chapter card
def chapter(name,num,title,sub,dur=2.6):
    DOT='<span style="width:10px;height:10px;border-radius:50%;background:var(--red);display:inline-block;margin-left:6px"></span>'
    idx=''
    for n,t in CH_LIST:
        col='var(--ink)' if n==num else 'rgba(31,28,24,.32)'
        idx+=f"<div style='display:flex;gap:18px;align-items:baseline;margin:7px 0;color:{col}'><span class='mono' style='font-size:18px;width:30px'>{n}</span><span class='serif' style='font-size:30px'>{t}</span>{DOT if n==num else ''}</div>"
    body=f"""<div id="pn" class="abs paper" style="inset:0;">
  <div id="k" class="abs kicker" style="left:150px;top:150px">Chapter {num}</div>
  <div id="num" class="abs serif it" style="left:140px;top:205px;font-size:300px;line-height:1">{num}</div>
  <div class="abs" style="left:150px;top:560px;width:1100px">
    <div id="tt" class="serif" style="font-size:132px;line-height:.98">{title}</div>
    <div id="rl" class="rule" style="width:1000px;margin:34px 0 26px;transform-origin:left"></div>
    <div id="sb" class="hand" style="font-size:52px;color:var(--muted)">{sub}</div></div>
  <div id="ix" class="abs" style="right:150px;top:300px;width:420px">{idx}</div>
  <div class="abs mono" style="right:150px;top:158px;font-size:20px;color:var(--muted);letter-spacing:.1em">{P['series_tag']}</div>
</div>"""
    js=f"""tl.fromTo('#pn',{{clipPath:'inset(100% 0 0 0)'}},{{clipPath:'inset(0% 0 0 0)',duration:.55,ease:'power4.inOut'}},0);
tl.fromTo('#num',{{yPercent:40,opacity:0}},{{yPercent:0,opacity:1,duration:.6,ease:'power3.out'}},.3);
tl.fromTo('#k',{{opacity:0,x:-20}},{{opacity:1,x:0,duration:.4}},.35);
tl.fromTo('#tt',{{yPercent:30,opacity:0}},{{yPercent:0,opacity:1,duration:.6,ease:'power3.out'}},.42);
tl.fromTo('#rl',{{scaleX:0}},{{scaleX:1,duration:.7,ease:'power3.inOut'}},.5);
tl.fromTo('#sb',{{opacity:0,y:12}},{{opacity:1,y:0,duration:.45}},.75);
tl.fromTo('#ix',{{opacity:0,x:30}},{{opacity:1,x:0,duration:.5,ease:'power3.out'}},.55);
tl.to('#pn',{{clipPath:'inset(0 0 100% 0)',duration:.5,ease:'power4.inOut'}},{dur-0.5:.3f});"""
    write(name,page(name,dur,body,'',js)); return dur

# ---------- title card after cold open
def title_card(name,dur=2.9):
    body=f"""<div id="pn" class="abs paper" style="inset:0">
 <div class="abs" style="left:0;right:0;top:300px;text-align:center">
  <div id="k" class="kicker">A real-world test · not a benchmark</div>
  <div id="l1" class="serif" style="font-size:120px;line-height:1.02;margin-top:40px">{P['title_l1']}</div>
  <div id="l2" class="serif" style="font-size:120px;line-height:1.02">{P['title_l2']}<span style="position:relative;display:inline-block">{P['title_l2_ul']}<svg id="ul" class="abs" style="left:-10px;top:96px;overflow:visible" width="560" height="40"><path class="mk" d="M5,18 C120,8 300,26 550,12" /></svg></span></div>
  <div id="h" class="hand" style="font-size:54px;color:var(--muted);margin-top:46px">{P['title_hand']}</div>
 </div></div>"""
    js=f"""tl.fromTo('#pn',{{clipPath:'inset(100% 0 0 0)'}},{{clipPath:'inset(0% 0 0 0)',duration:.5,ease:'power4.inOut'}},0);
tl.fromTo('#k',{{opacity:0}},{{opacity:1,duration:.4}},.3);
tl.fromTo('#l1',{{opacity:0,y:30}},{{opacity:1,y:0,duration:.55,ease:'power3.out'}},.35);
tl.fromTo('#l2',{{opacity:0,y:30}},{{opacity:1,y:0,duration:.55,ease:'power3.out'}},.55);
tl.fromTo('#ul path',{{strokeDasharray:600,strokeDashoffset:600}},{{strokeDashoffset:0,duration:.5,ease:'power2.inOut'}},1.0);
tl.fromTo('#h',{{opacity:0,rotation:-2}},{{opacity:1,rotation:0,duration:.4}},1.35);
tl.to('#pn',{{clipPath:'inset(0 0 100% 0)',duration:.5,ease:'power4.inOut'}},{dur-0.5:.3f});"""
    write(name,page(name,dur,body,'',js)); return dur

# ---------- generic sticky note / callout
def note(name,dur,x,y,w,html,rot=-2,t_in=0,hand=False,tape=True,size=40):
    fam='hand' if hand else 'serif'
    body=f"""<div id="c" class="abs card paper" style="left:{x}px;top:{y}px;width:{w}px;transform:rotate({rot}deg)">{'<div class="tape"></div>' if tape else ''}
<div class="{fam}" style="font-size:{size}px;line-height:1.08">{html}</div></div>"""
    js=card_js('#c',t_in,dur-0.4)
    write(name,page(name,dur,body,'',js)); return dur

def chip(name,dur,x,y,text,t_in=0,dark=True):
    st='' if dark else 'background:var(--red);'
    body=f"""<div id="c" class="abs" style="left:{x}px;top:{y}px"><div class="chip" style="font-size:24px;padding:13px 22px;{st}box-shadow:0 14px 30px -10px rgba(0,0,0,.6)">{text}</div></div>"""
    js=f"tl.fromTo('#c',{{opacity:0,scale:.7}},{{opacity:1,scale:1,duration:.45,ease:'back.out(2)'}},{t_in:.3f});tl.to('#c',{{opacity:0,duration:.3}},{dur-0.35:.3f});"
    write(name,page(name,dur,body,'',js)); return dur

def stamp(name,dur,x,y,text,rot=-8,t_in=0,size=86,sub=''):
    body=f"""<div id="s" class="abs" style="left:{x}px;top:{y}px;transform:rotate({rot}deg)">
<div style="border:7px solid var(--red);border-radius:14px;padding:10px 30px 6px;color:var(--red);background:rgba(243,237,226,.10);font-family:'Manr';font-weight:800;font-size:{size}px;letter-spacing:.06em;line-height:1;text-transform:uppercase;mix-blend-mode:normal;box-shadow:0 0 0 3px rgba(222,74,44,.25) inset;text-shadow:0 2px 12px rgba(0,0,0,.25)">{text}</div>
{f'<div class="hand" style="color:#fff;font-size:44px;margin-top:10px;text-shadow:0 2px 10px rgba(0,0,0,.7)">{sub}</div>' if sub else ''}</div>"""
    js=f"tl.fromTo('#s',{{opacity:0,scale:1.9}},{{opacity:1,scale:1,duration:.28,ease:'power4.in'}},{t_in:.3f});tl.fromTo('#s',{{x:-4}},{{x:0,duration:.25,ease:'elastic.out(2,.3)'}},{t_in+0.28:.3f});tl.to('#s',{{opacity:0,duration:.3}},{dur-0.35:.3f});"
    write(name,page(name,dur,body,'',js)); return dur

def circle_note(name,dur,cx,cy,rx,ry,label,lx,ly,t_in=0,seed=3,arrow=None,lsize=50,lcolor='#fff'):
    d=scribble_ellipse(cx,cy,rx,ry,seed)
    ar=''
    if arrow:
        (ax0,ay0,ax1,ay1)=arrow
        ar=f'<path class="mk ar" d="M{ax0},{ay0} Q{(ax0+ax1)/2+30},{(ay0+ay1)/2-40} {ax1},{ay1}"/><path class="mk ar2" d="M{ax1-22},{ay1-6} L{ax1},{ay1} L{ax1-6},{ay1-24}"/>'
    body=f"""<svg class="abs" style="inset:0" width="1920" height="1080"><path id="e" class="mk" d="{d}" style="stroke-width:7"/>{ar}</svg>
<div id="l" class="abs paper hand" style="left:{lx}px;top:{ly}px;font-size:{lsize}px;color:var(--ink);white-space:nowrap;padding:6px 20px 8px;border-radius:8px;box-shadow:0 14px 30px -10px rgba(0,0,0,.55);transform:rotate(-2deg)">{label}</div>"""
    js=(f"tl.fromTo('#e',{{strokeDasharray:3000,strokeDashoffset:3000}},{{strokeDashoffset:0,duration:.7,ease:'power2.inOut'}},{t_in:.3f});"
        +(f"tl.fromTo('.ar',{{strokeDasharray:400,strokeDashoffset:400}},{{strokeDashoffset:0,duration:.35}},{t_in+0.6:.3f});tl.fromTo('.ar2',{{opacity:0}},{{opacity:1,duration:.1}},{t_in+0.9:.3f});" if arrow else '')
        +f"tl.fromTo('#l',{{opacity:0,y:10}},{{opacity:1,y:0,duration:.35}},{t_in+0.65:.3f});"
        +f"tl.to(['svg','#l'],{{opacity:0,duration:.3}},{dur-0.35:.3f});")
    write(name,page(name,dur,body,'',js)); return dur

# ---------- list card (items revealed at times)
def list_card(name,dur,x,y,w,kicker,title,items,rot=-1.2,t_in=0,title_size=58,cols=1):
    """items: list of (t, html, kind) kind in '', 'x','ok','dot'"""
    rows=''
    for i,(t,h,k) in enumerate(items):
        mark={'x':'<span class="mk-x">✕</span>','ok':'<span class="mk-ok">✓</span>','dot':'<span class="mk-dot"></span>','':''}[k]
        rows+=f'<div id="r{i}" class="row">{mark}<div>{h}</div></div>'
    css=""".row{display:flex;gap:16px;align-items:flex-start;font-family:'Manr';font-weight:600;font-size:29px;line-height:1.22;padding:13px 0;border-top:1.5px dashed var(--line)}
.row b{font-family:'JBM';font-weight:400;color:var(--red)} .row small{display:block;font-weight:500;font-size:22px;color:var(--muted)}
.mk-x{color:var(--red);font-weight:800;font-size:30px;width:30px}.mk-ok{color:var(--olive);font-weight:800;font-size:30px;width:30px}.mk-dot{width:12px;height:12px;border-radius:50%;background:var(--red);margin-top:12px;flex:none}"""
    body=f"""<div id="c" class="abs card paper" style="left:{x}px;top:{y}px;width:{w}px;transform:rotate({rot}deg)"><div class="tape"></div>
<div class="kicker">{kicker}</div><div class="serif" style="font-size:{title_size}px;line-height:1;margin:10px 0 18px">{title}</div><div style="display:grid;grid-template-columns:repeat({cols},1fr);column-gap:34px">{rows}</div></div>"""
    t_in=max(t_in,min(t for t,h,k in items)-0.7)
    js=card_js('#c',t_in,dur-0.4)+''.join(pop(f'#r{i}',t) for i,(t,h,k) in enumerate(items))
    write(name,page(name,dur,body,css,js)); return dur

# ---------- bar chart card
def bar_card(name,dur,x,y,w,kicker,title,bars,maxv,unit_fmt,t_in=0,notes=(),horizontal=True,rot=-1):
    """bars: list of (t,label,value,color,valtext)"""
    rows=''
    for i,(t,lab,v,col,vt) in enumerate(bars):
        pct=max(1.5,100*v/maxv)
        rows+=f"""<div id="b{i}" style="margin:18px 0"><div style="display:flex;justify-content:space-between;font-family:'Manr';font-weight:700;font-size:25px"><span>{lab}</span><span class="mono" style="font-weight:400;color:{col}">{vt}</span></div>
<div style="height:30px;background:rgba(31,28,24,.07);border-radius:6px;margin-top:8px;overflow:hidden"><div class="fill" style="width:{pct:.1f}%;height:100%;background:{col};border-radius:6px;transform-origin:left"></div></div></div>"""
    nts=''.join(f'<div id="n{i}" class="hand" style="font-size:40px;color:var(--red);margin-top:8px">{h}</div>' for i,(t,h) in enumerate(notes))
    body=f"""<div id="c" class="abs card paper" style="left:{x}px;top:{y}px;width:{w}px;transform:rotate({rot}deg)"><div class="tape"></div>
<div class="kicker">{kicker}</div><div class="serif" style="font-size:54px;line-height:1;margin:10px 0 6px">{title}</div>{rows}{nts}</div>"""
    js=card_js('#c',t_in,dur-0.4)
    for i,(t,lab,v,col,vt) in enumerate(bars):
        js+=f"tl.fromTo('#b{i}',{{opacity:0}},{{opacity:1,duration:.25}},{t:.3f});tl.fromTo('#b{i} .fill',{{scaleX:0}},{{scaleX:1,duration:.8,ease:'power3.out'}},{t:.3f});"
    for i,(t,h) in enumerate(notes): js+=pop(f'#n{i}',t)
    write(name,page(name,dur,body,'',js)); return dur

# ---------- icons (simple line icons, 48px viewbox)
ICONS={
'cube':'<path d="M24 4 L42 14 L42 34 L24 44 L6 34 L6 14 Z M6 14 L24 24 L42 14 M24 24 L24 44"/>',
'pen':'<path d="M8 40 L12 28 L32 8 L40 16 L20 36 Z M28 12 L36 20 M8 40 L20 36"/>',
'game':'<path d="M10 16 H38 A8 8 0 0 1 46 24 V30 A8 8 0 0 1 32 34 L28 30 H20 L16 34 A8 8 0 0 1 2 30 V24 A8 8 0 0 1 10 16 Z M12 21 V29 M8 25 H16"/><circle cx="34" cy="23" r="1.8"/><circle cx="38" cy="28" r="1.8"/>',
'factory':'<path d="M4 42 V22 L16 28 V22 L28 28 V10 H36 V42 Z M4 42 H44 M40 42 V18"/>',
'chart':'<path d="M6 42 H44 M10 36 L20 24 L28 30 L42 12 M34 12 H42 V20"/>',
'law':'<path d="M24 6 V42 M14 42 H34 M8 14 H40 M12 14 L6 28 H18 Z M36 14 L30 28 H42 Z"/>',
'heart':'<path d="M24 41 C10 31 4 24 4 16 A9 9 0 0 1 24 12 A9 9 0 0 1 44 16 C44 24 38 31 24 41 Z M10 24 H18 L21 18 L26 30 L29 24 H38"/>',
'flask':'<path d="M18 6 H30 M20 6 V18 L8 40 A3 3 0 0 0 11 44 H37 A3 3 0 0 0 40 40 L28 18 V6 M13 32 H35"/>',
}
def icon(k,size=58,col='var(--ink)'):
    return f'<svg width="{size}" height="{size}" viewBox="0 0 48 48" style="fill:none;stroke:{col};stroke-width:2.6;stroke-linecap:round;stroke-linejoin:round">{ICONS[k]}</svg>'
def icon_grid(name,dur,x,y,items,t_in=0):
    tiles=''.join(f'<div id="t{i}" class="tile">{icon(k)}<div>{lab}</div></div>' for i,(t,k,lab) in enumerate(items))
    css=""".grid{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:16px}.tile{background:rgba(255,255,255,.55);border:1.5px solid var(--line);border-radius:12px;padding:16px 16px 14px;display:flex;flex-direction:column;gap:10px;font-family:'Manr';font-weight:700;font-size:22px}"""
    body=f"""<div id="c" class="abs card paper" style="left:{x}px;top:{y}px;width:540px;transform:rotate(-1deg)"><div class="tape"></div>
<div class="kicker">Built for</div><div class="serif" style="font-size:54px;line-height:1;margin-top:8px">real work, <span class="it">not chat</span></div><div class="grid">{tiles}</div></div>"""
    js=card_js('#c',t_in,dur-0.4)+''.join(f"tl.fromTo('#t{i}',{{opacity:0,scale:.8}},{{opacity:1,scale:1,duration:.35,ease:'back.out(2)'}},{t:.3f});" for i,(t,k,lab) in enumerate(items))
    write(name,page(name,dur,body,css,js)); return dur

# ---------- MoE grid
def moe(name,dur,x,y,t_total,t_active,t_ngram,t_less,t_in=0):
    import random
    r=random.Random(4); cells=''
    N=240
    act=[sorted(r.sample(range(N),8)) for _ in range(6)]
    for i in range(N): cells+=f'<div class="cl" id="q{i}"></div>'
    css=""".g{display:grid;grid-template-columns:repeat(24,1fr);gap:5px;margin:18px 0 8px}.cl{aspect-ratio:1;border-radius:3px;background:rgba(31,28,24,.13)}
.lab{font-family:'Manr';font-weight:700;font-size:27px;margin-top:12px;display:flex;gap:14px;align-items:center}.sw{width:20px;height:20px;border-radius:4px;flex:none}"""
    body=f"""<div id="c" class="abs card paper" style="left:{x}px;top:{y}px;width:640px;transform:rotate(1deg)"><div class="tape"></div>
<div class="kicker">Mixture of experts</div><div class="serif" style="font-size:56px;line-height:1;margin-top:8px">Huge model, <span class="it">small bite</span></div>
<div class="g">{cells}</div>
<div id="l1" class="lab"><span class="sw" style="background:rgba(31,28,24,.25)"></span><span><span class="mono">2.4T</span> parameters in total</span></div>
<div id="l2" class="lab"><span class="sw" style="background:var(--red)"></span><span>only <span class="mono" style="color:var(--red)">71B</span> active per token (~3%)</span></div>
<div id="l3" class="lab"><span class="sw" style="background:var(--mustard)"></span><span>+ <span class="mono">328B</span> n-gram embedding params</span></div>
<div id="l4" class="hand" style="font-size:40px;color:var(--red);margin-top:10px">→ frontier-sized, less compute per token</div></div>"""
    js=card_js('#c',t_in,dur-0.4)
    js+=f"tl.fromTo('.cl',{{opacity:0,scale:.3}},{{opacity:1,scale:1,duration:.5,stagger:{{each:.003,from:'random'}},ease:'power2.out'}},{t_total-0.3:.3f});"+pop('#l1',t_total)
    # cycling active experts
    t=t_active; k=0
    while t<dur-0.6:
        for i in act[k%6]: js+=f"tl.to('#q{i}',{{backgroundColor:'#DE4A2C',duration:.15}},{t:.3f});tl.to('#q{i}',{{backgroundColor:'rgba(31,28,24,.13)',duration:.25}},{t+0.75:.3f});"
        t+=0.9; k+=1
    js+=pop('#l2',t_active)+pop('#l3',t_ngram)+pop('#l4',t_less)
    write(name,page(name,dur,body,css,js)); return dur

# ---------- consulting / sponsor plug (text + contact from project.json: plug_kicker, plug_title, plug_tags, contact_email, plug_note)
def plug(name,dur,t_ind,t_email,t_in=0):
    tags=''.join(f'<span class="chip" style="font-size:18px">{t}</span>' for t in P['plug_tags'])
    body=f"""<div id="c" class="abs card paper" style="left:1215px;top:250px;width:620px;transform:rotate(1.2deg)"><div class="tape"></div>
<div class="kicker">{P['plug_kicker']}</div>
<div class="serif" style="font-size:60px;line-height:1.02;margin:12px 0 18px">{P['plug_title']}</div>
<div id="ind" style="display:flex;gap:10px;flex-wrap:wrap;margin-bottom:22px">{tags}</div>
<div id="em" style="border-top:1.5px dashed var(--line);padding-top:20px;display:flex;gap:16px;align-items:center">
<svg width="46" height="46" viewBox="0 0 48 48" style="fill:none;stroke:var(--red);stroke-width:2.8;stroke-linejoin:round;flex:none"><rect x="5" y="11" width="38" height="27" rx="3"/><path d="M6 13 L24 27 L42 13"/></svg>
<div class="mono" style="font-size:31px;letter-spacing:-.01em">{P['contact_email']}</div></div>
<div id="h" class="hand" style="font-size:40px;color:var(--muted);margin-top:10px">{P['plug_note']}</div></div>"""
    js=card_js('#c',t_in,dur-0.4)+(f"tl.fromTo('#ind .chip',{{opacity:0,y:10}},{{opacity:1,y:0,stagger:.12,duration:.3}},{t_ind:.3f});" if P['plug_tags'] else '')+pop('#em',t_email)+pop('#h',t_email+0.8)
    js+=f"tl.fromTo('#em .mono',{{backgroundColor:'rgba(230,178,62,0)'}},{{backgroundColor:'rgba(230,178,62,.45)',duration:.4}},{t_email+0.4:.3f});"
    write(name,page(name,dur,body,'',js)); return dur

# ---------- flow diagram (harness -> router -> model)
def flow(name,dur,t1,t1b,t2,t2b,t3,t_in=0,x=1240,y=170):
    tags1=''.join(f'<span>{t}</span>' for t in P['flow'][0][2]); tags2=''.join(f'<span class="r">{t}</span>' for t in P['flow'][1][2])
    body=f"""<div id="c" class="abs card paper" style="left:{x}px;top:{y}px;width:600px;transform:rotate(-1deg)"><div class="tape"></div>
<div class="kicker">The setup</div><div class="serif" style="font-size:54px;line-height:1;margin:8px 0 20px">How the test runs</div>
<div id="n1" class="nd"><div class="ic">1</div><div><div class="nt">{P['flow'][0][0]}</div><div class="ns">{P['flow'][0][1]}</div><div id="n1b" class="tags">{tags1}</div></div></div>
<svg id="a1" width="40" height="54" class="arw"><path class="mk" d="M20,4 C24,20 16,32 20,48 M12,38 L20,50 L28,38" style="stroke:var(--ink);stroke-width:3.5"/></svg>
<div id="n2" class="nd"><div class="ic">2</div><div><div class="nt">{P['flow'][1][0]}</div><div class="ns">{P['flow'][1][1]}</div><div id="n2b" class="tags">{tags2}</div></div></div>
<svg id="a2" width="40" height="54" class="arw"><path class="mk" d="M20,4 C16,20 24,32 20,48 M12,38 L20,50 L28,38" style="stroke:var(--ink);stroke-width:3.5"/></svg>
<div id="n3" class="nd"><div class="ic r">3</div><div><div class="nt">{P['flow'][2][0]}</div><div class="ns">{P['flow'][2][1]}</div></div></div></div>"""
    css=""".nd{display:flex;gap:18px;align-items:flex-start;background:rgba(255,255,255,.6);border:1.5px solid var(--line);border-radius:14px;padding:16px 20px}
.ic{width:42px;height:42px;border-radius:50%;background:var(--ink);color:var(--paper);display:grid;place-items:center;font-family:'JBM';font-size:20px;flex:none}.ic.r{background:var(--red)}
.nt{font-family:'InstrSerif';font-size:42px;line-height:1}.ns{font-family:'Manr';font-weight:600;font-size:21px;color:var(--muted);margin-top:4px}
.tags{display:flex;gap:8px;margin-top:10px}.tags span{font-family:'Manr';font-weight:700;font-size:17px;letter-spacing:.06em;text-transform:uppercase;border:1.5px solid var(--ink);border-radius:999px;padding:4px 12px}.tags span.r{border-color:var(--red);color:var(--red)}
.arw{display:block;margin:2px 0 2px 34px}"""
    t_in=max(t_in,t1-0.7)
    js=card_js('#c',t_in,dur-0.4)+pop('#n1',t1)+pop('#n1b',t1b)
    js+=f"tl.fromTo('#a1 path',{{strokeDasharray:120,strokeDashoffset:120}},{{strokeDashoffset:0,duration:.4}},{t2-0.4:.3f});"+pop('#n2',t2)+pop('#n2b',t2b)
    js+=f"tl.fromTo('#a2 path',{{strokeDasharray:120,strokeDashoffset:120}},{{strokeDashoffset:0,duration:.4}},{t3-0.4:.3f});"+pop('#n3',t3)
    js+=f"tl.set(['#n1','#n2','#n3','#n1b','#n2b'],{{opacity:0}},0);"
    write(name,page(name,dur,body,css,js)); return dur

# ---------- effort map
def effort(name,dur,t_three,t_low,t_high,t_x,t_in=0,x=1250,y=150):
    rows=[('low','low',t_low),('medium','high',t_high),('high','high',t_high+0.5),('xhigh','extra high',t_x),('max','extra high',t_x+0.5)]
    r=''.join(f'<div id="e{i}" class="er"><span class="a">{a}</span><svg width="70" height="20"><path d="M2,10 H62 M52,3 L63,10 L52,17" style="fill:none;stroke:var(--red);stroke-width:2.6;stroke-linecap:round"/></svg><span class="b">{b}</span></div>' for i,(a,b,t) in enumerate(rows))
    css=""".er{display:flex;align-items:center;gap:14px;padding:12px 0;border-top:1.5px dashed var(--line)}.er .a{font-family:'JBM';font-size:27px;width:150px}.er .b{font-family:'Manr';font-weight:800;font-size:27px;text-transform:uppercase;letter-spacing:.05em}
.hd{display:flex;gap:84px;font-family:'Manr';font-weight:700;font-size:17px;letter-spacing:.16em;text-transform:uppercase;color:var(--muted);margin:16px 0 6px}"""
    body=f"""<div id="c" class="abs card paper" style="left:{x}px;top:{y}px;width:560px;transform:rotate(1deg)"><div class="tape"></div>
<div class="kicker">Reasoning effort</div><div class="serif" style="font-size:54px;line-height:1;margin-top:8px">Only <span class="it">three</span> real levels</div>
<div class="hd"><span>/effort</span><span>{P['effort_label']}</span></div>{r}</div>"""
    t_in=max(t_in,t_three-0.7)
    js=card_js('#c',t_in,dur-0.4)+''.join(pop(f'#e{i}',t) for i,(a,b,t) in enumerate(rows))
    write(name,page(name,dur,body,css,js)); return dur

# ---------- prompt quote
def prompt_card(name,dur,lines,t_in=0,x=1210,y=150):
    r=''.join(f'<div id="p{i}" class="pl">{h}</div>' for i,(t,h) in enumerate(lines))
    css=""".pl{font-family:'InstrSerif';font-size:44px;line-height:1.1;padding:12px 0 12px 22px;border-left:4px solid var(--red);margin:12px 0}"""
    body=f"""<div id="c" class="abs card paper" style="left:{x}px;top:{y}px;width:640px;transform:rotate(-1deg)"><div class="tape"></div>
<div class="kicker">The prompt (abridged)</div>{r}</div>"""
    t_in=max(t_in,lines[0][0]-0.7)
    js=card_js('#c',t_in,dur-0.4)+''.join(pop(f'#p{i}',t) for i,(t,h) in enumerate(lines))
    write(name,page(name,dur,body,css,js)); return dur

# ---------- lower third
def lower_third(name,dur,kick,title,sub,t_in=0,x=330,y=880):
    body=f"""<div id="c" class="abs" style="left:{x}px;top:{y}px;display:flex;align-items:stretch;filter:drop-shadow(0 18px 30px rgba(0,0,0,.45))">
<div id="bar" style="width:10px;background:var(--red);border-radius:4px 0 0 4px"></div>
<div id="bx" class="paper" style="padding:18px 30px 18px 26px;border-radius:0 12px 12px 0">
<div class="kicker">{kick}</div><div class="serif" style="font-size:52px;line-height:1.02;margin-top:4px">{title}</div><div style="font-family:'Manr';font-weight:600;font-size:22px;color:var(--muted);margin-top:4px">{sub}</div></div></div>"""
    js=f"tl.fromTo('#bx',{{clipPath:'inset(0 100% 0 0)'}},{{clipPath:'inset(0 0% 0 0)',duration:.6,ease:'power4.out'}},{t_in+0.1:.3f});tl.fromTo('#bar',{{scaleY:0}},{{scaleY:1,duration:.3}},{t_in:.3f});tl.to('#c',{{opacity:0,x:-20,duration:.35}},{dur-0.4:.3f});"
    write(name,page(name,dur,body,'',js)); return dur

# ---------- HUD ticker (spend / version / elapsed)
def hud(name,dur,events,hide=()):
    """events: list of (t, field, value) field in spent/ver/run. hide: list of (t0,t1) windows to hide"""
    body="""<div id="h" class="abs paper" style="right:34px;top:30px;border-radius:14px;box-shadow:0 18px 40px -14px rgba(0,0,0,.6);display:flex;align-items:stretch;padding:12px 6px">
<div class="cel"><div class="lb">Spent</div><div class="vl mono red" id="spent">$0.00</div></div><div class="sep"></div>
<div class="cel"><div class="lb">Version</div><div class="vl mono" id="ver">v4</div></div><div class="sep"></div>
<div class="cel"><div class="lb">Running</div><div class="vl mono" id="run">0h 00m</div></div></div>"""
    css=""".cel{padding:0 20px}.lb{font-family:'Manr';font-weight:700;font-size:14px;letter-spacing:.18em;text-transform:uppercase;color:var(--muted)}
.vl{font-size:36px;line-height:1.1;margin-top:2px;white-space:nowrap}.red{color:var(--red)}.sep{width:1.5px;background:var(--line)}"""
    js="tl.fromTo('#h',{opacity:0,y:-20},{opacity:1,y:0,duration:.5,ease:'power3.out'},.1);"
    for (t,f,v) in events:
        js+=(f"tl.to('#{f}',{{yPercent:-60,opacity:0,duration:.16,ease:'power2.in'}},{t:.3f});"
             f"tl.set('#{f}',{{textContent:'{v}'}},{t+0.16:.3f});"
             f"tl.fromTo('#{f}',{{yPercent:60,opacity:0}},{{yPercent:0,opacity:1,duration:.24,ease:'power3.out'}},{t+0.16:.3f});"
             f"tl.fromTo('#h',{{scale:1}},{{scale:1.06,duration:.12,yoyo:true,repeat:1}},{t+0.1:.3f});")
    for (a,b) in hide:
        js+=f"tl.to('#h',{{opacity:0,duration:.2}},{a:.3f});tl.to('#h',{{opacity:1,duration:.3}},{b:.3f});"
    js+=f"tl.to('#h',{{opacity:0,duration:.3}},{dur-0.35:.3f});"
    write(name,page(name,dur,body,css,js)); return dur

# ---------- ETA crossed out
def eta(name,dur,items,t_in=0,x=1300,y=200):
    """items: list of (t_show, text, t_strike)"""
    r=''.join(f'<div id="e{i}" class="et"><span class="tx">{tx}</span><svg class="st" width="420" height="40"><path class="mk" d="M4,22 C120,12 260,30 410,16"/></svg></div>' for i,(t,tx,ts) in enumerate(items))
    css=""".et{position:relative;font-family:'JBM';font-size:40px;padding:10px 0}.st{position:absolute;left:-6px;top:20px;overflow:visible}"""
    body=f"""<div id="c" class="abs card paper" style="left:{x}px;top:{y}px;width:500px;transform:rotate(2deg)"><div class="tape"></div>
<div class="kicker">Claude Code says…</div>{r}<div id="hn" class="hand" style="font-size:44px;color:var(--red);margin-top:6px">narrator: it was not 15 minutes.</div></div>"""
    t_in=max(t_in,items[0][0]-0.7)
    js=card_js('#c',t_in,dur-0.4)
    for i,(t,tx,ts) in enumerate(items):
        js+=pop(f'#e{i}',t)+f"tl.fromTo('#e{i} path',{{strokeDasharray:500,strokeDashoffset:500}},{{strokeDashoffset:0,duration:.35}},{ts:.3f});tl.to('#e{i} .tx',{{opacity:.45,duration:.2}},{ts:.3f});"
    js+=pop('#hn',items[-1][2]+0.5)
    write(name,page(name,dur,body,css,js)); return dur

# ---------- flaw tracker strip (accumulating)
def flaws(name,dur,items,t_in=0,x=930,y=800,title='v5 review'):
    r=''.join(f'<div id="f{i}" class="fl {"ok" if k=="ok" else ""}"><span class="m">{"✓" if k=="ok" else "✕"}</span>{h}</div>' for i,(t,h,k) in enumerate(items))
    css=""".fl{display:flex;gap:10px;align-items:center;background:var(--paper);border-radius:10px;padding:12px 18px;font-family:'Manr';font-weight:700;font-size:24px;box-shadow:0 12px 26px -10px rgba(0,0,0,.6)}
.fl .m{color:var(--red);font-weight:800;font-size:26px}.fl.ok .m{color:var(--olive)}"""
    body=f"""<div class="abs" style="left:{x}px;top:{y}px;width:{1880-x}px"><div id="k" class="kicker" style="color:#f3ede2;text-shadow:0 1px 6px rgba(0,0,0,.8);margin-bottom:10px">{title}</div>
<div style="display:flex;flex-wrap:wrap;gap:12px">{r}</div></div>"""
    js=pop('#k',t_in)+''.join(f"tl.fromTo('#f{i}',{{opacity:0,y:20,rotation:-3}},{{opacity:1,y:0,rotation:0,duration:.45,ease:'back.out(1.8)'}},{t:.3f});" for i,(t,h,k) in enumerate(items))
    js+=f"tl.to('#root>div',{{opacity:0,duration:.3}},{dur-0.35:.3f});"
    write(name,page(name,dur,body,css,js)); return dur

# ---------- receipt
def receipt(name,dur,lines,total_t,t_in=0,x=1290,y=70):
    """lines: (t,label,value,bar%) bar% None or number"""
    r=''
    for i,(t,lab,val,bar) in enumerate(lines):
        bb=f'<div class="rb"><div class="rf" style="width:{bar}%"></div></div>' if bar is not None else ''
        r+=f'<div id="l{i}" class="rl"><div class="rr"><span>{lab}</span><span class="dots"></span><span>{val}</span></div>{bb}</div>'
    css=""".rc{font-family:'JBM';font-size:24px;color:var(--ink)}.rl{margin:12px 0}.rr{display:flex;gap:10px;align-items:baseline}.dots{flex:1;border-bottom:2px dotted rgba(31,28,24,.35);transform:translateY(-6px)}
.rb{height:14px;background:rgba(31,28,24,.08);margin-top:6px}.rf{height:100%;background:var(--ink);transform-origin:left}
.zz{position:absolute;left:0;right:0;bottom:-18px;height:20px;background:linear-gradient(-45deg,transparent 10px,var(--paper) 0) 0 0/20px 20px,linear-gradient(45deg,transparent 10px,var(--paper) 0) 0 0/20px 20px}"""
    body=f"""<div id="c" class="abs paper rc" style="left:{x}px;top:{y}px;width:540px;padding:34px 36px 40px;box-shadow:0 30px 60px -18px rgba(0,0,0,.6);transform:rotate(1.5deg)">
<div style="text-align:center;font-size:20px;letter-spacing:.3em">*** RECEIPT ***</div><div style="text-align:center;font-family:'InstrSerif';font-size:44px;margin:10px 0 2px">{P['receipt_title']}</div>
<div style="text-align:center;font-size:18px;color:var(--muted)">{P['receipt_sub']}</div><div style="border-top:2px dashed rgba(31,28,24,.4);margin:18px 0 6px"></div>
{r}<div style="border-top:2px dashed rgba(31,28,24,.4);margin:16px 0 8px"></div>
<div id="tot" class="rr" style="font-size:34px"><span>TOTAL</span><span class="dots"></span><span style="color:var(--red)">{P['receipt_total']}</span></div>
<div id="tn" style="font-size:19px;color:var(--muted);margin-top:6px;text-align:right">{P['receipt_note']}</div><div class="zz"></div></div>"""
    js=f"tl.fromTo('#c',{{clipPath:'inset(0 0 100% 0)',y:-30}},{{clipPath:'inset(0 0 -10% 0)',y:0,duration:.8,ease:'power2.out'}},{t_in:.3f});tl.to('#c',{{opacity:0,y:-20,duration:.35}},{dur-0.4:.3f});"
    for i,(t,lab,val,bar) in enumerate(lines):
        js+=pop(f'#l{i}',t)
        if bar is not None: js+=f"tl.fromTo('#l{i} .rf',{{scaleX:0}},{{scaleX:1,duration:.7,ease:'power3.out'}},{t+0.1:.3f});"
    js+=pop('#tot',total_t)+pop('#tn',total_t+0.4)
    write(name,page(name,dur,body,css,js)); return dur

# ---------- big quote lower
def quote(name,dur,html,sub,t_in=0):
    body=f"""<div id="c" class="abs paper" style="left:0;right:0;bottom:0;height:300px;box-shadow:0 -20px 50px -20px rgba(0,0,0,.5)">
<div class="abs" style="left:150px;top:52px;right:150px"><div id="q" class="serif" style="font-size:86px;line-height:1">{html}</div><div id="s" class="hand" style="font-size:46px;color:var(--muted);margin-top:16px">{sub}</div></div></div>"""
    js=f"tl.fromTo('#c',{{yPercent:100}},{{yPercent:0,duration:.6,ease:'power4.out'}},{t_in:.3f});"+pop('#q',t_in+0.3,.5)+pop('#s',t_in+0.9)+f"tl.to('#c',{{yPercent:100,duration:.5,ease:'power3.in'}},{dur-0.55:.3f});"
    write(name,page(name,dur,body,'',js)); return dur

# ---------- loop diagram
def loop(name,dur,t_in,t_loop,x=1300,y=230):
    vs=['v5','v6','v7','v8?']
    r=''.join(f'<div id="v{i}" class="vb {"dim" if i==3 else ""}">{v}</div>'+(f'<svg id="a{i}" width="54" height="30"><path d="M4,15 H44 M34,6 L46,15 L34,24" style="fill:none;stroke:var(--red);stroke-width:3;stroke-linecap:round"/></svg>' if i<3 else '') for i,v in enumerate(vs))
    css=""".vb{font-family:'JBM';font-size:36px;background:rgba(255,255,255,.65);border:2px solid var(--ink);border-radius:10px;padding:8px 14px}.vb.dim{opacity:.4;border-style:dashed}"""
    body=f"""<div id="c" class="abs card paper" style="left:{x}px;top:{y}px;width:540px;transform:rotate(-1.5deg)"><div class="tape"></div>
<div class="kicker">Iteration count</div><div class="serif" style="font-size:52px;line-height:1;margin:8px 0 18px">Going in <span class="it">loops</span></div>
<div style="display:flex;align-items:center;gap:6px">{r}</div><div id="h" class="hand" style="font-size:40px;color:var(--red);margin-top:12px">each one "almost there"</div></div>"""
    js=card_js('#c',t_in,dur-0.4)+''.join(pop(f'#v{i}',t_in+0.3+i*0.35) for i in range(4))+pop('#h',t_loop)
    write(name,page(name,dur,body,css,js)); return dur

# ---------- end card
def end_card(name,dur,t_sub,t_week):
    body=f"""<div id="c" class="abs card paper" style="left:1200px;top:240px;width:640px;transform:rotate(1deg)"><div class="tape"></div>
<div class="kicker">If this was useful</div><div class="serif" style="font-size:66px;line-height:1;margin:10px 0 22px">Like, comment & <span class="it">subscribe</span></div>
<div id="sb" style="display:inline-flex;align-items:center;gap:14px;background:var(--red);color:#fff;border-radius:999px;padding:16px 30px;font-family:'Manr';font-weight:800;font-size:28px;letter-spacing:.06em;text-transform:uppercase">
<svg width="26" height="26" viewBox="0 0 24 24"><path d="M12 22a2.5 2.5 0 0 0 2.5-2.5h-5A2.5 2.5 0 0 0 12 22zm7-6V11c0-3.1-1.6-5.6-4.5-6.3V4a2.5 2.5 0 0 0-5 0v.7C6.6 5.4 5 7.9 5 11v5l-2 2v1h18v-1z" fill="#fff"/></svg>Subscribe</div>
<div id="wk" style="border-top:1.5px dashed var(--line);margin-top:26px;padding-top:18px;font-family:'Manr';font-weight:600;font-size:27px;line-height:1.35">{P['end_tagline']}</div></div>"""
    js=card_js('#c',0,dur-0.4)+f"tl.fromTo('#sb',{{scale:.6,opacity:0}},{{scale:1,opacity:1,duration:.45,ease:'back.out(2.2)'}},{t_sub:.3f});tl.to('#sb',{{scale:1.07,duration:.18,yoyo:true,repeat:1}},{t_sub+0.9:.3f});"+pop('#wk',t_week)
    write(name,page(name,dur,body,'',js)); return dur

# ---------- b-roll framed clip
def broll(name,dur,clip,x,y,w,h,label='',rot=-1.5,t_in=0):
    body=f"""<div id="c" class="abs paper" style="left:{x}px;top:{y}px;width:{w}px;padding:14px 14px 0;border-radius:10px;box-shadow:0 34px 70px -20px rgba(0,0,0,.65);transform:rotate({rot}deg)"><div class="tape" style="left:16%"></div>
<div style="width:{w-28}px;height:{h}px;overflow:hidden;border-radius:4px;background:#111"><video id="v" src="../clips/{clip}" data-start="0" data-duration="{dur:.3f}" muted playsinline style="width:100%;height:100%;object-fit:cover"></video></div>
<div class="hand" style="font-size:38px;padding:8px 6px 10px;color:var(--ink)">{label}</div></div>"""
    js=f"tl.fromTo('#c',{{opacity:0,y:60,rotation:{rot+4}}},{{opacity:1,y:0,rotation:{rot},duration:.6,ease:'{ENTER}'}},{t_in:.3f});tl.to('#c',{{opacity:0,y:40,duration:.4,ease:'power2.in'}},{dur-0.45:.3f});"
    write(name,page(name,dur,body,'',js)); return dur

