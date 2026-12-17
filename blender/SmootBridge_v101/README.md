# C29 "A College Student Became A Unit Of Measurement" — SmootBridge v101 (HQ v2 style)

Plan: `blender/director/plans/SmootBridge_PLAN.md` (audited). Beats: `TIMING.md`. Credits: `CREDITS.md`. Settings: `SETTINGS.md`.

Cast: Adam Shah = Oliver Smoot (grey tee, the human ruler); Benny Walsh (maroon tee) chalks and paints; Leo Hartley (navy tee) tape measure, repaints, phone.
Daylight with the approved sky-blue gradient (no clouds) instead of the real night event: the HQ v2 brief forbids dark openings.

Story in one camera: flop on the bridge → chalk mark → push-up/stand/walk/flop cycle → speed ramp + whoosh to the far end (counter 364.4 SMOOTS ± 1 EAR)
→ "SMOOTS" painted at the far end (DA KRAS FILMS paint can) → year flicker 1958→TODAY with repaints → generic map app, unit "smoot"
→ matched push into a map world, route to a far city (≈ 203,500 smoots) → tower of 260 Adams + 1 leg beside a generic Art-Deco tower.

Source assets (models, Poly Haven textures) are not committed (`.gitignore`); the .blend has everything packed.

## Preview (watched start to end, Dec 17 2026, 01:05 UTC; director fixes applied)
`SmootBridge_v101_preview_540x960_30fps.mp4`: 46.6 s, VO + 43 synced SFX (visible sources only) + script captions, no frame stamp.
Preview render: Cycles 4 spp + OIDN, motion blur off (final file has motion blur on).

Director review fixes (Dec 16 23:12): stamp removed; darker textured asphalt, less pale sidewalk, grade sat x1.45 + stronger
S-curve, lower exposure; warm saturated map; opening reframed (all three students readable); denser window grid on the generic
Art-Deco tower; year changes are clean holds (no sliding in-between frames).

Checks: style_check PASS 4/5 (contrast 0.165, still under 0.185). limb_check: nothing beyond each rig's rest-pose baseline except
Leo's intended over-the-shoulder tape toss. body_prop_cross: only hand-on-held-prop contact. clip_scan: N/A (no hand/finger
bones). Results in `checks/`.

Known faults / limits:
- Contrast 0.165 overall (bridge shots 0.19-0.22; overhead sidewalk and tower shots are flatter).
- No finger rig: props in relaxed Tripo hands (mid-distance only).
- The tower is a generic Art-Deco model (no real landmark model, per the brief), skinned procedurally.
- Final ~2.5 s is a slow hold on the stack top.
