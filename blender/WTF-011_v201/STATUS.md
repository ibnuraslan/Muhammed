# WTF-011_v201 (He Built a Secret Apartment Under Their House): build status log

## 00:15 UTC, Dec 24 (T+0:47)
- Read CLAUDE.md, LESSONS_LEARNED, PRODUCTION_RULES, sheet_dec23/BRIEF.md + WTF_SCRIPTS.md, batch3_nl/CAST_AND_BRIEF.md (split rendering).
- VO: the first `WTF-011_VO.mp3` was WTF-012's (transcribed: brain cells / Doom), as the director confirmed. The real WTF-011 VO
  (commit 9977117d, 34.69 s) transcribes word for word to the script (103 words, speech 0.00-34.18 s). Built straight to it:
  beat frames = 1 + round(word time x 60), film frames 1-2172. **Flag:** that file is byte-identical (md5 ed8b3aca...) to the
  repo's `WTF-010_VO.mp3`, so the WTF-010 slot may hold the wrong recording; worth checking WTF-010.
- Director plan (visual-storytelling-director, audit PASS on pass 2): `blender/director/plans/WTF-011_PLAN.md`, 20 beats.
- Cast (3 rigs): MAIN = the squatter (lead, ~60%); OLDER = the neighbour at the side fence (phone call); WOMAN = the mother upstairs
  (bill, talks through the floor). Police = flashlight beams through the hatch + red/blue light wash (no officer rigs). The daughter
  is implied by the crayon "dad, mom, little girl" drawing (in the front window and on the living-room wall) and the toy duck.
- Deviations from the plan (rules win): no screen-overlay logo (the DA KRAS FILMS print is on a moving box in the den, the last
  1.5 s); no readable text (the phone shows a call icon, the bill a bolt + rising bars, the calendar coloured month headers + red Xs);
  no cruiser (no free asset fetched in time; the police lights wash over the neighbour instead); the meter box became the family's
  wall socket upstairs (the orange cable is plugged into it and runs down through the floor).
- Set: one cut-away house (Poly Haven CC0 models/textures): yellow siding, brick foundation with the hatch, front yard + neighbour's
  yard with a picket side fence; upstairs living room; the dug-out den (TV stack, consoles, kitchenette, string lights, bulbs, bed,
  calendar). The +X side is open in section (side wall shown only for the exterior shots; a den side wall only while the camera is inside).
- Build: `scripts/film.py` (f_setup, f_perf, f_dev, f_cam) builds the film in ~70 s. 3 test-sheet rounds + hand close-ups fixed:
  lawn through the den floor, the Poly Haven shrub clusters (9 m spread) leaking into the den and the hatch push, the camera through the
  kitchen counter and the floor slab, the drawing behind the wall, OLDER's phone floating (bake reference), his hands above the rail,
  the risky shrug arm (now shoulders + head only).
- Measured: ~7.5 s/frame at 540x960, 3 spp, 4 threads.
- **SPLIT RENDERING:** packed .blend (177.9 MB, 2 parts + sha256), `render_range.sh`, `RENDER_READY.md` pushed. This session renders
  range 1 (1-543) now; ranges 2-4 are for helper sessions.

## 00:40 UTC
- Watching range 1 as it rendered: the hook had OLDER in profile (head yaw too far toward the house, eye hidden by the glasses), dark
  stubble strands on his jaw from the `vis_O` / `surprised` shape keys, and a dim brick background. Fixed: head yaw 0-12 deg (he still
  looks at the house), camera 3/4 front, OLDER's expressions use `vis_A` / `vis_E` only, neighbour's house in mint siding.
  Re-packaged (same frame range and settings, new sha256); range 1 restarted from scratch. Limb checks (every 10th frame, on camera):
  MAIN 0, OLDER 0, WOMAN 0.

## 00:50 UTC
- (Clock note: the previous entry's "00:40" was really 00:25.) Range 1 watched up to f447: hook, sneak, hatch push, call, police
  wash, the push to the hatch all read. Fault: MAIN started moving into the 1 m hatch at f127-133 while still on camera (upper body
  would pass through the wall above it). Fix: he stays bent at the hatch until the camera has craned away (walk 146-170, den from 172).
  Re-packaged (sha256 2d50fb6c...); only film frames 121-179 change, re-rendered and spliced into range 1. No helper segments yet:
  this session renders ranges 2-4 itself after range 1 (ETA ~02:35 UTC) unless helper segments land first.

## 01:30 UTC
- Range 1 done, watched, segment pushed (frames 121-199 re-rendered after a second entry fix: MAIN's legs were still in the hatch
  when the camera came back to it at f165-171; he now goes in at f136-158 while the hatch is off camera).
- Watching range 2: MAIN stood frozen mid-stride from ~f600 (legs keys interpolated slowly from 'stand' toward the next walk-cycle
  key hundreds of frames later; same pattern before WOMAN's walk and MAIN's B16 turn). Fixed with 'stand' holds before every walk
  cycle; re-packaged (pushed before ranges 3-4 start, so they render clean). Frames 545-699 re-rendered from it and spliced into
  range 2; the rest of range 2 has at most a slight knee bend (accepted). No helper segments have arrived; this session renders all.

## 02:15 UTC
- Range 3 watch: in the B14/B15 cross-section the 4 m deep floor slab hid MAIN's head (characters stood at x=0.4, far from the cut).
  Fixed: MAIN (from f1110) and WOMAN (bill spot + walk) now stand at x=3.4, right behind the cut, still directly above each other;
  rings, plumb line, beams and camera retargeted; section camera at 1.40 m tilted up (her head and his face both in frame); a warm
  fill near the cut. Re-packaged; frames 1181-2171 re-rendering from it (1089-1179 kept: no character on screen there).

## 03:35 UTC: preview + 2K done (watched); ON HOLD for the style gate
- All 1086 preview frames rendered by this session (no helper segments arrived); every frame watched on contact pages as it landed;
  segment joins checked (no jumps). Preview: `WTF-011_v201_preview_540.mp4` (540x960, 30 fps, 36.2 s, VO + CC0 SFX + captions).
  2K: `WTF-011_v201_2K_1440x2560.mp4` (lanczos upscale of the watched preview, captions redrawn at 1440, CRF 23, under 95 MB).
- Range 4 watch: B16 spin + hands up, B17 crayon family drawing, B18 plumb-line wide, B19 calendar Xs, B20 logo box (~1.6 s) all read.
- **Style gate (blender/style/style_check.py): FAIL, 3/5** (saturation, vivid share, highlights, brightness pass; contrast 0.176 vs
  0.185; cool-blue frames 3% vs 25%: the film is warm daylight/peach interiors). Not fixed with a post-grade on the preview only, because the
  preview would then no longer match the package. Fix for the next pass: more cool sky / teal in frame (sky-blue walls upstairs, cooler den
  fill) and a steeper compositor curve; then re-render.
- Known brief imperfections (accepted at the deadline, all under 0.3 s): MAIN's legs visible deep in the den below the slab for ~4 preview frames
  at f1181-1187 (head hidden by the floor); WOMAN cut at the waist for 2 preview frames at f1765-1767 while the camera rises; MAIN's shoulder at
  the right frame edge for ~3 preview frames at f1993-1997 as the camera passes him; floor/wall-heavy cable frames f1075-1081 and f1149-1163;
  the console shot (f817-885) is floor-heavy; the upstairs room is empty for ~0.7 s (f1775-1795) on the way to the drawing.
- Deadline: the 4-hour mark was 03:28 UTC; preview and 2K finished at ~03:30.
- Status: **ON HOLD** (style gate 3/5 must reach 4/5 before any client preview). Nothing was sent to the client. No paid renders.

## 03:40 UTC: director rules (messages received at 02:38 and 02:51; read after the render)
- Audio peak <= -6 dB: **fixed** (mix normalised to -6.0 dBFS peak; preview + 2K re-muxed, video unchanged). SFX sit 11-19 dB under the VO;
  the room-tone bed is at -30 dB under the VO.
- Credit line only on an end card: n/a (all assets CC0, no credit line).
- Hook: opens on OLDER's 3/4 close-up with a slow push-in, eyes widening (character on screen, camera moving). OK.
- **Still to fix (needs a full re-render, together with the style pass):** no stray outlines (the film uses 12 plan-called highlight
  outlines; cut to one or none, set by the plan); aqua no-cloud sky (exteriors use the partly-cloudy Poly Haven sky).
