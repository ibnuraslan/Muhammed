# WaterTubes_v007: farm render sheet

| Item | Value |
|---|---|
| File | `WaterTubes_v007_60fps.blend`, 87 MB, compressed. Everything is packed, including the VO. No linked libraries, no drivers, no Python. Stored as a regular git file (no LFS). |
| Blender | 5.2.2 (opens with `--factory-startup`; MPFB was only used to build the people) |
| Engine | Cycles, saved as CPU; GPU works too (no special features) |
| Resolution | 1080 × 1920 at 100 % |
| Frame rate | 60 fps (fps_base 1.0) |
| Frame range | **1–1769**, step 1 (29.5 s). Built to the client's VO from the start (the v006 recording), no retime. |
| Camera | One camera, `CAM_Film`, keyed on every frame, one continuous move, no camera markers, no cuts. DOF off. |
| Samples | 24 max, adaptive sampling on (min 8, noise threshold 0.05) |
| Denoising | OpenImageDenoise (albedo + normal) |
| Light paths | Max 6, diffuse 2, glossy 2, transmission 4, transparent 12, caustics off, indirect clamp 6. Persistent data on. Simplify: subdivision 2, texture limit 2048. |
| Motion blur | Off (animated-CG look) |
| Colour | AgX, look "AgX - Punchy", exposure +0.2 |
| Output | PNG RGB 8-bit to `//render/WaterTubes_v007_####.png` |
| Audio | `WaterTubes_v007_VO.mp3` is packed as the sound strip `VO` at frame 1. The same mp3 sits next to the .blend for encoding. |
| Caches and sims | None. The tube fill, the flood surface and the spray are geometry nodes driven by keyed empties (`TubeCtl`, `FloodCtl`, `FloodCtl2`, `HouseCtl`, `ClockCtl`); nothing reads the scene clock. Every frame renders independently. Do not delete these empties. |
| Animated visibility | Constant `hide_render` + `hide_viewport` keys switch the two sets: MAIN renders frames 1–830 and 1087–1769, CUT (the cross-section) renders 831–1086. Both switches happen on open-sky frames inside a fast tilt. Do not use any "render visible only" override. |

## The one move
| Frames | Time | VO | What the camera sees |
|---|---|---|---|
| 1–176 | 0.0–2.9 s | "He filled a long tube with water in his front yard" | Front yard: he watches the blue tube swell from the valve (the hose runs from the house tap). The DA KRAS FILMS print is on the tube. |
| 177–413 | 2.9–6.9 s | "then added more tubes until his whole house was surrounded" | The camera cranes up; the coupled tube ring fills all the way round the house. |
| 414–528 | 6.9–8.8 s | "Then the flood hit." | Down the street: the brown surge rushes in with a foam front, past the parked car and bins. |
| 529–719 | 8.8–12.0 s | "Water rushed through the neighborhood, smashing into homes." | The surge sweeps across the neighbour's lawn and piles up against her house. |
| 720–830 | 12.0–13.8 s | "But the tubes around his house were holding thousands of gallons" | Back at his ring: he points at the full tube. Fast tilt up across the sky. |
| 831–1086 | 13.8–18.1 s | "...making them far too heavy for the flood to move." | The clean cross-section of the tube with its water line; white arrows press down (the weight), brown flood water and orange arrows push from the street side; the tube does not move. Fast tilt back. |
| 1087–1273 | 18.1–21.2 s | "The water hit the barrier and flowed right around it." | The surge hits the ring with spray (f1118) and flows round it; he flinches, hands up; the inside stays dry. |
| 1274–1338 | 21.2–22.3 s | "When it was over," | The water drains away, leaving mud and puddles outside the ring only. |
| 1339–1438 | 22.3–24.0 s | "the homes nearby were wrecked," | The neighbour on her muddy lawn with the wet sofa and debris, hands raised in dismay. |
| 1439–1559 | 24.0–26.0 s | "but his house was completely dry." | He stands on his dry green lawn behind the tube, presents it with both palms, smiles. |
| 1560–1769 | 26.0–29.5 s | "He used water to stop water." | A double fist pump; the camera cranes up to the dry ring in the muddy street and keeps moving to the last frame. |

## Logo
DA KRAS FILMS is printed in white on the blue tube by the valve. It reads in full in about f146–246 (about 1.7 s; partly from f75), and again, smaller, on the tube in the wide shots.

## Suggested test frames before the full job
- **20**: he and the tube at the start
- **700**: the surge across the neighbour's lawn
- **960**: the cross-section
- **1130**: the water hitting the ring
- **1700**: the closing crane

## Measured render time (full resolution, 4-core CPU, no GPU, opened with `--factory-startup`)
f20 88.7 s, f700 66.7 s, f960 66.3 s, f1130 69.9 s, f1700 71.7 s. All are under the 120 s limit; expect much faster on the farm's GPUs.
