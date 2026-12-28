# Raft133Days_v202: C23 "He Survived 133 Days At Sea By Turning Everything Into Bait" (Batch 3 next-level rebuild)

**Status: v202 = the client's Dec 28 changes + the director's full audit on top of the approved v201. ON HOLD until the client
checks the preview.** v201 is untouched in `blender/Raft133Days_v201/`.

## What changed from v201
Client (Dec 28):
1. **No kneeling anywhere.** Every raft pose that knelt (S01–S14, S16–S17, S22–S24, S29, S32, S36–S43) now **sits cross-legged on the
   deck** (leg angles solved on the rig: knees out wide, left shin in front of the right). Hand targets written for the kneeling
   height are lowered by the measured root drop; resting hands lie on the knees. In S44–S47 he **sits on the bow edge with his feet in
   the water**. Standing shots stay standing.
2. **Life ring / rope (0:36–0:38) rebuilt.** A fishing boat comes in from the horizon he is facing. A fisherman (cast rig SECOND,
   maroon hoodie) stands on its stern deck holding the ring, throws it underarm (2234), and it lands flat in the water beside MAIN's
   right shin, against the raft's bow edge (2268, splash). It floats on the real sea surface. MAIN leans out, his right fist closes on
   the rim (2284), he lifts it out, and holds it upright in both fists while the fisherman pulls hand over hand and the raft is drawn
   in. **The rope always runs from the cleat on the boat's deck, through the fisherman's fists and over the stern rail, to the ring.**
   It sags along the water while slack and goes taut when he holds on.
3. **No outline on the life ring.**
4. **Credit:** ONE small line (0.008×H, white at 55 %, soft shadow, about 60 px above the bottom), over the last 2 s only. The two-line
   mid-film credit (end−10 s → end−5 s) is gone. All eleven names do not fit one line at that size, so the line reads
   "3D models: Sketchfab artists, CC BY 4.0 — full credits in the description". The full credit text is in `CREDITS.md`.
5. **Physical logic:** the ring floats on the same water as everything else, the rope has a real path, the boat moves in and stops,
   and nothing pops in.

Director audit (session relay, Dec 28):
- The white ripple rings round the small fish (0:04.5), the cyan ring round the raft and the white arc (0:28.25–28.75) are removed.
- The all-props yellow outline (0:29.25) is removed. Neon outlines stay only on the subject the VO names.
- Near-empty frames are reframed with MAIN in shot:
  - 0:07.5 (tuna strike): side view of MAIN at the bow, with the line and the water.
  - 0:11.75 (strips only): low angle on MAIN's face, with the strips above him.
  - 0:25.0 (blank teal whip): now a hard cut into the flashback.
  - 0:26 (red hull close-up): MAIN at the rail, reacting.
- The floating "DAY 133" text is removed. S43 stays on his face, looking out to sea.
- The boat no longer sits static and close. It approaches from the horizon (over his shoulder), with the fisherman visible on deck
  and MAIN reacting (wonder → jaw drop → joy, waving).
- No DA KRAS FILMS name board on the boat (client: no studio title ever). The looping sea-bed audio is gone. Peak −6 dBFS.

## Files
- `Raft133Days_v202_60fps.blend`: packed RenderStreet file (1080×1920, 60 fps, frames 1–2330, everything packed incl. the VO strip). See `SETTINGS.md`.
- `Raft133Days_v202_preview.mp4`: 540×960 30 fps preview with the client VO, the SFX mix, the fixed-style captions and the one-line credit
  (every 2nd frame rendered from the exact packed file).
- `Raft133Days_v202_2K.mp4`: 1440×2560 upscale of that preview.
- `Raft133Days_v202_VO.mp3`: the client's VO (`briefs/batch3/vo/C23_VO.mp3`). `sfx/`: the SFX clips of the mix.
- `CREDITS.md` (11 CC-BY Sketchfab models, CC0 HDRI/texture, CC0 SFX), `SETTINGS.md`, `STATUS.md` (build log with measured times).
- `checks/`: limb check, grade numbers, style check.
- `scripts/`: everything that rebuilds the film:
  `extract_rig.py` (MAIN rig from the C27 package) + `hairfix.py` (C32 hair/moustache fix) → `set.py` (sea, sky, raft, props) →
  `film.py` (+ `film_props.py`, `film_shots.py`, `film_flash.py`, `film_end.py`, `film_devices.py`, `film_camera.py`; `hands.py` measured grips)
  → `package.py`; `queue_render.py` (preview frames), `captions.py`, `mix_sfx.py`, `assemble_preview.sh`, `rig_limb_check.py`, `grade_metrics.py`.
  Plan: `blender/director/plans/Raft133Days_v201_PLAN.md`.

## Rebuild
```
B=/opt/blender/blender-5.2.2-linux-x64/blender
$B -b --factory-startup --python scripts/extract_rig.py -- C27.blend main_rig.blend   # C27 = FortyFruitTree_v201 package (claude/c27-fortyfruit-v201)
$B -b --factory-startup --python scripts/set.py -- V101.blend ASSETS set.blend  # V101 = the v101 package (CC-BY models), ASSETS = Poly Haven files
$B -b set.blend --python scripts/film.py -- main_rig.blend film.blend Second_rig.blend   # SECOND = claude/cast-nl-rigs cast_nl/second
$B -b film.blend --python scripts/package.py -- Raft133Days_v202_60fps.blend Raft133Days_v202_VO.mp3 TMP
```

## The film (one camera, 47 set-ups, timed to the VO)
MAIN is the castaway and the only person in the film (faded, salt-stained tee + stubble; clean tee in the flashback).
Spring drawn out of the torch → bent into a J hook (lime outline) → cast, the small fish bites → bait → a tuna strikes, hauled onto the planks →
knife, strips → hung on the drying line, dried in the sun → the smell, a gull lands on the post, both hands take it → bait again, a fin circles,
the shark strikes, is hauled up and slides onto the raft, snaps; he falls back → grabs the water container, two blows → eats a dark strip →
flashback (daylight, historical; hard cut in): clean tee at the ship's rail, the torpedo wake, the fireball on the hull, the ship goes down →
alone on the raft → the four things he has (torch, tin, rope, knife) → present: the catch chain on the line glows one by one → time-lapse →
a fishing boat comes in, the fisherman throws the life ring on its rope, it lands beside him, he grabs it and is drawn in, laughing.

## Checks (on the packed v202 file / the v202 preview)
| Check | Result |
|---|---|
| Watched the whole assembled preview at 4 fps against MASTER_CHECKLIST (155 frames, captions + credit on; `checks/watch_4fps_page1-3.jpg`), plus batch sheets of every rendered range while it rendered | done. Faults found by watching were fixed and their ranges re-rendered from the updated package: sky after the flashback cut, the tin against his crossed legs, the chain shot aimed too high, the ring held through his thighs (STATUS.md) |
| No kneeling | none in any shot: cross-legged on the deck, standing, or sitting on the bow edge |
| Cast-rig limb check (every 6th frame, `checks/limb_check_package.json`) | **0 arm-in-body, 0 arm-in-leg hits**. Remaining flags are the life-ring torus: 2281 (his fist closing on the rim) and 2305–2329 (ring held at his chest; checked at 540×960, clear of thighs and face) |
| style_check.py (preview MP4, `checks/style_check.txt`) | **PASS 5/5** (sat 0.53, vivid 0.48, contrast 0.23, highlights 0.4 %, brightness 0.42, cool sky 95 %) |
| Audio | peak −6.0 dBFS, 4 kHz high-pass mean −41.5 dB, no looping bed; SFX only on visible actions |
| Package | 85.2 MB, opens with factory startup, 0 unpacked images, 0 libraries, frames 1–2330, 1080×1920 60 fps, Cycles 96 spp |

## Known limits (honest list for the director)
1. The opening (0:00–0:01.4) is still the hands-on-the-torch close-up approved in v201. MAIN's torso is in frame but not his face
   until 0:01.5.
2. The time-lapse (S42) and the "alone" top-down (S36) show MAIN small in a large sea for about 0.7 s each (unchanged from v201).
3. The fisherman (SECOND) is only seen at 2–5 m. His face keys were removed and his meshes decimated to keep the package under
   95 MB. He has no lip or face acting.
4. Gull and shark are rigid models (as in v201). The flashback cut frame (1503) carries one frame of motion blur.
5. The credit line does not list the eleven authors (they do not fit one line at 0.008×H). The full text is in CREDITS.md for the
   video description.
6. Casting vs history: the real castaway (Poon Lim) was a young Chinese steward; MAIN is mandated and the VO names no one.
