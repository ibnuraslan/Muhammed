# C33 LoadedGloves v202: STATUS

## 03:06 UTC: director review of v201 = FAIL; v202 fixes built, re-render running
Fixes (scripts in `scripts/`, v201 untouched):
- MAIN's near-kneel crouch (0:26.5-28, S10-S11): he now stands at his son's right side, leaning in, left hand resting on
  the son's shoulder, right arm relaxed (`film.py`). His looks re-aimed down at the son.
- MAIN's face at 0:31.5-33.25 (POV): vision-blur device removed (in focus), camera moved from 0.2 m / 32 mm to a 60 mm
  single from beside the son's head (no wide-angle face distortion, no rope/post in the lens); grief/sad/tender face
  presets softened (sad 1.2 -> 0.75 etc.).
- Crowd: per-fan hue shift removed: every fan keeps the real cast colours (no pink/purple mannequins).
- Glowing outlines: all compositor outlines removed, plus the glowing damage/bruise/hole highlight rings (the pink
  streak on the son's forehead at 0:10 was the bruise ring).
- Credit line: off the picture; a 2 s end card after the film (`endcard.py`, `assemble_v2.sh`).
- Audio: limited to -6.7 dB peak (was -5.1; `limit_mix.sh`).
Re-render: the material/pose changes reach every arena shot, so f1-2114 (all of it) plus the cell/cutaway frames with
the removed outlines (f2266-2352, 2520-2642, 2662-2742); 1201 preview frames, measured ~25 s/frame per worker x 2 =
12.5 s/frame, ETA ~07:15 UTC. The rest (212 frames, no crowd/outlines/MAIN) reused from the watched v201 preview.

## 04:37 UTC (hourly)
- 706/1413 preview frames valid. Measured 5.4 frames/min overall (~11 s/frame), ETA ~07:00 UTC.
- Watched so far (f1-457, f1131-1499, f1501-1657): real-colour crowd, no outlines or highlight rings, MAIN standing at
  his son's side with a hand on his shoulder. Clean.

## 06:02 UTC (hourly)
- 1094/1413 preview frames valid (~5 frames/min). Watched f1-800, f1131-1890: clean.
- Caught while watching: the new POV framing put MAIN's face at the left edge (the camera aimed 7 cm in front of his head,
  which falls off a 3/4 face). Re-aimed at the head (60 mm, more frontal, tested stills centred and sharp); f1889-2005 will be
  re-rendered from the fixed film after the main pass. ETA all frames ~07:40 UTC.

## 07:07 UTC: v202 complete, pushed (director review pending)
- All 1413 preview frames rendered on the fixed film and watched (contact pages, every frame); POV f1889-2005 re-rendered
  after the re-aim and watched. Assembled preview watched end to end (2 fps sheet + captions + end card). Blank-frame scan 0.
- Audio peak -6.76 dB (limit -6). Preview 49.1 s (47.1 film + 2 s end card).
- Package: 91.6 MB, md5 e79a67425e8582c508c8ff75734211bf; factory-startup re-render vs preview RMSE 1.1-1.8 % (cutaway glove 4.5 %,
  smoother leather in the package, as in v201). 2K 78.6 MB.
- The director session could not be messaged from here (platform refusal); this log is the report. Nothing sent to the client.

## 07:22 UTC: HOOK rule applied (director message queued 02:52)
- Opening checked: f1-40 already moved on the son taking the hook, but as an arc that drifted slightly back (0.81 -> 0.90 m).
  Now a clear push-in (~1.3 m -> 0.75 m) on the hook landing; f67-116 SECOND close-up now dollies in (was mostly a zoom).
  No flat screen, graphic or static object in the first 2 s. f1-39 + f67-115 re-rendered and watched.
- Preview/2K re-assembled (2K 78.7 MB, audio peak -6.76 dB, blank scan 0); package rebuilt: 91.6 MB, md5 829c84bb869f1608ac5b1f80592f3430;
  factory-startup re-render vs preview RMSE 1.1-3.3 % (3.3 % = motion blur on the fast push-in).
