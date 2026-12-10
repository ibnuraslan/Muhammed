# BulletInBrain_v001 — C11 "The Bullet Stayed In His Brain For 30 Years" (batch 3)

**Status: first full build, self-QC preview done. ON HOLD until the client VO arrives (`blender/briefs/batch3/vo/C11_VO.mp3`) and the film is retimed to it. The .blend is not pushed yet (brief: push the .blend only on PASS and after the VO retime).**

1080×1920, 60 fps, Cycles, one camera. Placeholder timing: 2.4 words/s from 0.3 s, frames **1–2550**. Every beat is keyed in its own frame block (see `beats.json`), so each beat can be retimed when the VO arrives.

## The film
1. **f1–668, x-ray (stylised anatomy, solid, no see-through):**
   - Frame 1 is already moving: a spinning Minié bullet in bullet-time beside the skull's right cheekbone.
   - It snaps into the bone: bone chips burst, glowing cracks spread and the skull whips back.
   - The right eyeball is punched out of its orbit and tumbles away. It is clean, with no blood.
   - The camera cranes over the open cranium (a clean horizontal anatomy cutaway) as the bullet ploughs a red channel across the brain and lodges.
   - An explosion flash leads into the forest.
2. **f669–1140, night forest:**
   - His face, close: the lost right eye is shut and bruised, and the swollen left eye sags shut.
   - His left fingertip lifts the lid and the eye opens.
   - He staggers on, one hand holding the eye open. Explosions, flares, tracers and dirt fly behind him.
   - The camera orbits behind him, rises, and flies **through the open door** of the glowing field-hospital tent.
3. **f1140–1780, field hospital (1860s, no x-ray):**
   - The DA KRAS FILMS supply crate is read once, about f1150–1250.
   - He sits on a crate. Doctor 1 holds a brass candle beside his face to look at the wound, while doctor 2 stands at the open surgical kit.
   - They exchange looks and shake their heads.
   - A shell lands outside: the lanterns swing and dust falls.
   - The camera cranes over his shoulder to the doctors, then back to his face: a relieved exhale.
   - A lantern flare leads into the next scene.
4. **f1781–2130, x-ray time-lapse (his later years):** the light cycles day and night, metal flakes drift from the bullet up to the forehead, and the bullet shrinks.
5. **f2131–2550, his home about 30 years later (1890s):**
   - He sits in a red armchair while the window light cycles. His hair is grey and his face has aged.
   - He touches the healed, bullet-shaped scar in the middle of his forehead, and the camera pushes in.

## Director notes applied
- Frame 1: the bullet, big and sharp, with the skull behind it.
- Clean flat brain cut: voxel remesh, then a boolean cut.
- **Period wardrobe:**
  - Soldier: dark-blue wool sack coat, off-white shirt, sky-blue trousers, and a dark-blue kepi with no insignia.
  - Doctors: a cream shirt and dark trousers, and a dark suit.
  - Old man: an 1890s striped shirt and brown wool trousers.
  - All of these are the MakeHuman CC0 garments repainted in `scripts/00_textures.py`.
- The lost right eye stays shut with a plum bruise.
- The tent lightbox x-ray is replaced by a candle exam and a surgical kit; the x-ray appears only in the later-years time-lapse.
- The logo is shown once.
- The scar is visible at the end.
- **Quality bar:**
  - Depth of field on close-ups: f/2.8 for lenses of 38 mm and longer, f/4 for 30 mm and longer, f/5.6 for wider shots, focused on the subject every frame.
  - Motion blur is on (shutter 0.5).
  - Rim and key lights follow his face in the forest.

## Hands (only three contacts)
- **Eye hold, f826–1138:** left index fingertip on the upper lid. The audit gives 0.1 mm contact error.
- **Candle, f1150–1800:** wrap grip on the chamberstick stem, Child Of the wrist. The error is 0.0 mm.
- **Scar touch, f2366–2446:** right index fingertip on the scar. The error is 0.3 mm.

## SFX
`review/sfx_mix.wav` is the SFX bed only, full length and aligned to frame 1, made by `scripts/sfx_synth.py`. Every sound is synthesised from noise and tones, so there are no third-party samples and nothing to license (CC0).

| Frames | Sounds |
|---|---|
| f1–170 | bullet whine, then the bone crack and thud |
| f172–260 | chips tinkling |
| f344–372 | eye pop and whoosh |
| f538–600 | channel sizzle |
| f660–672 | flash whoosh |
| f669–1140 | forest: wind, crickets, distant booms, the near blast with falling dirt, footsteps, breaths |
| f1118 | tent-flap whoosh |
| f1140–1780 | tent: room tone, the shell boom, chain rattle, dust |
| f1700–1760 | exhale |
| f1870–2125 | x-ray: a clock that speeds up, metal flakes |
| f2124 onwards | home: clock, birds, chair creak |

Peaks are at −18 dBFS, about 12 dB under a voice mixed at −6 dBFS. There is no music.

## Scripts
| Script | What it does |
|---|---|
| `00_textures.py` | period garment textures |
| `00_xray_film.py` | x-ray film still (no longer used in the tent) |
| `01_build.py` | sets, characters, props, look |
| `02_animate.py` + `02c_camera.py` | acting and the one camera |
| `03_package.py` | packs the .blend |
| `sfx_synth.py` | builds the SFX bed |
| `render_frames.py` | renders single frames for review |
| `render_check.py` | render check on the packed file |

Asset credits are in `CREDITS.md`.

## Self-QC (round 1, fresh-subagent harsh review + my own watch of every page)
`review/preview.mp4` is the preview of the packed file, made from every 5th frame with the SFX bed. f2301–2546 were re-rendered from the final package and spliced in. `review/pages/` holds all 11 contact pages.

The review returned FAIL. Fixed since then:
- the candle mesh was lying sideways in his hand
- the top-down crane in the tent
- the hand covering the face at the touch
- modern clothes and ripped jeans
- the bullet popping in on the brain
- the slow, floating eyeball
- the electric lamp and the "laptop" photo frame (now an oil lantern)
- moiré on the floor

**Still open:**
- **f2381–2396 (about 0.3 s).** During the reach to the scar, the old man's index finger flips to point up above his head before it settles on the scar. Three re-stages did not remove it.
- **f1126–1146.** The fly-through passes close to the door post.
- **f1401–1546.** During the doctors' head-shakes, the soldier is seen from behind his kepi.
- **Brain section.** It is stylised: a clean cut with a swirled grey/white-matter pattern.

## Render check (packed file, `--factory-startup`)
**Render check: PASS** (VO strip still to come):
- No libraries, all images packed, no drivers or texts.
- One camera, `CAM_Film`, with no markers.
- 1080×1920 at 100 %, 60 fps, frames 1–2550.
- Output to PNG.
- Cycles: 12 samples, adaptive threshold 0.08, OIDN, AgX Punchy, persistent data on.
- Full-resolution test frames on 4 CPU cores:

| Frame | Time |
|---|---|
| f1 | 25 s |
| f900 | 83 s |
| f1300 | 99 s |
| f2420 | 65 s |

All four are within the 120 s budget, and none is black or pink.
