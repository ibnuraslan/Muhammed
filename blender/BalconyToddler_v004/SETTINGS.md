# BalconyToddler_v004: farm render sheet

Values read back from `BalconyToddler_v004_60fps.blend` in factory-startup Blender 5.2.2 (no add-ons).

| Item | Value |
|---|---|
| File | `BalconyToddler_v004_60fps.blend`: 47 MB, compressed. All images and the VO are packed; no linked libraries, no drivers. |
| Blender | 5.2.2 LTS |
| Engine | Cycles, device saved as CPU (GPU is fine). |
| Resolution | 1080 × 1920 at 100 % |
| Frame rate | 60 fps (fps_base 1.0) |
| Frame range | **1–1751**, step 1 (29.2 s at 60 fps; the client's voiceover `BalconyToddler_v004_VO.mp3`, identical to v003's, md5 dc15a284…) |
| Camera | **One camera, `CAM_Film`, in one continuous move.** No camera cuts and no camera markers. Keyed every frame (location, rotation, lens, focus distance, f-stop); horizon always level. f-stop 8 or more (11 on the two face close-ups). |
| Samples | 36, adaptive, noise threshold 0.05 (48 measured up to 145 s a frame on 4 cores; 36 looks the same and stays under 120 s) |
| Denoising | On (OpenImageDenoise, albedo + normal passes) |
| Light paths | Max 6, diffuse 3, glossy 3, transmission 6, transparent 12; caustics off |
| Performance | Persistent data on; Simplify: texture limit 2048, subdivision max 2 |
| Motion blur | Off (animated look) |
| Colour | AgX, look "AgX - Punchy", exposure −0.1 |
| Output | PNG to `//render/BalconyToddler_v004_####.png` |
| Audio | The VO is packed on the sequencer as a timing reference; "Sequencer" is off for the render (3D scene only). Join the frames at 60 fps and lay the VO from frame 1. |
| Caches / sims | None: all motion is keyframes. |

## Beats (film frames, unchanged from v003)
| Beat | First frame | VO words |
|---|---|---|
| 01 | 1 | A toddler slipped |
| 02 | 57 | between the bars |
| 03 | 127 | of a second-floor balcony. |
| 05 | 224 | His body fell through, |
| 07 | 314 | but his head |
| 08 | 369 | became trapped, |
| 09 | 421 | leaving him hanging above the ground. |
| 10 | 554 | People on the street saw |
| 11 | 633 | what happened and quickly |
| 12 | 692 | stacked chairs |
| 13 | 743 | beneath him. |
| 16 | 807 | One man climbed up |
| 17 | 871 | and grabbed |
| 18 | 915 | the boy's legs, holding his weight |
| 19 | 1016 | so the bars wouldn't crush his neck. |
| 20 | 1147 | He stayed like that for several minutes |
| 21 | 1256 | until the child's |
| 22 | 1307 | grandmother got |
| 23 | 1353 | inside the apartment |
| 24 | 1405 | and pulled him back through the railing. |
| 25 | 1497 | Somehow, |
| 26 | 1581 | the toddler escaped completely unharmed. |

## Logo (DA KRAS FILMS)
- White logo on the green shop sign over the ground-floor shop: reads in full, sharp and unobstructed in the street wide, **f133–225 (1.55 s)**.
- Dark logo on the café sign across the street (from v003): reads in full f651–677 (0.45 s).

## Suggested test frames
- **175**: the street wide with the shop-sign logo.
- **960**: the man on the chair tower holding the boy's legs.
- **1700**: grandma and the boy, end shot.
