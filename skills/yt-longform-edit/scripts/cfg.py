"""Project config loader. Run every script from <project>/edit/. config.json lives there.
config.json:
{
  "sources": {"B": "../raw1.mov", "C": "../raw2.mov"},   # key -> raw file (relative to edit/)
  "speed": 1.2, "fps": 60,
  "audio_patch": {"C": "audio_fix/C_patched.wav"},       # optional: replacement audio per source (echo fix)
  "face_segments": ["i1","p1"],                           # talking-head segs: alternating 1.0/1.12 punch
  "face_center": [1000,430],
  "punch": [["i1","giant",1.14]],                         # [seg, word, zoom] hard punch-in at word
  "zoom": {"f9b": [[t0,t1,z0,z1,cx0,cy0,cx1,cy1], ...]},  # animated zooms (seg-relative seconds, source px)
  "blur": {"m7a": [[x,y,w,h]]},                           # privacy blur boxes
  "freeze": {}                                             # seg -> source time to freeze at (avoid!)
}"""
import json,os
_C=None
def C():
    global _C
    if _C is None: _C=json.load(open('config.json'))
    return _C
def src_path(k): return C()['sources'][k]
def stem(k): return os.path.splitext(os.path.basename(src_path(k)))[0]
