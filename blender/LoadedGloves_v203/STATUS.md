# C33 LoadedGloves v203: STATUS

## 09:20 UTC: director review of v202 = FAIL (2 points); v203 fixes built, re-render running
- The son's curly hair read as clay / brain-like blobs: replaced by real strand hair (`strandhair.py`). The dark hair region of
  his mesh is melted smooth (weighted Laplacian, before the armature) and covered with ~40k short, curly, back-combed strands
  (Geometry Nodes curves rebuilt every frame on the armature-deformed scalp, thin tubes, dark-brown anisotropic shader). The
  fringe stays above the brow so the bruise reads. Tested on the close-ups f21, f281, f671, f1750 before the run.
- MAIN at 0:31.5-33.25: the high-angle close-up is now an eye-level medium close-up (50 mm, from in front of him over his son's
  head); his head stays nearer level in that beat (eyes down to his son), so his face and the approved hair read normally.
- Re-render: every frame with the son in it (f1-346, f599-720, f1595-2114 = 494 preview frames); the rest reused from the watched
  v202 preview. Measured ~45 s/frame per worker x 2 workers (hair doubles the cost) = ~22 s/frame, ETA ~12:25 UTC.

## 10:21 UTC (hourly)
- Watching the first v203 frames showed faint purple outlines of the old sculpted curls through the strands in the macro shot
  (the bruise tint still coloured the hair mesh). Fixed: the melted hair mesh under the strands is now near-black and matte
  (HairRegion attribute), and slightly lighter hair faces are included. Run restarted on the fixed film for every son frame
  except the wide f41-180 (no visible difference there): 432 preview frames, ~22 s/frame, ETA ~13:00 UTC.

## 11:32 UTC (hourly)
- 1173/1413 preview frames valid (~2.7 frames/min with the strand hair, ~22 s/frame). ETA ~13:30 UTC.
- Watched so far (f1-300, f1697-1801): the son's hair reads as real strand hair in close-ups and medium shots; bruise readable.

## 12:53 UTC (hourly)
- 1380/1413 preview frames valid, ~22 s/frame; last ~33 frames ETA ~13:25 UTC, then assembly, package, push.

## 13:13 UTC: v203 complete, pushed (director review pending)
- All 1413 preview frames valid; every re-rendered frame watched on contact pages (son close-ups, medium, two-shots, MAIN's
  eye-level close-up). Blank-frame scan 0. Audio peak -6.76 dB.
- Package: 94.1 MB (strand hair included), md5 ffe0af44e6a3dd3cb312b4b877467176; factory-startup re-render vs preview RMSE 0.9-2.7 %. 2K 82.9 MB.
- The director session could not be messaged from here (platform refusal); this log is the report. Nothing sent to the client.
