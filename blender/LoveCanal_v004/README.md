# B05 LoveCanal v004: The Love Canal Disaster, animated restyle

**Status: AWAITING DIRECTOR REVIEW** (not client-approved; do not submit a paid render before the director signs off)

Vertical explainer, 1080×1920, 60 fps, Cycles, frames **1–1966** (32.75 s). It is rebuilt from `LoveCanal_v003` (left untouched; the client never rendered it), in the animated look of `STYLE_ANIMATED.md`: bright, clean, saturated CGI, neither photoreal nor cartoon. The client VO (`LoveCanal_v004_VO.mp3`, identical to v003) and every shot's timing are unchanged (`beats.json`), with no time warp. One camera (`Camera`) with v003's hard cuts keyed on it; no whips, flashes or fades. The DA KRAS FILMS logo is on the moving-truck box in S19 (frames 1608–1694). All characters are MPFB humans in real MakeHuman garments (casualsuit, worksuit, elegantsuit).

## Render check: PASS
On the exact delivered file `LoveCanal_v004_60fps.blend` (md5 `2f7d6a4f2510b9e72005d5cbc8613113`, 87 MB):
- Opens with `--factory-startup -b`: no missing images, no linked libraries, VO strip present, every texture packed.
- 1080×1920 at 100 %, 60 fps, range 1–1966, camera `Camera`, PNG output `//render/LoveCanal_v004_`.
- Full-resolution test renders (4 CPU threads, cold start, 16 spp adaptive 0.1 + OIDN). None black, empty or pink. **Texture check CLEAN**: frames inspected, every texture on the right object.

| frame | shot | time |
|---|---|---|
| 1 | S1 street, boy on bike | 54.3 s |
| 376 | S4 father close-up, glass | **102.2 s (worst)** |
| 983 | S10 dump, worker | 40.7 s |
| 1430 | S16 basement seep | 75.1 s |
| 1875 | S22 hospital | 71.0 s |
| 1966 | S22 last frame | 67.0 s |

**Worst frame time: 102.2 s** (frame 376), under the 120 s budget. Renders are in `review/render_check/`.

## What changed from v003
1. **Look** (`scripts/10_restyle.py`, `13_polish.py`):
   - Colour: AgX Punchy at +0.15 EV, and S22's darker exposure key is removed.
   - Kitchen: warm orange walls and yellow units behind the father's teal shirt.
   - Hospital: deep blue walls with a magenta blanket (it was skin-toned before).
   - Basement and soil: terracotta block walls and rich terracotta cut-away soil. The toxic pocket is warm-lit instead of murky olive.
   - Outdoors: ochre dump ground, a saturated sky and lawns, and stronger drum, truck and wardrobe colours.
   - Surfaces: bump strength is capped at 0.35 everywhere.
2. **A person in every shot** (`scripts/11_people.py`). In v003, S7–S18 had about 16 s with nobody in frame. The extra appearances are linked duplicates of the same characters (same meshes, garments and materials) with their own actions; the v003 rigs and actions are untouched.

   | shot | frames | who | what they do |
   |---|---|---|---|
   | S7 | 625–764 | the neighbour | walks toward camera on the lawn |
   | S8 | 765–914 | the boy | stands on the lawn above the pocket; the camera is raised and pulled back so both read |
   | S11 | 1034–1135 | a worker | stands between the dump trucks |
   | S13 | 1136–1220 | the worker | stands by the drum heap |
   | S14 | 1221–1282 | the worker | watches the dozer |
   | S15 | 1283–1369 | the worker | stands on the lawn by the rising frames |
   | S16 | 1370–1494 | the father | looks at the seep, in profile; the camera push is halved |
   | S17 | 1495–1551 | the boy | stands by the puddle |
   | S18 | 1552–1607 | the mother | walks under the water tower |

   `review/person_check.json` ray-tests head, chest and pelvis from the camera every 3rd frame: **longest stretch without a visible person: 0 s**.
3. **Hands** (`scripts/finger_scan.py`, `12_finger_fix.py`): see the finger scan below.
4. **Render time** (`scripts/15_render_opt.py`):
   - Sampling: 16 samples with adaptive threshold 0.1 and OIDN (albedo + normal).
   - Light paths: bounces 6/2/2/4, transparent 8; the light tree is off and Persistent Data is on.
   - Characters: each rig and its meshes is visible only where the character is placed (keyed hide_render and hide_viewport), so parked characters cost nothing.

## Finger scan (FINGER SCAN rule: touching fingertips 0–3 mm above the surface, never inside)
`scripts/finger_scan.py` measures every finger's distal-phalanx vertices against every nearby surface, every 3rd frame, for every placed character:
- other bodies, garments (inside means between the wearer's skin and the cloth), props and sets;
- a finger counts as a contact when it is within 6 mm of a surface or inside it;
- each contact is graded INSIDE (below 0), OK (0–3 mm) or GAP (3–6 mm).

**v003 as inherited:** 3,043 on-screen fault samples. Relaxed hanging hands sank 2–8 cm into loose trousers, jackets and dresses, and in one frame a fingertip showed through the mother's dress. In S22 the boy's hand was 8 mm inside his father's hand, in S9 the worker's glove was 12 mm into the drum, and in S1 the bike grips were 4.5 mm inside.

**v004 (`review/finger_scan.json`):** 175 on-screen fault samples (73 INSIDE, 102 GAP) out of 1,455 contact samples. **The rule is not met yet.** What remains:

| contact | frames | samples | depth |
|---|---|---|---|
| S1 boy's grips on the handlebars | 1–79 | 54 | up to 4.3 mm inside, or 3–6 mm off |
| S6 neighbour's right hand vs the house | 586–598 | 11 | inside (needs a re-stage) |
| S16 father's hands at his trousers | 1372–1492 | 27 | GAP 3–6 mm |
| S7 neighbour's hands at her dress | 625–763 | 21 | mostly GAP, worst 1.9 mm inside |
| S9 worker's glove on the drum | 943–973 | 9 | worst 1.3 mm inside |
| Dress, suit and jacket edges elsewhere | | 53 | small |

The fix works in three steps: it snaps each IK hand target onto the real wrist, searches for the smallest wrist offset that clears every fingertip (capped at 8 cm; contacts with a held prop are kept touching), then smooths and bakes the offset per frame. Close-up crops of the hand contacts (`scripts/hand_crops.py`) were checked:
- the S22 hand on the father's wrist and the S19 fingers on the box read as real contacts;
- the S4 glass grip is clean;
- the dress and trouser hands now rest on the cloth instead of vanishing into it.

## Review
- `review/preview.mp4`: the moving preview of this exact package with the VO (every 5th frame, 270×480). `review/pages/p01–p08.jpg` hold all 394 frames; all were watched.
- Notes from watching:
  - S7: the neighbour is small in the cut-away wide shot.
  - S19: the logo reads for 87 frames (1.45 s), unchanged from v003 and just under the 1.5 s rule.

## Rebuild
`scripts/build.sh` rebuilds everything from `../LoveCanal_v003/`: restyle → people → scan → finger fix → polish → patch → render pass → package → checks → preview. The finger passes run about 1 h each on 4 cores. The S9 keep-contact re-fix and the final targeted pass used subset scans and are listed in the script comments.
