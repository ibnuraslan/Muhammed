# LincolnAssassination_v004: animated-CGI restyle of v003, one continuous camera

**Status: AWAITING DIRECTOR REVIEW.** Do not send to the farm before the director passes it.

Source: `../LincolnAssassination_v003/` (unchanged; the client never rendered it). Same client VO (byte-identical),
same beat frames (`beats.json`), **frames 1–1503**, 1080×1920, 60 fps, Cycles. Look per `STYLE_ANIMATED.md`:
bright, clean CGI (not photoreal, not cartoon), as in the approved HeadsetBullet v004 and PrisonKeyCake v004.

```
Render check: PASS
  file   LincolnAssassination_v004_60fps.blend  md5 ddb8bd8b3053dd26b57e1f5bd10b7d65
  opened with --factory-startup; 1080x1920 100 %, 60 fps, Cycles CPU, 24 samples (adaptive), one camera CAM_Film, frames 1-1503
  14 full-res frames from this exact file, 4 threads:
    f1 86.5 s | f200 93.6 | f420 93.1 | f480 89.8 | f700 92.1 | f895 12.0 (flash) | f990 80.4 | f1080 45.9
    f1200 111.3 | f1250 102.5 | f1300 106.1 | f1350 100.9 | f1400 110.4 | f1450 113.8
  worst frame time: 113.8 s (f1450, barn), limit 120 s
  texture check CLEAN: 0 pink/missing-texture pixels in every test frame, no unpacked images, frames inspected by eye
  (review/render_check_frames.jpg, review/render_check.json)
```

## Files
- `LincolnAssassination_v004_60fps.blend`: the package (textures and VO packed, compressed, opens with `--factory-startup`).
- `LincolnAssassination_v004_VO.mp3`: the client VO (also in the sequencer at frame 1). `beats.json`: v003 beat frames.
- `review/preview.mp4`: moving preview with the VO, every 5th frame of 1–1503 at 270×480 (Cycles 4 spp + OIDN), rendered
  from this exact file; `review/pages/p01–p07.jpg`: the same frames as contact pages (all watched).
- `review/finger_scan.txt|json`, `review/hand_contacts_closeups.jpg`, `review/camcheck.txt`, `review/render_check*`, `review/MD5.txt`.
- `SETTINGS.md`, `CREDITS.md`, `scripts/`.

## Build (scripts/)
`v004_build.py` on the v003 package (runs `v004_look.py` → `v004_camera.py` → `v004_contacts.py`) →
`v004_contacts_dense.py` (per-frame hand contacts) → `v004_budget.py` (frame budget) → `v004_package.py`.
Checks: `finger_scan.py`, `camcheck.py`, `render_check.py`, `closeup.py`; preview with `blender/pipeline/preview.py` + `watch_pages.sh`.

## What changed from v003
- **Look:** AgX Punchy, cleaner saturated materials (box wallpaper teal, carpet and velvet red, plum stage, blue scenery
  sky), softer bumps, brighter key/fill lights, per-set ambient (warm theatre, blue night street, warm barn).
- **One continuous camera** (`CAM_Film`) replaces v003's 17 cuts: a keyed path through every beat. The set changes
  (theatre → street f893, street → barn f1131) go through a short white flash (≤0.22 s). Actor repositions, the
  gunman's move to the ledge and the horse/soldier swap all happen off camera or inside the flash; the S11 horse
  jump was removed with an object offset.
- **Logo:** DA KRAS FILMS playbill banner on the theatre wall (f1–100, clear of the top hat) and the street poster
  (f975–1015).
- **Staging fixes found while watching the preview:** S03 is filmed from the right side (no back-of-head orbit); S05 keeps
  face, gun and hat in frame at the trigger; barn shots keep him facing the camera; Soldier3 no longer walks through the barn wall
  (a v003 fault).
- **Hands (finger scan):** pistol grip remade (thumb along the side, index on the trigger, three fingers wrapped,
  0.7–2.4 mm off the gun); torch grips (thumb root turned 8° off the handle, fingers 0.4–1 mm off it); every hand that
  sank into its own suit or shoe is pushed out per frame (≤25 mm); the seated president's hands, which hung below
  the seat and curled into his thighs, now rest on top of his thighs.
- **Render budget:** the barn smoke volumes are off in the render (164 s → 114 s worst barn frame); flame cards and fire
  lights unchanged.

## Checks (all on the exact package above)
- **Finger scan** (`finger_scan.py`, every frame 1–1503, every hand vertex of every character against sets, props, other
  characters and own clothes, hands in view): **0 hits** in 2,246,309 point-surface tests. Every contact is 0–3 mm.
  The deepest point anywhere is a gunman fingertip on his trousers at −0.10 mm (f873), within the scan's 0.3 mm
  numeric tolerance. Close-up crops of every contact (pistol, three torches, stage floor, shoe, thighs, hanging hands,
  president, actor) were rendered and looked at: `review/hand_contacts_closeups.jpg`.
- **Camera** (`camcheck.py`, every frame): never within 0.12 m of a surface, no lens blockers. Longest stretch without a
  person in frame is 19 frames (0.32 s, f599–617). Whips ≤15 frames, white flashes ≤0.22 s, no time warp (all action at 1×).
- **Preview:** all 7 pages watched start to finish from this exact file, with the VO. No faults left.

## Known limits
- The torch grips: fingers touch the handle but are only partly wrapped (visible only at close range; soldiers are small in frame).
- The barn's soft smoke haze above the flames is gone (render budget); the fire wall reads clearly without it.
