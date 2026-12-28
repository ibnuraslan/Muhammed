# FIC-003_v206: RENDER READY (preview, split rendering) — build v202 (v14 + close-up lens fix)

**Use the .blend from the latest commit only.** The first pushed blend (commit a1e820b) had motion-blur smear on the first
frame of each shot (cut hold one frame early); fixed since build v2. v3-v4 only change film frames 161-517 (range 1,
rendered here), so ranges 2-4 are identical in v2, v3 and v4.

- Packed file: `FIC-003_v206_60fps.blend` (92.8 MB, factory-startup checked, all assets + VO packed). Built to the client VO
  (`blender/director/vo/FIC-003_VO.mp3`, 49.55 s; cut-aware retime, `scripts/retime_fic.py` + `scripts/timemap.py`).
- **Film frame range: 1-3144** (60 fps, 52.4 s). The preview renders every 2nd film frame (odd frames) -> 1572 frames at 30 fps.
- Script: `./render_range.sh START END` (START odd), run from `blender/FIC-003_v206/`. Output `segments/seg_START_END.mkv`
  (ffv1 lossless, 30 fps). Blender 5.2.2 at `/opt/blender/blender-5.2.2-linux-x64/blender` (or set `BLENDER=`).
- **Split into 4 equal ranges (393 preview frames each):**

| Range | START | END | Content |
|---|---|---|---|
| 1 (build session renders it) | 1 | 785 | hook, houses, suburb glide (EVA, heaviest) |
| 2 | 787 | 1571 | mint porch, door, dinner, TV, photos |
| 3 | 1573 | 2357 | family photo, JUL 15, the rush, window, station dissolve |
| 4 | 2359 | 3143 | home build-up, porch, door, the mother, pull-out |

- Expected cost (measured here, 4 CPU cores, 2 workers x 2 threads): ~23-28 s per frame per worker on EVA frames, interior
  ~15-20 s -> about 5-7 preview frames/min per session -> **~60-80 min per range**.
- Helpers: push only `blender/FIC-003_v206/segments/seg_START_END.mkv` to `claude/fic-003-v201` (not the frame JPEGs).
- No helper segments had arrived by 00:40 UTC, so this session renders ranges 2-4 itself in sequence after range 1
  (`/opt/assets/fic003/chain.sh` skips any range whose segment a helper has already pushed).
- Build v5: the Oldsmobile model's baked black ground plane is hidden (it rendered as a black panel under the car).
  Affects film frames ~441-815 (re-rendered here); ranges 3-4 render from v5.
- Build v6: porch camera stays outside as he enters (no push past his backpack), the TV shot is framed from the TV side
  (he drifted past the lens), denser steam on the pot. Changes film frames ~1041-1300 only.
- Build v7: the TV shot is a hard cut from his face to the TV (the pan was a 0.4 s blur). Film frames ~1164-1375 only.
- Build v8: dark mouth interior + softer jaw on fear/disbelief (a grey lump showed in the open mouth). Face shots only.
- Build v9: the rush camera pulled back (a blurred chair filled the lens) and the window profile centred. Range 3 only.
- Build v10: helmet orbit ends at his side + earlier cut to a stronger photo push (the orbit swept a backpack corner into the lens; the push held 2.7 s). Range 3 only.
- Build v11: window frame bars hidden while we look out (a mullion split the frame), wider childhood-home door (hinge gap). Ranges 3 (>=2097) and 4.
- Build v12: window shot over his shoulder (station fills the frame while it dissolves, then his profile), no glass reflections / outside lights in view. Range 3 (>=2097) + lights in range 4.
- Build v13 (director rules, Dec 24): all neon outline hulls removed (they existed on HouseA/B, Pot, TV only: film frames 357-520 and 1084-1242). Ranges 3-4 unchanged; range 1 is re-rendered from 333 and range 2 frames 1079-1247 are patched from v13. Credit line moved to the 2 s end card (50.4-52.4 s, with the logo). Mix peak -7.0 dBFS, SFX +2 dB (~6 dB under the VO).
- Build v14 (scripts/patch_mother_walk.py on the v13 package): the door no longer sweeps through the mother (she waits 1.53 m from the hinge), she walks three real steps and crosses the threshold on "steps outside", the hall-glow card moved behind her, and MAIN's grief insert is tighter (42 mm). Changes film frames 2541-3143 (range 4 re-rendered from 2583).

## v202 (director review, Dec 24)
MAIN's helmet close-ups read squashed (camera 0.47-0.69 m from his face on a 32-42 mm lens). `scripts/patch_cu_lens.py`
pulls the camera back along its own line to the head (x2.6 / x2.2 / x2.6) and lengthens the lens by the same factor
(83-88 mm, 70 mm, 109 mm), keeps focus on the same point of the face, moves the cut-hold sub-frame keys with the shots,
and hides two props the new camera would look through (Tag1979 in 1521-1581, a clear panel in 2726-2770).
**Changed film frames: 1521-1665 and 2726-2770 only.** Everything else is identical to v201 build v14.

## v203 (director review of v202, Dec 24)
The grief insert still read cartoonish at 109 mm (dead-frontal, eye level, heavy brows, pressed lips).
`scripts/patch_insert_v203.py` (on v202): camera orbited rigidly around his head 25° to the side and to 9° above eye
level (3/4 view, head in the same place in frame), 85 mm at 0.94 m; brows_sad x0.55, pressed lips (vis_M) x0.25, sad x0.75.
**Changed film frames: 2726-2770 only.** Everything else identical to v202.

## v204 (client rule, Dec 28)
No logo card / end card / title, ever. Post-only change (`scripts/assemble_final.sh`, `scripts/credit_line.py`): the logo
overlay is gone; the CC-BY credit is one small line (0.0072 x H so it fits on one line, white 55%, soft shadow, ~60 px from
the bottom at 1920) over the last 2 s of the final shot (50.4-52.4 s). The .blend and every render segment are identical
to v203 (the .blend has no logo or credit in it).

## v205 (client rules, Dec 28: story order + highlights)
`scripts/patch_story_v205.py` (on v204): the HomeDoor swing is re-timed (baked per frame) so the leaf uncovers the mother
on 'and his mother' (44.4 s, film 2671) instead of 43.6 s; same final angle, reached at 2694 as she starts to walk.
'MISSING' tags 1979 + 1986 pop at film 1454 ('reported', 24.2 s) instead of 1407/1458.
**Changed film frames: 1405-1477 and 2587-2697.** No ring/circle/outline highlights exist in the film (none to replace).

## v206 (director full audit, Dec 28) — FULL re-render (the hair colour changes MAIN in nearly every shot)
`scripts/patch_audit_v206.py` on v205 (+ `scripts/clippings.py` for the newspaper textures in `tex/`). Camera inserts are
written with hard-cut motion-blur holds on both sides. MAIN (Grafter_ROOT + IK_L/IK_R) is moved onto the childhood porch
from film 2970 with a sub-frame hold, facing his mother. Dissolve group: edge emission 0 (no ring), noise scale 9 / amp
0.45 (patchy reveal); 'BuildSparkles' Geometry Nodes object (1400 points, keyed PROG value, visible 2364-2465).
