# C06 v002 preview 8: simplify round + finger check, self-QC

**Verdict: FAIL. Not deliverable.** The `.blend` stays local (PASS-only rule).
- Package: `PenguinReturns_v002_60fps.blend`, 94 MB, md5 `66d69ea95e583244abf9d95a53415812`.
- `review/preview.mp4` is the moving preview of that package (every 5th frame, 270×480, VO + SFX, 31.25 s). Frames 196–541 were re-rendered from v002; the other frames are identical to v001 preview 7.

## Finger / hand penetration scan (mandatory)
`scripts/finger_scan.py` checks the deformed hand skin (3228 hand vertices) against every surface prop: table, cooler, logo, basin, sand, rocks, boat and house. It runs on every frame from 1 to 1873, and each inside hit is confirmed by ray parity.

v001 build, before the fix:

| Surface | Frames | Worst |
|---|---|---|
| Table | 437–533 | −22.8 mm |
| Cooler (fingers through the open lid) | 350–380 | −14.6 mm |
| Basin | 337–533 | −0.9 mm |

v002 (`scripts/06_contacts.py`):
- **Cooler:** mirrored so the lid hinges on the far side of the box.
- **Tabletop contacts:** pushed straight up.
- **Hand paths:** smoothed over 330–540. This also removed the source's 8 cm hand pop at 337.

v002 results:

| Surface | Result |
|---|---|
| Table | clean: closest contact +2.7 mm (in the 0–3 mm band) |
| Cooler | −0.6 mm on one frame (373); his fingers no longer pass the lid |
| Basin | −0.9 mm on 337–361 and 456–467. His right hand is inside the basin, washing, and rests against the inner wall. |

At full resolution that hand is completely hidden behind the penguin and the basin wall: see `basin_contact_fullres_crops_345_352_463_373.jpg`. I could not clear it by moving the hand or the basin, because the hand's own path sweeps along the 3 mm wall.

The per-frame data is in `finger_scan_v002.json`.

## Picture faults still open (independent review of preview 8 + my own pass)
**Severe:**
- **Crotch reads:**
  - 751–761 (laugh two-shot; penguin from behind at his groin)
  - 1176–1196 (reunion approach)
  - 1741–1761 (old man, approach)
- **Arm pose:**
  - At 536, his arm is bent behind his back for one frame on the release cut.
  - His arms are held out from his body (A-pose) at 601–636 and 866–946.
- **Feeding beat:** the fish never reaches the beak on screen (366–446; the snap plays on his face).
- **Possible jump in the greeting:** 1231 → 1236. The penguin turns and the framing shifts; still to check frame by frame.

**Medium:**
- **Laugh:** weak at 741–761.
- **Goodbye wave:** in a wide shot, face too small (796–861).
- **Hair:** the grey still reads like a cap (1666–1871).
- **Penguin:**
  - neck twists at 296–321 and 451–456
  - head-on "skull face" underwater (1366–1411)
- **Underwater blur:** streak blur in the chase (1611–1646).
- **Underwater blobs:** soft rock blobs near the lens (1506–1511, 1546).
- **Lighting:** changes from sunset to day inside one shot (1001–1046).

## Fixed this round (confirmed)
- **Water:** no character stands on the water.
- **Empty frames:** no 3+ tile stretch without a subject.
- **Cuts:** no whips; hard cuts are keyed at the half frame.
- **Framing:** no head cuts on story beats.
- **Arms:** elbows bent everywhere.
- **Lift:** a real lift to the chest.
- **Wash:** the heads are apart.
- **Hands:** the cooler and table contacts are fixed.
- **Logo:** reads at 331–396.
- **Ending:** a side-on two-shot with his hand on the penguin.

## Render check (v002 package, factory startup, full 1080×1920, idle 4-core CPU): PASS
- Times: frame 1 72 s, frame 350 73 s, frame 940 78 s, frame 1873 99 s (budget 120 s).
- Libraries 0, unpacked images 0.
- One camera (`CAM_Film`), no markers.
- The VO sound strip is packed at frame 1 (its datablock is still named `..._v001_VO.mp3`; it is the same client VO file).
- Frames 1–1873 at 60 fps.
