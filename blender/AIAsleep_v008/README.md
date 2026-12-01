# AIAsleep_v008: the from-scratch rebuild (batch 1, film 29)

**Status: ON HOLD.** It went through the three fix rounds the client approved. The render check passes. My own watch passes the cabin. A fresh reviewer still marks the macro eye cutaway (f1531–1756) FAIL; the items are in `review/CHECK4.md`. Watch `review/preview.mp4` before this goes to the client.

One man, one car cabin at night, one macro eye specimen, and one continuous camera. It is built to the client's VO (the v007 recording) from the start, frames **1–2040** at 60 fps. The render sheet is `SETTINGS.md`. Attribution is in `CREDITS.md`: everything is CC0, and there is no CC-BY asset. The scripts are in `scripts/`: 00 textures, 01 build, 02 animate, 03 package.

## The film
- **The night drive:** a generic East Asian man in a burnt-orange long-sleeve tee with the DA KRAS FILMS print, hands wrapped on the wheel. The city towers pass outside. The driver monitor sweeps a crisp cyan grid over his face.
- **The alarm:** a whip-pan to the dash screen (an icon only, no text): a red closed eye, and the cabin pulses red. He is puzzled, glances at it, sits up straighter and shakes his head. Red again. He forces his eyes wide, and the screen turns green. He relaxes, and the red comes back. A time-lapse follows: the road speeds up and the alarm returns again and again.
- **Inside the AI's view:** the camera pushes into the screen, through a cyan scan flash, onto a real-scale eye specimen. The AI's iris ring is green while the iris shows and turns red when the lids close. At the inner corner the lid section wipes in: skin, muscle and the fat pad of the epicanthic fold over the eye. Back in front, the relaxed fold covers the inner-upper iris, and the ring turns red once.
- **Back in the car:** a red flash, then his face in the pulsing red light. He sighs, gives a small resigned smile, and the film ends on his face.

## The client's lessons applied
- One character model all film.
- Real MakeHuman tee and jeans with thickness.
- The seat cushion and backrest are built to fit his seated body.
- The wheel grip is clearance-checked.
- No camera through geometry.
- No mirror or visor in front of the lens; the windscreen is non-reflective.
- The scan is a thin grid of light on the face only; the skin keeps its colour.
- The icon sits flush on a real dash screen.
- One time of day.

## Render check: PASS
Checked on the exact file `AIAsleep_v008_60fps.blend` (17 MB), opened with `blender --factory-startup -b`:
- No linked libraries, no unpacked images, and the VO sound is packed.
- No drivers, no Python text blocks, no timeline markers. No errors; the only warning is one Blender deprecation notice from the check script itself.
- Camera `CAM_Film`, 1080×1920 at 100 %, 60 fps, frames 1–2040, PNG to `//render/AIAsleep_v008_####.png`, and the VO strip at frame 1. Cycles, CPU device, AgX / AgX - Punchy.
- Full-resolution test frames, 16 adaptive samples, 4-core CPU with no GPU: f100 in 93.9 s, f640 in 95.6 s, f1640 in 48.2 s and f1950 in 99.2 s. All are under 120 s, and none is black, empty or pink.

## Review trail
`review/CHECK1.md` to `review/CHECK4.md`: four previews, each watched start to finish. Checks 2 to 4 also had a fresh harsh reviewer. Audit JSONs are in `review/`.
