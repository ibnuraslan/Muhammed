# BulletHitTwice_v003: C09 "The Bullet That Hit Him Twice" (batch 3, director round 2: the aftermath smoke)

**Status: READY: signed off by the director (round 2, md5 verified, preview watched).** Source version `BulletHitTwice_v002` is unchanged.
`BulletHitTwice_v003_60fps.blend` (45 MB, md5 `9356973e32306f99e046eb78b603dc91`) plus `BulletHitTwice_v003_VO.mp3`; farm settings in `SETTINGS.md`.
`review/preview.mp4` is the moving preview of this exact build (every 5th frame, 270×480, Cycles 4 samples + OIDN, frame numbers burned in)
with the client VO and the SFX bed (`review/sfx_mix.wav`, a placeholder; the client's real recordings will replace it).

## Render check: PASS
Run on the delivered file with `blender --factory-startup -b BulletHitTwice_v003_60fps.blend --python scripts/render_check.py`:
- 0 libraries, 0 unpacked images, the VO packed on a sound strip from frame 1, 0 drivers, one camera (`CAM_Film`), no markers.
- 1080×1920 at 100 %, 60 fps, frames 1–2320, PNG to `//render/BulletHitTwice_v003_####.png`, Cycles 9 samples adaptive + OIDN, AgX Punchy.
- Full-resolution frames on a 4-core CPU: f50 71 s, f600 73 s, f1015 60 s, f1106 65 s, f1285 (the blast) 90 s, f1340 56 s,
  f1630 (the aftermath smoke) 70 s, f1670 67 s, f2200 34 s. All ≤120 s; no black, empty or pink frames (`review/render_check.jpg`). The smoke fix: `review/smoke_v003.jpg` (preview frames f1601–1711) and `review/smoke_fullres_1630_1670.jpg`.
- **Texture check CLEAN**: the packager no longer de-duplicates images by name (the director's fix: the GLBs all name their textures
  `Image_0`…); bark, grass, crate wood and logo, dynamite, farmhouse, fence, skin, clothes, the reader and the board all render with their own textures.
- **Finger scan clean** (`scripts/finger_scan.py`, `review/finger_scan.json`): every finger joint and fingertip of both rigs against the trunk,
  crates, lid, matchbox, dynamite, strap, axe and desk, every frame 1–2320: no point under a surface by more than 3 mm (re-run on the exact v003 package: 0 frames with hits). Full-resolution crops
  of every contact (axe grip f800–875, the match f1110–1118, the fuse f1150, the reader at the desk f1900/f2150) checked.
  Re-staged for it: no hand contact with the bundle (he checks it by eye); the match is lit with a thumbnail flick in the air (no pinch off the
  box); a slimmer axe handle with an open-hand approach and release; a per-frame IK push-out pass for the rest.

One continuous camera, 1080×1920, 60 fps, Cycles, AgX Punchy. Timed to the client VO (`BulletHitTwice_v003_VO.mp3`, 38.1 s, speech
0.00–37.76 s): frames **1–2320** (38.7 s). Word times: `review/C09_VO.words.json`. Beat frames on the VO words: `beats.json`.

## Director round 2 (v002 de0b465: notes 1–5 accepted, one fix) and what changed in v003
| Note | v003 |
|---|---|
| f1560–1760: the explosion cloud is a static, lumpy brown blob hanging over the frame for ~3 s ("clay, not smoke") | `scripts/03s_smoke.py`: the blast's surface blobs (smoke, fire, fire cores) are hidden while the frame is black (f1614). After the black, a thin grey-brown smoke column rises off the broken stump: 9 soft camera-facing puffs with a round falloff and churning noise. They rise 0.55–1.45 m/s, drift sideways, grow ×1.35–1.7 and thin to nothing by f1716 (~1.5 s; the top thins first). They are hidden at f1728. The column sits at the upper-left edge of the body shot and leaves frame upward. The blast itself (f1268–1611) is unchanged. A volumetric version was tried and rejected: grainy at 9 samples, 122 s/frame. |

## Director round 1 (v001 08f448a not signed off) and what changed in v002
| Note | v002 |
|---|---|
| ≤0.7 s with no person: the bullet into the tree, bark macro and cross-section (~3 s) | The cross-section and bark macro are cut. The bullet leaves his temple; the camera eases to his front-right, his face in the foreground and the oak behind him; the bark bursts behind his head on "burying itself" (f253). |
| ~4.5 s of trees with no one (the time-lapse) | A 0.62 s seasons strobe (f513–549) between the young man walking off and the old man walking into frame. |
| Fire inside the trunk ~2.5 s | 0.5 s of fire over his shoulder (f1268–1300), round to his lit face, then back along the bullet's line toward the tree, looking at him, until the old bullet comes past the lens and flies at him. |
| ~8 s of newspaper and board with no person | A reader: we look over her shoulder at the 1905 page; she looks up on "repeated ever since", steps to the board, and the camera pushes in on the red-string "?" with her face in profile in the foreground. |
| 1.7× warp, 37.5°/frame whip | No visible span runs faster or slower than 1.3× (the warp anchors in `scripts/02w_warp.py`; content that is cut is collapsed while the camera is elsewhere). The camera is designed on the VO timeline: its sharpest turn outside the black frames is 12°/frame. |

Measured on the build (`review/camera_log.json`): no-person stretches 0.17, 0.62, 0.17, 0.50, 0.32, 0.13 s (all ≤0.7 s; the 12 black frames
excluded). Props and people appear or leave only on frames the camera cannot see (ray-tested): the young man leaves at f514, the old man
arrives at f550, the axe at f525, the crates at f698, the strap at f740 and the sticks and fuse at f784.

## The film (VO frames)
| Beat | Frames | VO | Picture |
|---|---|---|---|
| 1 | 1–114 | "A man was shot in the head," | Bullet time at his temple; the camera orbits from his face to his ear; the graze on "head". |
| 2 | 114–340 | "but the bullet only grazed him before burying itself inside a nearby tree." | The bullet leaves him; his face in the foreground, the oak behind; the bark bursts on "burying itself". |
| 3 | 340–510 | "He survived the shooting and eventually moved on." | He turns to the tree (the camera orbits to stay on his face) and walks away. |
| 4 | 510–695 | "More than ten years later, he returned to cut down that exact tree." | Seasons strobe (0.62 s), the old man walks into frame and up to the oak, past the stuck axe. |
| 5 | 695–947 | "The trunk was too thick to bring down normally," | Palm on the scar, the axe yank (on "too thick"), he steps back and looks up the trunk. |
| 6 | 947–1195 | "so he strapped dynamite to it and set off the explosives." | The camera orbits round him to the **DA KRAS FILMS** crates (logo readable f961–1041+) with him pressing the bundle behind them; the match, the fuse, the run. |
| 7 | 1195–1494 | "According to the story, the blast tore through the tree and sent the old bullet flying back out." | Over his shoulder for the blast (f1268), his lit face, back along the line until the bullet passes the lens and flies at him. |
| 8 | 1494–1630 | "It struck the same man in the head again." | Side-on: his face in slow-motion fear, the bullet coming. **Smash to black f1612–1623** (no contact). |
| 9 | 1624–1790 | "Only this time, he died." | His hat rolls to a stop; he lies still beyond it; a thin smoke column rises off the stump and thins out; the camera cranes up into the white smoke. |
| 10 | 1790–2081 | "The story first appeared in a newspaper in 1905 and has been repeated ever since," | White flash; over the reader's shoulder onto the 1905 page; she looks up and steps to the board. |
| 11 | 2081–2320 | "although there has never been solid proof that it actually happened." | Push in on the red-string "?" with her profile in the foreground. |

## Pipeline (v003)
`00_textures.py` → `01_build.py` (a.blend) → `01b_reader.py` (the reader; the desk slides 0.5 m right; the page moves to its left end)
→ `02_animate.py` (acting on the blocking timeline, then `02w_warp.py` warps every key onto the VO) → `03_camera.py` (the camera on the VO
timeline, DOF, flash card, visibility, props appearing unseen, the reader's acting, the bark burst, VO strip) → `03s_smoke.py` (v003: the aftermath smoke column) → `05_package.py`.
`02c_camera_v001.py` is kept for reference only. `sfx.py` places the bed through the same anchors (`review/C09.anchors.json`).

## Built to the lessons
- One camera on a PCHIP path with world-up track, keyed every frame, with a clearance pass that keeps the lens off the bodies, crates and trunk.
- Held props: the match is a Child Of the right wrist with a calibrated pinch; the axe uses `grip_object` wrap grips. Hands are keyed clear of the thighs on the turns and walks.
- The hat is the fitted MPFB fedora; at the black it is swapped for a static copy that rolls on the grass.
- Look: AgX Punchy, warm key sun and cool rim sun, DOF on the subject, motion blur on (shutter 0.3).

## Credits
See `CREDITS.md` (unchanged from v001; the reader is an MPFB/MakeHuman CC0 model with MakeHuman CC0 garments).
