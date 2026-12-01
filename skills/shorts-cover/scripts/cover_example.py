#!/usr/bin/env python3
"""Worked example of the hand-made paper cover (real room photo, big logo behind the head, product tag,
struck-through headline, note with arrow, official chart card). The CONFIG below is placeholder content.

Copy to <edit>/thumbnail/build_cover.py, then edit CONFIG (what is on the cover) and, when the shot or the
proof image differs, LAYOUT (where it sits). Point SHORTS_COVER_KIT at this skill's scripts/ folder (or keep
handmade_kit.py next to the copy), then run from <edit>/thumbnail:
    SHORTS_COVER_KIT=<skill>/scripts uv run --with pillow --with numpy python build_cover.py
Paths in CONFIG are relative to the copy's folder. Each build writes <out> and review_<out>.
See the shorts-cover SKILL.md for the rules behind each choice.
"""
import os, sys
from pathlib import Path
from PIL import Image
sys.dont_write_bytecode = True                       # keep __pycache__ out of the skill folder
sys.path.insert(0, os.environ.get("SHORTS_COVER_KIT", str(Path(__file__).resolve().parent)))
import handmade_kit as K

T = Path(__file__).resolve().parent
CONFIG = dict(
    out="thumbnail_v1.png",          # new name for every round; never overwrite an earlier one
    # the photo: a smile frame straight from the take, and its person matte (segment.swift)
    frame="smiles/s_03.png", matte="smiles/m_03.png",
    face_xy=(1310, 1850),            # point between nose and mouth, in the frame's own pixels (handmade_kit.py grid)
    # the product
    logo="../assets/logo.png",       # official logo, transparent PNG (scripts/logo.py)
    name="ACME MODEL",
    # the headline: a way of looking at it that the video argues against, struck through; the note hands off to the proof
    headline="COST PER TOKEN", struck=True,
    note=("LOOK HERE", "INSTEAD"),
    # the proof: a real crop of the official chart, in the chart image's own pixels
    proof="../assets/chart.png",
    proof_crop=(1790, 420, 2930, 1040),      # just the plotted lines
    proof_legend=(2130, 165, 2945, 235),     # the chart's own legend (or title) row
    proof_marks=[(2068, 513), (2808, 671)],  # line chart: [the point that wins, the point it beats]
)
LAYOUT = dict(                       # 1080x1920 space; these are the accepted positions
    zoom=1.24, face_y=0.42,          # face lands 42% down. Lower face_y to lift the person if a hand sits where the strip goes
    face_x=0.513,                    # 0.5 = centred; nudged here because a centred crop ran 20px off the right of the photo
    logo=dict(size=400, cx=806, cy=432, rot=9),      # its top edge may poke above the 4:5 crop; nothing else may
    tag=dict(x_left=24, cy=424, sz=74),
    strip=dict(y0=1058, y1=1232, sz=108),            # just under the chin, clear of fingers and mic
    card=dict(x=464, y=1250, w=592),
    note=dict(x=20, y=1296, w=418, h=292),
    marks=dict(mark_r=(20, 15), mark_dy=7, link=True),   # bar chart: one mark, mark_r=(72, 28), mark_dy=0, link=False
    strike=dict(low=20, rise=24),
)

def build(c=CONFIG, L=LAYOUT, seed=4):
    K.seed(seed)
    pal = K.brand_palette(T / c["logo"])                      # paper colours come from the product's own logo
    main, ink, white, accent = pal["main"], pal["ink"], pal["white"], pal["accent"]
    img = K.frame_crop(T / c["frame"], c["face_xy"], L["zoom"], L["face_y"], L["face_x"])
    matte = K.matte_crop(T / c["matte"], T / c["frame"], c["face_xy"], L["zoom"], L["face_y"], L["face_x"])
    K.logo_behind_head(img, Image.open(T / c["logo"]), matte, **L["logo"])
    fr = K.Front()
    # headline strip
    s = L["strip"]; mid, tw = K.strip(fr, s["y0"], s["y1"], c["headline"], s["sz"], bg=main, fg=white, edge=ink)
    if c.get("struck"): K.strike(fr, mid, tw, accent, **L["strike"])
    # proof card bottom right
    cd = L["card"]
    bottom, _ = K.proof_card(fr, T / c["proof"], c["proof_crop"], cd["x"], cd["y"], cd["w"], legend=c.get("proof_legend"),
                             marks=c["proof_marks"], mark_col=accent, **L["marks"])
    # note bottom left, with an arrow that ends just inside the card's left edge, two thirds of the way down it
    n = L["note"]
    K.note(fr, n["x"], n["y"], n["w"], n["h"], [(c["note"][0], 70, ink, 66, 0), (c["note"][1], 78, main, 152, 2)], bg=white, edge=ink)
    end = (cd["x"] + 60, cd["y"] + (bottom - cd["y"]) * 0.66)
    fr.put(K.arrow([(n["x"] + 110, n["y"] + n["h"] - 56), (n["x"] + 300, n["y"] + n["h"] - 42), end], w=11, col=accent, head=36), off=(4, 6), blur=5)
    # product name beside the logo
    K.tag(fr, c["name"], L["tag"]["x_left"], L["tag"]["cy"], L["tag"]["sz"], bg=ink, fg=white, edge=white)
    return K.finish(img, fr, T / c["out"], vig=0.1)

if __name__ == "__main__":
    out = build()
    print("cover", out)
    print("review", K.review_sheet([out], T / f"review_{Path(out).name}"))
