# SUR-001_v202: render settings sheet

All values below were read back from `SUR-001_v202_60fps.blend` in factory-startup Blender 5.2.2 (no add-ons).

| Item | Value |
|---|---|
| File | `SUR-001_v202_60fps.blend` (94.7 MB, compressed). All 102 images and the VO are packed. 0 linked libraries. |
| Blender | 5.2.2 LTS |
| Engine | Cycles. The device is saved as CPU; GPU works too. |
| Resolution | 1080 × 1920 at 100 % |
| Frame rate | 60 fps (fps_base 1.0) |
| Frame range | **1–3745**, step 1 (62.4 s) |
| Camera | One camera, `FilmCam`, no markers or camera switches. Its baked keys include hard reframes: two portal switches and the v202 cutaways at f1531, 1651, 1771 and 1841. DOF on; sensor 36 mm, fit Auto. |
| Samples | 96. Adaptive sampling on, noise threshold 0.03. |
| Denoising | On (OpenImageDenoise) |
| Light paths | Max 6. Diffuse 3, glossy 3, transmission 6, transparent 12, volume 0. Caustics off. Filter glossy 1.0. Indirect clamp 10. |
| Motion blur | On, shutter 0.5 |
| Persistent data | **Off**. With it on, the preview renders here showed stale-state glitches. Keep it off. |
| Colour management | Display sRGB. View AgX, look "AgX - Punchy". Exposure 0, gamma 1, no curves. |
| Output | PNG, RGB, 8-bit, `//render/SUR001_####.png` |
| Audio | The VO (`SUR-001_VO.mp3`) is packed and placed as a sequencer sound strip at frame 1, for reference. It has no effect on the image output. |
| Drivers | 6 internal drivers (gown colour, monitor screen switches). No add-ons, no simulations, no caches. |

## Lights
OR: Key, Fill, Back, Front, FaceKey (area lights). Section stage: Key, Fill, Rim, plus SurgSpot1/2. Ward: Ceiling, Window, Fill, FaceKey, SunBeam (keyed). All lights are hidden from the camera.

## Full-resolution check
See `README.md` → "Render check".
