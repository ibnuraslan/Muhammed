# GorillaReunion_v002 — C17 "The Gorilla Remembered Him After Five Years"

Status: fix round 2 done (all 9 faults in v001 `self_qc_preview_r14.md`), PASS on own review — awaiting director/client review. Farm file: `GorillaReunion_v002_60fps.blend` (retimed to client VO, 2185 frames). v001 untouched.

- Timeline: animated on 3180 frames, retimed to the client VO via `vo_anchors.json` → 2185 frames @ 60 fps. See SETTINGS.md, beats.json.
- Build: `scripts/01_build_men.py` → `02_rig_gorilla.py` → `03_build_set.py` → `04_animate.py` → `04b_look_fixes.py` → `04c_contact_solve.py` → `05_camera_light.py` (QA: `scripts/contact_scan.py`) (assets: see CREDITS.md).
- Review: `review/scene_plan.md`, boards `review/blocking_board*.jpg`, preview `review/preview.mp4` (when pushed).

## SFX (`review/sfx_mix.wav`)
- SFX only, mono 48 kHz, full length, aligned to frame 1, peak -18 dBFS (about 12 dB under a normalised VO), no music.
- Sources: 100 % synthesised by `scripts/06_sfx.py` (numpy noise/oscillator synthesis). No third-party samples, so there's no licence or credit needed.
- Events: gallop thuds, leaf bursts, whooshes on the whips, footsteps on dirt, birds, a low heartbeat under the slow-motion charge, two soft gorilla grunts, and hug/grab thumps.
- Note: levels were checked with ffmpeg volumedetect. The mix hasn't been listened to by ear in this cloud session, so the director should listen.

## v002 changes (vs v001)
- Hug / goodbye / ride restaged: bent arms, hands visibly on body/arm, no crossing or pass-through (contact solver 04c).
- Call mouth with teeth + tongue; charge knuckles planted; gallop reads as a run.
- Five-years crane keeps a subject (treetops) in frame; every hold ≤ 2 s (camera push-ins on logo, hug 1, group wide).
- Gorilla look: fur exposure lifted; silver fur switched to MELANIN parametrisation (COLOR mode blew out grey-white);
  bare body skin (all but face/hands/feet) darkened to warm brown with metallic+specular off (grey patches at full res).

## Render check: PASS (on the exact packed file)
- Preview watched start to finish: `review/preview.mp4` (437 frames, step 5, with VO+SFX), all crops checked.
- package_for_farm: 1080×1920, 60 fps, frames 1–2185, 12 samples, denoise, motion blur 0.35, AgX Punchy, PNG — PROBLEMS none.
- Texture check CLEAN: 68 images, all packed, none missing; 0 magenta pixels at full res.
- Full-res render time (this container, CPU): f400 74.7 s, f1250 105.9 s, f2150 90.3 s, f320/360/413 ≈ 68 s — all ≤ 120 s.
- Contacts: contact_scan 29 OK; 3 numeric flags on juvenile hands vs keeper (anim 480/540/620 = final ~320/360/413) checked
  at full res — the keeper's hand grips the juvenile's wrist, no visible pass-through (measurement counts wrist, not body).

## Known residuals (honest)
- Gorilla face reads as a flat grey mask inside a fur hood.
- The juvenile riding on the keeper's back reads as a soft fur mass (no clear head/limbs) at full res.
- Five-years whip is mostly sky with treetops at the bottom for ~0.25 s.
- Silverback saddle reads light brown rather than silver; a soft dark ground shadow lower-left in the group wide (final ~1716–1771).
- Knuckle-to-ground residuals of up to ~17 mm on a few frames (Silverback around anim 1300–1336).
