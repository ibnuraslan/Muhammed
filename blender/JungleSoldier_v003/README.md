# JungleSoldier_v003 (batch 3, C18)

**Film:** He Kept Fighting A War That Had Ended 30 Years Earlier

**Status: v003 fix round DONE, self-watch PASS (2026-12-14). Waiting for the director's review. The .blend is not pushed (110 MB, local package).**
- This version is copied from `JungleSoldier_v002`, which is left untouched.
- **Package:** `JungleSoldier_v003_60fps.blend`, md5 **ecb1cce647f48616a22ac171d50bf41a**, 110 MB, frames 1–2700, 60 fps, 1080×1920, VO strip at frame 1.
  - Rebuild: `01_build.py` → `02_animate.py` → `02c_camera.py` → `pipeline/retime_to_vo.py` (anchors) → `03_package.py`.
- **Preview:** `review/preview.mp4` (preview.py from that exact package, every 5th frame, VO padded to 45 s). All 11 contact pages were watched.
- **540 review render:** `render540/JungleSoldier_540x960_30fps.mp4` (from the same file; `scripts/render540.py` + `render540_mux.sh`).

### Fixes in this round (director's v003 list)
1. **Rifle grips closed on the real rifle mesh.** The v003 mesh search (`fist_center`) still put the commander's barrel 4–5 cm off, through his cuff. A cross-section plot of the rendered hand showed a solid ball of fingers with no hole. `contact_rod_rel()` in `02_animate.py` now does this:
   - It lays the rifle section across the palm at the knuckle crease. The palm skin is measured on the evaluated mesh: 23.6 / 21.6 mm.
   - It curls each finger from open until its phalanges touch the rifle mesh, then closes the thumb over them.
   - It checks the closed fist on the evaluated mesh. Soldier (fore-stock): 1137 vertices round the stock, 0 more than 2 mm inside. Commander (barrel): 1320 vertices, 0 inside.
   - The grip rotations are keyed with every rod-hand key. The hand-over gap is 0 mm.
   - **Gate:** full-res crops from the delivered file (`review/handover_carry_fullres_f2420_f2440_f2180.jpg`). The barrel passes through both closed fists at f2420. At f2440 the commander holds it and the soldier's hand opens away.
2. **Closed carry grip, f2036–2286, rifle visible** (same contact grip, camera on his rifle-hand side). The walk-carry used to slide to the side-carry in a straight line, which swept the rifle through his hip at f2032–2041 (body_prop_cross). The rifle now swings out to his side first.
3. **The camera stays on the hand side for the whole hand-over** (f2296–2450). The salute is seen over the commander's shoulder, and the camera never goes behind his back.
4. **Sharp final close-up, real hair.**
   - The close-up is focused on the eyes at f/5.6.
   - **Real strand hair** (`scripts/lib_hair.py`): a Geometry Nodes hair-curves object per man grows 65k short strands from the deformed `short01` cap.
     - The roots are fixed on the rest shape, so there is no flicker, and they ride the head.
     - The hair is combed back from an anchor on the head bone.
     - The soldier's dark strands grey with his ageing (`AGE_MIX_strands`). The shader is a matte Principled BSDF on the dark hair, blended into the Principled Hair BSDF for grey.
     - The cap alone had read as a helmet or beanie in every close-up.
   - **The beard shell is removed.** Its object-space stubble noise swam over the moving face and read as a brown blotch on the chin in the full-res close-up (the "blotchy" close-up).

### Checks on the delivered package (ecb1cce6)
- **Render check** (factory-startup, 4-core CPU): libraries 0, unpacked images none, VO packed at frame 1, one camera, 1080×1920 60 fps 1–2700.
  - Times: f1 = 91 s, f1350 = 121 s, f2700 = 125 s. A previous run on the near-identical file measured 78 / 115 / 120 s.
  - **f2700 is about 5 % over the 120 s budget.** It measures 115 s with the hair hidden, so the hair adds about 8 s. The DOF close-up is the heaviest frame.
- **Texture check:** PASS. 85 images all packed, the material→image mapping is identical to the pre-pack scene, and the pixel signatures match (0 mismatches).
- **clip_scan** (step 6, 2 cm): 4 single frames, the same as v001/v002: f1519 (sit-down), f1861 and f1891 (crouch), f2335 (the salute fingertips at the brow). Not in this round's scope.
- **limb_check:**
  - ARMBODY hits are 2–3-point shoulder hits (known false positive), plus 4–9 points on the sitting and crouch frames 1519–1561 and 1721–1733 (unchanged code). The arms read clean in the preview.
  - ARMBACK f929–945: he reaches for the coconut while the camera dives from above. It is not visible as a bent-back arm.
- **body_prop_cross:**
  - Rifle: finger edges graze the stock in the closed grips (contact).
  - The left shin brushes the lower stock on a few walk steps, f1896–1903 and 1928–2016. Crops show the stock against the leg, not through it.
  - The hip/torso sweep at f2032–2041 is fixed.
  - The rock contacts at f865–1081 (thigh and bracing hand) are from v002 and unchanged.

### v002 results (history)
- **Logo: PASS.** "DA KRAS FILMS" is fully readable at about f681–801 (2 s).
- **Render budget: PASS.** The packaged file was checked with factory-startup on a 4-core CPU with nothing else running:
  - Times: f1 = 63 s, f1350 = 94 s, f2700 = 102 s.
  - Settings: 10 adaptive samples (0.10) with OIDN.
  - File checks: everything packed, VO strip at frame 1, 1080×1920, 60 fps, 1–2700, one camera, 114 MB.
  - The local package (not pushed) has md5 ca3d330bd51ca3bff24209ef6215db84.
- **Packaging texture bug: fixed.** There is no name-based image merge; the packaged frames show the right bark and moss.
- **Rifle hand-over: FAIL.** The full-res crops (f2410, 2425, 2440) show the commander's wrap-grip fist closed beside the barrel, not round it; at f2440 there is a visible gap. The bone-space check (finger hole on the rifle axis) passed, so it doesn't match the rendered mesh. The independent review also flags:
  - the soldier's carry (f2036–2286): the rifle is pressed to his side with an open hand;
  - the hand-over start hidden behind the commander's back (f2371–2386);
  - a soft, blotchy final close-up.
- **Finger scan (clip_scan):** the same frames as v001 (f1519, 1861, 1891, 2335).
- The film is retimed to the client VO (`JungleSoldier_v002_VO.mp3`, 43.0 s): frames 1–2700. The anchors are in `JungleSoldier_v002.anchors.json`.

## v001 history
### Final-round result (preview 8)
- **Independent review: FAIL.**
  - After the hand-over the rifle stands upright with no hand on it, f2446–2505 (about 1 s). The commander's grip offset doesn't put his hand on the baked rifle.
  - The full DA KRAS FILMS logo reads for only about 1.3 s (f706–783); the brief requires 1.5 s.
- **Finger scan (`pipeline/clip_scan.py`, step 6, depth 2 cm)** flagged hands inside the body at:
  - f1519, the sit-down, 206 points;
  - f1891, the crouch before the rifle grab, 643 points;
  - f2335, the salute touching the forehead, 64 points;
  - f2401, the commander against the soldier at the hand-over, 24 points.
- **Fixed this round:**
  - the soldier stays on screen in the opening, the crane and the aircraft stretch (the camera stays with him at the tree, with no sky and no cloud fly-through);
  - he walks to the rock on camera, so there is no hidden cut;
  - the jet climbs away;
  - the salute is at the brow;
  - his hands rest on his knees while seated;
  - the film ends on a close-up of his face;
  - the packager no longer merges different models' textures that share a name (this bug had put palm bark on the big tree and pink/white missing textures on the moss in the packaged file).
- **Render check on the packaged file** (factory-startup, 4-core CPU, nothing else running):
  - The file checks pass: VO strip at frame 1, everything packed, 1080×1920, 60 fps, 1–2700, one camera, 114 MB.
  - Times: f1 = 79 s, f1350 = 113 s, f2700 = 125 s. f2700 is slightly over the 120 s limit.
  - Render settings: 12 adaptive samples (0.08) with OIDN, bounces 3/1/1/2/8, sun-shaft volume off.
  - The packaged file (local, not pushed) has md5 584302e33870e8e3e6b3c0c8f99cc389.

**Format**
- 1080×1920, 60 fps, Cycles, AgX Punchy.
- One continuous camera with no cuts. Scene changes happen inside the move: the crane over the canopy, the dive back, and the chase through a cloud bank.

**Cast:** two characters, one MPFB model each. Both are generic, with no real faces, names or insignia.

**Scripts** (in `scripts/`)
- `00_textures.py`: the uniform recolours, the leaflet (no readable text) and the logo crate stencil.
- `01_build.py`: the island, the clearing, the plants, the characters, the props, the aircraft, the leaflet rain (geometry nodes driven by the keyed `RainClock` empty, so a VO retime moves it too) and the look.
- `02_animate.py`: the acting, the props and the time-lapse, keyed per beat block.
- `02c_camera.py`: the one camera (PCHIP splines, level horizon).
- `03_package.py`, `render_check.py`: packaging and the render check.

**Beat frames:** in `beats.json`. **Scene plan:** `review/scene_plan.md`.

## Logo
The **DA KRAS FILMS** stencil is on the stolen-rice supply crate at the hideout.
- It reads in full at about **f900–1050** (2.5 s).
- It reads again at about f1360–1420 (the rice whip) and in the background of beats 10–12.

## Contacts (staged hand-first: the prop rides the hand)
- **Leaflet pinch** (right hand, f300–426). It is a Child Of the wrist. It swaps to the crumpled ball inside the closed fist on f426.
- **Coconut** (right hand, f1244–1318). It is baked per frame from the wrist cup. On the strike frame the whole nut hides and the two halves appear.
- **Rifle**
  - It stands against THE TREE until he takes it, with his left hand wrapped round the fore-stock, on f2420 (butt 1.5 cm above the floor).
  - It is carried upright.
  - The hand-over (f3075–3093): the commander's right hand closes round the barrel 22 cm above the soldier's hand. The gap is 0 mm at the switch.

## Self-QC log
- **Preview 1:** watched all 14 pages. 20+ faults found and fixed:
  - the empty sky at the opening
  - the leaflet held at his mouth
  - a 1 s legs-only stretch
  - black helmet hair
  - white moss curtains
  - aircraft flying tail-first
  - a 0.4 s white cloud
  - crotch-centred sitting framing
  - the camera clipping the commander
  - 2 s static holds
  - a face-palm salute
  - a straight pointing arm
  - the ending without the commander
  - the coconut not following the hand
  - the sack drag, which was cut
  - a sand wall on the hills
- **Preview 2:** pending.

## 540×960 / 30 fps final (Dec 14 2026)

- File: `render540/JungleSoldier_540x960_30fps.mp4` (md5 `ad809d9188226e5bffa5f3a119cdee47`, 33.3 MB).
- Rendered from the exact package (md5 `ecb1cce647f48616a22ac171d50bf41a`) with `scripts/render540.py`.
  Settings: Cycles CPU, 12 spp + OIDN, every 2nd frame (1,3,…,2699), no stamp.
  Muxed with `scripts/render540_mux.sh`: H.264 crf 18, VO-only AAC padded to the video length.
- Verified: 1350 frames, 45.000 s video and audio, no black frames, VO mean −20.8 dB / peak −1.7 dB.
- The render was resumed twice after container restarts (at f695 and f1661). Both seams were checked and are continuous.
- Whole-film sheet, seams and hand-over watched on the final MP4; it matches watched preview 3.
