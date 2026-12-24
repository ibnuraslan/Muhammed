# WTF-009_v201: "Tiny Robots That Swim Through Blood to Attack Clots"
Vertical explainer (1080×1920, 60 fps, Cycles), timed to the client VO (31.56 s) + a 2 s moving tail under the end card.
**Status: ON HOLD for director review.** Nothing has been sent to the client. No paid renders.

- Package: `WTF-009_v201_60fps.blend` (all packed incl. the VO; frame range 1–2014; see SETTINGS.md).
- Plan: `blender/director/plans/WTF-009_PLAN.md` (+ build deviations at its end). Build: `scripts/build.py` + `scripts/artery.py`
  (base = the WTF-005_v201 package for the lab set and the MAIN rig).
- Preview: `WTF-009_v201_preview.mp4` (540×960, 30 fps, VO + SFX + captions + end card), 2K: `WTF-009_v201_2K.mp4`.
- Story: MAIN (lead scientist, on screen in S1, S5 and S7) → artery: cells streaming, needle injects rice-shaped robots, clot,
  medicine stalls, flow stops → MAIN switches on the ring magnet on a vessel-model tube → artery: rotating field cue, robots flip
  end-over-end along the wall, blood swirls, medicine reaches the clot → lab: the robot tube's clot dissolves, "6×" vs "1×".
- Checks: limb check 0 hits (checks/), style gate PASS 4/5 with the assemble grade, audio peak −6.4 dBFS, SFX only for visible sources,
  credits only on the end card, logo on the control box (S5, S7). See STATUS.md for the log.

## Render check: PASS (12:19 UTC Dec 24)
- `WTF-009_v201_60fps.blend` md5 b106cdb3dd240d7b79cd5a4c474a3e5e (27.6 MB): opens with `--factory-startup`, no libraries, no missing images, VO packed, camera CAM,
  1080×1920 @ 100 %, 60 fps, range 1–2014, PNG output path set.
- Full-res test frames f1, f1000, f1900 rendered from the packed file (16 spp check render, 93–157 s/frame on 4 CPU threads): none black, empty or pink.
