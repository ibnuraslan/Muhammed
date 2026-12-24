# WTF-006_v202: director-review fixes on v201 (v201 kept untouched)
Branch `claude/wtf-006-v201`. Nothing has been sent to the client. No paid renders.

## 21:30 UTC Dec 24
Director review of v201: FAIL (small). Fixed:
1. The cross-section patient did not read as MAIN (no moustache, brown cap colour for the hair): the stage now keeps MAIN's real head whole
   (moustache, dark hair, eyes, face) above the neck; the midline section starts below the chin. Mouth slightly open (vis_O 0.5) so the
   scope and the extracted key pass the lips. `scripts/stage.py` (keep_head).
2. The ending was MAIN lying still: a slow push-in onto his face (f1585→1640) with a relieved smile (f1572 relief, f1604 smile, grin to the end)
   and two blinks (f1596, f1626). `scripts/camera.py`, `scripts/perf.py`.
Only the affected preview frames re-render: f335–491 (portal-in still + head on the stage), f1099–1290 (head + portal-out still),
f1531–1640 (ending) — head visibility measured per frame by projecting the stage head into the camera. An untouched stage frame (f601)
re-rendered from v202 matches v201 (RMSE 0.3 %, noise only). All v201 director rules stay applied (credit end card, −6 dB peak, aqua sky,
named highlights only). Packed `WTF-006_v202_60fps.blend` 91.4 MB.
