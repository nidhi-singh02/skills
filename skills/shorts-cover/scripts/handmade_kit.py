#!/usr/bin/env python3
"""Hand-made cover kit (1080x1920): a real photo with real things stuck on it.

Library for cover_example.py; see ../SKILL.md. All x/y/size arguments are in 1080x1920 space unless a
name says `src`. Paper and marker pieces are drawn at 2x (S) and scaled down by finish().
Needs: pillow, numpy. Lettering uses Marker Felt (a macOS system font). Elsewhere, point the
SHORTS_COVER_MARKER_FONT environment variable at any marker-style .ttf/.otf/.ttc you have the rights to use.

CLI helpers:
  python3 handmade_kit.py grid <image> <out.png> [--crop x0,y0,x1,y1] [--step N]
      numbered coordinate grid over an image, to read off a face centre or a chart point in source pixels
  python3 handmade_kit.py review <out.png> <cover1.png> [cover2.png ...]
      review sheet: each cover full size, its centre 4:5 Instagram grid crop, and at phone-feed size
  python3 handmade_kit.py faces <out.png> --box x0,y0,x1,y1 <frame1.png> [frame2.png ...]
      the same source-pixel box cut from every candidate frame, labelled, big enough to judge eyes and smile
"""
import colorsys, math, os, random, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, S = 1080, 1920, 2
SIZE = (W * S, H * S)
MARKER = os.environ.get("SHORTS_COVER_MARKER_FONT", "/System/Library/Fonts/MarkerFelt.ttc")  # .ttc index 1 = Wide (headlines), 0 = Thin
GRID_TOP, GRID_BOTTOM = 285, 1635                        # centre 4:5 crop of a 9:16 cover (Instagram grid)

def rnd(a, b): return random.uniform(a, b)
def mf(sz, idx=1):
    if not Path(MARKER).exists():
        sys.exit(f"marker font not found: {MARKER}. Set SHORTS_COVER_MARKER_FONT to a marker-style font file.")
    return ImageFont.truetype(MARKER, int(sz), index=idx if MARKER.lower().endswith(".ttc") else 0)
def seed(n): random.seed(n); np.random.seed(n)

# ------------------------------------------------------------------ hand tools
def wl(d, pts, w, col, jit=3.0, seg=16):
    """wobbly marker line through pts (2x pixel coords)."""
    out = []
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        n = max(2, int(math.hypot(x1 - x0, y1 - y0) / seg))
        for i in range(n):
            t = i / n; out.append((x0 + (x1 - x0) * t + rnd(-jit, jit), y0 + (y1 - y0) * t + rnd(-jit, jit)))
    out.append(pts[-1]); d.line(out, fill=col, width=int(w), joint="curve"); r = w / 2
    for p in (out[0], out[-1]): d.ellipse((p[0] - r, p[1] - r, p[0] + r, p[1] + r), fill=col)

def loose_ellipse(d, cx, cy, rx, ry, w, col, turns=1.15, jit=4):
    """scribbled circle that overshoots its start (2x pixel coords)."""
    pts = []; a0 = rnd(0, 6.28)
    for i in range(int(60 * turns)):
        a = a0 + 2 * math.pi * turns * i / (60 * turns); k = 1 + 0.05 * math.sin(a * 2 + 1) + i / (60 * turns) * 0.06
        pts.append((cx + rx * k * math.cos(a) + rnd(-jit, jit), cy + ry * k * math.sin(a) + rnd(-jit, jit)))
    d.line(pts, fill=col, width=int(w), joint="curve"); r = w / 2
    for p in (pts[0], pts[-1]): d.ellipse((p[0] - r, p[1] - r, p[0] + r, p[1] + r), fill=col)

def paper_poly(corners, col, jit=5, step=70, edge=(28, 14, 30), edge_w=3.5):
    """hand-cut paper from a polygon (1080-space corners): wobbly edge, paper grain, marker outline."""
    C = [(x * S, y * S) for x, y in corners]; jit *= S; step *= S; pts = []
    for a, b in zip(C, C[1:] + C[:1]):
        n = max(2, int(math.hypot(b[0] - a[0], b[1] - a[1]) / step))
        for i in range(n): t = i / n; pts.append((a[0] + (b[0] - a[0]) * t + rnd(-jit, jit), a[1] + (b[1] - a[1]) * t + rnd(-jit, jit)))
    m = Image.new("L", SIZE, 0); ImageDraw.Draw(m).polygon(pts, fill=255)
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    x0, y0 = max(0, int(min(xs)) - 8), max(0, int(min(ys)) - 8); x1, y1 = min(SIZE[0], int(max(xs)) + 8), min(SIZE[1], int(max(ys)) + 8)
    w, h = max(2, x1 - x0), max(2, y1 - y0)
    coarse = np.asarray(Image.fromarray(np.random.normal(0, 10, (h // 90 + 2, w // 90 + 2)).astype(np.float32), mode="F").resize((w, h), Image.BICUBIC))
    grain = np.random.normal(0, 3.0, (h, w)) + coarse
    tile = Image.fromarray(np.clip(np.array(col, np.float32)[None, None, :] + grain[..., None], 0, 255).astype("uint8")).convert("RGBA")
    img = Image.new("RGBA", SIZE, (0, 0, 0, 0)); img.paste(tile, (x0, y0)); img.putalpha(m)
    if edge_w: ImageDraw.Draw(img).line(pts + [pts[0]], fill=tuple(edge) + (255,), width=int(edge_w * S), joint="curve")
    return img

def paper(x0, y0, x1, y1, col, rot=0, **kw):
    img = paper_poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col, **kw)
    return rot_about(img, rot, (x0 + x1) / 2, (y0 + y1) / 2) if rot else img

def drop(layer, off=(10, 14), blur=14, op=0.5):
    a = layer.split()[3].filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * op))
    sh = Image.new("RGBA", layer.size, (8, 4, 16, 0)); sh.putalpha(a); out = Image.new("RGBA", layer.size, (0, 0, 0, 0)); out.alpha_composite(sh, off); return out

def hand_text(txt, cx, cy, sz, col, rot=0, jit_rot=2.4, jit_y=3, sp=1, idx=1, stroke=0, sc=(28, 14, 30)):
    """marker lettering, every letter slightly rotated and shifted. Returns a 2x layer."""
    lay = Image.new("RGBA", SIZE, (0, 0, 0, 0)); f = mf(sz * S, idx); d0 = ImageDraw.Draw(lay)
    ws = [d0.textlength(c, font=f) for c in txt]; tot = sum(ws) + sp * S * (len(txt) - 1); x = cx * S - tot / 2
    for c, w in zip(txt, ws):
        g = Image.new("RGBA", (int(sz * S * 1.7), int(sz * S * 1.7)), (0, 0, 0, 0))
        ImageDraw.Draw(g).text((g.width / 2, g.height / 2), c, font=f, fill=tuple(col) + (255,), anchor="mm", stroke_width=int(stroke * S), stroke_fill=tuple(sc) + (255,))
        g = g.rotate(rnd(-jit_rot, jit_rot), resample=Image.BICUBIC)
        lay.alpha_composite(g, (int(x + w / 2 - g.width / 2), int(cy * S - g.height / 2 + rnd(-jit_y, jit_y) * S))); x += w + sp * S
    return rot_about(lay, rot, cx, cy) if rot else lay

def text_w(txt, sz, sp=1, idx=1):
    f = mf(sz * S, idx); d = ImageDraw.Draw(Image.new("L", (4, 4)))
    return (sum(d.textlength(c, font=f) for c in txt) + sp * S * (len(txt) - 1)) / S

def rot_about(layer, ang, cx, cy): return layer.rotate(ang, resample=Image.BICUBIC, center=(cx * S, cy * S))

class Front:
    """2x canvas for the paper and marker pieces; put() adds each with its own soft shadow."""
    def __init__(self): self.im = Image.new("RGBA", SIZE, (0, 0, 0, 0))
    def put(self, layer, sh=True, off=(8, 12), blur=10, op=0.5):
        if sh: self.im.alpha_composite(drop(layer, (off[0] * S // 2, off[1] * S // 2), blur * S // 2, op))
        self.im.alpha_composite(layer)

def arrow(pts, w=9, col=(255, 84, 44), head=34):
    """marker arrow through pts; the head sits on the last point."""
    lay = Image.new("RGBA", SIZE, (0, 0, 0, 0)); d = ImageDraw.Draw(lay); P = [(x * S, y * S) for x, y in pts]
    wl(d, P, w * S, tuple(col) + (255,), jit=2.5 * S, seg=40)
    (x0, y0), (x1, y1) = P[-2], P[-1]; a = math.atan2(y1 - y0, x1 - x0)
    for da in (2.55, -2.55): wl(d, [(x1, y1), (x1 + head * S * math.cos(a + da), y1 + head * S * math.sin(a + da))], w * S, tuple(col) + (255,), jit=1.5 * S, seg=40)
    return lay

def finish(img, front, out, vig=0.1):
    """composite the front layer onto the photo, add film grain and a light vignette, save."""
    img = img.convert("RGBA"); img.alpha_composite(front.im.resize((W, H), Image.LANCZOS))
    yy, xx = np.mgrid[0:H, 0:W]; arr = np.asarray(img.convert("RGB")).astype(np.float32)
    arr += np.random.normal(0, 5.5, arr.shape[:2])[..., None]
    arr *= (1 - vig * np.clip(np.hypot((xx - 540) / 780, (yy - 960) / 1180) - 0.45, 0, 1) ** 1.5)[..., None]
    Image.fromarray(np.clip(arr, 0, 255).astype("uint8")).save(out); return str(out)

# ------------------------------------------------------------------ the photo
def _crop(im, face_xy, zoom, face_y, face_x, fill):
    """9:16 crop of a portrait source so the face centre lands at (face_x*W, face_y*H); zoom 1.0 = full width."""
    cx, cy = face_xy; cw = im.width / zoom; ch = cw * 16 / 9; x0 = cx - face_x * cw; y0 = cy - face_y * ch
    box = (int(x0), int(y0), int(x0 + cw), int(y0 + ch)); out = Image.new(im.mode, (box[2] - box[0], box[3] - box[1]), fill)
    if box[0] < 0 or box[1] < 0 or box[2] > im.width or box[3] > im.height:
        print(f"WARNING: crop {box} runs off the {im.width}x{im.height} photo; the gap is filled with black. "
              f"Raise face_y, lower zoom, or move face_x.", file=sys.stderr)
    sx0, sy0, sx1, sy1 = max(0, box[0]), max(0, box[1]), min(im.width, box[2]), min(im.height, box[3])
    out.paste(im.crop((sx0, sy0, sx1, sy1)), (sx0 - box[0], sy0 - box[1])); return out.resize((W, H), Image.LANCZOS)

def frame_crop(frame_path, face_xy, zoom=1.24, face_y=0.42, face_x=0.5):
    """the untouched photo, framed. face_xy = face centre in SOURCE pixels (read it with the grid helper)."""
    return _crop(Image.open(frame_path).convert("RGB"), face_xy, zoom, face_y, face_x, (0, 0, 0)).convert("RGBA")

def matte_crop(matte_path, frame_path, face_xy, zoom=1.24, face_y=0.42, face_x=0.5):
    """person matte (white = person) framed exactly like frame_crop. Make the matte with segment.swift."""
    src = Image.open(frame_path).size
    m = Image.open(matte_path).convert("L").resize(src, Image.BILINEAR)
    return _crop(m, face_xy, zoom, face_y, face_x, 0).filter(ImageFilter.GaussianBlur(1.2))

def logo_behind_head(img, logo, matte, size=400, cx=806, cy=432, rot=9, border=(252, 248, 240)):
    """big die-cut logo sticker, tucked BEHIND the person (hidden wherever the matte says person)."""
    lg = logo.convert("RGBA").resize((size, int(size * logo.height / logo.width)), Image.LANCZOS)
    pad = 60; st = Image.new("RGBA", (lg.width + 2 * pad, lg.height + 2 * pad), (0, 0, 0, 0)); st.alpha_composite(lg, (pad, pad))
    a = st.getchannel("A").point(lambda v: 255 if v > 60 else 0).filter(ImageFilter.MaxFilter(27)).filter(ImageFilter.GaussianBlur(3)).point(lambda v: 255 if v > 100 else 0).filter(ImageFilter.GaussianBlur(1.2))
    bd = Image.new("RGBA", st.size, tuple(border) + (0,)); bd.putalpha(a); bd.alpha_composite(st)
    bd = bd.rotate(rot, resample=Image.BICUBIC, expand=True)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); lay.alpha_composite(bd, (int(cx - bd.width / 2), int(cy - bd.height / 2)))
    grp = Image.new("RGBA", (W, H), (0, 0, 0, 0)); grp.alpha_composite(drop(lay, (8, 14), 16, .55)); grp.alpha_composite(lay)
    keep = np.asarray(grp.getchannel("A")).astype(np.float32) * (1 - np.asarray(matte).astype(np.float32) / 255)
    grp.putalpha(Image.fromarray(keep.astype(np.uint8))); img.alpha_composite(grp); return img

def brand_palette(logo_path):
    """colours for the paper pieces, sampled from the official logo: main, deep, ink (outlines), white, accent (one pen colour)."""
    a = np.asarray(Image.open(logo_path).convert("RGBA")).reshape(-1, 4); a = a[a[:, 3] > 200][:, :3].astype(int)
    sat = a.max(1) - a.min(1); c = a[sat > 40] if (sat > 40).sum() > 50 else a
    q = c // 16; keys, inv, cnt = np.unique(q, axis=0, return_inverse=True, return_counts=True)
    main = tuple(int(v) for v in c[inv.reshape(-1) == int(np.argmax(cnt))].mean(axis=0))
    h, l, s = colorsys.rgb_to_hls(*[v / 255 for v in main])
    def hl(L, Sx): return tuple(int(v * 255) for v in colorsys.hls_to_rgb(h, L, Sx))
    warm = h < 0.17 or h > 0.92                                        # red / orange / yellow brand
    return dict(main=main, deep=hl(max(0.12, l * 0.8), s), ink=hl(0.17, min(1, s * 0.75)), white=(250, 250, 255),
                accent=(36, 72, 220) if warm else (255, 84, 44))

# ------------------------------------------------------------------ pieces
def strip(fr, y0, y1, text, sz, bg, fg, edge, rot=-1.2, sp=1):
    """full-width paper strip with the headline. Returns (mid_y, text_width)."""
    mid = (y0 + y1) / 2
    fr.put(paper(-30, y0, W + 30, y1, bg, rot=rot, jit=5, step=60, edge=edge))
    fr.put(hand_text(text, 540, mid - 2, sz, fg, rot=rot, jit_rot=2.2, jit_y=3, sp=sp), sh=False)
    return mid, text_w(text, sz, sp=sp)

def strike(fr, mid, tw, col, rot=-1.2, w=8, low=20, rise=24):
    """one thin pen stroke, low through the letters, so the words still read first.
    It starts `low` px under the strip's mid line and climbs `rise` px left to right; rise=8 keeps it in the lower half throughout."""
    sl = Image.new("RGBA", SIZE, (0, 0, 0, 0))
    wl(ImageDraw.Draw(sl), [((540 - tw / 2 - 28) * S, (mid + low) * S), (540 * S, (mid + low - rise * 0.42) * S), ((540 + tw / 2 + 28) * S, (mid + low - rise) * S)], w * S, tuple(col) + (255,), jit=1.6 * S, seg=80)
    fr.put(rot_about(sl, rot, 540, mid), off=(3, 5), blur=4)

def circle(fr, cx, cy, rx, ry, col, w=9):
    """scribbled ring, e.g. round the key number. Keep it at least 20px inside the frame edge."""
    dl = Image.new("RGBA", SIZE, (0, 0, 0, 0))
    loose_ellipse(ImageDraw.Draw(dl), cx * S, cy * S, rx * S, ry * S, w * S, tuple(col) + (255,), turns=1.2, jit=2.5 * S)
    fr.put(dl, off=(5, 8), blur=6)

def note(fr, x0, y0, w, h, lines, bg, edge, rot=-3):
    """paper note (no tape). lines = [(text, size, colour, centre_y_offset, stroke_px), ...]"""
    cx, cy = x0 + w / 2, y0 + h / 2
    g = Image.new("RGBA", SIZE, (0, 0, 0, 0)); g.alpha_composite(paper(x0, y0, x0 + w, y0 + h, bg, jit=4, step=50, edge=edge))
    for text, sz, col, dy, stroke in lines:
        g.alpha_composite(hand_text(text, cx, y0 + dy, sz, col, sp=1, stroke=stroke, sc=edge))
    fr.put(rot_about(g, rot, cx, cy), off=(8, 12), blur=10)

def tag(fr, text, x_left, cy, sz, bg, fg, edge, rot=-6):
    """small paper label, e.g. the product name beside the logo."""
    tw = text_w(text, sz, sp=1) + 52; th = sz * 1.15 + 34; cx = x_left + tw / 2
    t = Image.new("RGBA", SIZE, (0, 0, 0, 0)); t.alpha_composite(paper(cx - tw / 2, cy - th / 2, cx + tw / 2, cy + th / 2, bg, jit=3, step=40, edge=edge, edge_w=2.5))
    t.alpha_composite(hand_text(text, cx, cy - 2, sz, fg, jit_rot=2.2, jit_y=2, sp=1))
    fr.put(rot_about(t, rot, cx, cy), off=(8, 12), blur=10)

def proof_card(fr, image_path, crop, x0, y0, cw, legend=None, marks=(), mark_col=(255, 84, 44), rot=3.5, pad=16, mark_r=(20, 15), mark_dy=7, link=True):
    """white card holding a REAL crop of an official chart or screenshot, with a pen ring on each of `marks`.
    crop / legend / marks are in the image's own pixels.
    legend = box of the image's own legend OR title row, pasted across the top so the card says what it shows.
    Line chart: two marks [winner, the one it beats], small ring just under each point (defaults), link=True
    draws an arrow from marks[1] to marks[0].  Bar chart or table: ONE mark at the centre of the numbers to
    compare, a wide ring round them (e.g. mark_r=(72, 28), mark_dy=0), link=False.
    Returns (bottom_y, [mark positions in 1080-space, before the card's rotation])."""
    ch = Image.open(image_path).convert("RGB"); X0, Y0, X1, Y1 = crop; LG = 54 if legend else 0
    k = (cw - 2 * pad) / (X1 - X0); chh = (Y1 - Y0) * k + 2 * pad + LG; cx, cy = x0 + cw / 2, y0 + chh / 2
    g = Image.new("RGBA", SIZE, (0, 0, 0, 0))
    ImageDraw.Draw(g).rectangle((x0 * S, y0 * S, (x0 + cw) * S, (y0 + chh) * S), fill=(255, 255, 255, 255))
    g.paste(ch.crop(crop).resize((int((cw - 2 * pad) * S), int((Y1 - Y0) * k * S)), Image.LANCZOS), (int((x0 + pad) * S), int((y0 + pad + LG) * S)))
    if legend:
        leg = ch.crop(legend); lw = cw - 2 * pad - 16; lh = min(LG - 8, lw * leg.height / leg.width); lw = lh * leg.width / leg.height
        g.paste(leg.resize((int(lw * S), int(lh * S)), Image.LANCZOS), (int((x0 + pad + 8) * S), int((y0 + pad + (LG - lh) / 2) * S)))
    d = ImageDraw.Draw(g); pts = [(x0 + pad + (px - X0) * k, y0 + pad + LG + (py - Y0) * k) for px, py in marks]
    for i, (mx, my) in enumerate(pts):                     # ring sits just below the point so its label stays readable
        loose_ellipse(d, mx * S, (my + mark_dy) * S, mark_r[0] * S, mark_r[1] * S, 6 * S, tuple(mark_col) + (255,), turns=1.2 - 0.05 * i, jit=1.0 * S)
    fr.put(rot_about(g, rot, cx, cy), off=(10, 16), blur=14)
    if link and len(pts) >= 2:
        (nx, ny), (ox, oy) = pts[0], pts[1]; sgn = 1 if ox > nx else -1
        a = arrow([(ox - sgn * 30, oy + 2), ((ox + nx) / 2, (oy + ny) / 2 - 22), (nx + sgn * 32, ny + 8)], w=7, col=mark_col, head=24)
        fr.put(rot_about(a, rot, cx, cy), off=(4, 6), blur=5)
    return y0 + chh, pts

# ------------------------------------------------------------------ helpers for looking
def coord_grid(image_path, out, crop=None, step=None):
    """save the image (or a crop) with a labelled coordinate grid, to read off source-pixel positions."""
    im = Image.open(image_path).convert("RGB"); x0, y0, x1, y1 = crop or (0, 0, im.width, im.height); im = im.crop((x0, y0, x1, y1))
    k = min(1.0, 1600 / max(im.size)); view = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS); d = ImageDraw.Draw(view)
    step = step or max(50, int(round(max(im.size) / 12 / 50)) * 50)
    try: f = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", 16)
    except Exception: f = None
    for x in range((x0 // step + 1) * step, x1, step): d.line(((x - x0) * k, 0, (x - x0) * k, view.height), fill=(255, 0, 0)); d.text(((x - x0) * k + 3, 3), str(x), fill=(255, 0, 0), font=f)
    for y in range((y0 // step + 1) * step, y1, step): d.line((0, (y - y0) * k, view.width, (y - y0) * k), fill=(0, 150, 0)); d.text((3, (y - y0) * k + 3), str(y), fill=(0, 120, 0), font=f)
    view.save(out); return str(out)

def review_sheet(paths, out):
    """one image per round: each cover full, its centre 4:5 grid crop, and at phone-feed size (180px wide)."""
    tw, th = 540, 960; col = tw + 12 + 400 + 12 + 180 + 30; sheet = Image.new("RGB", (col * len(paths), th + 20), (18, 18, 18))
    for i, p in enumerate(paths):
        im = Image.open(p).convert("RGB"); x = i * col
        sheet.paste(im.resize((tw, th), Image.LANCZOS), (x, 10))
        sheet.paste(im.crop((0, GRID_TOP, W, GRID_BOTTOM)).resize((400, 500), Image.LANCZOS), (x + tw + 12, 10))
        sheet.paste(im.resize((180, 320), Image.LANCZOS), (x + tw + 12 + 400 + 12, 10))
    sheet.save(out); return str(out)

def face_sheet(paths, out, box):
    """the same box (source pixels) from every candidate frame, labelled with its file name."""
    tiles = []
    for p in paths:
        im = Image.open(p).convert("RGB").crop(box); im = im.resize((360, int(360 * im.height / im.width)), Image.LANCZOS)
        ImageDraw.Draw(im).rectangle((0, 0, 150, 26), fill=(0, 0, 0)); ImageDraw.Draw(im).text((6, 6), Path(p).stem, fill=(255, 255, 0)); tiles.append(im)
    cols = min(6, len(tiles)); rows = -(-len(tiles) // cols); tw, th = tiles[0].size
    sheet = Image.new("RGB", (cols * tw, rows * th), (18, 18, 18))
    for i, im in enumerate(tiles): sheet.paste(im, ((i % cols) * tw, (i // cols) * th))
    sheet.save(out); return str(out)

if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) >= 3 and a[0] == "grid":
        crop = tuple(int(v) for v in a[a.index("--crop") + 1].split(",")) if "--crop" in a else None
        step = int(a[a.index("--step") + 1]) if "--step" in a else None
        print(coord_grid(a[1], a[2], crop, step))
    elif len(a) >= 3 and a[0] == "review": print(review_sheet(a[2:], a[1]))
    elif len(a) >= 5 and a[0] == "faces" and "--box" in a:
        i = a.index("--box"); box = tuple(int(v) for v in a[i + 1].split(",")); print(face_sheet([p for j, p in enumerate(a[2:], 2) if j not in (i, i + 1)], a[1], box))
    else: sys.exit(__doc__)
