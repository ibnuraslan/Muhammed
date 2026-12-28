# RENDER_READY: C28 RealWinnie_v201 (split rendering, director protocol of Dec 24)

- **File:** `RealWinnie_v201_60fps_v5.blend` (packed, opens with factory startup; film build v40 / package v41, md5 e42a80ff223fdd7170431bc2d6d3b2cd).
  It carries every director-review fix (blank veils, hook framing, no cap, child from behind/soft, writing framing, ending motion,
  cooler interiors), the seating rule (father's chair) and the natural-posture rule (hunter stands and bends; ghost stands).
- **Script:** `./render_range.sh START END [THREADS]` renders the 540×960 preview frames (odd film frames = 30 fps, 4 spp + OIDN, only
  the current set loaded, display curve left to the assembly) and writes the lossless segment `segments/seg_START_END.mkv`.
  Push only the `.mkv` (frames folders are git-ignored).
- **Total film range:** 1–2760 (60 fps). Preview frames needed: the odd frames.
- **Already rendered by the build session (do not re-render):** 1–240, 241–352 (rendering now), 353–399, 1301–1745.
  The build session renders **range 0 = 400–850** and **range 4 = 2431–2760** itself now (helpers: take ranges 1–3).

**Update 00:50 UTC:** no helper segments arrived, so the build session is rendering every range itself (3 local workers); all
ranges are covered and nothing is needed from helpers now.

## The four helper ranges (frames still to render)
| Range | Film frames | Preview frames | Set(s) | Expected s/frame (540×960, 2 threads) |
|---|---|---|---|---|
| 1 | `./render_range.sh 851 1300` | 225 | camp road end, dock, zoo gate, zoo rail | 8–12 |
| 2 | `./render_range.sh 1747 2090` | 172 | ride end, bedroom | 7–10 |
| 3 | `./render_range.sh 2091 2430` | 170 | bedroom end, study (writing), pages | 7–10 |
| 4 | `./render_range.sh 2431 2760` | 165 | page, ghost, ending | 6–9 |

Ranges 1 and 2 are the longest; with 4 threads expect about half those times. When a segment lands in `segments/`, the build session
splices it, adds the VO, SFX and captions, watches every frame, and re-renders any faulty range itself.
