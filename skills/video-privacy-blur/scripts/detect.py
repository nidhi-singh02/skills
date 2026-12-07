"""Find sensitive text in a video.

Pass 1: OCR frames at --fps (default 5). Boxes are carried through frames where OCR misses (selection highlight,
zoom blur) by chaining feature-based motion between neighbouring frames.
Pass 2 (adaptive): wherever boxes appear, vanish or move, re-OCR just those moments at --refine-fps (default 20),
so fast slides (toasts, drawers) are covered frame by frame instead of every 0.2 s.

usage: python3 detect.py VIDEO --rules rules.json --out work/boxes.json [--fps 5] [--refine-fps 20] [--start S --end E]
"""
import argparse
import json
import os
import sys
import threading
from concurrent.futures import ThreadPoolExecutor

import cv2
import numpy as np

import common

IDENT = np.array([[1, 0, 0], [0, 1, 0]], np.float64)


def features(rgb):
    g = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    sc = 960.0 / g.shape[1]
    g = cv2.resize(g, (960, int(g.shape[0] * sc)), interpolation=cv2.INTER_AREA)
    kp, des = cv2.ORB_create(2000, scaleFactor=1.2, nlevels=8, edgeThreshold=15, fastThreshold=7).detectAndCompute(g, None)
    return (np.float32([k.pt for k in kp]) if kp else np.zeros((0, 2), np.float32)), des, sc


def motion(a, b):
    """2x3 partial-affine mapping frame-a coords -> frame-b coords (960px space), or identity."""
    (pa, da, _), (pb, db, _) = a, b
    if da is None or db is None or len(pa) < 15 or len(pb) < 15:
        return IDENT
    m = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True).match(da, db)
    if len(m) < 15:
        return IDENT
    src = np.float32([pa[x.queryIdx] for x in m]); dst = np.float32([pb[x.trainIdx] for x in m])
    M, inl = cv2.estimateAffinePartial2D(src, dst, method=cv2.RANSAC, ransacReprojThreshold=2.5, maxIters=2000)
    return M if (M is not None and inl is not None and int(inl.sum()) >= 12) else IDENT


def chain(M1, M2):
    return (np.vstack([M2, [0, 0, 1]]) @ np.vstack([M1, [0, 0, 1]]))[:2]


def move_box(b, M, sc):
    pts = np.float32([[b[0] * sc, b[1] * sc], [b[2] * sc, b[1] * sc], [b[2] * sc, b[3] * sc], [b[0] * sc, b[3] * sc]])
    q = cv2.transform(pts[None], M)[0] / sc
    return [float(q[:, 0].min()), float(q[:, 1].min()), float(q[:, 0].max()), float(q[:, 1].max()), b[4]]


def ocr_pass(video, fps, W, H, start, end, rules, workers, with_features):
    """-> (n_frames, boxes{i}, feats{i}, empties). Frame i is at time start + i/fps."""
    boxes, feats, empties = {}, {}, [0]
    sem = threading.BoundedSemaphore(workers * 2); lock = threading.Lock()

    def work(i, rgb):
        try:
            toks = common.ocr_tokens(rgb, min_conf=rules["min_conf"])
            bx = [list(b) for b in common.sensitive_boxes(toks, rules, W)]
            f = features(rgb) if with_features else None
            with lock:
                boxes[i] = bx; feats[i] = f
                empties[0] += 0 if toks else 1
        finally:
            sem.release()

    n = 0
    with ThreadPoolExecutor(workers) as ex:
        for i, t, rgb in common.stream_frames(video, fps, W, H, start, end):
            sem.acquire(); ex.submit(work, i, rgb.copy()); n += 1
    return n, boxes, feats, empties[0]


def changed(a, b, move_tol=18.0):
    """True if an item appeared, vanished, or moved faster than move_tol px per sample between two neighbouring samples.
    (Different OCR word splits of the same line do not count as change.)"""
    for x in a:
        y = common.same_item(x, b)
        if y is None or abs((x[1] + x[3]) / 2 - (y[1] + y[3]) / 2) > move_tol or abs(x[0] - y[0]) > move_tol * 2:
            return True
    return any(common.same_item(y, a) is None for y in b)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("--rules"); ap.add_argument("--out", default="vpb_work/boxes.json")
    ap.add_argument("--fps", type=float, default=5.0); ap.add_argument("--refine-fps", type=float, default=20.0)
    ap.add_argument("--refine-pad", type=float, default=0.5, help="seconds re-sampled either side of each change")
    ap.add_argument("--no-refine", action="store_true")
    ap.add_argument("--start", type=float); ap.add_argument("--end", type=float)
    ap.add_argument("--gap-sec", type=float, default=1.5); ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    common.need("ffmpeg"); common.need("tesseract")
    rules = common.load_rules(a.rules)
    info = common.probe(a.video); W, H = info["width"], info["height"]
    t0 = a.start or 0.0
    n, boxes, feats, empt = ocr_pass(a.video, a.fps, W, H, a.start, a.end, rules, a.workers, True)
    if n and empt / n > 0.25:
        print(f"WARNING: {empt}/{n} sampled frames returned no OCR words - OCR may be failing; results unreliable", file=sys.stderr)
    # bridge OCR misses between two detections by moving the earlier boxes with the measured page motion
    gap = max(1, int(a.gap_sec * a.fps)); cache = {}; filled = 0

    def step(k):
        if k not in cache:
            cache[k] = motion(feats[k], feats[k + 1])
        return cache[k]

    for i in range(n):
        if boxes.get(i):
            continue
        p = next((k for k in range(i - 1, max(-1, i - gap - 1), -1) if boxes.get(k)), None)
        q = next((k for k in range(i + 1, min(n, i + gap + 1)) if boxes.get(k)), None)
        if p is None or q is None:
            continue
        M = IDENT
        for k in range(p, i):
            M = chain(M, step(k))
        boxes[i] = [move_box(b, M, feats[p][2]) for b in boxes[p]]; filled += 1
    samples = {round(t0 + i / a.fps, 4): boxes.get(i, []) for i in range(n)}
    # pass 2: re-sample around every change at a finer rate
    refined = 0
    if not a.no_refine and a.refine_fps > a.fps:
        wins = []
        for i in range(n - 1):
            if changed(boxes.get(i, []), boxes.get(i + 1, [])):
                lo, hi = t0 + i / a.fps - a.refine_pad, t0 + (i + 1) / a.fps + a.refine_pad
                if wins and lo <= wins[-1][1]:
                    wins[-1][1] = max(wins[-1][1], hi)
                else:
                    wins.append([lo, hi])
        for lo, hi in wins:
            lo = max(lo, a.start or 0.0); hi = min(hi, info["duration"] if a.end is None else a.end)
            if hi - lo < 0.05:
                continue
            m, bx, _, _ = ocr_pass(a.video, a.refine_fps, W, H, lo, hi, rules, a.workers, False)
            for j in range(m):
                samples[round(lo + j / a.refine_fps, 4)] = bx.get(j, []); refined += 1
    ts = sorted(samples)
    out = dict(video=a.video, size=[W, H], base_fps=a.fps, refine_fps=a.refine_fps, duration=info["duration"],
               samples=[dict(t=t, boxes=samples[t]) for t in ts])
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    json.dump(out, open(a.out, "w"))
    hit = sum(1 for t in ts if samples[t])
    print(f"{n} base frames @ {a.fps} fps (+{refined} refined @ {a.refine_fps} fps); {hit}/{len(ts)} samples have boxes ({filled} bridged); empty-OCR base frames: {empt}; wrote {a.out}")


if __name__ == "__main__":
    main()
