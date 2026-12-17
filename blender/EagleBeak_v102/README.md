# EagleBeak_v102: C21 "They Rebuilt An Eagle's Broken Beak" (client correction round on v101)

Built on the v101 package (branch `claude/b3v2-c21-eagle-beak`, kept untouched) and timed directly to the client VO:
**frames 1–1735, 60 fps (28.9 s)**. Beats: `TIMING.md`. Render sheet: `SETTINGS.md`. Credits: `CREDITS.md`.
Preview: `preview/EagleBeak_v102_preview.mp4` (540×960, 60 fps, every frame rendered, VO + CC0 SFX + 3–5-word captions).

## Client notes on v101 → what v102 does
1. **Plain blue** → the approved gradient is composited at exact display values: #5CCFF5 at the top → #0E8FCF at the bottom, no clouds
   (measured top pixel 91,207,245). AgX + Punchy + S-curve + saturation run in the compositor on the 3D render only (`scripts/grade_v102.py`).
2. **Statue** → new rig (`scripts/rig_v102.py`): neck chain (3) + head, jaw (lower mandible) with a pink mouth, eyeballs with blinking lids,
   wings L/R, tail, breathing bone, feather-ruffle displacement. Acting is baked every frame: quick head snaps and tilts, 32 blinks,
   eye darts, breathing, wing shifts, a feather shake, recoil on the hit, head shakes, gulps.
3. **Eating shot** → close 3/4 on the head. The beak opens, the meat rides on the lower mandible, slides out of the broken front and falls
   into the dish, twice. The upper beak is a modelled stump with a jagged fracture face; the lower mandible is longer than it.
4. **Mould / pin / gloves** → the mould is a 4 mm shell from the convex hull of the stump, carried in by the hand, pressed on, wrapping back
   over the stump without crossing it. Only ONE gloved hand is ever on screen at a time, with its forearm to the frame edge.
   Gloves are long-cuff nitrile (sheen, coat, wrinkle bump).
5. **CAD** → model centred on the screen with margin (bounding-sphere fit).
6. **Prosthetic floats** → the prosthetic is the exact complement of the stump's fracture line and is skinned to the head (bone `pros`),
   so it cannot drift. Measured gap after seating: 0 mm.
7. **Final eating** → she grips a strip of trout between the mandibles, tears it off the fish (the fish shows the bite) and swallows,
   twice. Nothing scales; the strip slides into the mouth while the beak is open.
8. **Glitches / stutter** → every frame rendered (frame_step 1), no stamp, no held frames. mpdecimate on the delivered MP4: **0 dropped**.

## Checks (final build)
- `scripts/contact_qa.py`, every frame of every contact: prosthetic gap 0 mm; glove inside a beak mesh in 2 frames, each a ≤1 mm graze
  (f661, 3 vertices on the lower-mandible tip; f1187, 1 vertex on the prosthetic hook it is holding); mould vertices touching the stump or
  lower mandible: 1–4 vertices for ~20 frames mid-wrap (f571–588); food inside the outer beak walls only while biting the trout (beak tip in the flesh).
- `limb_check.py`: 0. `clip_scan.py`: only hits against the masked-out (never rendered) vet torsos, as in v101.
- `style_check.py`: PASS 5/5. mpdecimate: 0.
- Preview render: frames 1–763 at 5 spp, 764–1735 at 3 spp (+OIDN). The 1080p farm file uses 128 spp.

## Known limits
- The eagle is still the CC0 golden-eagle scan (faceted feathers on the folded wings).
- In S9 the trout is fairly small in frame.
