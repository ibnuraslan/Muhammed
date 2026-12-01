# EscapeArtist_v011: the from-scratch rebuild (batch 1, film 34)

**Status: client fix round 2 done (relayed by the director), ready for the director's watch.** Round 2 re-staged the key filing with real contact, made the boy's hand turn the gears and replaced the protest with a real-scale street protest (see "Fix round 2" below). `review/preview.mp4` is the preview of exactly this build: every 5th frame with the VO, watched start to finish, with the final camera and grip ranges (f221–421 and f2556–2741) spliced in from the same build.

One prisoner, one guard, the prisoner as a boy, four protesters, one continuous camera, built to the client's VO (the v010 recording, frames **1–2815** at 60 fps, 46.9 s). The render sheet is `SETTINGS.md`. Attribution, with ready-to-paste CC-BY lines, is in `CREDITS.md`. The beat frames are in `beats.json`. The scripts are in `scripts/`:
- `00_textures`: the orange tee
- `01_build`: the sets, characters and props
- `02_animate` + `02c_camera`: the acting and the one camera
- `03_package`
- `render_check`

## The film (in VO order)
1. **0–4 s, cell A at night.** He sits at the desk beside the barred cell door. The guard stands just outside, with his keys on his hip. He glances through the door bars. A key macro shows the outline glowing as it traces every notch.
2. **4–7.4 s.** The metal blank stands clamped upright in a small bench vise on the desk. He draws the file along its teeth edge, and the file face stays on the edge on every frame. Filings drop, and the key shape emerges (a shape key). He then pulls the new key out of the vise.
3. **7.4–9 s.** He stands, steps to the door and turns the new key in the lock. He pushes the door open, and the camera rises out through the doorway into the corridor lamp.
4. **9–15 s, the memory.** Out of the bench lamp, the boy stands at his workbench, turning the brass gear train he built by the red crank knob on the big gear. His fingers hold the knob as it goes round. His father's red toolbox sits beside it, and his hand rests on its lid. **DA KRAS FILMS** is printed on the toolbox front and reads in full at about frames 805–925.
5. **15–19 s.** Police lights flash red and blue through the window onto his worried face. The camera pushes into the window lights.
6. **19–20.7 s, "four years".** Back in cell A at the bars. The camera rises to the back window and the searchlight glare.
7. **20.7–24.4 s, the yard at night.** The camera comes out of the searchlight, past the blanket thrown over the razor wire and over the fence, to him outside. He rises from a crouch and runs.
8. **24.4–31 s, solitary.** The searchlight finds him. Seen from outside his barred window, he looks out, grips one bar, takes his makeshift saw from the sill and saws the other bar, his face above it; filings drop.
9. **31–36 s, the corridor.** He holds a toothpaste tube bent into an L, points it at the guards (the camera) and runs out through the bright doorway.
10. **36–42.8 s, the decades.** The tally-mark wall, then him on the bunk. The window light cycles day and night, and his hair greys (the same hair texture, desaturated).
11. **42.8–45 s, the protest.** The camera flies out through the window and over the fence, then drops to eye height on the street outside the prison. Four protesters stand on the pavement with candles at their feet, each holding a blank sign on a pole with both hands, pumping it and chanting. The fence and the prison, with his lit window, are behind them.
12. **45–46.9 s.** Back to the old man at the barred window, both hands on the bars.

## Built to the client's lessons
- One model per character. The clothes are real CC0 MakeHuman garments with thickness: the prisoner's tee recoloured orange with the print removed, jeans, the guard's navy shirt, and the boy's striped shirt. There are no onesies and no crotch frames.
- Held props ride the hand bones (Child Of). The grips were chosen by a reachability test so the wrists stay in their limits. The bars are gripped with `grip_object`.
- One camera with no cuts. Scene changes happen inside real lights (a lamp, a police light, a searchlight, the door slot, the doorway, the window), with short flashes.
- AgX Punchy, with saturated sets: teal cell, purple corridor, rust solitary, mustard workshop, night-blue yard.

## Fix round 1 (client-approved, relayed by the director)
1. **Faces in frame:**
   - **Solitary (sawing):** now filmed from outside the barred window, with his face between the bars above the saw (about 25–31 s).
   - **Key macro:** shortened to about 1 s, with the glow tracing inside it, then back to his face (the glow keeps running).
   - **Tally-wall shot:** looks along the wall to him on the bunk.
   - **Fly-out to the protest:** shorter (about 1.9 s).
   - **Opening:** his head now turns TO the keys. The head-aim helper's mirrored yaw on this rig was fixed, so his face reads in the glance.
2. **Motion on the holds:**
   - In the police-light beat, the boy looks back into the room, steps back, then looks up at the window again.
   - In the decades, he rocks on the bunk and his gaze shifts between the window and the floor.
3. **Contacts:**
   - The old man's right hand grips its bar like the left.
   - The file blade is bigger and its face is turned to the camera.
4. **Props:** the saw is 1.5× and the toothpaste tube 1.45×, re-calibrated to the grips.
5. **Aged face:** from f2240 to f2520, the MPFB old-skin texture (wrinkles and spots) blends into his skin, a jowl and under-eye sag shape key comes in, and his eyebrows grey with his hair.

## Fix round 2 (client must-fixes, relayed by the director)
1. **Key filing**: re-staged so the file visibly works the blank.
   - The blank is clamped upright in a bench vise.
   - The file is held in a diagonal tool grip, chosen by a reach and wrist-bend search; the wrist stays near neutral.
   - The file's face is driven along the teeth edge, and filings drop.
   - **Contact audit** (in `02_animate.py`, every 2nd frame of f268–392): file face to teeth edge ≤ 0.3 mm; file handle to the grip ≤ 2.2 mm; right-wrist bend ≤ 30°. The earlier staging bent the wrist 41–80°.
2. **Gears**: the boy's right hand pinches the crank knob on the big gear and follows it round as he turns the train.
   - **Audit** (every 4th frame of f576–780): pinch point to knob ≤ 0.2 mm; wrist bend ≤ 40°.
   - His left hand rests on the bench.
3. **Protest**: four new real-scale MPFB characters (one model each), on a pavement and kerb by a road under a streetlamp, outside the fence.
   - Clothes are real CC0 MakeHuman garments: male casualsuit02 and casualsuit04, female casualsuit02 and casualsuit01 (T-shirt and jeans).
   - Each grips the sign pole with both hands (`grip_object` on the pole), at heights set from their own shoulders.
   - The signs are blank coloured boards. The camera is at eye height (about 1.65 m), 2 m from them.
4. The earlier fixes are kept: both hands on the bars, faces in frame, the larger saw and tube, and the aged face.

## Known limits after this round
- **No face:** the flights out of and back into the solitary window (about 43.0–43.9 s and 45.1–45.6 s) are short moves with no face. The corridor exit ends on his back, running into the bright doorway (about 35.5–36.3 s).
- **Ageing:** clear at full resolution (see test frame 2780), modest at 270 px preview size.
- **Tee print:** three protesters' MakeHuman tees carry the small stick-figure print from the CC0 texture. It can be painted out, as was done for the prisoner's tee, if wanted.

## Render check: PASS
Run on the exact delivered file, `EscapeArtist_v011_60fps.blend` (62 MB), opened with `blender --factory-startup -b` (Blender 5.2.2, no add-ons):
- **Opens cleanly**: no errors or warnings from the file. The only console lines are Cycles' "no CUDA library" notice on this GPU-less machine and a deprecation notice from the check script itself.
- **Packing**: no linked libraries, no unpacked or missing images, the VO sound is packed, and the VO strip is at frame 1.
- **No code**: no drivers and no Python text blocks.
- **Camera and output**:
  - one camera, `CAM_Film`, with no camera markers;
  - 1080 × 1920 at 100 %, 60 fps (fps_base 1.0), frames 1–2815;
  - PNG to `//render/EscapeArtist_v011_####.png`.
- **Look**: AgX Punchy. Cycles 14 adaptive samples (threshold 0.08), OIDN, short light paths, persistent data on.
- **Test frames**, rendered at full resolution with the file's own settings on a 4-core CPU with no GPU, after fix round 2 and the protester wardrobe change. All are within the 120 s budget; none is black, empty or pink:

| Frame | Render time | Content |
|---|---|---|
| 300 | 79 s | filing the key in the vise (the first frame of the job, including scene sync) |
| 1420 | 55 s | running outside the fence at night |
| 2670 | 54 s | the street protest, four people with signs |
| 2780 | 77 s | the ending: the aged man at the barred window, both hands on the bars |

- **Moving preview**: `review/preview.mp4` (every 5th frame, 270 × 480, with the VO), watched start to finish. The last fixed ranges are spliced in from the same build.
