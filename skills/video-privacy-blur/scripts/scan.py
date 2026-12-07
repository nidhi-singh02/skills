"""Verify a blurred video: OCR it (every second, and densely inside the covered ranges) and fail on any leak.

Exit codes: 0 clean | 1 sensitive text found | 2 usage/dependency | 3 scan INVALID (OCR not working or another
scan running) - an invalid scan is never "clean".

usage: python3 scan.py OUT.mp4 --rules rules.json [--active work/mask_active.json] [--dense-fps 5]
                       [--source ORIGINAL.mp4]   # also checks protected regions are unchanged
"""
import argparse
import json
import os
import sys
import threading
from concurrent.futures import ThreadPoolExecutor

import numpy as np

import common

LOCK = os.path.join(os.path.expanduser("~"), ".vpb_scan.lock")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("--rules"); ap.add_argument("--active"); ap.add_argument("--dense-fps", type=float, default=5.0)
    ap.add_argument("--base-fps", type=float, default=1.0); ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--save-hits", help="folder for a crop of every hit, so ALL hits can be reviewed by eye (OCR residue from the cover also shows up here)")
    ap.add_argument("--boxes", help="boxes.json from detect.py: scan every frame (--edge-fps) around each appear/vanish/move moment")
    ap.add_argument("--edge-fps", type=float, default=30.0); ap.add_argument("--edge-pad", type=float, default=0.5)
    ap.add_argument("--source", help="original video, to verify protected regions are untouched")
    ap.add_argument("--max-empty", type=float, default=0.25, help="fail as INVALID if more than this share of frames give zero OCR words")
    a = ap.parse_args()
    common.need("ffmpeg"); common.need("tesseract")
    pid = None
    if os.path.exists(LOCK):
        try:
            pid = int(open(LOCK).read()); os.kill(pid, 0)
        except (ValueError, ProcessLookupError, PermissionError):
            pid = None   # stale lock from a dead process
    if pid:
        print(f"INVALID: another scan is running (pid {pid}). Two overlapping scans corrupt each other; wait for it to finish.", file=sys.stderr)
        sys.exit(3)
    open(LOCK, "w").write(str(os.getpid()))
    try:
        rules = common.load_rules(a.rules)
        info = common.probe(a.video); W, H = info["width"], info["height"]
        times = set(np.arange(0, info["duration"], 1.0 / a.base_fps).round(3).tolist())
        if a.active:
            act = json.load(open(a.active))
            for lo, hi in act["ranges"]:
                times.update(np.arange(lo, hi, 1.0 / a.dense_fps).round(3).tolist())
        if a.boxes:
            from detect import changed
            smp = json.load(open(a.boxes))["samples"]
            n_edge = 0
            for u, v in zip(smp, smp[1:]):
                if changed(u["boxes"], v["boxes"]):
                    lo, hi = u["t"] - a.edge_pad, v["t"] + a.edge_pad
                    times.update(np.arange(max(0, lo), hi, 1.0 / a.edge_fps).round(3).tolist()); n_edge += 1
            print(f"edge windows: {n_edge} change moments scanned at {a.edge_fps:g} fps")
        times = sorted(t for t in times if t < info["duration"])
        res, lock = {}, threading.Lock()

        def work(t, rgb):
            toks = common.ocr_tokens(rgb, min_conf=rules["min_conf"])
            hits = []
            for x0, y0, x1, y1, why in common.sensitive_boxes(toks, rules, W):
                if why == "line-trigger":      # trigger words alone are fine; flag only when a readable value follows
                    right = [u for u in toks if abs(u["y"] - y0) < 20 and u["x"] >= x0 and len(u["text"]) >= 12]
                    if not right:
                        continue
                hits.append((why, int(x0), int(y0), int(x1), int(y1)))
                if a.save_hits:
                    from PIL import Image as _I
                    os.makedirs(a.save_hits, exist_ok=True)
                    crop = rgb[max(0, int(y0) - 30):int(y1) + 30, max(0, int(x0) - 40):int(x1) + 40]
                    _I.fromarray(crop).save(os.path.join(a.save_hits, f"t{t:08.3f}_{len(hits)}.png"))
            with lock:
                res[t] = (len(toks), hits)

        # grab each wanted frame with its own seek: exact times, no drift
        import subprocess
        from PIL import Image
        import io

        def grab(t):
            r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{t:.3f}", "-i", a.video, "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"],
                               capture_output=True)
            return np.array(Image.open(io.BytesIO(r.stdout)).convert("RGB")) if r.stdout else None

        def job(t):
            rgb = grab(t)
            if rgb is not None:
                work(t, rgb)

        with ThreadPoolExecutor(a.workers) as ex:
            list(ex.map(job, times))
        n = len(res); empty = sum(1 for v in res.values() if v[0] == 0)
        leaks = sorted((t, v[1]) for t, v in res.items() if v[1])
        print(f"scanned {n} frames ({len(times)} requested); frames with zero OCR words: {empty}; frames with sensitive text: {len(leaks)}")
        if n == 0 or empty / n > a.max_empty:
            print(f"INVALID: {empty}/{n} frames returned no OCR words, so a clean result would prove nothing. Fix OCR first.", file=sys.stderr)
            sys.exit(3)
        for t, h in leaks[:25]:
            print(f"  LEAK at {t:7.2f}s  {[(w, x, y) for w, x, y, *_ in h]}")
        rc = 1 if leaks else 0
        if a.source and rules.get("protect"):
            from build_mask import protect_shape
            diffs = []
            for sp in rules["protect"]:
                for t in times[:: max(1, len(times) // 25)]:
                    box = protect_shape(sp, t)
                    if not box:
                        continue
                    x0, y0, x1, y1 = (int(v) for v in box)
                    ca, cb = grab_src(a.source, t), grab(t)
                    if ca is not None and cb is not None:
                        # inner 70% of the box avoids rounded-corner pixels
                        mx, my = int((x1 - x0) * 0.15), int((y1 - y0) * 0.15)
                        pa = ca[y0 + my:y1 - my, x0 + mx:x1 - mx].astype(int); pb = cb[y0 + my:y1 - my, x0 + mx:x1 - mx].astype(int)
                        diffs.append(float(np.abs(pa - pb).mean()))
            if diffs:
                print(f"protected-region mean abs diff vs source: avg {np.mean(diffs):.2f}, max {np.max(diffs):.2f} (codec noise is ~1-4; >8 means it was touched)")
                if np.max(diffs) > 8:
                    print("PROTECT FAILED: a protected region was altered", file=sys.stderr); rc = max(rc, 1)
        print("RESULT:", "CLEAN" if rc == 0 else "LEAKS FOUND")
        sys.exit(rc)
    finally:
        try:
            os.remove(LOCK)
        except OSError:
            pass


def grab_src(path, t):
    import subprocess, io
    from PIL import Image
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{t:.3f}", "-i", path, "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True)
    return np.array(Image.open(io.BytesIO(r.stdout)).convert("RGB")) if r.stdout else None


if __name__ == "__main__":
    main()
