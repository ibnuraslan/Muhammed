# JungleSoldier_v001 (batch 3, C18)

**Film:** He Kept Fighting A War That Had Ended 30 Years Earlier

**Status: in self-QC, not delivered.**
- The preview is blocked at 2.4 words/s from 0.3 s, giving frames 1–3392 (56.5 s).
- It will be retimed to the client VO before packaging.
- No .blend has been pushed yet. It is pushed only on PASS and after the VO retime.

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
