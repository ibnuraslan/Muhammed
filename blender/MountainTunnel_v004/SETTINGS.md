# MountainTunnel_v004: farm render sheet

These values were read back from `MountainTunnel_v004_60fps.blend`, opened in factory-startup Blender 5.2.2 with no add-ons.

| Item | Value |
|---|---|
| File | `MountainTunnel_v004_60fps.blend`: 78 MB, compressed. Every image and the VO are packed (no unpacked images, libraries or missing fonts). |
| Blender | 5.2.2 LTS |
| Engine | Cycles. The device is saved as CPU, but GPU is fine. |
| Resolution | 1080 × 1920 at 100 % |
| Frame rate | 60 fps (fps_base 1.0) |
| Frame range | **1–1991**, step 1 (33.2 s: the VO speech plus a 0.5 s tail) |
| Camera | One camera, `CAM_MAIN`, in one continuous move. There are no camera cuts or camera markers. The white flash card `FlashCard` sits in front of the lens. Its opacity is keyed; do not override it. |
| Samples | 20, adaptive threshold 0.06. Denoising OpenImageDenoise with albedo and normal passes. |
| Light paths | Max 4, diffuse 2, glossy 2, transmission 4, transparent 12. Caustics off. Persistent data on. |
| Simplify | Texture limit 2048 |
| Motion blur | Off (animated look) |
| Colour | AgX, look **AgX - Punchy**, exposure +0.3 |
| Output | PNG frames to `//render/MountainTunnel_v004_####.png` |
| Audio | Your voiceover `MountainTunnel_v004_VO.mp3` is packed as the sound strip `VO` from frame 1. Add the mp3 at frame 1 when you encode the video at 60 fps. |
| Animated values | Sun rotation (10a time-lapse), the Cutter passage depth, the arrow/X/route visibility, the flash card. All are keyed; do not override them. |
| Constraints | Hand IK and Limit Rotation constraints on the finger bones. They are evaluated live, so keep them on. |

## Measured cost
On the exact package, at full resolution with 4 CPU threads on this cloud container: **51–99 s per frame**. The worst is the gorge, f1600, at 98.7 s; the median is about 65 s. The heavy frames are the enclosed rock passage and gorge (1–148, 1562–1746). The farm's GPU nodes will be much faster.

Suggested test frames before approving the whole job: **1** (passage close-up), **420** (villagers + logo), **875** (wife at the cliff), **1600** (gorge dive), **1900** (hospital + logo).

Logo: DA KRAS FILMS on the village crate (frames 386–456) and the hospital crate (frames 1896–1991).
