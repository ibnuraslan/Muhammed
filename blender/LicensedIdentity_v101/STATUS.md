# LicensedIdentity v101 — build status (for the director)

My send_message replies to session_01XfwPSmLbHQF2WV66wM8mt5 are refused ("elevated_session_untrusted_device"),
so status lives here and is pushed to `claude/licensed-identity-v001`.

## 09:58 UTC — acknowledged all three director messages
- Extras build (Tripo cast GLBs) KILLED. main_rigged_v1 / salesperson_rigged_v1 / Tripo cast DROPPED.
- Batch 3 method confirmed (BulletHitTwice CREDITS: MPFB2 system assets). Cast is now MakeHuman/MPFB2 (CC0):
  LEAD (afro01 hair tinted black, casualsuit06 tee→mustard, jeans→grey, shoes02 grey), DBL (same phenotype/face,
  elegantsuit01 charcoal, short02 slick), EMP (elegantsuit01 navy), G1/G2 (casualsuit01 navy uniform), STRANGER (female).
  Recolour only, no new garment shapes, no cloth sim. Studio rig controls (anim_lib.make_human_ctrl, hand_poses limits).
- Turnarounds (idle + action pose, 4 views): `review/cast_turnaround_*.jpg` — no tears, no limb/cloth intersections.
- Deliverable = final preview 540×960 30 fps with VO + fixed captions, watched with watch_pages.sh; .blend 1080×1920/60.
- Folder `blender/LicensedIdentity_v101/`.

## VO check (whisper word timestamps + silencedetect), `review/LicensedIdentity_VO.words.json`
Plan markers are right through line 19; **from line 20 on they are ~2 s early** (line 19 runs 54.32–58.49 s,
line 20 starts 59.02 s). Speech ends 101.65 s → no silent 2.5 s logo tail; the logo reads during line 39.
Corrected line-start frames are in `scripts/li.py` (LINE_S).

## Progress
- frames rendered: 0 / 6113 · s/frame: not yet measured · ETA: after the first 30 preview frames.
