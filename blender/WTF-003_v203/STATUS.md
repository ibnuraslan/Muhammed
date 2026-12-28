# WTF-003_v203: status (client rules of Dec 28 + the director's full audit of v202)
Source versions v201/v202 untouched. Branch `claude/wtf-003-v201`. Nothing sent to the client. No paid renders.

## Changes (re-render of the affected frames only)
| Audit / checklist item | v203 |
|---|---|
| 1. ring highlights (white, red, pink, orange) | all rings removed (clamp ring pop, crack ring, pain ring on the stomach, break ring); the intestine pink glow removed too |
| 2. clamp recoloured flat yellow / red | the clamp keeps its steel colour; the highlight is a neon (#C6FF3A) edge glow on the clamp itself (fresnel rim in its own material), on "clamp", "sitting beside" and "broken apart" |
| 3. flat red car icon at "after a car accident" | 1 s 3D crash flashback (f140–205, whip in and out): MAIN's red car with its crumpled nose in the flank of a blue car on a road, aqua no-cloud sky, debris, low dolly |
| 4. in-scene logos | DA KRAS print removed from the mug and the bedside cabinet (client Dec 28: no logo/title ever) |
| 5. MAIN's hair inconsistent / grey | near-black throughout: no ageing; the hair's white sheen (what read as silver) cut to a dark tint, base colour darkened, metallic map removed; the kitchen top light softened |
| 6. credit block at the end | no end card; the film ends on MAIN asleep in the 1998 OR with the camera pushing in; ONE small credit line (0.008×H, white 55 %, soft shadow, ~60 px from the bottom) over the last 2 s (`scripts/credit_line.py`) |
| 7. near-empty white blur 0:16, blank 0:30.75 | the ending no longer cuts to the stitch macro; whips are 2 preview frames (v202) |
| 8. flat clamp drawing on the tray (0:04) | the tray-slot drawing is gone; the slice (real 3D clamp inside the abdomen) now starts at f236 ("they accidentally left") |
| Checklist: hook | opens on a moving medium of the surgeon bent over MAIN pulling the last stitch (push-in), not a hand macro |
| Checklist: audio | peak −6.6 dB, 4 kHz high-pass mean −43.1 dB (limit −40) |

## 20:15 UTC, Dec 28: v203 delivered for review
- `WTF-003_v203_preview.mp4` (540×960, 31.0 s, ends on the film's last shot, no card) and `WTF-003_v203_2K.mp4`; `WTF-003_v203_60fps.blend`
  (94.4 MB, factory-startup OK). Segments in `segments/` (LFS). 664 changed/missing preview frames re-rendered, the rest reused from v202.
- Watched start to finish at 4 fps against `blender/briefs/MASTER_CHECKLIST.md` (and the re-rendered ranges as contact pages):
  hook moving with characters; no screen held over 1 s; MAIN in every beat, hair dark in every shot; no rings, glows or recoloured
  clamp; no logos; whips 1–2 frames; ends on MAIN with the camera moving; one small credit line at 29–31 s; style 4/5; audio peak −6.6 dB,
  4 kHz high-pass mean −43.0 dB.
- Known / open: the colour grade is a post grade in the MP4s (eq sat 1.6, contrast 1.22), not yet in the .blend → ON HOLD for a farm
  render until it is put in the file and checked; the S10 wall clock is out of frame; the 18-year ageing is now told by the VO only
  (hair stays dark per the client rule).
