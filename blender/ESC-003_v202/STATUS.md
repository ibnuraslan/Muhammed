# ESC-003 v202 (director review of v201: FAIL) - build status

## 02:10 UTC Dec 24
Fixes from the director's review (all in scripts, v201 untouched):
- SKY: camera and reflection rays see the fixed sky: aqua #2CD3D9 at the edges, #B8D8E0 glow, NO clouds (HDRI kept for lighting only).
- Near-empty frames: 0:10.25 bare wall -> the subway entrance fills the frame; 0:21.0-21.5 flat pale band -> the aerial aims down into the city.
- '75 m DOWN' dive panel clipped at the right edge (0:51-1:03) -> camera re-centred, panel fully in frame.
- Credits strip mid-film removed -> a 2 s end card after the last frame (last frame held, credits on a dark card).
- Static stretches 0:40-0:50 (push-in + orbit), 1:01-1:09 (sweeping orbit over the pools), 1:17-1:20 (push-in then a bigger rising orbit).
- Audio peak limited to -6.2 dBFS (was -5.8).
Also carried from v201: one-sided boat decal, "YEAR 1" pill, seating/posture rules, VO timing f1-4843 (+2 s end card in the edit).
Full preview re-render started (the sky changes almost every frame).

## 02:58 UTC: client HOOK rule applied
- First 2 s: now a fast push-in from a full figure to a close shot of MAIN on the roof (grimace, slide lifted off the ripple), camera moving
  throughout, then the pull-back into the dive. No flat screens or graphics open the film (the pill is a small top-third label on a 3D shot).
  Frames 1-151 are re-rendered from the updated package after the main pass.
- Main v202 pass: 2 workers, ~8 s/frame each, ETA ~04:40 UTC.

## 06:05 UTC: v202 DONE (report)
All director items fixed and watched in the assembled preview (every 6th frame of the final MP4 + every frame of all fixed ranges):
- Sky: cloud-free aqua #2CD3D9 + #B8D8E0 glow everywhere (camera and reflections). HDRI kept for lighting only.
- 0:10.25 bare wall -> subway entrance fills the frame (a 2-frame whip remains at 10.4 s); 0:21 -> the aerial aims into the city.
- '75 m DOWN' panel fully in frame (0:51-1:03); MAIN at the left edge of that frame.
- Credits: only on a 2 s end card after the last frame (film 80.7 s + card = 82.7 s).
- Static stretches: push-in/orbit 0:40-0:51, sweeping pool orbit 1:01-1:09, push-in + rising orbit on the ending.
- Audio peak -6.2 dBFS (measured with volumedetect on the MP4).
- Client hook rule: the first second is a moving push-in on MAIN on the roof; no flat screen/graphic opens the film.
- Extra fixes found while watching: pool walls filling the frame (1:07-1:09) -> camera stays high/west; wall approach steeper.
- style_check: the pale fixed sky dropped it to 3/5 -> finishing LUT (grade/ESC-003_v202_finish.cube) -> 5/5. The LUT is part of the
  delivery (apply in the edit with the captions/VO); the preview and 2K have it.
Files: ESC-003_v202_60fps.blend (packed), ESC-003_v202_preview.mp4, ESC-003_v202_2K.mp4 (<95 MB), VO, LUT, SETTINGS/README/CREDITS.
Nothing sent to the client.
