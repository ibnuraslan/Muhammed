# C10 PoolDrainTrap_v001: preview status (for the director)

**Status: first full preview, self-QC'd. Not packaged.** No .blend is delivered yet. The client VO for C10 hasn't arrived, so this is still the placeholder timing (2.4 words/s, frames 1–2600, 43.3 s).

- `review/preview.mp4`: every 5th frame (12 fps, 270×480) of the exact current build, with the SFX bed and no VO.
- `review/pages/p01–p11.jpg`: contact pages of every preview frame, with the frame number burned in.
- `review/sfx_mix.wav`: the SFX bed only, full length, aligned to frame 1.
  - Every sound is synthesised by `scripts/04_sfx.py` (numpy). There are no third-party samples, so the whole bed is original CC0 work. No music.
  - Peak −20 dBFS, mean −43 dB. It sits at least 12 dB under a VO peaking around −6 dBFS.
  - The script takes beat anchors, so it follows a per-beat VO retime.
- `review/hand_*.jpg` and `mask_f2060.jpg`: full-resolution (1080×1920 render) crops of every contact:
  - f720: his grip on the grate edge.
  - f900: his hand into the drain.
  - f1300 and f1880: the adults' palms on his sides.
  - f2050: the paramedic on the push bar.
  - f2060: the oxygen mask on his nose and mouth.

## Self-QC done
- Every page was watched, plus one independent harsh review by a subagent. Faults found and fixed:
  - A stepped-animation bug: deferred cuts had made every later key CONSTANT.
  - The water underside mirrored every head upside down.
  - The lifeguard's hand crossed the boy's face during the plunge.
  - The clock was half-hidden behind the door.
  - The pool ladder read as a white panel underwater.
  - His head dipped through the floor on the dive.
  - His fingers went through the drain rim.
  - The logo showed in tragic beats.
  - The ring cut through his head.
  - The camera passed through the ambulance.
- Persistent Data is OFF: Cycles ignored animated visibility with it on (a hidden logo still rendered). The render time per frame still has to be measured at packaging.
- A floor-penetration sweep every 4 frames for the boy, Dad and the lifeguard: 0 hits.

## Known weak spots (frames in this preview's timeline)
- **f780–990 (reaching into the drain):** his face reads only partly (profile and top of the head) while his arm goes into the opening.
- **f1421–1446:** a full-body frame that centres low, on the swim shorts and the drain.
- **f1831–1911 (the final heaves):** the boy is centre-frame with his eyes closed for about 1.3 s. The adults' straining faces are at the frame edges.
- **f2001–2140 (stretcher):** his eyes are closed under the oxygen mask for about 2 s. The paramedic is pushing and visible.
- **Hospital facade (f2333–2440):** plain, a box with square windows. The time-lapse reads through the sky and the light changes.
- **Ending (f2560–2600):** the boy's smile is mild; the bone-driven smile is weak on this rig.
- **Swim clothes at the end:** he leaves the hospital still in his swim clothes (one model per character).
