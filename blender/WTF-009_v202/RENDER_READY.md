# RENDER_READY: WTF-009_v202 (director full audit, Dec 28): split re-render of the CHANGED ranges only

- File: `WTF-009_v202_60fps.blend` (md5 2fd3f50888e02a0141e3420d06ccabcc, 74 MB, all packed incl. the VO and the OLDER rig; factory-startup OK).
- Film frames 1–2014 @ 60 fps; preview = odd frames, 540×960, 30 fps. `./render_range.sh START END` renders the odd frames of one range
  and writes `segments/jpg_START_END.tar` (JPEG frames). **Push only the .tar** (the repo is close to its size quota; no .mkv).
- Unchanged and reused from v201 (checked: v202 renders them identically, mean diff ≈ 2/255): A2 f494–700, A3 f777–866, S6 f1019–1510.

| Job | Ranges (film frames) | Frames | Content | Who |
|---|---|---|---|---|
| 1 | 1–336 | 168 | lab hook (dark hair, exposure) + hero robot / injection | build session |
| 2 | 337–493, then 701–776 | 117 | M1 MAIN at the microscope, P1 + P2 patient clutching his chest | helper |
| 3 | 867–1018, then 1511–1701 | 172 | S5 clinic ring magnet, S7 first half | helper |
| 4 | 1703–2014 | 156 | S7 second half (pointing, ending) | helper |

**Package update 21:05 UTC Dec 28 (md5 e427c506fb2c1c00f0c5e9febc388c57):** P1/P2 fix only. OLDER's hand landed on his throat (reads as
choking); it now rests on his upper chest on the camera side, and the P1/P2 cameras were reframed (his right side, face + hand). Only
f387–493 and f701–776 change; every other range from md5 2fd3f508… stays valid. The build session re-renders P1/P2 (jpg_387_493.tar
overrides those frames from jpg_337_493.tar in scripts/collect.sh; jpg_701_776.tar is replaced).

**Package update 21:30 UTC Dec 28 (md5 1a133d99fbc6f2493f88a8118e4d95d6):** S7 fix: the robot tube (spinner, dissolving clot) is now the BACK tube so its
solid "6×" sign (on a post right above it) reads against the clear background; "1×" stands above the front (medicine-only) tube.
S7 f1511–2014 must be re-rendered from this package (split: 1511–1761, 1763–2014). jpg_1703_2014.tar (old S7) was removed.
P1/P2 (387–493, 701–776) and 251–336 rendered from e427c506… are identical in this package.

**Package update (md5 d07b7380fd33c8a1a2c6685f59fd1092):** S5 reframed (higher, wider camera from the far side: MAIN, console, patient and the ring closing
around his chest all in frame). Only f867–1018 change: jpg_867_1018.tar must be re-rendered from this package. S7 renders from
1a133d99… and P1/P2 / 251–336 renders from e427c506… are identical in this package.

**Package update (md5 088da52118d99f4d0cb0571e2564a742):** S7 opening camera keeps MAIN's head in frame (the old close-up on the
tubes showed his torso only for ~0.4 s). Changes f1511–1699 only (re-render as jpg_1511_1699.tar; it overrides those frames of
jpg_1511_1761.tar in collect.sh). Everything else is identical to d07b7380….
