# WTF-006_v203: client rule Dec 28 + MASTER_CHECKLIST pass on v202 (v201/v202 kept untouched)
Branch `claude/wtf-006-v201`. Nothing has been sent to the client. No paid renders.

## Dec 28
- **End card removed** (client rule): the film ends on the final action shot (MAIN's face, camera pushing in). The CC-BY credit is one
  small line (Montserrat, 0.008×H, white @ 55 %, soft shadow, ~60 px above the bottom at 1920) over the last 2 s of that shot only
  (25.33–27.33 s). `scripts/captions.py` (credit PNG) + `scripts/assemble_segments.sh` (overlay, no card).
- MASTER_CHECKLIST (claude/beautiful-ptolemy-c5vrcq, Dec 28) checked against v202; fixed:
  - MAIN's hair read brown with grey/silver sheen in the OR close-ups → hair base colour darkened (HSV value 0.30), sheen 0.35 → 0.05 with a
    dark tint, specular 0.10: near-black in every shot (OR + the cross-section head). `scripts/film.py`.
  - The ending close-up was at 32 mm → 55 mm from 0.92 m (checklist: 50–65 mm close-ups). `scripts/camera.py`.
  - Audio: peak −6.4 dBFS; 4 kHz high-pass mean −42.8 dB (< −40). Sky: aqua gradient, no clouds. No logo card / title anywhere.
- Only frames showing MAIN's hair (measured per frame by projection) + the two monitor portal stills re-render: f1–185, f335–481,
  f1111–1290, f1449–1640 (353 preview frames); the rest reuses v202 frames.
