"""Ink component library (palette B: forest + brass on warm paper).
Built for a real local-model comparison video (Inkling 2 Mini vs Qwen 3.8 27B); the cutaway diagrams near
the bottom are kept as worked examples of that edit: copy one and rewrite its text for your own video.
Every component writes comps/<name>.html (1920x1080, transparent) and returns its duration.
Per-project text (chapters, plug contact) comes from gfx/project.json via base.project()."""
from base import *
ENTER = "back.out(1.4)"
_PJ = project()
CHAPTERS = [tuple(c) for c in _PJ.get("chapters", [("01", "The model"), ("02", "Setup"), ("03", "Claude Code"), ("04", "Fish tank"),
            ("05", "Fixes"), ("06", "Mario"), ("07", "Head to head"), ("08", "Final thoughts")])]

EXTRA = """
.ink{color:var(--ink)} .fg{color:var(--red)} .brass{color:var(--mustard)}
.kick{font-family:'Manr';font-weight:800;font-size:19px;letter-spacing:.2em;text-transform:uppercase;color:var(--muted)}
.cardp{position:absolute;background:var(--paper);border-radius:16px;box-shadow:0 30px 60px -18px rgba(0,0,0,.55),0 3px 10px rgba(0,0,0,.18);padding:30px 36px;box-sizing:border-box;color:var(--ink)}
.row{display:flex;justify-content:space-between;align-items:baseline;gap:20px;border-top:2px dashed var(--line);padding:13px 0;font-family:'Manr';font-weight:600;font-size:29px}
.row b{font-family:'JBM';font-weight:400;font-size:28px;color:var(--red)}
.pill{display:inline-block;background:var(--ink);color:var(--paper);font-family:'Manr';font-weight:800;font-size:22px;letter-spacing:.09em;text-transform:uppercase;padding:11px 20px;border-radius:999px;box-shadow:0 14px 30px -10px rgba(0,0,0,.6)}
.pill.g{background:var(--red)} .pill.b{background:var(--mustard);color:var(--ink)} .pill.p{background:var(--paper);color:var(--ink)}
.strike{position:relative;color:var(--muted)} .strike::after{content:"";position:absolute;left:-4px;right:-4px;top:52%;height:4px;background:var(--mustard);transform-origin:left;transform:scaleX(var(--sx,1))}
.brw{position:absolute;background:#fff;border-radius:14px;overflow:hidden;box-shadow:0 34px 70px -20px rgba(0,0,0,.55),0 0 0 1.5px rgba(28,33,29,.12)}
.brw .bar{height:46px;background:#ECE9E0;display:flex;align-items:center;gap:10px;padding:0 18px;font-family:'JBM';font-size:17px;color:#5d635b}
.brw .bar i{width:12px;height:12px;border-radius:50%;background:#cfcabd;display:inline-block}
.brw .url{margin-left:14px;background:#F8F6F0;border-radius:7px;padding:5px 14px;flex:1;white-space:nowrap;overflow:hidden}
.brw .vp{position:absolute;left:0;right:0;top:46px;bottom:0;overflow:hidden}
.brw .vp img{width:100%;display:block}
.hand{font-family:'Cav';font-weight:700}
svg .mk{stroke:var(--mustard)}
"""

def P(name, dur, body, css="", js=""):
    write(name, page(name, dur, body, EXTRA + css, js)); return dur

def card_in(sel, t_in, t_out, dy=28, rot=2):
    return (f"tl.fromTo('{sel}',{{opacity:0,y:{dy},rotation:'+={rot}'}},{{opacity:1,y:0,rotation:'-={rot}',duration:.55,ease:'{ENTER}'}},{t_in:.3f});"
            f"tl.to('{sel}',{{opacity:0,y:-16,duration:.32,ease:'power2.in'}},{t_out:.3f});")

def pop(sel, t, dur=.38, frm='{opacity:0,y:12}'):
    return f"tl.fromTo('{sel}',{frm},{{opacity:1,y:0,duration:{dur},ease:'power3.out'}},{t:.3f});"

def hide0(sels):
    return "".join(f"tl.set('{s}',{{opacity:0}},0);" for s in sels)

# ------------------------------------------------------------------ chapter card
def chapter(name, num, title, sub, dur=2.5):
    rail = ""
    for n, t in CHAPTERS:
        on = n == num; past = int(n) < int(num)
        col = 'var(--ink)' if on else ('rgba(28,33,29,.55)' if past else 'rgba(28,33,29,.28)')
        bar = 'var(--red)' if on else ('rgba(28,33,29,.55)' if past else 'rgba(28,33,29,.16)')
        rail += f"<div style='flex:1;color:{col}'><div class='rb' style='height:7px;border-radius:4px;background:{bar};margin-bottom:12px'></div><span class='mono' style='font-size:16px'>{n}</span>&nbsp; <span style='font-family:Manr;font-weight:700;font-size:17px;letter-spacing:.08em;text-transform:uppercase'>{t}</span></div>"
    body = f"""<div id="pn" class="abs gridp" style="inset:0">
 <div id="num" class="abs serif" style="left:150px;top:120px;font-size:330px;line-height:.9;color:var(--mustard);font-style:italic">{num}</div>
 <div id="k" class="abs kick" style="left:160px;top:470px">Chapter {num}</div>
 <div id="tt" class="abs serif" style="left:150px;top:520px;font-size:132px;line-height:1;width:1650px">{title}</div>
 <svg id="ul" class="abs" style="left:150px;top:672px;overflow:visible" width="900" height="30"><path class="mk" d="M4,16 C220,6 520,24 890,10" style="stroke:var(--red);stroke-width:6"/></svg>
 <div id="sb" class="abs hand" style="left:158px;top:715px;font-size:58px;color:var(--red)">{sub}</div>
 <div id="rl" class="abs" style="left:160px;right:160px;bottom:96px;display:flex;gap:14px">{rail}</div>
</div>"""
    js = f"""tl.fromTo('#pn',{{clipPath:'inset(0 0 100% 0)'}},{{clipPath:'inset(0 0 0% 0)',duration:.5,ease:'power4.inOut'}},0);
tl.fromTo('#num',{{yPercent:30,opacity:0}},{{yPercent:0,opacity:1,duration:.6,ease:'power3.out'}},.22);
tl.fromTo('#k',{{opacity:0,x:-16}},{{opacity:1,x:0,duration:.35}},.3);
tl.fromTo('#tt',{{yPercent:25,opacity:0}},{{yPercent:0,opacity:1,duration:.55,ease:'power3.out'}},.36);
tl.fromTo('#ul path',{{strokeDasharray:1000,strokeDashoffset:1000}},{{strokeDashoffset:0,duration:.6,ease:'power2.inOut'}},.6);
tl.fromTo('#sb',{{opacity:0,y:10}},{{opacity:1,y:0,duration:.4}},.8);
tl.fromTo('#rl',{{opacity:0,y:16}},{{opacity:1,y:0,duration:.45,ease:'power3.out'}},.45);
tl.to('#pn',{{clipPath:'inset(100% 0 0 0)',duration:.45,ease:'power4.inOut'}},{dur-0.45:.3f});"""
    return P(name, dur, body, "", js)

# ------------------------------------------------------------------ title card (worked example: edit the text for each video)
def title_card(name, dur=3.0):
    body = """<div id="pn" class="abs gridp" style="inset:0">
 <div id="k" class="abs kick" style="left:0;right:0;top:150px;text-align:center">One prompt · two local models · my laptop</div>
 <div id="h" class="abs serif" style="left:0;right:0;top:205px;text-align:center;font-size:150px;line-height:1">Same prompt. <span style="font-style:italic;color:var(--red)">New</span> model.</div>
 <div id="c1" class="cardp" style="left:300px;top:500px;width:560px;height:290px;transform:rotate(-2.5deg)"><div class="kick">Thinking Machines</div><div class="serif" style="font-size:76px;margin-top:10px"><span class="hlt">Inkling 2 Mini</span></div><div class="mono" style="font-size:24px;margin-top:22px;color:var(--muted)">26.4B · looped MoE · 5.4B active</div></div>
 <div id="c2" class="cardp" style="left:1060px;top:500px;width:560px;height:290px;transform:rotate(2deg)"><div class="kick">Alibaba · Qwen</div><div class="serif" style="font-size:76px;margin-top:10px">Qwen 3.8 27B</div><div class="mono" style="font-size:24px;margin-top:22px;color:var(--muted)">27B · dense · my previous pick</div></div>
 <div id="q" class="abs serif" style="left:905px;top:565px;font-size:150px;color:var(--mustard);font-style:italic">?</div>
 <div id="hd" class="abs hand" style="left:0;right:0;top:860px;text-align:center;font-size:68px;color:var(--red)">can the new one build a better game?</div>
</div>"""
    js = f"""tl.fromTo('#pn',{{clipPath:'inset(100% 0 0 0)'}},{{clipPath:'inset(0% 0 0 0)',duration:.5,ease:'power4.inOut'}},0);
tl.fromTo('#k',{{opacity:0}},{{opacity:1,duration:.35}},.25);
tl.fromTo('#h',{{opacity:0,y:26}},{{opacity:1,y:0,duration:.55,ease:'power3.out'}},.3);
tl.fromTo('#c1',{{opacity:0,y:60,rotation:-8}},{{opacity:1,y:0,rotation:-2.5,duration:.6,ease:'{ENTER}'}},.6);
tl.fromTo('#c2',{{opacity:0,y:60,rotation:8}},{{opacity:1,y:0,rotation:2,duration:.6,ease:'{ENTER}'}},.75);
tl.fromTo('#q',{{opacity:0,scale:.4}},{{opacity:1,scale:1,duration:.45,ease:'back.out(2.5)'}},1.05);
tl.fromTo('#hd',{{opacity:0,y:10}},{{opacity:1,y:0,duration:.4}},1.3);
tl.to('#pn',{{clipPath:'inset(0 0 100% 0)',duration:.45,ease:'power4.inOut'}},{dur-0.45:.3f});"""
    return P(name, dur, body, "", js)

# ------------------------------------------------------------------ lower third
def lower(name, dur, kick, title, sub, x=120, y=860, t_in=0):
    body = f"""<div id="c" class="abs" style="left:{x}px;top:{y}px;display:flex;align-items:stretch;filter:drop-shadow(0 18px 30px rgba(0,0,0,.45))">
<div id="bar" style="width:12px;background:var(--red);border-radius:5px 0 0 5px"></div>
<div id="bx" class="paper" style="padding:16px 32px 18px 26px;border-radius:0 12px 12px 0">
<div class="kick">{kick}</div><div class="serif" style="font-size:58px;line-height:1.02;margin-top:4px">{title}</div><div style="font-family:'Manr';font-weight:600;font-size:23px;color:var(--muted);margin-top:4px">{sub}</div></div></div>"""
    js = (f"tl.fromTo('#bx',{{clipPath:'inset(0 100% 0 0)'}},{{clipPath:'inset(0 0% 0 0)',duration:.6,ease:'power4.out'}},{t_in+0.1:.3f});"
          f"tl.fromTo('#bar',{{scaleY:0}},{{scaleY:1,duration:.3}},{t_in:.3f});tl.to('#c',{{opacity:0,x:-20,duration:.35}},{dur-0.4:.3f});")
    return P(name, dur, body, "", js)

# ------------------------------------------------------------------ browser b-roll card (scrolling page)
def browser(name, dur, img, url, x, y, w, h, s0=0, s1=600, rot=-1.2, t_in=0, label="", lx=None, ly=None, hl=None, zoom=1.0):
    """img in assets/pages (1440 wide). s0/s1 scroll offsets in *display* px. hl=(t,x,y,w) marker sweep in page coords (display px)."""
    lab = f'<div id="lb" class="abs hand" style="left:{lx}px;top:{ly}px;font-size:54px;color:var(--red);transform:rotate(-3deg);white-space:nowrap">{label}</div>' if label else ''
    hlh = ''
    if hl:
        hlh = f'<div id="hlm" class="abs" style="left:{hl[1]}px;top:{hl[2]}px;width:{hl[3]}px;height:{hl[4] if len(hl)>4 else 30}px;background:rgba(233,213,138,.55);transform-origin:left;mix-blend-mode:multiply"></div>'
    body = f"""<div id="c" class="brw" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;transform:rotate({rot}deg)">
<div class="bar"><i></i><i></i><i></i><span class="url">{url}</span></div>
<div class="vp"><div id="pg" style="position:relative;width:{zoom*100:.0f}%;margin-left:{-(zoom-1)*50:.0f}%"><img src="../assets/pages/{img}">{hlh}</div></div></div>{lab}"""
    js = (f"tl.fromTo('#c',{{opacity:0,y:70,rotation:{rot+4}}},{{opacity:1,y:0,rotation:{rot},duration:.65,ease:'{ENTER}'}},{t_in:.3f});"
          f"tl.fromTo('#pg',{{y:{-s0}}},{{y:{-s1},duration:{max(0.5,dur-t_in-1.4):.2f},ease:'power1.inOut'}},{t_in+0.6:.3f});"
          f"tl.to('#c',{{opacity:0,y:50,duration:.4,ease:'power2.in'}},{dur-0.45:.3f});")
    if label: js += pop('#lb', t_in + 0.8) + f"tl.to('#lb',{{opacity:0,duration:.3}},{dur-0.45:.3f});"
    if hl: js += f"tl.fromTo('#hlm',{{scaleX:0}},{{scaleX:1,duration:.5,ease:'power2.out'}},{hl[0]:.3f});"
    return P(name, dur, body, "", js)

# ------------------------------------------------------------------ cutaway: full paper with a window left open for the face bubble
def cutaway(name, dur, hole, inner, inner_js="", css="", t_in=0, kick=""):
    """hole=(x,y,w,h) — the creator's face bubble stays visible through it."""
    x, y, w, h = hole; x += 3; y += 3; w -= 6; h -= 6; r = 92
    path = (f"M0 0 H1920 V1080 H0 Z M{x+r} {y} H{x+w-r} Q{x+w} {y} {x+w} {y+r} V{y+h-r} Q{x+w} {y+h} {x+w-r} {y+h} "
            f"H{x+r} Q{x} {y+h} {x} {y+h-r} V{y+r} Q{x} {y} {x+r} {y} Z")
    ring = f'<div id="ring" class="abs" style="left:{x-8}px;top:{y-8}px;width:{w+16}px;height:{h+16}px;border-radius:{r+8}px;box-shadow:0 0 0 8px var(--paper),0 24px 50px -10px rgba(0,0,0,.35);pointer-events:none"></div>'
    k = f'<div class="abs kick" style="left:{x+w+70}px;top:70px">{kick}</div>' if kick else ''
    body = f"""<div id="cw" class="abs" style="inset:0"><div id="bgp" class="abs gridp" style="inset:0;clip-path:path(evenodd,'{path}')"></div>{ring}{k}
<div id="inner" class="abs" style="inset:0">{inner}</div></div>"""
    js = (f"tl.fromTo('#cw',{{clipPath:'inset(0 0 0 100%)'}},{{clipPath:'inset(0 0 0 0%)',duration:.55,ease:'power4.inOut'}},{t_in:.3f});"
          + inner_js +
          f"tl.to('#cw',{{clipPath:'inset(0 100% 0 0)',duration:.5,ease:'power4.inOut'}},{dur-0.5:.3f});")
    return P(name, dur, body, css, js)

# ------------------------------------------------------------------ spec / list card
def spec(name, dur, x, y, w, kick, title, rows, t_in=0, rot=-1.2, note=None):
    """rows: (t, label, value)"""
    r = "".join(f'<div id="r{i}" class="row"><span>{l}</span><b>{v}</b></div>' for i, (t, l, v) in enumerate(rows))
    nt = f'<div id="nt" class="hand" style="font-size:42px;color:var(--red);margin-top:8px">{note[1]}</div>' if note else ''
    body = f"""<div id="c" class="cardp" style="left:{x}px;top:{y}px;width:{w}px;transform:rotate({rot}deg)">
<div class="kick">{kick}</div><div class="serif" style="font-size:58px;line-height:1;margin:8px 0 14px">{title}</div>{r}{nt}</div>"""
    js = card_in('#c', t_in, dur - 0.4) + hide0([f'#r{i}' for i in range(len(rows))]) + "".join(pop(f'#r{i}', t) for i, (t, l, v) in enumerate(rows))
    if note: js += hide0(['#nt']) + pop('#nt', note[0])
    return P(name, dur, body, "", js)

# ------------------------------------------------------------------ hand-drawn circles + label
def circles(name, dur, items, label, lx, ly, t_label, lsize=58, arrow=None):
    """items: (t, cx, cy, rx, ry)"""
    paths = "".join(f'<path id="e{i}" class="mk" d="{scribble_ellipse(cx,cy,rx,ry,seed=i+3)}" style="stroke:var(--mustard);stroke-width:7"/>' for i, (t, cx, cy, rx, ry) in enumerate(items))
    ar = ''
    if arrow:
        a0, b0, a1, b1 = arrow
        ar = f'<path id="ar" class="mk" d="M{a0},{b0} Q{(a0+a1)/2+40},{(b0+b1)/2-50} {a1},{b1}" style="stroke:var(--mustard);stroke-width:5"/>'
    body = f"""<svg class="abs" style="inset:0" width="1920" height="1080">{paths}{ar}</svg>
<div id="l" class="abs paper hand" style="left:{lx}px;top:{ly}px;font-size:{lsize}px;color:var(--ink);white-space:nowrap;padding:6px 22px 8px;border-radius:10px;box-shadow:0 14px 30px -10px rgba(0,0,0,.55);transform:rotate(-2deg)">{label}</div>"""
    js = "".join(f"tl.fromTo('#e{i}',{{strokeDasharray:3000,strokeDashoffset:3000}},{{strokeDashoffset:0,duration:.7,ease:'power2.inOut'}},{t:.3f});" for i, (t, cx, cy, rx, ry) in enumerate(items))
    if arrow: js += f"tl.fromTo('#ar',{{strokeDasharray:600,strokeDashoffset:600}},{{strokeDashoffset:0,duration:.4}},{t_label-0.2:.3f});"
    js += hide0(['#l']) + pop('#l', t_label) + f"tl.to(['svg','#l'],{{opacity:0,duration:.3}},{dur-0.35:.3f});"
    return P(name, dur, body, "", js)

# ------------------------------------------------------------------ chips (one or many, each with own time)
def chips(name, dur, items, t_out=None):
    """items: (t, x, y, text, style) style in '', 'g', 'b', 'p'"""
    h = "".join(f'<div id="p{i}" class="abs" style="left:{x}px;top:{y}px"><span class="pill {s}">{tx}</span></div>' for i, (t, x, y, tx, s) in enumerate(items))
    js = hide0([f'#p{i}' for i in range(len(items))])
    js += "".join(f"tl.fromTo('#p{i}',{{opacity:0,scale:.7}},{{opacity:1,scale:1,duration:.4,ease:'back.out(2)'}},{t:.3f});" for i, (t, x, y, tx, s) in enumerate(items))
    js += f"tl.to('#root>div',{{opacity:0,duration:.3}},{(t_out or dur-0.35):.3f});"
    return P(name, dur, h, "", js)

# ------------------------------------------------------------------ hand note (Caveat on paper scrap)
def handnote(name, dur, x, y, text, t_in=0, size=60, rot=-3, color='var(--red)'):
    body = f'<div id="n" class="abs paper hand" style="left:{x}px;top:{y}px;font-size:{size}px;color:{color};padding:4px 24px 8px;border-radius:10px;box-shadow:0 14px 30px -10px rgba(0,0,0,.5);transform:rotate({rot}deg);white-space:nowrap">{text}</div>'
    js = hide0(['#n']) + f"tl.fromTo('#n',{{opacity:0,scale:.85,rotation:{rot-4}}},{{opacity:1,scale:1,rotation:{rot},duration:.45,ease:'back.out(2)'}},{t_in:.3f});tl.to('#n',{{opacity:0,duration:.3}},{dur-0.35:.3f});"
    return P(name, dur, body, "", js)

# ------------------------------------------------------------------ stopwatch / big number
def counter(name, dur, x, y, kick, t0, t1, v1, unit, sub, t_in=0, w=560):
    body = f"""<div id="c" class="cardp" style="left:{x}px;top:{y}px;width:{w}px;transform:rotate(1.5deg)">
<div class="kick">{kick}</div>
<div class="serif" style="font-size:150px;line-height:.95;color:var(--red);font-variant-numeric:tabular-nums"><span id="v">0</span><span style="font-size:70px"> {unit}</span></div>
<div id="sb" style="font-family:'Manr';font-weight:600;font-size:30px;margin-top:6px">{sub}</div></div>"""
    js = card_in('#c', t_in, dur - 0.4) + f"const o={{v:0}};tl.to(o,{{v:{v1},duration:{t1-t0:.2f},ease:'power2.out',onUpdate:()=>{{document.getElementById('v').textContent=Math.round(o.v)}}}},{t0:.3f});"
    js += hide0(['#sb']) + pop('#sb', t1 - 0.2)
    return P(name, dur, body, "", js)

# ------------------------------------------------------------------ photo card (still from footage / image)
def photo(name, dur, img, x, y, w, h, crop, rot=1.5, t_in=0, cap="", circ=None):
    """crop=(object-position, scale) applied to img inside frame. circ=(t,cx,cy,rx,ry) in card coords"""
    cc = ''
    if circ:
        cc = f'<svg class="abs" style="left:0;top:0;overflow:visible" width="{w}" height="{h}">' + "".join(
            f'<path id="e{i}" d="{scribble_ellipse(c[1],c[2],c[3],c[4],seed=i+5)}" style="fill:none;stroke:var(--mustard);stroke-width:6;stroke-linecap:round"/>' for i, c in enumerate(circ)) + '</svg>'
    body = f"""<div id="c" class="abs paper" style="left:{x}px;top:{y}px;width:{w}px;padding:14px 14px 0;border-radius:12px;box-shadow:0 34px 70px -20px rgba(0,0,0,.65);transform:rotate({rot}deg)">
<div style="position:relative;width:{w-28}px;height:{h}px;overflow:hidden;border-radius:5px;background:#fff"><img src="{img}" style="position:absolute;{crop}">{cc}</div>
<div class="hand" style="font-size:40px;padding:8px 6px 10px;color:var(--ink)">{cap}</div></div>"""
    js = f"tl.fromTo('#c',{{opacity:0,y:60,rotation:{rot+4}}},{{opacity:1,y:0,rotation:{rot},duration:.6,ease:'{ENTER}'}},{t_in:.3f});tl.to('#c',{{opacity:0,y:40,duration:.4,ease:'power2.in'}},{dur-0.45:.3f});"
    if circ: js += "".join(f"tl.fromTo('#e{i}',{{strokeDasharray:2000,strokeDashoffset:2000}},{{strokeDashoffset:0,duration:.6}},{c[0]:.3f});" for i, c in enumerate(circ))
    return P(name, dur, body, "", js)

# ------------------------------------------------------------------ video clip card
def clipcard(name, dur, clip, x, y, w, h, cap="", rot=-1.2, t_in=0, cdur=None):
    body = f"""<div id="c" class="abs paper" style="left:{x}px;top:{y}px;width:{w}px;padding:12px 12px 0;border-radius:12px;box-shadow:0 34px 70px -20px rgba(0,0,0,.65);transform:rotate({rot}deg)">
<div style="width:{w-24}px;height:{h}px;overflow:hidden;border-radius:5px;background:#111"><video id="v" src="../clips/{clip}" data-start="0" data-duration="{(cdur or dur):.3f}" muted playsinline style="width:100%;height:100%;object-fit:cover"></video></div>
<div class="serif" style="font-size:44px;padding:8px 6px 10px;color:var(--ink)">{cap}</div></div>"""
    js = f"tl.fromTo('#c',{{opacity:0,y:60,rotation:{rot+4}}},{{opacity:1,y:0,rotation:{rot},duration:.6,ease:'{ENTER}'}},{t_in:.3f});tl.to('#c',{{opacity:0,y:40,duration:.4,ease:'power2.in'}},{dur-0.45:.3f});"
    return P(name, dur, body, "", js)

# ------------------------------------------------------------------ consulting / sponsor plug
def plug(name, dur, t_email, x=1180, y=230, t_in=0):
    """Text + contact from project.json: plug_kicker, plug_title, contact_email, plug_note."""
    kick = _PJ.get("plug_kicker", "Work with me")
    title = _PJ.get("plug_title", 'Not sure where AI fits in <span style="font-style:italic;color:var(--red)">your</span> business?')
    email = _PJ.get("contact_email", "{{YOUR_EMAIL}}")
    note = _PJ.get("plug_note", "link's in the description too")
    body = f"""<div id="c" class="cardp" style="left:{x}px;top:{y}px;width:660px;transform:rotate(1.2deg)">
<div class="kick">{kick}</div>
<div class="serif" style="font-size:62px;line-height:1.02;margin:12px 0 22px">{title}</div>
<div id="em" style="border-top:2px dashed var(--line);padding-top:20px;display:flex;gap:16px;align-items:center">
<svg width="46" height="46" viewBox="0 0 48 48" style="fill:none;stroke:var(--red);stroke-width:2.8;stroke-linejoin:round;flex:none"><rect x="5" y="11" width="38" height="27" rx="3"/><path d="M6 13 L24 27 L42 13"/></svg>
<div class="mono" style="font-size:31px;letter-spacing:-.01em"><span class="hlt">{email}</span></div></div>
<div id="h" class="hand" style="font-size:42px;color:var(--muted);margin-top:12px">{note}</div></div>"""
    js = card_in('#c', t_in, dur - 0.4) + hide0(['#em', '#h']) + pop('#em', t_email) + pop('#h', t_email + 0.9)
    return P(name, dur, body, "", js)

# ------------------------------------------------------------------ experiment tag (small lab label)
def tag(name, dur, x, y, num, title, lines, t_in=0):
    ls = "".join(f'<div style="display:flex;justify-content:space-between;gap:24px"><span style="color:var(--muted)">{a}</span><span>{b}</span></div>' for a, b in lines)
    body = f"""<div id="c" class="cardp" style="left:{x}px;top:{y}px;width:470px;padding:20px 26px;transform:rotate(-1deg)">
<div class="kick" style="color:var(--red)">Experiment {num}</div><div class="serif" style="font-size:44px;line-height:1;margin:4px 0 10px">{title}</div>
<div class="mono" style="font-size:21px;line-height:1.6">{ls}</div></div>"""
    js = card_in('#c', t_in, dur - 0.4)
    return P(name, dur, body, "", js)

# ------------------------------------------------------------------ end banner
def endcard(name, dur, t_sub, x=1080, y=170):
    body = f"""<div id="c" class="cardp" style="left:{x}px;top:{y}px;width:760px;padding:36px 42px;transform:rotate(1.4deg)">
<div class="kick">The only benchmark that counts</div>
<div class="serif" style="font-size:80px;line-height:1;margin-top:10px">Don't trust the chart.<br><span style="font-style:italic;color:var(--red)">Test it yourself.</span></div>
<svg width="600" height="36" style="display:block;margin-top:10px"><path id="u" d="M6 22 C 160 6, 360 32, 592 12" style="fill:none;stroke:var(--mustard);stroke-width:7;stroke-linecap:round"/></svg>
<div id="sb" style="display:inline-flex;align-items:center;gap:14px;background:var(--red);color:var(--paper);border-radius:999px;padding:16px 30px;font-family:'Manr';font-weight:800;font-size:27px;letter-spacing:.07em;text-transform:uppercase;margin-top:18px">
<svg width="26" height="26" viewBox="0 0 24 24"><path d="M12 22a2.5 2.5 0 0 0 2.5-2.5h-5A2.5 2.5 0 0 0 12 22zm7-6V11c0-3.1-1.6-5.6-4.5-6.3V4a2.5 2.5 0 0 0-5 0v.7C6.6 5.4 5 7.9 5 11v5l-2 2v1h18v-1z" fill="#F5F3EC"/></svg>Subscribe for live tests</div></div>"""
    js = card_in('#c', 0, dur - 0.4) + "tl.fromTo('#u',{strokeDasharray:700,strokeDashoffset:700},{strokeDashoffset:0,duration:.6},.6);" + hide0(['#sb']) + f"tl.fromTo('#sb',{{scale:.6,opacity:0}},{{scale:1,opacity:1,duration:.45,ease:'back.out(2.2)'}},{t_sub:.3f});tl.to('#sb',{{scale:1.06,duration:.18,yoyo:true,repeat:1}},{t_sub+1.0:.3f});"
    return P(name, dur, body, "", js)

# ================================================================== cutaway diagrams
HOLE_BR = (0, 388, 402, 414)   # face bubble in browser recordings (left) — re-measure per project
HOLE_TM = (0, 448, 400, 418)   # face bubble in terminal / game recordings (left) — re-measure per project

def H(x, y, inner, cls='abs', style=''):
    return f'<div class="{cls}" style="left:{x}px;top:{y}px;{style}">{inner}</div>'

def loop_diagram(name, dur, hole, t_lesser, t_24, t_loop):
    blk = lambda c, i: f'<i class="ly {c}" id="L{i}"></i>'
    lay = "".join(blk('d', i) for i in range(6)) + '<span id="mid" class="mid">' + "".join(blk('m', i) for i in range(6, 18)) + '</span>' + "".join(blk('d', i) for i in range(18, 24))
    inner = f"""
<div class="abs kick" style="left:520px;top:110px">How Inkling 2 Mini thinks</div>
<div id="t1" class="abs serif" style="left:510px;top:150px;font-size:96px;line-height:1">A <span style="font-style:italic;color:var(--red)">looped</span> transformer</div>
<div id="stack" class="abs" style="left:520px;top:420px;display:flex;align-items:flex-end;gap:9px">{lay}</div>
<div id="tok" class="abs" style="left:500px;top:395px;width:30px;height:30px;border-radius:50%;background:var(--red);box-shadow:0 0 0 8px rgba(47,93,70,.18)"></div>
<svg id="arc" class="abs" style="left:0;top:0;overflow:visible" width="1920" height="1080"><path d="M790 690 C 900 820, 1300 820, 1400 690" style="fill:none;stroke:var(--mustard);stroke-width:7;stroke-linecap:round"/><path d="M1376 708 L1402 686 L1412 718" style="fill:none;stroke:var(--mustard);stroke-width:7;stroke-linecap:round;stroke-linejoin:round"/></svg>
<div id="x3" class="abs hand" style="left:1000px;top:790px;font-size:84px;color:var(--mustard)">×3</div>
<div id="lb1" class="abs mono" style="left:520px;top:700px;font-size:24px;color:var(--muted)">24 layers</div>
<div id="lb2" class="abs hand" style="left:1080px;top:830px;font-size:46px;color:var(--ink)">middle 12 run three times, same weights</div>
<div id="cap" class="abs" style="left:520px;top:270px;font-family:Manr;font-weight:600;font-size:36px;color:var(--ink)">more thinking per token &nbsp;→&nbsp; <span class="hlt">fewer tokens to finish the task</span></div>"""
    css = """.ly{display:block;width:40px;height:250px;border-radius:7px} .ly.d{background:var(--ink)} .ly.m{background:var(--mustard)}
.mid{display:flex;gap:9px;padding:12px;border:4px dashed rgba(47,93,70,.55);border-radius:14px}"""
    ts = [0.9 + i * 0.035 for i in range(24)]
    js = "".join(f"tl.fromTo('#L{i}',{{scaleY:0,transformOrigin:'50% 100%'}},{{scaleY:1,duration:.35,ease:'power3.out'}},{t:.3f});" for i, t in enumerate(ts))
    js += hide0(['#cap', '#arc', '#x3', '#lb1', '#lb2', '#tok']) + pop('#t1', 0.5) + pop('#cap', t_lesser) + pop('#lb1', t_24)
    js += f"tl.fromTo('#arc path',{{strokeDasharray:900,strokeDashoffset:900}},{{strokeDashoffset:0,duration:.8,ease:'power2.inOut'}},{t_loop:.3f});tl.set('#arc',{{opacity:1}},{t_loop:.3f});"
    js += f"tl.fromTo('#x3',{{opacity:0,scale:.5}},{{opacity:1,scale:1,duration:.45,ease:'back.out(2.5)'}},{t_loop+0.5:.3f});" + pop('#lb2', t_loop + 0.8)
    # token travels: through first 6, loops middle x3, exits
    x0 = 525; step = 49; t = max(t_24, 1.8)
    js += f"tl.set('#tok',{{opacity:1,x:0}},{t:.3f});"
    js += f"tl.to('#tok',{{x:{6*step},duration:.6,ease:'none'}},{t:.3f});"
    t += .6
    for k in range(3):
        js += f"tl.to('#tok',{{x:{18*step+24},duration:.7,ease:'none'}},{t:.3f});"
        t += .7
        if k < 2: js += f"tl.set('#tok',{{x:{6*step+24}}},{t:.3f});"
        js += "".join(f"tl.to('#L{i}',{{backgroundColor:'#2F5D46',duration:.12,yoyo:true,repeat:1}},{t-0.7+(i-6)*0.05:.3f});" for i in range(6, 18))
    js += f"tl.to('#tok',{{x:{24*step+48},duration:.5,ease:'none'}},{t:.3f});tl.to('#tok',{{opacity:0,duration:.2}},{t+0.5:.3f});"
    return cutaway(name, dur, hole, inner, js, css)

def prompt_stack(name, dur, hole, items, t_total, t_time):
    """items: (t, label). Claude Code request prompt stack + time-to-first-token bar."""
    blocks = "".join(f'<div id="b{i}" class="blk"><span>{l}</span></div>' for i, (t, l) in enumerate(items))
    inner = f"""
<div class="abs kick" style="left:520px;top:100px">Every Claude Code request, before you type a word</div>
<div class="abs serif" style="left:510px;top:140px;font-size:84px;line-height:1">Why the <span style="font-style:italic;color:var(--red)">first word</span> took so long</div>
<div class="abs" style="left:520px;top:300px;width:700px;display:flex;flex-direction:column-reverse;gap:12px">{blocks}</div>
<div id="tot" class="abs" style="left:1260px;top:330px;width:560px"><div class="serif" style="font-size:120px;line-height:.9;color:var(--red)">20–30k</div><div style="font-family:Manr;font-weight:700;font-size:30px;margin-top:8px">tokens of prompt, every turn</div></div>
<div id="tm" class="abs" style="left:1260px;top:600px;width:560px">
 <div class="kick">At 266 tokens/sec to read it</div>
 <div style="height:34px;background:rgba(28,33,29,.08);border-radius:8px;margin:14px 0 10px;overflow:hidden"><div id="tbar" style="height:100%;width:100%;background:var(--mustard);transform-origin:left"></div></div>
 <div class="serif" style="font-size:66px;line-height:1">75–110 s <span style="font-size:36px;font-family:Manr;font-weight:700;color:var(--muted)">before the first token</span></div></div>"""
    css = """.blk{background:var(--ink);color:var(--paper);border-radius:12px;padding:24px 28px;font-family:Manr;font-weight:700;font-size:32px;box-shadow:0 10px 24px -12px rgba(0,0,0,.5)}"""
    js = hide0([f'#b{i}' for i in range(len(items))] + ['#tot', '#tm'])
    js += "".join(f"tl.fromTo('#b{i}',{{opacity:0,y:-40}},{{opacity:1,y:0,duration:.45,ease:'bounce.out'}},{t:.3f});" for i, (t, l) in enumerate(items))
    js += pop('#tot', t_total) + pop('#tm', t_time) + f"tl.fromTo('#tbar',{{scaleX:0}},{{scaleX:1,duration:2.2,ease:'none'}},{t_time+0.3:.3f});"
    return cutaway(name, dur, hole, inner, js, css)

def ctx_bar(name, dur, hole, t_limit, t_prompt, t_break, t_again, t_press=None):
    inner = f"""
<div class="abs kick" style="left:520px;top:110px">The 32k context window</div>
<div class="abs serif" style="left:510px;top:150px;font-size:88px;line-height:1">Full <span style="font-style:italic;color:var(--red)">before</span> I asked anything</div>
<div id="bar" class="abs" style="left:520px;top:420px;width:1300px;height:120px;border:4px solid var(--ink);border-radius:16px;overflow:hidden;background:#fff">
 <div id="pf" style="position:absolute;left:0;top:0;bottom:0;width:92%;background:var(--mustard);transform-origin:left;display:flex;align-items:center;padding-left:30px;font-family:Manr;font-weight:800;font-size:34px">Claude Code prompt ≈ 30k</div>
 <div style="position:absolute;right:0;top:0;bottom:0;width:8%;background:repeating-linear-gradient(45deg,rgba(47,93,70,.15) 0 10px,transparent 10px 20px)"></div></div>
<div id="l32" class="abs mono" style="left:1700px;top:560px;font-size:28px">32k</div>
<div id="room" class="abs hand" style="left:1540px;top:300px;font-size:50px;color:var(--red)">room for my work ↓</div>
<div id="brk" class="abs" style="left:520px;top:640px;display:flex;gap:28px;align-items:center">
 <span class="pill g" style="font-size:26px">prompt cache breaks</span><span class="serif" style="font-size:56px">→</span><span class="pill" style="font-size:26px">re-read everything</span><span class="serif" style="font-size:56px">→</span><span class="pill b" style="font-size:26px">wait again</span></div>
<div id="ag" class="abs hand" style="left:540px;top:760px;font-size:60px;color:var(--red)">…again and again, every message</div>
<div id="pr" class="abs" style="left:520px;top:300px;font-family:Manr;font-weight:700;font-size:32px;color:var(--muted)">bigger window = more RAM pressure, so I started small: <span class="hlt" style="color:var(--ink)">32k</span></div>"""
    js = hide0(['#bar', '#l32', '#room', '#brk', '#ag', '#pr']) + (pop('#pr', t_press) + f"tl.to('#pr',{{opacity:0,duration:.3}},{t_prompt-0.2:.3f});" if t_press else '') + pop('#bar', t_limit) + pop('#l32', t_limit + .2)
    js += f"tl.fromTo('#pf',{{scaleX:0}},{{scaleX:1,duration:1.2,ease:'power2.out'}},{t_prompt:.3f});" + pop('#room', t_prompt + 1.3)
    js += f"tl.fromTo('#brk',{{opacity:0,x:-30}},{{opacity:1,x:0,duration:.5,ease:'power3.out'}},{t_break:.3f});" + pop('#ag', t_again)
    return cutaway(name, dur, hole, inner, js)

def cache_diagram(name, dur, hole, t_hit, t_break, t_reread, t_think):
    msgs = "".join(f'<div class="msg" id="m{i}"><span class="mono">msg {i+1}</span></div>' for i in range(7))
    inner = f"""
<div class="abs kick" style="left:520px;top:110px">How every new message works</div>
<div class="abs serif" style="left:510px;top:150px;font-size:88px;line-height:1">The whole chat is <span style="font-style:italic;color:var(--red)">re-sent</span></div>
<div class="abs" style="left:520px;top:380px;display:flex;gap:14px">{msgs}</div>
<div id="hit" class="abs" style="left:520px;top:560px;font-family:Manr;font-weight:700;font-size:34px"><span class="pill g">cache hit</span>&nbsp; read back instantly</div>
<div id="mis" class="abs" style="left:520px;top:660px;font-family:Manr;font-weight:700;font-size:34px"><span class="pill b">cache broken</span>&nbsp; start again from msg 1, read everything</div>
<div id="cur" class="abs" style="left:520px;top:372px;width:6px;height:150px;background:var(--red);border-radius:3px"></div>
<div id="th" class="abs" style="left:520px;top:780px;font-family:Manr;font-weight:700;font-size:34px"><span class="pill">thinking: high</span>&nbsp; by default, adds hidden reasoning tokens on top</div>"""
    css = ".msg{width:170px;height:130px;border-radius:14px;background:#fff;border:3px solid var(--ink);display:grid;place-items:center;font-size:24px}"
    js = hide0(['#hit', '#mis', '#th', '#cur'])
    js += "".join(f"tl.fromTo('#m{i}',{{opacity:0,y:20}},{{opacity:1,y:0,duration:.3}},{0.7+i*0.12:.3f});" for i in range(7))
    js += f"tl.to('.msg',{{backgroundColor:'rgba(47,93,70,.22)',borderColor:'#2F5D46',duration:.3,stagger:.06}},{t_hit:.3f});" + pop('#hit', t_hit)
    js += f"tl.to('.msg',{{backgroundColor:'#fff',borderColor:'#C49A2C',duration:.25}},{t_break:.3f});" + pop('#mis', t_break + 0.2)
    js += f"tl.set('#cur',{{opacity:1,x:0}},{t_reread:.3f});tl.to('#cur',{{x:{7*184},duration:3.2,ease:'none'}},{t_reread:.3f});tl.to('#cur',{{opacity:0,duration:.2}},{t_reread+3.2:.3f});"
    js += pop('#th', t_think)
    return cutaway(name, dur, hole, inner, js, css)

def reasons(name, dur, hole, items, title='Why it crawled'):
    """items: (t, head, sub)"""
    r = "".join(f'<div id="r{i}" class="rr"><span class="n">{i+1}</span><div><div class="h">{h}</div><div class="s">{s}</div></div></div>' for i, (t, h, s) in enumerate(items))
    inner = f"""<div class="abs kick" style="left:520px;top:100px">Claude Code + Inkling 2 Mini on my Mac</div>
<div class="abs serif" style="left:510px;top:140px;font-size:88px;line-height:1">{title}</div>
<div class="abs" style="left:520px;top:290px;width:1300px">{r}</div>"""
    css = """.rr{display:flex;gap:26px;align-items:flex-start;border-top:2px dashed var(--line);padding:18px 0}
.rr .n{font-family:InstrSerif;font-style:italic;font-size:64px;line-height:.8;color:var(--mustard);width:44px}
.rr .h{font-family:Manr;font-weight:800;font-size:36px}.rr .s{font-family:Manr;font-weight:500;font-size:27px;color:var(--muted);margin-top:4px}"""
    js = hide0([f'#r{i}' for i in range(len(items))]) + "".join(pop(f'#r{i}', t) for i, (t, h, s) in enumerate(items))
    return cutaway(name, dur, hole, inner, js, css)

def harness(name, dur, hole, t_cc, t_pi, t_tools, t_site):
    inner = f"""<div class="abs kick" style="left:520px;top:100px">The harness decides the prompt size</div>
<div class="abs serif" style="left:510px;top:140px;font-size:88px;line-height:1">Prefill was my <span style="font-style:italic;color:var(--red)">bottleneck</span></div>
<div id="cc" class="abs" style="left:520px;top:300px;width:560px">
 <div class="kick" style="color:var(--ink)">Claude Code</div>
 <div class="st" style="background:var(--ink)">system prompt</div><div class="st" style="background:var(--ink)">every tool definition</div><div class="st" style="background:var(--ink)">MCP servers</div><div class="st" style="background:var(--ink)">skill list + hooks</div>
 <div class="serif" style="font-size:54px;color:var(--red);margin-top:10px">20–30k tokens</div></div>
<div id="pi" class="abs" style="left:1180px;top:300px;width:560px">
 <div class="kick" style="color:var(--ink)">Pi · minimal harness</div>
 <div class="st" style="background:var(--red)">small system prompt</div>
 <div id="tools" style="display:flex;gap:10px;margin-top:12px"><span class="pill b">read</span><span class="pill b">write</span><span class="pill b">edit</span><span class="pill b">bash</span></div>
 <div class="serif" style="font-size:54px;color:var(--red);margin-top:18px">a fraction of it</div></div>
<div id="site" class="brw" style="left:1180px;top:640px;width:640px;height:380px;transform:rotate(1.5deg)"><div class="bar"><i></i><i></i><i></i><span class="url">pi.dev</span></div><div class="vp"><img id="pimg" src="../assets/pages/pi.jpg" style="width:100%"></div></div>"""
    css = ".st{color:var(--paper);border-radius:12px;padding:20px 24px;font-family:Manr;font-weight:700;font-size:30px;margin-top:10px}"
    js = hide0(['#cc', '#pi', '#tools', '#site']) + pop('#cc', t_cc) + pop('#pi', t_pi)
    js += f"tl.fromTo('#tools .pill',{{opacity:0,scale:.6}},{{opacity:1,scale:1,duration:.35,stagger:.15,ease:'back.out(2)'}},{t_tools:.3f});tl.set('#tools',{{opacity:1}},{t_tools:.3f});"
    js += f"tl.fromTo('#site',{{opacity:0,y:80}},{{opacity:1,y:0,duration:.6,ease:'{ENTER}'}},{t_site:.3f});tl.to('#pimg',{{y:-120,duration:5,ease:'power1.inOut'}},{t_site+0.6:.3f});"
    return cutaway(name, dur, hole, inner, js, css)

def skills_folder(name, dur, hole, t_new, t_link, t_only, t_hour):
    many = "".join(f'<div class="sk">{s}</div>' for s in ["agent-browser", "email", "obsidian", "vercel", "telegram", "deploy", "review", "qa", "scrape", "docs", "pdf", "+ 30 more"])
    inner = f"""<div class="abs kick" style="left:520px;top:100px">Trick for faster local sessions</div>
<div class="abs serif" style="left:510px;top:140px;font-size:88px;line-height:1">Load <span style="font-style:italic;color:var(--red)">one</span> skill, not all of them</div>
<div id="all" class="abs" style="left:520px;top:300px;width:600px"><div class="mono" style="font-size:26px;margin-bottom:12px">~/.pi/agent/skills/</div><div style="display:flex;flex-wrap:wrap;gap:10px">{many}</div></div>
<div id="new" class="abs" style="left:1200px;top:300px;width:640px"><div class="mono" style="font-size:26px;margin-bottom:12px">~/.pi/skills-game/</div>
 <div id="lnk" class="sk on">playwright-cli <span style="opacity:.6">→ symlink</span></div>
 <div id="cmd" class="mono" style="margin-top:30px;background:var(--ink);color:var(--paper);padding:18px 22px;border-radius:12px;font-size:23px;line-height:1.5">pi --skill ~/.pi/skills-game \\<br>&nbsp;&nbsp;&nbsp;--thinking low</div></div>
<div id="hr" class="abs hand" style="left:1220px;top:760px;font-size:64px;color:var(--red)">→ whole game built in ~1 hour</div>"""
    css = ".sk{font-family:JBM;font-size:22px;padding:10px 14px;border-radius:10px;background:#fff;border:2px solid var(--line)} .sk.on{border-color:var(--red);background:rgba(47,93,70,.12);font-size:28px;display:inline-block}"
    js = hide0(['#new', '#lnk', '#cmd', '#hr']) + pop('#all', 0.6) + pop('#new', t_new) + pop('#lnk', t_link)
    js += f"tl.to('#all .sk',{{opacity:.25,duration:.4,stagger:.03}},{t_only:.3f});" + pop('#cmd', t_only + 0.4) + pop('#hr', t_hour)
    return cutaway(name, dur, hole, inner, js, css)

def prompt_quote(name, dur, hole, lines, kick, extra=None):
    """lines: (t, html) big serif lines; extra: (t, html) hand note"""
    r = "".join(f'<div id="p{i}" class="pl">{h}</div>' for i, (t, h) in enumerate(lines))
    ex = f'<div id="ex" class="hand" style="font-size:54px;color:var(--red);margin-top:22px">{extra[1]}</div>' if extra else ''
    inner = f"""<div class="abs kick" style="left:520px;top:110px">{kick}</div><div class="abs" style="left:520px;top:170px;width:1320px">{r}{ex}</div>"""
    css = ".pl{font-family:InstrSerif;font-size:58px;line-height:1.12;padding:10px 0 10px 28px;border-left:6px solid var(--mustard);margin:16px 0}"
    js = hide0([f'#p{i}' for i in range(len(lines))] + (['#ex'] if extra else [])) + "".join(pop(f'#p{i}', t) for i, (t, h) in enumerate(lines))
    if extra: js += pop('#ex', extra[0])
    return cutaway(name, dur, hole, inner, js, css)

def three_sites(name, dur, hole, ts):
    def b(i, img, url, x, y, w, h, r):
        return f'<div id="s{i}" class="brw" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;transform:rotate({r}deg)"><div class="bar"><i></i><i></i><i></i><span class="url">{url}</span></div><div class="vp"><img id="i{i}" src="../assets/pages/{img}" style="width:100%"></div></div>'
    inner = f"""<div class="abs kick" style="left:70px;top:90px">Pick whichever runtime fits your machine</div>
{b(0,'ollama.jpg','ollama.com',70,190,340,560,-2)}{b(1,'unsloth.jpg','unsloth.ai',440,170,340,560,1.2)}{b(2,'lmstudio.jpg','lmstudio.ai',810,195,340,560,-1)}
<div id="lb" class="abs hand" style="left:160px;top:820px;font-size:64px;color:var(--red);transform:rotate(-2deg)">Ollama · Unsloth · LM Studio</div>"""
    js = hide0(['#s0', '#s1', '#s2', '#lb'])
    for i, t in enumerate(ts):
        js += f"tl.fromTo('#s{i}',{{opacity:0,y:70,scale:.9}},{{opacity:1,y:0,scale:1,duration:.55,ease:'{ENTER}'}},{t:.3f});tl.to('#i{i}',{{y:-160,duration:4,ease:'power1.inOut'}},{t+0.5:.3f});"
    js += pop('#lb', ts[-1] + 0.5)
    return cutaway(name, dur, hole, inner, js)
