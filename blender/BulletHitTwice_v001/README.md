# BulletHitTwice_v001: C09 "The Bullet That Hit Him Twice" (batch 3)

**Status: IN REVIEW, not packaged.** No `.blend` is delivered yet. It is pushed only on PASS, after the retime to the client VO,
with a "Render check: PASS" block here. `review/preview.mp4` is the moving preview of the current build (every 5th frame,
270×480, Cycles 4 samples + OIDN, frame numbers burned in) with the synthesised SFX bed (`review/sfx_mix.wav`).

One man (ONE MPFB model, young then 10+ years older with grey hair and a fedora), one oak, one continuous camera.
1080×1920, 60 fps, Cycles, AgX Punchy. Blocking timeline at 2.4 words/s: frames 1–3024 (50.4 s). The beat frames are in `beats.json`.
Every beat is keyed inside its own frame block (`B`/`E` tables at the top of `scripts/02_animate.py`), so the film can be
retimed per beat to the client VO at 1×.

## The film
| Beat | Frames | Picture |
|---|---|---|
| 1 | 1–194 | Bullet-time: the bullet creeps past the young man's right temple (4.5 cm clear of the hair), the camera orbits his head, and a thin red graze line appears. |
| 2 | 194–519 | Chase behind the bullet to the oak, impact (bark chips, the hole), then a push in. The trunk opens as a clean cross-section with the bullet lodged in the wood. |
| 3 | 519–719 | He turns to look back at the tree in shock, then walks away. |
| 4 | 719–1044 | Time-lapse orbit: autumn → snow → spring twice, the scar heals over, clouds and shadows race. He comes back older, wearing a fedora. |
| 5 | 1044–1269 | Palm on the healed scar; both hands yank the stuck axe twice; he steps back and looks up the trunk. |
| 6 | 1269–1544 | Low past the **DA KRAS FILMS** dynamite crate (logo readable about f1290–1375). He presses the strapped bundle, takes a match from the box, strikes it on the box side, lights the fuse (sparks), and runs. |
| 7 | 1544–1994 | The BLAST in slow motion: textured fire, dark-orange smoke, splinters, torn leaves, a shockwave ring on the grass. The crown topples and the crates go over. The camera finds the old bullet tumbling out of the wood and follows it toward him. |
| 8 | 1994–2219 | Seen side-on, his face in slow-motion fear, the bullet coming in. **Smash to black at f2196–2207, with the bullet still about 11 cm (a hand's width) from his face. No contact is ever shown.** |
| 9 | 2208–2344 | Aftermath: his hat rolls to a stop in the grass, he lies still beyond it (no wound), the crown is down; the camera cranes up. |
| 10 | 2344–2719 | A short white flash (6 frames), then the 1905 newspaper on a desk. It has greeked text; only "1905" reads, and the illustration is engraved from our own blast frame. The camera pulls back to the corkboard of later clippings. |
| 11 | 2719–3024 | Red string on the corkboard forms a "?"; slow push-in on it. |

## Built to the lessons
- One camera on a PCHIP path with world-up track, keyed every frame. Waypoints plus an automatic clearance pass keep the lens ≥0.4 m from his body, the crates and the trunk outside the deliberate macros.
- Props appear only while the camera cannot see them: a ray-tested "appear unseen" for the axe, the crates and the bundle.
- Held props: the match is a Child Of the right wrist with a calibrated pinch (stick along the fingers, head past the tips). The pick-up angle is the best reachable one (about 20° residual). The strike and the fuse lighting land at 0 mm / 0°.
- The axe is gripped with `grip_object` wrap grips; the fingers stay closed until the release.
- The hat is the fitted MPFB fedora, pushed 9 mm over the hair. At the black it is swapped for a static copy that rolls on the grass.
- Look: AgX Punchy, saturated sky, field and wardrobe, plus a warm key sun and a cool rim sun. Depth of field is focused on the subject (f/5.6 on macros, f/8–11 elsewhere). Motion blur is on (shutter 0.3).

## SFX (`review/sfx_mix.wav`, 48 kHz stereo, aligned to frame 1)
Everything is synthesised by `scripts/sfx.py` (numpy noise, filters and sine sweeps), so it is CC0 by construction and needs no third-party sources.
The blast peaks at about −12 dBFS and everything else sits at −18 to −34 dBFS. There is no music and no constant bed. It cuts to silence on the black frames.
After the VO retime, run `python3 scripts/sfx.py review/sfx_mix.wav timing.json` with the retimed `B`/`E` tables.

## Scripts
`00_textures.py` (newspaper and clippings), `01_build.py` (sets, oak split for the blast, the man, props, FX, newspaper room),
`02_animate.py` + `02c_camera.py` (acting, FX, the camera, DOF, flash card), `03_package.py`, `render_check.py`, `preview_range.py`, `sfx.py`.
Assets come from `find_models.py` (Sketchfab CC-BY) and `fetch_polyhaven.py` (CC0); see `CREDITS.md`.
