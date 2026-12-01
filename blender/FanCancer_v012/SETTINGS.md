# FanCancer_v012: farm render sheet

| Item | Value |
|---|---|
| File | `FanCancer_v012_60fps.blend`, compressed. Everything is packed, including the VO. No linked libraries, no drivers, no Python. Hero textures (her and his skin, hair, the tee and jacket, the cheque, the logo boards) are 2048 px, the rest 512–1024 px. Stored as a regular git file (no LFS). |
| Blender | 5.2.2 |
| Engine | Cycles. The device is saved as CPU; GPU also works, and no special features are used. |
| Resolution | 1080 × 1920 at 100 % |
| Frame rate | 60 fps (fps_base 1.0) |
| Frame range | **1–2120**, step 1 (35.3 s). Built to the client's VO (the v011 recording) from the start, so no retime. |
| Camera | One camera, `CAM_Film`, keyed on every frame, in **one continuous move with no cuts and no camera markers**. DOF off. Clip start 2 mm (for the real-scale skin cross-section). |
| Samples | 24 max, adaptive sampling on (min 8), noise threshold 0.05 (measured 71–90 s per full-res frame on a 4-core CPU) |
| Denoising | On (OpenImageDenoise, albedo + normal) |
| Light paths | Max 6, diffuse 2, glossy 2, transmission 4, transparent 12. Caustics off. Persistent data on. Simplify: subdivision 2, texture limit 2048. |
| Motion blur | Off (animated look) |
| Colour | Display sRGB. View **AgX**, look **Punchy**, exposure −0.3. |
| Output | PNG, RGB, 8-bit, to `//render/FanCancer_v012_####.png` |
| Audio | `FanCancer_v012_VO.mp3` (34.8 s) is packed as the sound strip `VO` at frame 1. The same mp3 sits next to the .blend for encoding. |
| Caches and sims | None: no simulations, particles, Alembic or baked data. All motion is keyframes, plus two geometry-nodes modifiers (`GN_Cells` on `X_Cells`, `GN_Confetti` on `Confetti`). They read the keyed empties `CellCtl` and `ConfettiCtl` and never read the scene clock. Do not delete either empty. |
| Add-ons | None needed. MPFB2 was used only to build the characters. |
| Animated visibility | Constant `hide_render` + `hide_viewport` keys switch the four sets. RINK renders in 1–290, 497–1140 and 1841–2120, MACRO in 291–496, CLINIC in 1141–1725 and HOME in 1726–1840. Every switch happens on a frame filled by the mole or by a phone screen. Do not use any "render visible only" override. |

## The one move
| Frames | Time | VO | What the camera sees |
|---|---|---|---|
| 1–165 | 0.0–2.7 s | "At a hockey game, she spotted a strange mole" | From the ice: the DA KRAS FILMS boards, two skaters gliding past, him in the team box, her behind the glass. She leans in and stares. |
| 165–290 | 2.7–4.8 s | "on the back of a man's neck" | The camera orbits round him to the back of his neck and pushes into the mole until it fills the frame. |
| 291–496 | 4.8–8.3 s | "It was an odd color … cancer" | The same mole on a real-scale skin cross-section. The camera drops to the cut face, where dark cancer cells spread down into the dermis. Then it rises back into the mole. |
| 497–700 | 8.3–11.7 s | "She didn't want to upset a stranger …" | Out of his neck and round to her face through the glass. She hesitates and glances round, then nods. |
| 700–860 | 11.7–14.3 s | "So she typed a note in big letters on her phone" | The camera cranes over the glass. She types; the note fills with big blurred letters. |
| 860–1015 | 14.3–16.9 s | "and pressed it against the glass. He read it" | Back over the glass: she presses the phone flat to the glass. He turns round and reads it, puzzled. |
| 1015–1140 | 16.9–19.0 s | "and walked away without a word" | He turns and walks off along the box. The camera follows the back of his neck into the mole. |
| 1141–1420 | 19.0–23.7 s | "But he went to a doctor … it was cancer" | The same mole in the clinic. A doctor checks it with a dermatoscope. The camera rounds to his worried face. |
| 1420–1520 | 23.7–25.3 s | "They removed it in time" | Back round: a bandage on his neck, the doctor smiling. He exhales in relief. |
| 1520–1725 | 25.3–28.7 s | "Then he asked the internet … The story spread" | He posts on his phone; share icons rise from the screen. The camera pushes into his screen. |
| 1726–1840 | 28.8–30.7 s | "she was found" | The same post on her phone at home. She reacts, hand to her chest, and beams. The video call opens on the rink, and the camera pushes in. |
| 1841–2120 | 30.7–35.3 s | "both teams surprised her with a $10,000 scholarship …" | The rink: players of both teams, him, the cheering stands and confetti. The camera pans to her holding the big cheque, then cranes up and settles. |

## Logo
DA KRAS FILMS is printed on the dasher-board ad panels in front of the team box (white on deep blue). It reads in full in **f1–150** (2.5 s, the opening) and again at **f2040–2120** (the final crane).

## Suggested test frames before the full job
- **60**: the rink from the ice, the logo boards
- **420**: the skin cross-section with the cells
- **1000**: he reads the phone on the glass
- **1345**: the clinic, his face
- **1950**: her with the cheque

## Measured render time
Full-resolution test frames on a 4-core CPU (no GPU), from the delivered file: **f60 71 s, f1000 73 s, f1950 90 s**, all 120 s or less. Expect it to be much faster on the farm's GPUs.
