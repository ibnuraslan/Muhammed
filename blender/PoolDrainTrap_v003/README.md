# PoolDrainTrap_v003: C10 "His Leg Got Trapped In A Pool Drain" (batch 3)

**Status: SUPERSEDED by PoolDrainTrap_v004 (finger-scan fix, signed off on ec9b96d). Was READY (signed off on 10c5d28; .blend md5 7d79b6bf36f72ed95620a57118c9d1ba). Built to the client VO, render check PASS, preview with VO + SFX watched start to finish.** v003 covers the director's notes on the a56e80c (v002) package. v001 and v002 are kept unchanged.
- **Clock run:** the camera keeps the people in frame until a fast whip up out of the water. The clock is alone for at most 0.7 s (f1256–1296).
- **Hospital exterior:** a closer, 0.55 s time-lapse ends as the doors open on the family. The empty facade plus the flash is about 0.65 s, and the family reads by f1736.
- Both are trimmed in the camera keys, not sped up by the warp.

One boy (about 10), his mom and dad, a lifeguard and a paramedic, one continuous camera, built to the client's VO (`PoolDrainTrap_v003_VO.mp3`, 31.8 s, starting at 0.5 s), frames **1–1975** at 60 fps (32.9 s).
- **Render sheet:** `SETTINGS.md`
- **Attribution** (ready-to-paste CC BY lines): `CREDITS.md`
- **Preview:** `review/preview.mp4`, every 5th frame of exactly this build, with the VO and the SFX bed. Contact pages are in `review/pages/`.

Scripts are in `scripts/`:
- `00_textures`: garment recolours and the tee logo
- `01_build`: sets, characters, props, look
- `02_animate` + `02c_camera`: acting and the one camera, blocked in per-beat frame blocks
- `05_retime`: the warp onto the VO (anchors in `vo/retime_C10.json`, word times in `vo/C10_VO.words.json`)
- `04_sfx`: the synthesised SFX bed, retimed with the same anchors
- `03_package`
- `render_check`

## The film (VO time)
1. **0–0.9 s: the open.** Underwater, the boy kneels at the drain, his leg sucked in. Panic, bubbles, then a rewind out through the surface.
2. **0.9–3 s, "a boy was swimming through a lazy river".** He laughs, treading water. The DA KRAS FILMS kiosk is behind him. He dunks his face, and his goggles slip off.
3. **3–5 s, "part of his goggles fell through a grate".** His face just above the water as he looks down for them. Then a quick drop to the grate: the goggles slip through (under 1 s).
4. **5–9 s, "the grate was lifted, and he swam down".** He dives, lifts the grate and kicks down to the hole.
5. **9–12.7 s, "while reaching inside, his leg slipped into the drain".** A floor-level camera across the drain shows his face as his arm goes in. He pushes up and the leg is sucked in.
6. **12.7–19.7 s, "adults tried desperately to pull him free".**
   - Dad and the lifeguard plunge in and lift him under the arms. Their faces strain, with legs braced on the floor.
   - On "lost consciousness" his eyes close. The camera stays on his face for less than 1 s.
7. **20–23.9 s, "it took more than nine minutes".** A fast whip up to the clock and back (0.7 s with no person).
   - The pool-house clock sweeps nine minutes in 0.7 s.
   - Then Dad's and the lifeguard's strained 3/4 faces.
   - The leg comes free, and they stand up through the surface with him.
   - He comes round with a cough.
8. **24–28 s, "rushed to the hospital".** The stretcher run to the ambulance, the paramedic pushing, Dad alongside. The boy is under an oxygen mask, eyes open with slow blinks. A flash in the red ambulance light carries us to the hospital.
9. **28–32.9 s, "11 days... before eventually recovering".**
   - A 0.55 s time-lapse of days and nights over the red-cross facade, ending as the doors open on the family.
   - The family walks out of the lobby and hugs under the canopy: Mom's and Dad's hands on his shoulders, his arms round their waists.
   - All three smile, and the camera pushes in to a medium two-shot. The logo on Mom's tee is readable for about 1.9 s.

## Fixes in this version
- **Child boy:** MPFB child head targets (round head and cheeks, small nose and chin) and full-fringe hair. His body height is unchanged, so every grip holds.
- **Clock:** alone at most 0.7 s.
- **Ambulance:** the paramedic and Dad stay in frame.
- **Hospital:** the facade time-lapse is short and has a red-cross emblem (no text). The lobby is furnished.
- **Ending:** acting (a side hug and real smiles from MPFB expression shape keys), not a line-up. It closes on a medium two-shot with the logo readable.
- **Eyes:** never closed on camera for more than 1 s. Open on the stretcher.
- **Drain reach:** his face reads.
- **Goggles:** the goggles-only stretch is under 1 s.
- **Self-QC faults found and fixed:**
  - Mom popping in
  - the camera inside Dad's body
  - a shot centred on the shorts
  - the clock running long after the retime

## Render check: PASS
Run on the exact delivered file, `PoolDrainTrap_v003_60fps.blend` (56 MB), opened with `blender --factory-startup -b` (Blender 5.2.2, no add-ons):
- **Opens cleanly:** no errors from the file. The only console lines are Cycles' "no CUDA library" notice on this GPU-less machine and a deprecation notice from the check script itself.
- **Packing:** no linked libraries, no unpacked or missing images, and the VO sound is packed. The VO strip starts at frame 31 (0.5 s).
- **No code:** no drivers and no Python text blocks.
- **Camera and output:**
  - one camera, `CAM_Film`, with no camera markers
  - 1080 × 1920 at 100 %, 60 fps (fps_base 1.0), frames 1–1975
  - PNG to `//render/PoolDrainTrap_v003_####.png`
- **Look:** AgX Punchy. Cycles 8 adaptive samples (threshold 0.1), OIDN, short light paths. Persistent data off (animated visibility).
  - The first check at 20 samples took 126–240 s, which is over budget.
  - At 8 samples the full-res crops are visually identical (skin, hair, logo, water).
- **Test frames:** rendered at full resolution with the file's own settings on a 4-core CPU with no GPU. All are within the 120 s budget, and none is black, empty or pink (`review/render_check/`):

| Frame | Render time | Content |
|---|---|---|
| 200 | 104 s | underwater, the goggles slipping off (the first frame of the job, including scene sync) |
| 600 | 75 s | reaching into the drain |
| 1050 | 83 s | the adults holding him under water |
| 1270 | 47 s | the clock |
| 1450 | 77 s | breaking the surface |
| 1600 | 52 s | the stretcher at the ambulance |
| 1960 | 79 s | the ending, Mom's tee logo |

- **Moving preview:** `review/preview.mp4` (every 5th frame, 270 × 480, with the VO and the SFX bed), rendered from this build and watched start to finish.
