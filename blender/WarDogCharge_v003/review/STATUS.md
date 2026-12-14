# WarDogCharge_v003: review status

**PASS (Dec 14 2026).** The full moving preview (`review/preview.mp4`, every 5th frame with the VO, rendered from the
exact package, md5 `7b739d59fd299ab4565fbcc96f641218`) was watched start to finish, all 8 pages. Every previously failing
frame was checked at full resolution. Render check from the exact package: settings clean, every frame under 120 s on CPU.

## Round-6 faults (v001/v002) and the v003 fix
| # | Fault | v003 | Checked |
|---|---|---|---|
| 1 | f476–486: the dog lands on the kneeling runner | runner moved clear; landing watched from above the north-east wall | full-res f481/f486, preview |
| 2 | f486–506: the dog lost in dust and blur after landing | high view over the wall, f-stop 5.6, shutter 0.25 | full-res f486/f496, preview |
| 3 | f516–686: the B5 attack reads calm | wider view over the wall; bigger lunges, rearing at the gunner, who flinches; the gun knocked over | full-res f600/f640, preview |
| 4 | f336–376: push into the slot under the plank, sandbag fills the frame | slot push removed; behind the dog with the nest ahead, then round his side (26 mm) | full-res f356/f376/f385, preview |
| 5 | f1236–1256: the dog's body crosses the prisoner's legs | dog guards 1.6 m away (was 1.15); camera cranes up and over the dog's side; on-screen gap measured ≥ 9 % of frame height (was 1.6 %) | full-res f1244/1256/1264/1276/1290, preview |
| 6 | f1041–1071: the runner's crouch floats, then snaps | fixed in v002, confirmed | full-res f1045/f1056, preview |
| 7 | f1266–1446: held half-lunge; the graze only a small red spot | full kneel; graze is a dark red streak in the fur (the red-on-white dressing read as a flag); the plain dressing only at the ceremony | full-res f1300/1350/1440, preview |
| 8 | minor: blur f261–281, f1086–1106, f1251–1266; empty ground f271–296; wall skim f696–716 | shutter 0.35 → 0.25; slower swings; the dog stays in frame; high B5 view clears the wall | preview |
| 9 | render budget: f600 133 s, f1637 124 s | 14 spp f360–720, 12 spp eye macro, images ≤ 1024 px; max measured 107 s | SETTINGS.md |

## Known note (kept, for the client)
- f1526–1641: the handler's hand is on the dog's harness while he pins the medal ("ceremony contact, to confirm with the client" in round 6).
