"""Shared helpers for video-privacy-blur: rules, OCR (stdin, /tmp-safe), ffmpeg frame streaming."""
import io
import json
import re
import shutil
import subprocess
import sys

import numpy as np
from PIL import Image

DEFAULT_RULES = {
    # regexes matched (case-insensitive) against single OCR words
    "patterns": [
        r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",   # email (also catches names like a@b.com.json)
        r"[A-Za-z0-9._%+-]{3,}@",                              # cut-off email: name + '@' even if the domain is hidden/cropped
        r"\$2[aby]\$\d\d\$",                                  # bcrypt hash
        r"\bsk-[A-Za-z0-9_-]{8,}",                            # sk- style API keys
        r"\beyJ[A-Za-z0-9_-]{8,}",                            # JWT
        r"\bAKIA[0-9A-Z]{12,}",                               # AWS key id
        r"\bgh[pousr]_[A-Za-z0-9]{20,}",                      # GitHub tokens
        r"\bxox[baprs]-[A-Za-z0-9-]{10,}",                    # Slack tokens
        r"client_id=|code_challenge|state=[0-9a-f]{16,}",     # OAuth URL parts
        r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}",  # UUID
        r"[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{8,}",              # partial id fragments
        # any long run mixing upper-case, lower-case and digits (API keys, secrets, ids) whatever its label says
        r"(?=[A-Za-z0-9+/_=.-]*[A-Z])(?=[A-Za-z0-9+/_=.-]*[a-z])(?=[A-Za-z0-9+/_=.-]*\d)[A-Za-z0-9+/_=.-]{24,}",
    ],
    # exact strings (names, usernames, hostnames, client names) - case-insensitive substring match
    "literals": [],
    # a word matching one of these blurs everything to its right on the same text line
    "line_triggers": [r"secret[-_]?key\s*:?", r"api[-_]?key\s*:?", r"password\s*:?", r"token\s*[:=]", r"authorization\s*:?", r"bearer"],
    "extra_line_triggers": [], # added to `line_triggers` (labels whose value must be covered, e.g. "AWS_SECRET_ACCESS_KEY")
    "line_extend": 700,        # px to cover right of a trigger word when its value is not OCR-readable
    "min_conf": 10,            # tesseract confidence floor for a word to count
    "pad_x": 10, "pad_y": 8,   # padding around every box (px at video resolution)
    "extra_patterns": [],      # added to `patterns` (use this instead of replacing the defaults)
    "allow": [],               # a match whose text fits one of these regexes is ignored (known-safe text, scan false alarms)
    "protect": [],             # regions that must never be blurred, see SKILL.md (rounded shapes)
}


def load_rules(path=None):
    rules = json.loads(json.dumps(DEFAULT_RULES))
    if path:
        user = json.load(open(path))
        for k, v in user.items():
            rules[k] = v
    rules["_pat"] = [re.compile(p, re.I) for p in rules["patterns"] + rules.get("extra_patterns", [])]
    rules["_allow"] = [re.compile(p, re.I) for p in rules.get("allow", [])]
    rules["_trig"] = [re.compile(p, re.I) for p in rules["line_triggers"] + rules.get("extra_line_triggers", [])]
    rules["_lit"] = [s.lower() for s in rules["literals"] if s]
    return rules


def need(cmd):
    if not shutil.which(cmd):
        sys.exit(f"missing dependency: {cmd} (macOS: brew install {'tesseract' if cmd == 'tesseract' else 'ffmpeg'})")


def probe(video):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height,r_frame_rate,nb_frames,color_space,color_primaries,color_transfer:format=duration",
                          "-of", "json", video], capture_output=True, text=True, check=True).stdout
    j = json.loads(out)
    s = j["streams"][0]
    num, den = (int(x) for x in s["r_frame_rate"].split("/"))
    return dict(width=int(s["width"]), height=int(s["height"]), fps=num / den, fps_str=s["r_frame_rate"],
                duration=float(j["format"]["duration"]), color_space=s.get("color_space"),
                color_primaries=s.get("color_primaries"), color_trc=s.get("color_transfer"))


def stream_frames(video, fps, width, height, start=None, end=None):
    """Yield (index, time_s, RGB ndarray) at `fps`, read from an ffmpeg pipe (no frame files on disk)."""
    cmd = ["ffmpeg", "-nostdin", "-v", "error"]
    if start is not None:
        cmd += ["-ss", str(start)]
    if end is not None:
        cmd += ["-t", str(end - (start or 0))]
    cmd += ["-i", video, "-vf", f"fps={fps}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    size = width * height * 3
    i = 0
    while True:
        buf = p.stdout.read(size)
        if len(buf) < size:
            break
        yield i, (start or 0) + i / fps, np.frombuffer(buf, np.uint8).reshape(height, width, 3)
        i += 1
    p.stdout.close()
    p.wait()


def _ocr_once(rgb, scale, psm, min_conf, tag):
    im = Image.fromarray(rgb)
    if scale != 1:
        im = im.resize((im.width * scale, im.height * scale), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "PNG")
    r = subprocess.run(["tesseract", "stdin", "stdout", "--psm", str(psm), "tsv"], input=buf.getvalue(), capture_output=True)
    toks = []
    for line in r.stdout.decode("utf8", "ignore").splitlines()[1:]:
        p = line.split("\t")
        if len(p) < 12 or not p[11].strip():
            continue
        try:
            conf = float(p[10])
        except ValueError:
            continue
        if conf < min_conf:
            continue
        toks.append(dict(text=p[11], x=int(p[6]) / scale, y=int(p[7]) / scale, w=int(p[8]) / scale, h=int(p[9]) / scale,
                         conf=conf, line=(tag, int(p[2]), int(p[3]), int(p[4]))))
    return toks


def ocr_tokens(rgb, scale=2, psm=11, min_conf=10, passes=2):
    """OCR one RGB frame; returns words from up to two passes (plain + local-contrast adaptive threshold).
    The adaptive pass reads text that sits on mixed backgrounds (a white card over a dark bar) where plain OCR
    returns nothing. Images go to tesseract on STDIN: tesseract/Leptonica cannot open paths that start with
    /tmp/ on macOS (it rewrites them), which silently yields empty OCR."""
    import cv2
    toks = _ocr_once(rgb, scale, psm, min_conf, 0)
    if passes >= 2:
        g = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
        ad = cv2.adaptiveThreshold(g, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 41, 12)
        toks += _ocr_once(np.dstack([ad] * 3), scale, psm, min_conf, 1)
    return toks


DASHES = str.maketrans({"\u2014": "-", "\u2013": "-", "\u2012": "-", "\u2212": "-"})   # OCR often reads '-' as an em dash


def _join_line(g):
    """Rebuild a text line from its OCR words. OCR splits one email/key into several words ('alice.test@' +
    'example.com'), so patterns must run on the rebuilt line, not on single words. Returns (text, spans)."""
    s, spans, prev = "", [], None
    for u in g:
        if prev is not None and (u["x"] - (prev["x"] + prev["w"])) > 0.6 * max(u["h"], prev["h"]):
            s += " "
        txt = u["text"].translate(DASHES)
        spans.append((len(s), len(s) + len(txt), u))
        s += txt
        prev = u
    return s, spans


def _right_edge(spans, pos):
    """x coordinate of text position `pos` in the rebuilt line (proportional inside the OCR word that holds it)."""
    for x0, x1, u in spans:
        if x0 <= pos <= x1:
            return u["x"] + u["w"] * ((pos - x0) / max(1, x1 - x0))
    return None


def _union(spans, a, b):
    hit = [u for (x0, x1, u) in spans if x0 < b and x1 > a]
    if not hit:
        return None
    return (min(u["x"] for u in hit), min(u["y"] for u in hit), max(u["x"] + u["w"] for u in hit), max(u["y"] + u["h"] for u in hit))


def sensitive_boxes(toks, rules, width):
    """OCR words -> list of (x0, y0, x1, y1, reason). Matching runs per rebuilt text line. No padding applied."""
    lines = {}
    for t in toks:
        lines.setdefault(t["line"], []).append(t)
    out = []
    for g in lines.values():
        g.sort(key=lambda u: u["x"])
        text, spans = _join_line(g)
        for p in rules["_pat"]:
            for m in p.finditer(text):
                if any(al.search(m.group(0)) for al in rules["_allow"]):
                    continue
                b = _union(spans, m.start(), m.end())
                if b:
                    out.append((*b, "pattern:" + m.group(0)[:48]))
        low = text.lower()
        for lit in rules["_lit"]:
            k = low.find(lit)
            while k >= 0:
                b = _union(spans, k, k + len(lit))
                if b:
                    out.append((*b, "literal:" + lit))
                k = low.find(lit, k + 1)
        for p in rules["_trig"]:
            for m in p.finditer(text):
                b = _union(spans, m.start(), m.end())
                if not b:
                    continue
                line_right = max(u["x"] + u["w"] for u in g)
                y0 = min(u["y"] for u in g); y1 = max(u["y"] + u["h"] for u in g)
                start = _right_edge(spans, m.end()) or b[2]
                out.append((start, y0, min(width, max(line_right, start + rules["line_extend"])), y1, "line-trigger"))
    return out


def same_item(b, group, dy=18.0, overlap=0.3):
    """The box in `group` that is the same on-screen item as box `b`, or None. OCR splits one line into different
    word boxes from frame to frame, so match on vertical position + horizontal overlap, never on exact coordinates."""
    cy = (b[1] + b[3]) / 2
    for c in group:
        if abs((c[1] + c[3]) / 2 - cy) > dy:
            continue
        if min(b[2], c[2]) - max(b[0], c[0]) >= overlap * min(b[2] - b[0], c[2] - c[0]):
            return c
    return None
