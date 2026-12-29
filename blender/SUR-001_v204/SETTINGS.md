# SUR-001_v204: render settings sheet

All values below were read back from `SUR-001_v204_60fps.blend` in factory-startup Blender 5.2.2 (no add-ons).

| Item | Value |
|---|---|
| File | `SUR-001_v204_60fps.blend` (94.0 MB, compressed). All 100 images (incl. the re-rendered portal_out still) and the VO are packed; 0 missing files. 0 linked libraries. |
| Blender | 5.2.2 LTS |
| Engine | Cycles. The device is saved as CPU; GPU works too. |
| Resolution | 1080 × 1920 at 100 % |
| Frame rate | 60 fps (fps_base 1.0) |
| Frame range | **1–3745**, step 1 (62.4 s) |
| Camera | One camera, `FilmCam`, no markers or camera switches. Its baked keys include hard cuts; v204 restaged f1351–1968 as OR wide / insert / OTS / insert / OR wide / insert / OR wide (cuts at 1351, 1506, 1561, 1706, 1766, 1880, 1939). DOF on; sensor 36 mm, fit Auto. |
| Samples | 96. Adaptive sampling on, noise threshold 0.03. |
| Denoising | On (OpenImageDenoise) |
| Light paths | Max 6. Diffuse 3, glossy 3, transmission 6, transparent 12, volume 0. Caustics off. Filter glossy 1.0. Indirect clamp 10. |
| Motion blur | On, shutter 0.5 |
| Persistent data | **Off**. With it on, the preview renders here showed stale-state glitches. Keep it off. |
| Colour management | Display sRGB. View AgX, look "AgX - Punchy". Exposure 0, gamma 1, no curves. |
| Output | PNG, RGB, 8-bit, `//render/SUR001_####.png` |
| Audio | The VO (`SUR-001_VO.mp3`) is packed and placed as a sequencer sound strip at frame 1, for reference. It has no effect on the image output. |
| Drivers | 11 internal drivers (shoulder raise, jaw viseme, monitor switches). No add-ons, no simulations, no caches. |
| Compositor | **On**, device **CPU** (headless GPU compositing exits silently). Node group `SUR_Grade`, 35 nodes, none muted: Object Index pass → GLOW outline highlights (ID masks 1 knife, 2 eye pad, 3 bone flap, 4 artery; keyed GLOW_AMT_1–4; dilate/core/halo blur sized from resolution_x; neon #FFE23A rim, subject keeps its colours) → HueSat (sat 1.25, value 1.07) → Bright/Contrast +6. View layer: Object Index pass on. |

## Lights
OR: Key, Fill, Back, Front, FaceKey (area lights). Section stage: Key, Fill, Rim, plus SurgSpot1/2. Ward: Ceiling, Window, Fill, FaceKey, SunBeam (keyed). All lights are hidden from the camera.

## Full-resolution check
See `README.md` → "Render check".
