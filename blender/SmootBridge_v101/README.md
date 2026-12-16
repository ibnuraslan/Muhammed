# C29 "A College Student Became A Unit Of Measurement" — SmootBridge v101 (HQ v2 style)

Plan: `blender/director/plans/SmootBridge_PLAN.md` (audited). Beats: `TIMING.md`. Credits: `CREDITS.md`. Settings: `SETTINGS.md`.

Cast: Adam Shah = Oliver Smoot (grey tee, the human ruler); Benny Walsh (maroon tee) chalks and paints; Leo Hartley (navy tee) tape measure, repaints, phone.
Daylight with the approved sky-blue gradient (no clouds) instead of the real night event: the HQ v2 brief forbids dark openings.

Story in one camera: flop on the bridge → chalk mark → push-up/stand/walk/flop cycle → speed ramp + whoosh to the far end (counter 364.4 SMOOTS ± 1 EAR)
→ "SMOOTS" painted at the far end (DA KRAS FILMS paint can) → year flicker 1958→TODAY with repaints → generic map app, unit "smoot"
→ matched push into a map world, route to a far city (≈ 203,500 smoots) → tower of 260 Adams + 1 leg beside a generic Art-Deco tower.

Source assets (models, Poly Haven textures) are not committed (`.gitignore`); the .blend has everything packed.

## Preview (watched start to end, Dec 16 2026, 23:10 UTC)
`SmootBridge_v101_preview_540x960_30fps.mp4`: 46.6 s, VO + 43 synced SFX (visible sources only) + script captions.
Preview render: Cycles 4 spp + OIDN, motion blur off (final file has motion blur on).

Checks: style_check PASS 4/5 (contrast 0.144 low). limb_check: no arm-through-body beyond each rig's rest-pose
baseline except Leo's intended over-the-shoulder tape toss (f205–217). body_prop_cross: only hand-on-held-prop
contact (chalk, brush, phone, tape). clip_scan: N/A on these rigs (no hand/finger bones to probe). Results in `checks/`.

Known faults / limits:
- Hands have no finger rig: props sit in the relaxed Tripo hands (mid-distance only, no hand close-ups).
- Leo's kneeling legs in the year time-lapse (f1375–1705) look stiff; one-frame jumps at each year change.
- Opening: Benny is half out of frame on the left for the first ~2 s.
- Final ~2.5 s is a slow hold on the stack top beside the spire.
