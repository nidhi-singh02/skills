# video-privacy-blur: reference

Everything here was measured on real work (a 16-minute screen-recording tutorial) and on two synthetic test clips.

## Rules file (rules.json)
| key | meaning |
|---|---|
| `patterns` | regexes matched on each **rebuilt text line** (case-insensitive). Defaults: email, cut-off email (`name@`), bcrypt `$2a$10$`, `sk-...`, JWT `eyJ...`, AWS/GitHub/Slack tokens, OAuth `client_id=`/`code_challenge`, UUIDs and partial id fragments. Setting this key replaces the defaults. |
| `literals` | exact strings (case-insensitive substring): names, usernames, hostnames, repo/client names. |
| `line_triggers` | a label such as `secret-key:`, `api-key`, `password`, `token:`, `bearer` covers everything to its right on that line, even if the value is not OCR-readable. |
| `extra_patterns`, `extra_line_triggers` | appended to the defaults. Use these, not `patterns`/`line_triggers`, which replace them. |
| `allow` | regexes; a match whose text fits one is ignored (known-safe text, scan false alarms from smudged residue). |
| `line_extend` | px covered right of a trigger when the value is unreadable (default 700). |
| `pad_x`, `pad_y` | padding around each box (default 10, 8). |
| `protect` | regions never covered. `{box | keyframes:[{t,box}], radius, t0, t1}`; `radius` is the corner radius as a share of the shorter side (0.3 suits a webcam bubble). |

## Why each design choice exists
- **Rebuild lines before matching.** OCR split `alice.test@example.com` into `alice.test@` + `example.com`, and `bob.sample@gmail.com` into three overlapping words. Word-level regexes saw no email at all. OCR also reads `-` as an em dash (`secret—key:`), so dashes are normalised first.
- **Cut-off emails still leak.** A bubble can hide the end of an address; `carol.hidden@exa` has no domain, so there is a separate `name@` pattern.
- **OCR misses text under a blue selection highlight** and during blurry zoom frames. Boxes are carried through those frames with feature-based motion (ORB + RANSAC affine) between neighbouring frames, but only when a detection exists on both sides within 1.5 s.
- **Fast elements need fine sampling.** Toasts and drawers slide in over ~0.4 s. At 5-10 fps samples the first/last frames were uncovered (independent audit found leaks at 5.27 s, 7.37 s, 26.5 s). So detection re-samples at 20 fps around every change, and the scan checks every frame (30 fps) around the same moments.
- **Opaque cover, not blur.** The covered area is replaced by a 12x7 colour field (the frame averaged and scaled up), so no glyph structure survives. A Gaussian blur at sigma 8 was unreadable to OCR but is not a guarantee; a real recorded blur was still partly legible.
- **ffmpeg `maskedmerge` is wrong for this.** A gray mask is converted to limited range (255 becomes 235) and chroma is blended at 50%, so ~8% of the original text stays visible. `alphamerge` + `overlay` gives 100% coverage.
- **Protect the bubble by its real rounded shape.** A rectangle cut-out around it uncovered a white patch and a token fragment next to it. When the recorder zooms, the bubble scales and moves with the page, so use keyframes (`find_protect.py`).
- **Tesseract and `/tmp/`.** On macOS, Leptonica rewrites image paths that start with `/tmp/`, so tesseract returns nothing (it only "works" when the shell is in that file's folder). It looks like random empty OCR. Scripts pipe the PNG on stdin (`tesseract stdin stdout`). A colon in a folder name is NOT the problem (tested).
- **Labels are unreliable, values are not.** OCR chopped `AWS_SECRET_ACCESS_KEY=wJalr...` into `AWS` / `"SECRET,` / `KEY=...` on different lines, so no label rule fired and the key tail stayed readable. A default rule now flags any long run (24+ chars) mixing upper-case, lower-case and digits, whatever its label. Label covers also start right after the label text, not after the whole OCR word (a 4-character key start used to peek out).
- **Unstable OCR boxes cause over-covering.** The same line is split into different word boxes in each frame. Matching items across frames by exact box made every frame look like "something appeared", adding halos everywhere; items now match on vertical position plus horizontal overlap. One agent's output lost nearly every harmless log line before this fix (`health` readable in 0/752 frames, after: 470/752).
- **Text entering from a frame edge is partly cut off and unreadable to OCR** for up to a second while it scrolls in. Boxes that appear/vanish within 90 px of an edge keep the strip between the box and that edge covered for 1 s (`--edge-margin`, `--edge-hold`). Do not blank a permanent strip.
- **Review the scan hits by eye.** The cover itself leaves smudges that OCR reads as junk like `INFO@`, `GEL@` or mangled fragments of harmless lines; among such hits real key tails hid. `--save-hits` writes a crop of each hit.
- **A scan is only valid if OCR worked.** `scan.py` exits 3 when more than 25% of frames return zero words. A "clean" result from silently empty OCR is worse than no scan.
- **One scan at a time.** Two overlapping scans deleted each other's frame folder and produced 583 empty OCR files out of 2033. `scan.py` takes a lock.

## Test evidence
Clip B, dark terminal (25 s): fresh agent using the skill -> 0 leaks in my independent audit (752 frames at 30 fps, bubble difference 1.0) but harmless lines mostly gone and a 70 px bottom strip blanked by hand; after the fixes below, my own narrow-rules run -> 0 leaks, bubble difference 0.9, harmless lines readable in 170-470 of 752 frames each.

Clip A, hard synthetic (zoom to 1.35x, scroll, toast, sliding drawer, highlighted key, 1-second leak):
- Tool pipeline, 40 s clip: about 55 s detect + mask + apply.
- First version (word-level regex, 5-10 fps): independent audit found leaks; fixed by line rebuild, cut-off email rule, adaptive refine, edge-window scan.
- A no-skill agent also solved the clip, but by hand-fitting a per-clip zoom/scroll model and eyeballing transient items (about 14 minutes of agent time, verification by its own OCR only).

## Quality settings
`apply_blur.py` re-encodes at CRF 12, preset slow, same resolution and frame rate, source colour tags kept, audio copied. A 59.94 fps 1080p source scored SSIM 0.998 / PSNR 52-55 dB on untouched regions. Do not drop quality to save time; the user usually forbids it.

## Limits
- OCR cannot read very low-contrast text, text under heavy highlight, or text smaller than ~10 px. Tell the user which stretches to skim.
- Secrets in the **audio** are not handled.
- Webcam bubble finder works on plain light/dark pages; always check its debug sheet.
- Faces, license plates, and images of text that OCR can't read need manual boxes (add them as extra `samples` boxes or a separate pass).
