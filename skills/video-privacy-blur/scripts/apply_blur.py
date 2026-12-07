"""Cover masked regions with a truly OPAQUE fill and re-encode near-losslessly, keeping audio.

The cover is the whole frame averaged to a 12x7 colour field and scaled back up (no text structure survives),
composited with alphamerge+overlay. Do NOT use ffmpeg `maskedmerge` with a gray mask: it converts the mask to
limited range (255 -> 235) and blends chroma at 50%, so ~8% of the original text stays visible.

usage: python3 apply_blur.py VIDEO --mask work/mask.mkv --out out.mp4 [--crf 12] [--preset slow] [--solid]
"""
import argparse
import subprocess

import common


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("--mask", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--crf", default="12"); ap.add_argument("--preset", default="slow")
    ap.add_argument("--solid", action="store_true", help="flat black boxes instead of the frosted colour field")
    a = ap.parse_args()
    common.need("ffmpeg")
    info = common.probe(a.video)
    W, H, fps = info["width"], info["height"], info["fps_str"]
    cover = "drawbox=x=0:y=0:w=iw:h=ih:color=black:t=fill" if a.solid else f"scale=12:7:flags=area,scale={W}:{H}:flags=bicubic"
    fg = (f"[1:v]fps={fps},scale={W}:{H}:flags=bilinear,gblur=sigma=1.2,format=gray[m];"
          f"[0:v]format=yuv444p,split[o][b];[b]{cover}[bl];[bl]format=yuva444p[bla];[bla][m]alphamerge[ba];"
          f"[o][ba]overlay=format=yuv444,format=yuv420p[v]")
    tags = []
    for flag, val in (("-colorspace", info["color_space"]), ("-color_primaries", info["color_primaries"]), ("-color_trc", info["color_trc"])):
        if val and val != "unknown":
            tags += [flag, val]
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", a.video, "-i", a.mask, "-filter_complex", fg,
           "-map", "[v]", "-map", "0:a?", "-c:v", "libx264", "-preset", a.preset, "-crf", a.crf, "-pix_fmt", "yuv420p", "-r", fps,
           *tags, "-c:a", "copy", "-movflags", "+faststart", a.out]
    subprocess.run(cmd, check=True)
    print("wrote", a.out)


if __name__ == "__main__":
    main()
