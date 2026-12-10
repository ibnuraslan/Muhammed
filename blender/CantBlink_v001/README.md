# C25 CantBlink_v001 — She Was Born Without The Ability To Blink

**Status: ON HOLD — review preview only.** Blocking timing (2.4 words/s from 0.3 s), frames 1–2984 at 60 fps.
The `.blend` package is pushed only after the client VO (`blender/briefs/batch3/vo/C25_VO.mp3`) arrives, the film is
retimed to it and it passes review (brief rule). No render check yet, so there is no "Render check: PASS" block.

## What is here
- `review/scene_plan.md`, `review/board.jpg`: the approved plan and the blocking board.
- `review/preview.mp4`: the full moving preview (every 5th frame, 270×480, Cycles 4 spp + OIDN, frame numbers burned in)
  with the SFX bed. It was watched page by page and reviewed independently three times.
- `review/sfx_mix.wav`: the SFX bed only, full length, aligned to frame 1 (48 kHz stereo, peaks at −18 dBFS).
  Once the VO is in, it is re-generated at −12 dB under the voice peak (`scripts/sfx.py beats.json out.wav vo.wav`).
- `scripts/`: the full build (`02_build.py` builds the whole film from scratch), `charlib.py` (MPFB characters and face
  controls) and `sfx.py`. `assets/`: CC-BY GLB set models (see CREDITS.md).
- `beats.json`: the beat frames, retimed per beat when the VO arrives.

## Beats (blocking frames)
1. 19 — a macro of the drooping LEFT lid with a tear, then a colour-coded cutaway opens (an empty levator slot in a red outline).
2. 394 — she frowns and can't blink, closes her eyes; the camera sinks into the closed lid (wipe 1).
3. 544 — out of the closed lid of the same girl asleep in the OR; the surgical lamps switch on.
4. 819 — a macro: a glowing spark traces the green frontalis sling under the skin, from the lid to the brow muscle.
5. 1244 — awake: the brow lifts (the frontalis glows), the sling pulls the lid open (wipe 2 out of the OR macro).
6. 1544 — she relaxes and the lid closes; she does it once more, faster.
7. 1794 — the cutaway closes; she blinks with her brow and smiles; the camera pushes into her iris (wipe 3).
8. 2169 — age 13 at the lockers: a classmate points and laughs, and she hunches and looks down; the camera pushes into her iris (wipe 4).
9. 2569 — age 19 at her laptop at night: hearts and comment bubbles rise from the laptop sides, and she looks up and smiles.

Logo: DA KRAS FILMS on the laptop lid, readable in full at 2681–2846 (2.75 s), plus the mug.

## SFX sources
All SFX are synthesised in `scripts/sfx.py` with numpy (noise, sine and filter synthesis), so they are our own and CC0.
No third-party samples or music are used. The bed has: a soft low heartbeat (B1), a reveal shimmer and a slot pulse, whooshes on the
wipes, the OR lamp clunk and hum, soft monitor beeps, a needle "zip", a sling click and chime, rising and falling glides
for the brow lift and relax, a corridor murmur, a bell, a locker bang and snickers (B8), soft notification pops (B9)
and a warm swell at the smile.

## QA (scripts on the scene, frame step 6)
`qa_check`: every remaining flag is intended.
- CAMJUMP ×4 at 544, 1244, 2169 and 2569: the four planned full-frame wipes (closed lid, anatomy macro, iris push-ins).
- FILL (surface <12 cm, hair) on the eye macros and face close-ups: by design.
- FAN/CLAW on KidA.R, 2317–2401: the deliberate pointing finger.
- EMPTY at 607–673: the OR wide, where she is small under the drape (visible).
- PROPMOVE: the hearts and bubbles (graphic elements, no hand needed).

## Known issues / accepted look notes
- MakeHuman (MPFB) hair cards read as a smooth "helmet" in close-ups. This is the stylised library hair.
- The cutaway is a stylised ring/fibre pattern (no text labels), not a medical-illustration render.
- Skin is on the pale side under the bright high-key light.
