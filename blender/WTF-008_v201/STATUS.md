# WTF-008_v201 "A Sewing Needle Entered Her Body While She Slept": build status
Branch `claude/wtf-008-v201`. Nothing sent to the client. No paid renders.

## 00:05 UTC Dec 24 (T+0:35)
- VO: the first `WTF-008_VO.mp3` was the WTF-003 clamp script (flagged; the director removed it). The real VO (36.83 s) arrived and
  matches the script word for word (faster-whisper transcript in `timing/`). The film is built to it: f1–2300 @ 60 fps, no retime.
- Director plan: `blender/director/plans/WTF-008_PLAN.md` (audit pass 2 = PASS). Build simplifications taken from the plan's own
  fallbacks to meet the 4 h deadline: hard cuts instead of monitor portals; the existing CT gantry instead of a new C-arm (the X-ray
  angles show on the monitor with an angle dial); no hands in the macros (S9 grasper on the cross-section stage).
- Cast: WOMAN = patient (lead), MAIN = lead surgeon (scrubs recolour; on screen in S1b, S6a, S6c, S10b, background S7a), SECOND = radiographer (S7a).
  MAIN's cap and mask were dropped after the test sheet (the cap read as a helmet, the mask as a beard blob) and his gloves read as
  mittens, so they are off: his face and hands stay clean. Noted as a realism compromise.
- Sets: SUR-001 v201 hybrid OR (CT gantry, boom + vitals monitors), new living room (Poly Haven CC0 sofa, table, plant, pillows,
  basket, picture, lamp, wood floor, plaster), skin + abdomen cross-sections, the scope-view still, tray + ruler.
- Seating: she sits on the sofa seat (pelvis on the seat, thighs on the cushion, feet on the rug), then lies on her side along the
  cushions (pose swap on the cut). Checked from the side, front and top.
- Packed `WTF-008_v201_60fps.blend` 92.9 MB. Split render started (RENDER_READY.md): range 1 here, ~11 s/frame.

## 00:35 UTC Dec 24 (T+1:05)
- Style gate: `blender/style/style_check.py` FAIL 2/5 on the raw look → a compositor grade is now stored in the package
  (`WTF008_Grade`: saturation 1.30 (1.45 made skin orange), contrast +12, gamma 0.97, CPU compositor) so the client's render matches the preview: **PASS 5/5** (sat 0.307, vivid 0.19, contrast 0.21).
- Checks on the packed file: cast limb check (arm/hand vs torso/head/legs, left vs right, hands vs Hoop/Scope/Drape, every 6th frame,
  in frustum): **WOMAN 0, MAIN 0, SECOND 0 hits** (`checks/limb_*.json`).
- Seating check (`scripts/seat_check.py`, WOMAN body/clothes/hair vs sofa + pillows, >1.5 cm under the surface): the first build failed
  (trousers 180 verts into the seat while sitting; shirt/body up to 1300 verts while lying/rolling). Fixed: seat hip +4 cm, side-lying
  height re-measured, knees bent more, roll 28°→18°. Re-check result in `checks/seat_Woman.json` (remaining: a few hair-tip vertices
  resting into the throw pillow, and ≤3 cm knee contact into the soft seat cushion at the end of the roll).
- No helper sessions were started for WTF-008 (the director's earlier helpers sit PENDING; a message to the director session was refused
  by the platform), so all four ranges render here in sequence. To fit the time the preview uses 4 spp + OIDN without motion blur
  (the package keeps 96 spp + motion blur). Measured 4.5–7 s/frame → full preview ETA ≈ 01:55 UTC.
