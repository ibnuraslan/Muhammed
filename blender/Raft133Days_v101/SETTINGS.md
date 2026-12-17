# Render settings (C23 Raft133Days v101)

- Frame range **1–2360** at **60 fps** (39.3 s), timed to the client VO (see TIMING.md). Resolution 1080×1920, 100 %.
- Engine Cycles, 128 samples, OpenImageDenoise, max bounces 6, caustics off. Motion blur on (shutter 0.35).
- Colour: AgX, look **AgX - High Contrast**, exposure +0.15, no curve. AgX - Punchy was tried first: on this film it scored 3/5 on
  `style/style_check.py` (no pixels above luma 0.85, low contrast); High Contrast passes 4/5 (highlights 0.7 %, contrast 0.160 < 0.185 is the one low metric).
- Sky: gradient world (camera rays): input #00B0FF ×2.56 at the horizon → #008BFF ×1.21 at the zenith, calibrated through AgX Punchy to land as close
  as AgX allows to the approved #5CCFF5 → #0E8FCF. No clouds, no haze, no volumetrics in the air.
- Sea: a deep water slab (transmission + teal absorption/scatter), shadow-ray invisible so the sun lights fish under water.
- The client VO is packed in the file as a sound strip on channel 1 from frame 1.
- Lights: sun (key from Leo's front-left; switched to the camera side for the tin and flashback beats, then spins in the time-lapse), a soft area key on his hands for the opening only.
- Sea floor: an unlit teal plane 6 m down inside the water slab (no light leaking through the slab bottom, no raft shadow on the seabed).
