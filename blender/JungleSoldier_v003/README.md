# JungleSoldier_v003 (batch 3, C18)

**Film:** He Kept Fighting A War That Had Ended 30 Years Earlier

**Status: v003 fix round in progress (director decision 2026-12-12). Not delivered; no .blend pushed.**
- This version is copied from `JungleSoldier_v002`, which is left untouched.
- Fixes in this round:
  1. **Rifle grips are recalibrated from the rendered fist.** `fist_center()` in `02_animate.py` projects the evaluated body-mesh hand vertices (fingers 2–5 and palm) across the fist axis, then puts the barrel through the most enclosed clearance. The full-res crops are the gate.
  2. **The soldier's carry (B10) is shot from his rifle-hand (+y) side,** so the rifle and his closed fist face the lens.
  3. **The camera stays on the hand side for the whole hand-over:** the salute is seen over the commander's shoulder, and the camera never passes behind his back.
  4. **The final close-up is focused on the eyes at f/5.6.** The hair is MPFB `short01` (a real short crop) for both men, greyed by scaling the strand texture's brightness, so it no longer reads as a flat helmet.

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
