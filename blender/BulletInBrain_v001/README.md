# BulletInBrain_v001 — C11 "The Bullet Stayed In His Brain For 30 Years" (batch 3)

**Status: READY. Signed off by the director (round 3, commit 69a4aa2). Packed .blend md5 starts 4bfa4895. The timing notes were applied by `scripts/04_recut.py`. VO + SFX preview done, render check PASS.**

1080×1920, 60 fps, Cycles, one camera. Timed to the client VO: frames **1–1940** (32.3 s). Word timestamps are from faster-whisper (`scripts/vo_words.json`). The blocking was retimed beat by beat with `pipeline/retime_to_vo.py` and `scripts/anchors.json`; `beats.json` lists the beat frames. All frame numbers below are final (retimed) frames.

## The film
1. **f1–452, x-ray (stylised anatomy, solid, no see-through):**
   - Frame 1 is already moving: a spinning Minié bullet in bullet-time beside the skull's right cheekbone.
   - It snaps into the bone: bone chips burst, glowing cracks spread and the skull whips back.
   - **Cut-in, f97–170:** at the hit, his face in the night forest snaps back, with an orange impact flash on the right cheek and a camera shake.
   - The right eyeball is punched out of its orbit and tumbles away. It is clean, with no blood.
   - The camera cranes over the open cranium (a clean horizontal anatomy cutaway) as the bullet ploughs a red channel across the brain and lodges.
   - **Cut-in, f331–390:** on "deep inside his brain", his face reels and sways.
   - An explosion flash leads into the forest.
   - Each cut-in sits behind a 7-frame light flash. The longest x-ray stretch is now 2.7 s (f171–330).
2. **f453–832, night forest:**
   - His face, close: the lost right eye is shut and bruised, and the swollen left eye sags shut.
   - His left fingertip lifts the lid and the eye opens.
   - He staggers on, one hand holding the eye open. Explosions, flares, tracers and dirt fly behind him.
   - The camera orbits behind him, rises, and flies **through the open door** of the glowing field-hospital tent.
3. **f832–1281, field hospital (1860s, no x-ray):**
   - The empty door pass lasts about 0.35 s (f815–837). Then the DA KRAS FILMS crate is held in the foreground from f838 to f935 (1.6 s), with the seated soldier and doctor 1 in shot.
   - He sits on a crate. Doctor 1 holds a brass candle beside his face to look at the wound, while doctor 2 stands at the open surgical kit.
   - They exchange looks and shake their heads.
   - A shell lands outside: the lanterns swing and dust falls.
   - The camera cranes over his shoulder to the doctors, then back to his face: a relieved exhale.
   - A lantern flare leads into the next scene.
4. **f1283–1639, x-ray time-lapse (his later years):** the light cycles day and night, metal flakes drift from the bullet up to the forehead, and the bullet shrinks.
   - **Cut-in, f1431–1495:** on "thirty years", his ageing face at home, in the armchair, with the scar forming. The x-ray stretches on either side are 2.5 s and 2.4 s.
5. **f1640–1940, his home about 30 years later (1890s):**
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
- **Eye hold, f604–831:** left index fingertip on the upper lid. The audit gives 0.1 mm contact error.
- **Candle, f839–1279:** wrap grip on the chamberstick stem, Child Of the wrist. The error is 0.0 mm.
- **Scar touch, f1801–1861:** right index fingertip on the scar. The error is 0.3 mm.

## SFX
`review/sfx_mix.wav` is the SFX bed only, full length and aligned to frame 1, made by `scripts/sfx_synth.py`. Every sound is synthesised from noise and tones, so there are no third-party samples and nothing to license (CC0).

| Frames | Sounds |
|---|---|
| f1–106 | bullet whine, then the bone crack and thud |
| f107–154 | chips tinkling |
| f195–212 | eye pop and whoosh |
| f329–388 | channel sizzle |
| f444–456 | flash whoosh |
| f453–832 | forest: wind, crickets, distant booms, the near blast with falling dirt, footsteps, breaths |
| f816 | tent-flap whoosh |
| f832–1281 | tent: room tone, the shell boom, chain rattle, dust |
| f1237–1269 | exhale |
| f1392–1635 | x-ray: a clock that speeds up, metal flakes |
| f1633 onwards | home: clock, birds, chair creak |

Peaks are at −18 dBFS, about 12 dB under a voice mixed at −6 dBFS. There is no music.

## Scripts
| Script | What it does |
|---|---|
| `00_textures.py` | period garment textures |
| `00_xray_film.py` | x-ray film still (no longer used in the tent) |
| `01_build.py` | sets, characters, props, look |
| `02_animate.py` + `02c_camera.py` | acting and the one camera |
| `04_recut.py` | director timing notes, in final frames: face cut-ins, flashes, the logo shot (runs on the retimed file) |
| `03_package.py` | packs the .blend |
| `sfx_synth.py` | builds the SFX bed |
| `render_frames.py` | renders single frames for review |
| `render_check.py` | render check on the packed file |

Asset credits are in `CREDITS.md`.

## Self-QC (round 1, fresh-subagent harsh review + my own watch of every page)
`review/preview.mp4` is the preview of the retimed package (every 5th frame, 270×480) with the client VO and the SFX bed mixed in. I watched all 8 contact pages in `review/pages/` (round 3).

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
- **f1812–1823 (about 0.3 s).** During the reach to the scar, the old man's index finger flips to point up above his head before it settles on the scar. Three re-stages did not remove it; it is framed tight so only a sliver shows at the top-left.
- **Retime compression.** The walk and the tent action play about 1.3× faster than blocked, to fit the VO. They read as hurried but not broken.
- **Ghost head.** In the x-ray it reads as a thin blue hoop rather than a full head outline.
- **f822–836.** The fly-through passes close to the door post.
- **f1025–1133.** During the doctors' head-shakes, the soldier is seen from behind his kepi.
- **Brain section.** It is stylised: a clean cut with a swirled grey/white-matter pattern.

## Render check (packed file, `--factory-startup`)
**Render check: PASS** (round-3 package, after `04_recut.py`):
- No libraries, all images packed, no drivers or texts.
- VO packed: strip `VO` (`BulletInBrain_v001_VO.mp3`) starts at frame 1.
- One camera, `CAM_Film`, with no markers.
- 1080×1920 at 100 %, 60 fps, frames 1–1940.
- Output to PNG.
- Cycles: 12 samples, adaptive threshold 0.08, OIDN, AgX Punchy, persistent data on.
- Full-resolution test frames on 4 CPU cores (stills in `review/rendercheck_round3.jpg`):

| Frame | Time |
|---|---|
| f1 | 17 s |
| f100 (forest face cut-in) | 61 s |
| f880 (logo crate with people) | 79 s |
| f1460 (home face cut-in) | 64 s |

All four are within the 120 s budget.
