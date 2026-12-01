# QA checklist (every item; each of these was found by the creator in a cut a self-check had called "verified")

Run `qa.py`, then:
1. **Transcript read, sentence by sentence** (verify/qa/transcript.txt). Look for: retakes ("I will be testing it… I would be testing it"), repeated phrases, sentences cut mid-way at a join, missing words ("short form ___"), off-topic asides. Repeat flags inside played-back content (e.g. reviewing a reel that itself has repeated words) are fine — say so.
2. **Silences** ≥1s flagged: cut unless it's a deliberate beat (title card, reveal). Pauses while staring at a screen recording count as dead air.
3. **Echo**: any flag where a recording plays on speakers → echo_fix.py. Also run `echo_fix.py --detect` on every playback section even if not flagged.
4. **Sheets, every one**: overlays covering the thing being discussed; empty/loading b-roll first frames; numbers on HUD vs screen; card text typos; tape/colours outside the approved palette; zoom framing; face bubble cut off.
5. **Hook**: re-read the first 15s transcript — does it reveal the outcome? If yes, fix.
6. **Outro**: one continuous take, last sentence complete.
7. Freeze flags: OK only if the screen recording itself is static.
8. Segment frame counts / A/V duration equal (lip-sync drift).
Report to the creator: what was checked, what was fixed, what couldn't be verified. Never "done" with open flags.
9. **Overlay durations** (render_all.py duration check): every webm = manifest dur. A short webm makes a cutaway vanish mid-segment.
10. **Graphics vs screen**: on every sheet, check no card/chip covers what the creator is pointing at or reading, that scroll b-roll never shows blank page, and that cards end before the screen changes (e.g. spec card still up after the creator scrolled to another tweet).
11. **Comparison fairness**: nothing on screen hints at the winner before the reveal (arrows, gaze, one side looking nicer in the hook).
12. Missing-word flags from the whisper long pass: re-hear the exact output clip before treating it as a real cut error.
