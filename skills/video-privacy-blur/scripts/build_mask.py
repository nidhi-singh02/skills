"""boxes.json (+ protect regions from the rules file) -> grayscale mask video + covered time ranges.

White = cover this pixel. The mask runs at the refine rate; for each mask frame it unions the boxes of every sample
within +-hold seconds (so motion and partly-read secrets are covered), pads them, then subtracts protect regions
(e.g. the webcam bubble) using their real rounded shape.

usage: python3 build_mask.py boxes.json --rules rules.json --out work/mask.mkv
"""
import argparse
import bisect
import json
import subprocess

import numpy as np
from PIL import Image, ImageDraw

import common

DOWN = 4  # mask is stored at 1/4 resolution; apply_blur scales it back up


def protect_shape(sp, t):
    """Box [x0,y0,x1,y1] of protect spec `sp` at time t, or None. Spec: {box | keyframes[{t,box}], radius, t0, t1}."""
    if "t0" in sp and t < sp["t0"]:
        return None
    if "t1" in sp and t > sp["t1"]:
        return None
    kf = sp.get("keyframes")
    if kf:
        kf = sorted(kf, key=lambda k: k["t"])
        if t <= kf[0]["t"]:
            return kf[0]["box"]
        if t >= kf[-1]["t"]:
            return kf[-1]["box"]
        for a, b in zip(kf, kf[1:]):
            if a["t"] <= t <= b["t"]:
                f = (t - a["t"]) / max(1e-6, b["t"] - a["t"])
                return [x + (y - x) * f for x, y in zip(a["box"], b["box"])]
    return sp.get("box")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("boxes"); ap.add_argument("--rules"); ap.add_argument("--out", default="vpb_work/mask.mkv")
    ap.add_argument("--edge-grow", type=int, default=70, help="px added around boxes that appear or vanish (sliding toasts/drawers are not yet readable to OCR)")
    ap.add_argument("--edge-margin", type=int, default=90, help="a box appearing/vanishing within this many px of a frame edge is treated as sliding in/out of view")
    ap.add_argument("--edge-hold", type=float, default=1.0, help="seconds before/after such an event that the strip between the box and the frame edge stays covered")
    ap.add_argument("--hold", type=float, default=0.2, help="seconds each sample's boxes also cover either side: OCR reads long secrets partially in some frames")
    a = ap.parse_args()
    rules = common.load_rules(a.rules)
    d = json.load(open(a.boxes))
    W, H = d["size"]; mfps = max(d["base_fps"], d.get("refine_fps", d["base_fps"]))
    mw, mh = W // DOWN, H // DOWN
    ts = [s["t"] for s in d["samples"]]; bx = [s["boxes"] for s in d["samples"]]
    px, py = rules["pad_x"], rules["pad_y"]

    def near(b, group):
        return common.same_item(b, group) is not None

    grown = []   # per sample: the boxes that have no counterpart in the previous or next sample, enlarged
    for k, bs in enumerate(bx):
        prev = bx[k - 1] if k > 0 else []; nxt = bx[k + 1] if k + 1 < len(bx) else []
        g = []
        for b in bs:
            if not near(b, prev) or not near(b, nxt):
                g.append([b[0] - a.edge_grow, b[1] - a.edge_grow, b[2] + a.edge_grow, b[3] + a.edge_grow])
        grown.append(g)
    edge = []   # per sample: boxes that appear/vanish near a frame edge, stretched to that edge (partly visible text is unreadable to OCR)
    for k, bs in enumerate(bx):
        prev = bx[k - 1] if k > 0 else []; nxt = bx[k + 1] if k + 1 < len(bx) else []
        g = []
        for b in bs:
            if near(b, prev) and near(b, nxt):
                continue
            e = list(b[:4]); m = a.edge_margin
            if b[1] < m: e[1] = 0
            if H - b[3] < m: e[3] = H
            if b[0] < m: e[0] = 0
            if W - b[2] < m: e[2] = W
            if e != list(b[:4]):
                g.append(e)
        edge.append(g)
    n = int(d["duration"] * mfps) + 1
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{mw}x{mh}", "-r", str(mfps),
                          "-i", "-", "-c:v", "ffv1", "-pix_fmt", "gray", a.out], stdin=subprocess.PIPE)
    active = []
    for k in range(n):
        t = k / mfps
        f = np.zeros((mh, mw), np.uint8)
        # mask frame k shows video from [t, t+1/mfps): cover the union of every sample within +-hold seconds
        # (always at least the sample before and after), because OCR sees only part of a long secret in some frames
        j = bisect.bisect_right(ts, t + 1.0 / mfps) - 1
        lo = min(bisect.bisect_left(ts, t - a.hold), j - 1)
        hi = max(bisect.bisect_right(ts, t + 1.0 / mfps + a.hold), j + 2)
        for jj in range(max(0, lo), min(len(ts), hi)):
            for b in bx[jj] + grown[jj]:
                x0 = max(0, b[0] - px) / DOWN; y0 = max(0, b[1] - py) / DOWN
                x1 = min(W - 1, b[2] + px) / DOWN; y1 = min(H - 1, b[3] + py) / DOWN
                f[int(y0):int(y1) + 1, int(x0):int(x1) + 1] = 255
        elo = bisect.bisect_left(ts, t - a.edge_hold); ehi = bisect.bisect_right(ts, t + 1.0 / mfps + a.edge_hold)
        for jj in range(elo, ehi):
            for b in edge[jj]:
                x0 = max(0, b[0] - px) / DOWN; y0 = max(0, b[1] - py) / DOWN
                x1 = min(W - 1, b[2] + px) / DOWN; y1 = min(H - 1, b[3] + py) / DOWN
                f[int(y0):int(y1) + 1, int(x0):int(x1) + 1] = 255
        for sp in rules.get("protect", []):
            box = protect_shape(sp, t + 0.5 / mfps)
            if box:
                im = Image.new("L", (mw, mh), 0)
                x0, y0, x1, y1 = (v / DOWN for v in box)
                ImageDraw.Draw(im).rounded_rectangle((x0, y0, x1, y1), radius=sp.get("radius", 0.3) * min(x1 - x0, y1 - y0), fill=255)
                f[np.array(im) > 127] = 0
        if f.any():
            active.append(t)
        p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait()
    ranges = []
    for t in active:
        if ranges and t - ranges[-1][1] <= 1.5 / mfps:
            ranges[-1][1] = t
        else:
            ranges.append([t, t])
    ranges = [[round(x, 3), round(y + 1 / mfps, 3)] for x, y in ranges]
    json.dump(dict(fps=mfps, ranges=ranges), open(a.out.rsplit(".", 1)[0] + "_active.json", "w"))
    print(f"mask: {n} frames @ {mfps} fps, {len(ranges)} covered ranges -> {a.out}")


if __name__ == "__main__":
    main()
