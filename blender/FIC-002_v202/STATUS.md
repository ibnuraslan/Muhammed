# FIC-002_v202 status

**2026-12-24 09:55 UTC: _v2 READY FOR DIRECTOR REVIEW** (not sent to the client).

- Director review of v201 (preview 05:52, FAIL small) → fixes in `scripts/f_cam.py` (+ dusk light 420 W). See README "v202 changes".
- Rebuilt the scene (build 18) and retimed it to the VO (film19, end 2781). Camera diff against v201: 314 preview frames changed. Only those were
  re-rendered (540×960, 3 spp + OIDN, preview bounces, no motion blur) and merged over the v201 frames. The red-light span
  (33 frames, VO f2133–2197) was rendered twice: the first framing still lacked MAIN. Now his shoulder and arm, the dashboard and the red light are in frame.
- Watched the whole assembled v202 preview (VO + SFX + captions + end card) start to finish (contact pages at 8 fps; `checks/v202_watch_p*.jpg`,
  `checks/v202_redlight_frames.jpg`): no blank or near-empty frames; every flagged timestamp now has a subject.
- Audio peak −6.0 dB. Duration 48.37 s. 2K 72.7 MB (CRF 21).
- Package from film19: 172.6 MB → `.part0` + `.part1`, sha256 verified on reassembly. Factory-startup check clean.
- Source `FIC-002_v201` untouched (its scripts were restored to the v201 commit; the v202 edits live in `FIC-002_v202/scripts`).
