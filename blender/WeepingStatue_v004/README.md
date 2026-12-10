# WeepingStatue v004: B03 "The Weeping Jesus Statue", animated-look rebuild

**Status: READY** (director sign-off 2026-12-10: md5 091df1b93c47454867bd2c46d58506ea verified, preview watched; keyed-cut camera structure and 16 spp accepted).

Vertical true-story short, 1080 × 1920, 60 fps, Cycles, timed to the client VO (`WeepingStatue_v004_VO.mp3`, the same
recording as v003, md5 97ffb2a4b819d59c386f0e6cbc6ed55a). The client never rendered v003. This version restyles every
shot to the animated look (`blender/STYLE_ANIMATED.md`; approved references HeadsetBullet v004, PrisonKeyCake v004) and
fixes the faults found on the way. The source `blender/WeepingStatue_v003/` is untouched.

**Timing is v003's, frame for frame:** the same 18 shot blocks at the same VO word frames (`beats.json`, `shots_vo.json`),
frame range 1–1724, no retime and no time warp. Where people were added to a shot, they play their own acting from
another shot at 1× (copied, never stretched).

## Files
- `WeepingStatue_v004_60fps.blend`: the render package (textures and VO packed, factory-startup clean, one camera `CAM`).
- `WeepingStatue_v004_VO.mp3`: client VO (unchanged).
- `beats.json`, `shots_vo.json`: shot start frames at `1 + round(word_s × 60)` (unchanged from v003).
- `review/preview.mp4`: moving preview (every 5th frame, 270 × 480, Cycles 4 spp + OIDN, frame numbers burned in, with VO).
- `review/pages/`: the contact pages of every preview frame (all watched).
- `review/qa/`: check reports (finger scan, person gap, camera, render check).
- `scripts/`: the v004 build on top of the v003 package (see "Build").

## Shots (VO words → frames, unchanged) and what changed in v004
| Shot | Frames | VO | v004 picture |
|---|---|---|---|
| S01 | 1–143 | "A statue of Jesus suddenly started leaking" | Macro on the white marble toes as the drop swells, a quick whip (0.18 s) round the feet to a low reverse angle: the wet feet above, the first believer looking up, a man pointing at them; the drop falls |
| S03 | 144–264 | "what people believed was holy water" | The statue on the honey-stone cross against the teal wall, the first three believers below it |
| S02 | 265–349 | "from its feet" | Low reverse angle from beside the cross: the drop falls past camera onto the wet plinth, the believers look up |
| S04 | 350–456 | "Nobody knew where it was coming from" | Crowd at the wall, two point at the feet (v003 staging) |
| S05 | 457–562 | "so crowds gathered around" | Crowd 3/4, faces up (v003 staging) |
| S07 | 563–626 | "collecting the water" | Low reverse angle: the red cup on the plinth fills from the drips, the crowd beyond |
| S08 | 627–698 | "and touching the statue" | A man reaches up and lays his fingertip on the wet stone beside the statue's foot (fingertip now 0.8–0.9 mm off the stone; it hovered 1 cm off in v003) |
| S06 | 699–808 | "believing it was a miracle" | The woman in close-up looking up (v003 staging) |
| S09 | 809–910 | "But one man investigated" | Bathroom wide: the investigator and the caretaker |
| S10 | 911–983 | "and discovered a bathroom pipe" | He points at the pipe; the caretaker stays beside him (in v003 he walked out THROUGH the investigator, 957–977) |
| S11 | 984–1049 | "had caused a drain" | Low from the back wall: the drain wells up in front, both men look down at it |
| S12 | 1050–1122 | "to overflow" | 3/4 from below: the orange coupling drips, he looks up at it |
| S13 | 1123–1212 | "Moisture was traveling through the wall" | Tilt down the dark wet streak and the trickle, the two men talking either side |
| S14F | 1213–1350 | "and leaking from the statue" | The dripping feet in the foreground, the crowd looking up beyond |
| S15 | 1351–1434 | "Religious groups became furious" | Open palms, the crowd leans in, two men point (v003 staging) |
| S17 | 1435–1507 | "with his explanation" | His close-up, eyes down |
| S16 | 1508–1612 | "and accused him of blasphemy" | The crowd points at him |
| S18 | 1613–1724 | "forcing him to flee the country" | He walks away pulling his case (logo). His fist now closes round the handle bar (in v003 it rode 5–8 cm above it), and the case no longer vanishes on frame 1724 |

## Look (STYLE_ANIMATED.md)
- Every photo-scanned grey surface (concrete wall, mossy plaster, paving, marble floor) is now a clean painted
  surface with only a faint tone variation: teal courtyard wall, honey-stone cross and plinth, bright white statue
  (no dirt), terracotta paving, purple / saffron / coral houses, saffron bathroom with aqua tiles, a clean blue/white
  checker floor, white PVC with an orange coupling (the leak point), clean blue water, a red cup, a navy case.
- The wet marks are clean, darker, glossy bands of the same surface (no brown grime). AgX Punchy, exposure +0.15,
  sky fill and sun up (lifted shadows), normal maps on skin and cloth ×0.35, cloth and skin saturation ×1.2.
- On the four reverse angles that look against the sun (S01, S02, S07, S14F) a small camera-riding fill (20 W) keeps
  the faces readable.

## Rules check
- One camera object `CAM` (as v003: the 18 hard cuts are keyed jumps on the same camera). Whips: one, 11 frames
  (0.18 s, S01). No white flashes. No time warp: every frame is on the VO's own timeline; added acting is copied at 1×.
- No stretch over 0.7 s without a person: worst 0.47 s (frames 1–28, the opening toe macro) (the opening toe macro). v003 had 6.12 s.
- Real MakeHuman garments on every person (casualsuit, elegantsuit, worksuit). DA KRAS FILMS logo (white) on both
  faces of the case, S15–S18; it reads in full and sharp at 1616–1724 (1.8 s).
- FINGER SCAN (`scripts/qa_finger_scan.py`, every frame, every fingertip of every on-stage person against every set
  piece, prop, other person, own clothes and own head/torso skin; signed skin distance of the distal finger segments):
  **PASS on all 1724 frames: 0 tip-frames inside any surface, 2531 tip-frames touching at 0–3 mm** (the rest are
  3–10 mm near-touches with no contact, e.g. relaxed hands beside the trousers). Report: `review/qa/finger_scan.txt`.
  Fixed on the way (all inherited from v003): fingers 2–5 cm inside jackets and trousers, the S08 fingertip 1 cm off
  the stone, two men's hands inside each other in S10, the S18 fist riding above the case handle. Close-up 1080×1920 crops of every hand contact were rendered and looked at (S08 touch, clasped hands,
  hands against the suit, S18 grip, the S15 pointing hand).

## Build
On the untouched v003 package: `10_look.py` (surfaces, light, grade) → `11_stage.py` + `11_stage_shots.py` (people in
every beat, cameras of the changed shots, the S10 fix) → `12_hands.py` + `12_hands_plan.py` run twice (contacts from
`qa_finger_scan.py` on the staged file, then on the result: `review/qa/hands_round1_events.json`, `hands_round2_events.json`) → `14_polish.py` (S18 grip and last frame, S03 framing,
face fill) → `13_package.py` (farm settings, VO, pack). Checks: `qa_finger_scan.py`, `qa_person_gap.py`,
`qa_camera.py` (reports in `review/qa/`).

## Render check: PASS
Run on the exact delivered file, `WeepingStatue_v004_60fps.blend` (61 MB, md5 091df1b93c47454867bd2c46d58506ea), opened
with `blender --factory-startup -b` (Blender 5.2.2, no add-ons):
- It opens with no errors or warnings. No linked libraries, no unpacked or missing images or sounds, no drivers.
- One camera, `CAM`, with no camera markers. 1080 × 1920 at 100 %, 60 fps (fps_base 1.0), frames 1–1724.
- The VO sound is packed and the VO strip starts at frame 1. PNG output to `//render/WeepingStatue_v004_####.png`.
- AgX Punchy. Cycles 16 samples (adaptive 0.05) + OIDN albedo/normal, persistent data on (see SETTINGS.md).
- Full-resolution test frames, each rendered in a fresh process on this cloud machine (CPU only, 4 cores):

| Frame | Render time | Content |
|---|---|---|
| 1 | **90.1 s (worst)** | statue toes macro (start) |
| 100 | 56.3 s | the first believers under the feet |
| 509 | 64.2 s | crowd 3/4 |
| 600 | 62.6 s | low reverse angle, red cup |
| 753 | 78.9 s | the woman's close-up (hair) |
| 862 | 80.6 s | bathroom two-shot (middle) |
| 1016 | 82.0 s | drain wells up |
| 1300 | 63.4 s | feet + crowd |
| 1392 | 73.8 s | S15 crowd |
| 1560 | 68.7 s | S16 crowd points |
| 1724 | 61.1 s | he walks away with the case (end) |

  Worst frame **90.1 s ≤ 120 s**. None is black, empty or pink.
- **Texture check CLEAN**: the packager does not de-duplicate or remap images (pack only); every test frame shows the
  right textures, with 0 % magenta (missing-texture) pixels.
- No-person stretch: worst 0.47 s (≤ 0.7 s). Camera: one whip of 0.18 s, no white flashes, horizon roll 0°, no time warp.
- FINGER SCAN: PASS (0 inside on all 1724 frames). Moving preview `review/preview.mp4` (with the VO) rendered from this
  exact file and watched start to finish, every contact page (`review/pages/p01–p07`).


