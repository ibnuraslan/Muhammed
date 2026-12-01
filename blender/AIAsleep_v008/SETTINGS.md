# AIAsleep_v008: farm render sheet

| Item | Value |
|---|---|
| File | `AIAsleep_v008_60fps.blend`, 17 MB, compressed. Everything is packed, including the VO. No linked libraries, no drivers, no Python. Stored as a regular git file (no LFS). |
| Blender | 5.2.2 |
| Engine | Cycles. The device is saved as CPU; GPU also works, and no special features are used. |
| Resolution | 1080 × 1920 at 100 % |
| Frame rate | 60 fps (fps_base 1.0) |
| Frame range | **1–2040**, step 1 (34.0 s). Built to the client's VO (the v007 recording) from the start, so no retime. |
| Camera | One camera, `CAM_Film`, keyed on every frame, in **one continuous move with no cuts and no camera markers**. DOF off. Clip start 3 mm (for the real-scale macro eye). |
| Samples | 16 max, adaptive sampling on (min 6, noise threshold 0.06) |
| Denoising | On (OpenImageDenoise) |
| Light paths | Max 6, diffuse 2, glossy 2, transmission 4, transparent 12, volume 0. Caustics off. Indirect clamp 10. Persistent data on. Simplify: subdivision 2, texture limit 2048. |
| Motion blur | Off |
| Colour | Display sRGB. View **AgX**, look **AgX - Punchy**, exposure 0. |
| Output | PNG, RGB, 8-bit, to `//render/AIAsleep_v008_####.png` |
| Audio | `AIAsleep_v008_VO.mp3` (33.6 s) is packed as the sound strip `VO` at frame 1. The same mp3 sits next to the .blend for encoding. |
| Caches and sims | None: no simulations, particles, Alembic or baked data. All motion is keyframes (bones, objects, shape keys, light and material values). One Boolean modifier per macro tissue layer uses the keyed box `MC_Cutter` (hidden in render). Do not delete it. |
| Add-ons | None needed. MPFB2 was used only to build the character. |
| Animated visibility | Constant `hide_render` + `hide_viewport` keys switch the two sets: the CABIN collection renders in frames 1–1299 and 1878–2040, the MACRO collection in 1300–1877. Both switches happen inside a full-frame scan flash (f1290–1310 cyan, f1872–1888 red). Do not use any "render visible only" override. |

## The one move
| Frames | Time | What the camera sees |
|---|---|---|
| 1–175 | 0.0–2.9 s | Night drive. Passenger-side medium on the driver, pushing in to a 3/4 close-up. The driver-monitor projects a cyan grid that sweeps his face. |
| 176–262 | 2.9–4.4 s | Whip-pan to the centre screen: the red closed-eye icon, the cabin floods red and pulses. Back to his face, startled. |
| 263–522 | 4.4–8.7 s | Close on his face in the red light: puzzled, brows down, glances at the screen. The alarm stops (f421). |
| 523–719 | 8.7–12.0 s | He sits up straighter and shakes his head; the camera pulls back to a medium; the logo on his tee reads. |
| 720–947 | 12.0–15.8 s | Red again. He forces his eyes wide open (f822–835); whip-pan to the screen, now a green open-eye icon (f850–900), and back. |
| 948–1135 | 15.8–18.9 s | His eyes relax, and the red alarm returns (f1030). Frustrated exhale. |
| 1136–1289 | 18.9–21.5 s | The time-lapse: the road scrolls at 5x and the alarm flashes again and again. Medium on him, then a whip-pan to the screen and a push into it. |
| 1290–1310 | 21.5–21.8 s | Cyan scan flash; inside it the set changes to the macro eye. |
| 1310–1489 | 21.8–24.8 s | The macro eye with the AI's iris ring (green). The lids close: the ring turns red. They open: green again. |
| 1490–1776 | 24.8–29.6 s | The camera moves to the inner corner. The cutter slides in and the section shows skin, muscle and fat folding over the inner corner (the epicanthic fold), then slides out. |
| 1777–1871 | 29.6–31.2 s | Front view: the fold relaxes over the inner upper iris, and the ring turns red once (f1812). |
| 1872–1888 | 31.2–31.5 s | Red flash; inside it the set changes back to the cabin. |
| 1888–2040 | 31.5–34.0 s | Close on his face in the pulsing red light; he sighs, then a small resigned smile while the camera eases back. Ends on his face. |

## Logo
DA KRAS FILMS is printed on his tee (white on burnt orange). It reads in full in **f1–170** (2.8 s) and **f521–716** (3.3 s), and in part in most cabin close-ups.

## Measured render time
Full-resolution test frames (1080×1920, the saved settings) on a 4-core CPU with no GPU, opened with `--factory-startup`: f100 93.9 s, f640 95.6 s, f1640 48.2 s, f1950 99.2 s. All are under the 120 s cap.

## Suggested test frames before the full job
100 (opening medium, logo), 200 (red screen), 640 (sit-up, logo), 860 (green screen), 1420 (macro eye closed, red ring), 1650 (eyelid section), 1850 (fold over the iris, red ring), 1950 (his face in the red light).
