# ESC-003 v205 (client rules Dec 28: no end card, small credit line, MASTER_CHECKLIST) - build status

(v204/v203/v202 history below; the v204 folder is untouched.)

(v203/v202 history below; the v203 folder is untouched.)

(v202 history below; v202 folder untouched.)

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

## 10:00 UTC Dec 24: v203 DONE (report to the director)
All items from the v202 review are fixed and were watched as moving video: every frame of each re-rendered range, plus every 6th frame of the final MP4 from start to finish.
- Near-empty frames: "drains sewers" (0:08.8-0:10) is now an over-the-shoulder shot of MAIN with the street and taxis. "drain tunnel / sewer outlet"
  (0:14.4-0:15.8) stays on MAIN after the stomp, then rises. "taller than the / empire state building" (0:23-0:25) looks down on the wall walkway, with the Da Kras sign
  and MAIN in frame.
- Dive panel 0:52.5-1:03: the camera moves across the panel, cuts to MAIN's reaction ("grab it instantly", 0:58-0:59.6), then returns to the panel.
- Ending: the camera pushes in to a close shot of MAIN from 1:16 to 1:20.7 and never pulls away. The 2 s CREDITS card then holds on MAIN.
- Other changes: S12 opens on MAIN in the boat, and the roof transfer is framed on the mast.
Checks: preview 82.7 s with audio peak -6.2 dBFS, style_check 5/5 (finishing LUT grade/ESC-003_v203_finish.cube). 2K 1440x2560, 90.4 MB, decodes
clean. The packed .blend is 1080x1920, 60 fps, frames 1-4843, VO strip at f19, CPU compositor.
Files: ESC-003_v203_60fps.blend, ESC-003_v203_preview.mp4, ESC-003_v203_2K.mp4, ESC-003_v203_VO.mp3, LUT, README/SETTINGS/CREDITS.
Known and accepted: a brief top-down view of the wall and river at 0:23.2-0:23.6, and the subway shot (0:10-0:11) is seen from behind MAIN.
Nothing was sent to the client. No paid renders.

## Dec 24 (afternoon): v204 DONE (report to the director)
Every item from the v203 review is fixed. I watched every frame of each re-rendered range and every 6th frame of the final MP4 from start to finish.
1. Cyan outlines: the compositor rims on the submerged cars (0:33.75), the survey pole and the depth gauge (0:35.25) are removed. Re-rendered 0:29.7-0:36.5.
2. Pools 1:03.5-1:09.75: the 8 pools now form an avenue behind MAIN. He is large in the foreground, three-quarter to the camera, seated in the boat, and
   turns his head to the pools and reacts (eyes wide, jaw drop, talk, surprise, resigned) while "+20,000,000 L" counts up above them. Re-rendered 1:02.6-1:10.1.
3. Aerial 0:15.75-0:23.5: the camera stays on MAIN at the street until 0:18.6 for his reaction (looks around, hands to hips, determined face). Then about 3 s of crane
   (straight up the street canyon) and fly-over to the rising wall. It comes in along the wall top (city, river and the 500 m label in frame) and lands on MAIN at the
   walkway with the Da Kras sign from 0:22. No blank wall face, no top-down wall. Re-rendered 0:15.1-0:24.2.
SFX moved with the new camera. Audio peak -6.2 dB, preview 82.7 s, style_check 5/5. Hook, sky, end card on MAIN: unchanged.
Files: ESC-003_v204_60fps.blend (packed, 62.0 MB, frames 1-4843, VO at f19), ESC-003_v204_preview.mp4, ESC-003_v204_2K.mp4 (1440x2560, 90.6 MB, decodes clean), VO, LUT.
Nothing was sent to the client. No paid renders.
