# BulletHitTwice_v002: C09 "The Bullet That Hit Him Twice" (batch 3)

**Status: READY FOR DIRECTOR REVIEW: packaged, timed to the client VO.** `BulletHitTwice_v002_60fps.blend` (35 MB) plus
`BulletHitTwice_v002_VO.mp3`; farm settings in `SETTINGS.md`. `review/preview.mp4` is the moving preview of this exact build
(every 5th frame, 270×480, Cycles 4 samples + OIDN, frame numbers burned in) with the client VO and the SFX bed (`review/sfx_mix.wav`).

## Render check: PASS
Run on the delivered file with `blender --factory-startup -b BulletHitTwice_v002_60fps.blend --python scripts/render_check.py`:
- 0 libraries, 0 unpacked images, the VO packed on a sound strip from frame 1, 0 drivers, one camera (`CAM_Film`), no markers.
- 1080×1920 at 100 %, 60 fps, frames 1–2320, PNG to `//render/BulletHitTwice_v002_####.png`, Cycles 9 samples adaptive + OIDN, AgX Punchy.
- Full-resolution test frames on a 4-core CPU: f50 67 s, f1015 63 s, f1300 88 s, **f1340 109 s (the slowest)**, f1370 101 s, f1950 29 s.
  All are ≤120 s, with no black, empty or pink frames (`review/render_check.jpg`). At 14 samples the fire frames took 127–131 s;
  at 9 samples they look the same side by side.
- Checks on the retimed build: qa_check (only the known intended macro, prop and hat flags), clip_scan (hands clear of the thighs
  after the fix; the remaining flags are hidden behind the crates), limb_check (only the known shoulder and bundle-press false positives),
  body_prop_cross (every crossing seen at full resolution: hidden by the crates or the frame edge, or the intended axe, bundle and match grips).

One man (ONE MPFB model, young then 10+ years older with grey hair and a fedora), one oak, one continuous camera.
1080×1920, 60 fps, Cycles, AgX Punchy. **Timed to the client VO** (`BulletHitTwice_v002_VO.mp3`, 38.1 s; speech 0.00–37.76 s):
frames **1–2320** (38.7 s). Each beat starts on its first spoken word (`1 + round(t × 60)`, word times in `review/C09_VO.words.json`).
The beat frames are in `beats.json`.

### VO retime
The film was built on a 2.4 words/s blocking timeline (frames 1–3024), with every beat keyed in its own frame block
(`B`/`E` tables at the top of `scripts/02_animate.py`). When the client VO arrived, `pipeline/retime_to_vo.py` warped every
key piecewise-linearly onto it, using the anchors in `review/C09.anchors.json` (the sync record), and
`scripts/04_retime_meta.py` warped the stored `B`/`E` tables. `fix_scene_time.py --audit` found no raw-clock sources.
Extra anchors inside the beats: the bark impact (f290); the logo stretched to f976–1084 (readable about 1.6 s); the logo-to-bundle
arc kept at 1×; the blast on the word "blast" (f1259); the smash to black kept at 12 frames (f1612–1623, on "again").
After the retime, the sharpest camera turn is 37.5° in one frame (f957), within the 60° limit.

## The film
| Beat | Frames | Picture |
|---|---|---|
| 1 | 1–114 | Bullet-time: the bullet creeps past the young man's right temple (4.5 cm clear of the hair), the camera orbits his head, and a thin red graze line appears. |
| 2 | 114–389 | Chase behind the bullet to the oak, impact (bark chips, the hole), then a push in. The trunk opens as a clean cross-section with the bullet lodged in the wood. |
| 3 | 389–564 | He turns to look back at the tree in shock, then walks away. |
| 4 | 564–827 | Time-lapse orbit: autumn → snow → spring twice, the scar heals over, clouds and shadows race. He comes back older, wearing a fedora. |
| 5 | 827–968 | Palm on the healed scar; both hands yank the stuck axe twice; he steps back and looks up the trunk. |
| 6 | 968–1195 | Low past the **DA KRAS FILMS** dynamite crate (logo readable about f975–1080, 1.75 s). He presses the strapped bundle, takes a match from the box, strikes it on the box side, lights the fuse (sparks), and runs. |
| 7 | 1195–1494 | The BLAST in slow motion: textured fire, dark-orange smoke, splinters, torn leaves, a shockwave ring on the grass. The crown topples and the crates go over. The camera finds the old bullet tumbling out of the wood and follows it toward him. |
| 8 | 1494–1630 | Seen side-on, his face in slow-motion fear, the bullet coming in. **Smash to black at f1612–1623, with the bullet still about 11 cm (a hand's width) from his face. No contact is ever shown.** |
| 9 | 1624–1790 | Aftermath: his hat rolls to a stop in the grass, he lies still beyond it (no wound), the crown is down; the camera cranes up. |
| 10 | 1790–2081 | A short white flash (6 frames), then the 1905 newspaper on a desk. It has greeked text; only "1905" reads, and the illustration is engraved from our own blast frame. The camera pulls back to the corkboard of later clippings. |
| 11 | 2081–2320 | Red string on the corkboard forms a "?"; slow push-in on it. |

## Built to the lessons
- One camera on a PCHIP path with world-up track, keyed every frame. Waypoints plus an automatic clearance pass keep the lens ≥0.4 m from his body, the crates and the trunk outside the deliberate macros.
- Props appear only while the camera cannot see them: a ray-tested "appear unseen" for the axe, the crates and the bundle.
- Held props: the match is a Child Of the right wrist with a calibrated pinch (stick along the fingers, head past the tips). The pick-up angle is the best reachable one (about 20° residual). The strike and the fuse lighting land at 0 mm / 0°.
- The axe is gripped with `grip_object` wrap grips; the fingers stay closed until the release.
- The hat is the fitted MPFB fedora, pushed 9 mm over the hair. At the black it is swapped for a static copy that rolls on the grass.
- Look: AgX Punchy, saturated sky, field and wardrobe, plus a warm key sun and a cool rim sun. Depth of field is focused on the subject (f/5.6 on macros, f/8–11 elsewhere). Motion blur is on (shutter 0.3).

## SFX (`review/sfx_mix.wav`, 48 kHz stereo, aligned to frame 1)
Everything is synthesised by `scripts/sfx.py` (numpy noise, filters and sine sweeps), so it is CC0 by construction and needs no third-party sources.
The bed is capped at −15.5 dBFS, 12 dB under the VO peak (−3.3 dBFS). Everything except the blast sits at −22 to −38 dBFS. There is no music and no constant bed. It cuts to silence on the black frames.
It is placed on the VO timeline with `python3 scripts/sfx.py review/sfx_mix.wav review/C09.anchors.json`, the same warp as the picture.

## Scripts
`00_textures.py` (newspaper and clippings), `01_build.py` (sets, oak split for the blast, the man, props, FX, newspaper room),
`02_animate.py` + `02c_camera.py` (acting, FX, the camera, DOF, flash card), `03_package.py`, `render_check.py`, `preview_range.py`, `sfx.py`.
Assets come from `find_models.py` (Sketchfab CC-BY) and `fetch_polyhaven.py` (CC0); see `CREDITS.md`.
