# WTF-005_v201 "Scientists Found a Creature That Gives Birth by Exploding": build status log
Branch `claude/wtf-005-v201`. Nothing has been sent to the client. No paid renders.

## 00:15 UTC Dec 24 (T+0:50)
- Read CLAUDE.md, LESSONS_LEARNED, the sheet brief, the batch3_nl cast brief (split rendering protocol).
- VO `blender/director/vo/WTF-005_VO.mp3` transcribed (faster-whisper small.en): 82 words, 0.00–28.10 s, **matches the script word for word**.
- Director plan written and audited (pass 2 = PASS): `blender/director/plans/WTF-005_PLAN.md`. Creature = Volvox.
  MAIN = the lead scientist (on screen in 4 lab shots, ≈ 34 % incl. the monitor feed shots), standing the whole film (no seats, no kneeling).
- Built (`scripts/build.py` + `lab.py`, `volvox.py`, `mperf.py`, `camera.py`; rebuild ≈ 25 s): bright teal lab (own bench, Sketchfab CC-BY
  microscope/cabinets/back bench/petri dishes, glassware), MAIN rig extracted from the SUR-001 package (C27/C32 hair fix, hair darkened),
  micro world (cyan water dome, drifting colonies, motes; mother → 8 daughters → granddaughters, translucent gel shells + somatic cells,
  8-petal rupture via a keyed tear threshold + rim flare + cell bands), rings + tags (MOTHER cyan / BABY yellow / GRANDBABY magenta),
  monitor feed = three stills rendered from the micro world (nested, crowding, GRANDMA), card flip on "grandmother".
- Test sheets (4 rounds) fixed: square light glints in the shells (disk lights), washed tags (saturated plates, tags float in front of
  the mother's shell), faint granddaughters (darker/denser), lens-blocking flask in S4, stretched straight arms (MAIN closer to the bench),
  S10 profile face (head turned to camera, jaw-bone laugh keys; face shape keys are only mm-scale), grey hair, package 99 MB → 27.8 MB
  (SUR-001 scene and cast that came along with the rig file removed).
- Split render per protocol: `render_range.sh` + `RENDER_READY.md`. Range 1 rendering here.

## 00:55 UTC (T+1:30)
- Motion proxy (270×480, every 4th frame) watched for f437–1740 and fixed: S3 static 3.5 s hold → push-in to the baby with readable
  1→2→4→8 division (bright dividing cells); S6 nearly static with the monitor off-frame → progressive lean, face visible, feed in frame;
  S10 punchline off-screen (the MOTHER→GRANDMA swap happened on a monitor out of frame, and a rotating card showed the black bezel) →
  MAIN + monitor framed together, hard swap + 4 % pop.
- Limb check (arms/hands vs torso/head/legs, arm vs arm, hands vs bench top/monitor; every 4th frame, in frustum): **0 hits** (`checks/limb_Main.json`).
- Style gate: raw lab frames fail (too bright/grey), micro frames 4/5. The per-shot grade in `scripts/assemble.sh` passes 4–5/5 on both.
- Split render: range 1 here (~13 s/frame), range 2 helper (started 00:48, ~17 s/frame), range 3 helper (started 00:51),
  range 4 here after range 1. ETA all segments ≈ 02:15 UTC, then assemble, watch every frame, 2K.

## 02:22 UTC (T+3:00)
- All four segments in (range 1 + 4 here, ranges 2 + 3 from the helper sessions). Full 540×960 preview assembled (870 frames, 29.0 s)
  and **watched start to finish** (contact pages of every 2nd preview frame + full-size zooms on the knob hand, the point, the swap, the laugh).
- Fixes found by watching, re-rendering only the changed ranges (spliced losslessly with `scripts/splice.sh`):
  - S2 (f85–316): the mother was small and the move nearly static right after the hook → tighter framing, 44° orbit + push,
    an S2-only BABY tag (S3 frames unchanged).
  - S8 (f1275–1461): BABY and GRANDBABY tags overlapped and passing babies covered the BABY tag → tags separated, in front.
- Known, accepted: S5 GRANDBABY tag clipped by the right edge for ~0.3 s (f805–821); the S10 laugh opens the jaw and shows the
  lower teeth (face shape keys on this rig are mm-scale, so the jaw bone does the laugh) — review this in the preview.
- MAIN screen share: S1 + S4 + S6 + S10 = 536 / 1740 frames = 31 % (plus the monitor feed of his experiment).

## 03:00 UTC (T+3:35): preview done
- Final 540×960 30 fps preview with VO, SFX and captions: `WTF-005_v201_preview_540.mp4` (29.0 s, 870 frames); 2K: `WTF-005_v201_preview_2K.mp4`
  (1440×2560, 58 MB). Segments in `segments/` (S2 and S8 re-renders spliced in; the patches stay local).
- Style gate on the full preview: **PASS 4/5** (saturation 0.51, vivid 38 %, highlights 1.3 %, brightness 0.54, teal 90 %; contrast 0.144 low).
- Render package: `WTF-005_v201_60fps.blend` md5 5dd45b3405a6d1797e2e981e5f1f1330 (27.8 MB, f1–1740, 1080×1920 60 fps; factory-startup load OK, everything packed incl. VO).
- Checks: limb/arm check 0 hits; no seats, no kneeling (MAIN stands the whole film); no side gags; SFX only for visible actions.
- Watched start to finish (every 2nd preview frame + full-size zooms). Open items for the director's review: S10 laugh (jaw open,
  lower teeth showing: watch that it reads as laughing, not a grimace); S5 GRANDBABY tag edge-clip for ~0.3 s at f805–821.
- Nothing sent to the client. No paid renders.

## 03:17 UTC: director rules (Dec 24) applied
- HOOK rule: S1 extended to f1–121 (2.0 s of MAIN at the eyepieces, camera pushing in), cut to the micro world on "smaller"
  (S1 re-rendered and spliced; S2 frames from f122 unchanged).
- Credit line moved off the film onto a **2 s end card** (logo + CC-BY line, brand teal) appended after f1740: previews are 31.0 s.
  The .blend render range stays f1–1740 (the end card is a post overlay, `timing/captions/endcard_*.png`).
- Checked: no stray outlines (only the plan's MOTHER/BABY/GRANDBABY rings + tags), audio peak −7.7 dBFS, SFX 8–12 dB under the VO,
  no ambience bed (no hiss); no sky in this film.
- Final package md5 c8993d2dcfdc44933d8f3da1d86bbc49. Previews re-assembled; style gate PASS 4/5. Opening re-watched.

## 02:48 UTC Dec 25: final previews re-assembled per the director's checklist
- Every rule checked against the preview:
  - **Hook:** 2 s of MAIN with the camera pushing in.
  - **Outlines:** none stray; only the plan's rings and tags.
  - **Credit line:** only on the 2 s end card, which now has a slow 7 % push-in so the ending is not static.
  - **Audio:** peak −7.7 dBFS measured on the final mp4.
  - **Sky:** none in this film.
  - **Empty frames:** none; every frame shows MAIN, the lab or the colonies.
- `WTF-005_v201_preview_540.mp4` and `WTF-005_v201_preview_2K.mp4` (31.0 s) re-made. Style gate PASS 4/5. The render package is unchanged.
