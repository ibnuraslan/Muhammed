# EscapeArtist_v011: the from-scratch rebuild (batch 1, film 34)

**Status: ON HOLD.** Pushed after my fix rounds, as the brief asks. My own watch of the final preview passes most beats, but a fresh reviewer graded the final preview **FAIL**. Its points and my assessment are listed below. Watch `review/preview.mp4` (every 5th frame, with the VO) before this goes to the client. The director decides whether to spend one of the client's approved fix rounds on the open items.

One prisoner, one guard, the prisoner as a boy, one continuous camera, built to the client's VO (the v010 recording, frames **1–2815** at 60 fps, 46.9 s). The render sheet is `SETTINGS.md`. Attribution, with ready-to-paste CC-BY lines, is in `CREDITS.md`. The beat frames are in `beats.json`. The scripts are in `scripts/`:
- `00_textures`: the orange tee
- `01_build`: the sets, characters and props
- `02_animate` + `02c_camera`: the acting and the one camera
- `03_package`
- `render_check`

## The film (in VO order)
1. **0–4 s, cell A at night.** He sits at the desk beside the barred cell door. The guard stands just outside, with his keys on his hip. He glances through the door bars. A key macro shows the outline glowing as it traces every notch.
2. **4–7.4 s.** He files a metal blank held in his left hand into the same key, with up-and-down strokes on the notches. The key shape emerges (a shape key).
3. **7.4–9 s.** He stands, steps to the door and turns the new key in the lock. He pushes the door open, and the camera rises out through the doorway into the corridor lamp.
4. **9–15 s, the memory.** Out of the bench lamp, the boy stands at his workbench watching the brass gear train he built turn. His father's red toolbox sits beside it, and his hand rests on its lid. **DA KRAS FILMS** is printed on the toolbox front and reads in full at about frames 805–925.
5. **15–19 s.** Police lights flash red and blue through the window onto his worried face. The camera pushes into the window lights.
6. **19–20.7 s, "four years".** Back in cell A at the bars. The camera rises to the back window and the searchlight glare.
7. **20.7–24.4 s, the yard at night.** The camera comes out of the searchlight, past the blanket thrown over the razor wire and over the fence, to him outside. He rises from a crouch and runs.
8. **24.4–31 s, solitary.** The searchlight finds him. The camera comes out of the light of the door slot. He stands at the barred window, grips one bar, takes his makeshift saw from the sill and saws the other bar; filings drop.
9. **31–36 s, the corridor.** He holds a toothpaste tube bent into an L, points it at the guards (the camera) and runs out through the bright doorway.
10. **36–42.8 s, the decades.** The tally-mark wall, then him on the bunk. The window light cycles day and night, and his hair greys (the same hair texture, desaturated).
11. **42.8–45 s.** The camera flies out through the window, over the yard and the fence, to candles and blank placards tied to the fence outside.
12. **45–46.9 s.** Back to the old man at the barred window, both hands on the bars.

## Built to the client's lessons
- One model per character. The clothes are real CC0 MakeHuman garments with thickness: the prisoner's tee recoloured orange with the print removed, jeans, the guard's navy shirt, and the boy's striped shirt. There are no onesies and no crotch frames.
- Held props ride the hand bones (Child Of). The grips were chosen by a reachability test so the wrists stay in their limits. The bars are gripped with `grip_object`.
- One camera with no cuts. Scene changes happen inside real lights (a lamp, a police light, a searchlight, the door slot, the doorway, the window), with short flashes.
- AgX Punchy, with saturated sets: teal cell, purple corridor, rust solitary, mustard workshop, night-blue yard.

## Open items (from the fresh reviewer's FAIL and my full-resolution test frames)
- **No face for long stretches**, the most important:
  - the sawing is filmed over his shoulder (about 27.3–31 s);
  - the fly-out to the protest (about 42.8–45.5 s);
  - the key macro (about 0.7–3 s);
  - the tally wall (about 36.4–38.2 s).
- **Near-static holds**: the police-light stare (about 15.7–17.9 s) and the seated decades (about 38.2–40.9 s). Only the light and slow camera pushes move.
- **Props at preview size**:
  - the saw and the bent toothpaste tube read weakly at 270 px;
  - in full-resolution frame 300 the file sits just above the blank's edge;
  - in frame 2780 the old man's right hand is open beside the bar.
- **Ageing**: the hair greys, but the face stays young.
- The reviewer also listed some items I believe are misreads at tile size: the key is in the lock during the unlock, and the logo reads for about 1.6–2 s.

## Render check: PASS
Run on the exact delivered file, `EscapeArtist_v011_60fps.blend` (31 MB), opened with `blender --factory-startup -b` (Blender 5.2.2, no add-ons):
- **Opens cleanly**: no errors or warnings from the file. The only console lines are Cycles' "no CUDA library" notice on this GPU-less machine and a deprecation notice from the check script itself.
- **Packing**: no linked libraries, no unpacked or missing images, the VO sound is packed, and the VO strip is at frame 1.
- **No code**: no drivers and no Python text blocks.
- **Camera and output**:
  - one camera, `CAM_Film`, with no camera markers;
  - 1080 × 1920 at 100 %, 60 fps (fps_base 1.0), frames 1–2815;
  - PNG to `//render/EscapeArtist_v011_####.png`.
- **Look**: AgX Punchy. Cycles 14 adaptive samples (threshold 0.08), OIDN, short light paths, persistent data on.
- **Test frames**, rendered at full resolution with the file's own settings on a 4-core CPU with no GPU. All are within the 120 s budget; none is black, empty or pink:

| Frame | Render time | Content |
|---|---|---|
| 300 | 99 s | filing the key at the desk (the first frame of the job, including scene sync) |
| 1420 | 57 s | running outside the fence at night |
| 2780 | 98 s | the ending: the old man at the barred window |

- **Moving preview**: `review/preview.mp4` (every 5th frame, 270 × 480, with the VO), watched start to finish. The last fixed ranges are spliced in from the same build.
