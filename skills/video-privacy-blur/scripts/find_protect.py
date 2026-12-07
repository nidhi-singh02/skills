"""Measure a webcam bubble (or any overlay that must stay clear) over time and print a `protect` rules entry.

It looks inside a search ROI for the largest region that differs from the dominant background colour, once every
--every seconds. Works for a camera bubble on a light/plain page. ALWAYS eyeball the debug sheet it writes.

usage: python3 find_protect.py VIDEO --roi 900,0,1280,500 [--every 0.5] [--sheet work/protect_check.jpg]
"""
import argparse
import json

import cv2
import numpy as np

import common


def bbox(rgb, roi, min_area, min_size=121):
    x0, y0, x1, y1 = roi
    c = rgb[y0:y1, x0:x1].astype(np.int16)
    q = (c // 16).reshape(-1, 3)
    key = q[:, 0] * 256 + q[:, 1] * 16 + q[:, 2]
    mode = np.bincount(key).argmax()
    bg = np.array([mode // 256, (mode // 16) % 16, mode % 16]) * 16 + 8
    m = (np.abs(c - bg).sum(axis=2) > 90).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))   # small: bigger values glue the bubble to nearby bars
    # opening with a big kernel deletes anything thinner than min_size (header bars, text rows, scrollbars)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((min_size, min_size), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    if n < 2:
        return None
    i = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    x, y, w, h, area = st[i]
    if area < min_area:
        return None
    return [int(x + x0), int(y + y0), int(x + x0 + w), int(y + y0 + h)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("--roi", required=True, help="x0,y0,x1,y1 region that contains the bubble at all times")
    ap.add_argument("--every", type=float, default=0.5); ap.add_argument("--min-area", type=int, default=20000); ap.add_argument("--min-size", type=int, default=121, help="thinnest feature (px) that may count as the bubble")
    ap.add_argument("--radius", type=float, default=0.3); ap.add_argument("--sheet", default="vpb_work/protect_check.jpg")
    a = ap.parse_args()
    roi = [int(v) for v in a.roi.split(",")]
    info = common.probe(a.video); W, H = info["width"], info["height"]
    kfs, tiles, prev = [], [], None
    for i, t, rgb in common.stream_frames(a.video, 1.0 / a.every, W, H):
        b = bbox(rgb, roi, a.min_area, a.min_size | 1)
        if b is None:
            continue
        if prev is None or max(abs(u - v) for u, v in zip(b, prev)) > 3:   # keep only changes
            kfs.append(dict(t=round(t, 3), box=b)); prev = b
        if len(tiles) < 12 and i % max(1, int(1 / a.every * 3)) == 0:
            v = rgb.copy(); cv2.rectangle(v, (b[0], b[1]), (b[2], b[3]), (255, 0, 0), 4)
            tiles.append(cv2.resize(v, (W // 3, H // 3)))
    if tiles:
        import os
        os.makedirs(os.path.dirname(os.path.abspath(a.sheet)), exist_ok=True)
        rows = [np.hstack(tiles[k:k + 4] + [np.zeros_like(tiles[0])] * (4 - len(tiles[k:k + 4]))) for k in range(0, len(tiles), 4)]
        cv2.imwrite(a.sheet, cv2.cvtColor(np.vstack(rows), cv2.COLOR_RGB2BGR))
    print(json.dumps({"protect": [dict(radius=a.radius, keyframes=kfs)]}, indent=1))
    print(f"# {len(kfs)} keyframes; check the red boxes in {a.sheet} before using", flush=True)


if __name__ == "__main__":
    main()
