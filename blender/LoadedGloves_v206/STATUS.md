# C33 LoadedGloves v206: STATUS

## 19:10 UTC: director full audit (10 points) + client rules Dec 28 (no rings, story order, no end card); render running
Built from v204/v205 (both untouched). Fixes:
1. MAIN's close-ups (became suspicious / because his son's, it felt wrong, unusually damaged, father was watching): medium
   close-ups at 50-65 mm (were 30-46 mm at 0.3-0.5 m).
2. Ropes across MAIN's face at the apron: every apron shot is now from his side, between the apron edge and the ropes.
3. "The glove was far thinner": MAIN at the officials' table holding and squeezing the glove (1146-1204), a 1 s ghost-glove
   comparison insert (1205-1264), his face reacting (1265-1315).
4. "Small holes": holes macro cut to 0.45 s + MAIN's face reacting (1465-1489).
5. BANNED ring removed (client: no circles); the hooked gloves' own outline glows neon while the VO names them, 0.3 s fades.
6. Cross-section stretch broken into beats of 2 s or less: cutaway 2447-2566, trainer's head drop with clasped hands 2567-2626,
   plaster cutaway 2627-2705.
7. Trainer in the cell: hands clasp between his knees, head drops (2160-2290).
8. Ending: father and son in the corner, camera pushing in, the son lifts his head to his father (2706-2825); no end card;
   one small CC-BY line over the last 2 s.
9. MAIN's hair: dark matte material in every shot.
10. Audio remixed (glove-flight whoosh removed, squeeze/cut cues added): peak -6.74 dB, 4 kHz highpass mean -45.3 dB.
Story order checked by projecting each character's head into the camera (within 14 m) on every 6th frame: nobody appears
before the VO introduces them (the trainer only from the cell shot, 35.3 s).
Re-render: 874 preview frames (every shot with a change or with MAIN's hair in it); ETA ~22:40 UTC.

## 20:29 UTC (hourly)
- 772/1413 preview frames valid. The son's strand hair now renders only in his shots (keyed visibility; it was being rebuilt in
  every frame). Measured ~32 s/frame per worker on MAIN shots, ~43 s with the son's hair; ~3.3 frames/min overall. ETA ~01:30 UTC.
- Watched so far (f343-459, f1889-1957): apron shots clear of the ropes, 50-65 mm, MAIN's hair dark. Clean.

## 21:20 UTC (hourly)
- 969/1413 preview frames valid (~4 frames/min now). Watched f343-606, f1889-1957, f2053-2173: clean. ETA ~23:30 UTC.

## 21:50 UTC (hourly)
- 1126/1413 preview frames valid (~5 frames/min). Watched f343-960, f1889-1957, f2053-2420: clean. ETA ~23:30 UTC.

## 22:40 UTC (hourly)
- 1309/1413 preview frames valid. Caught while watching: in the new "it felt wrong" close-up (f1101-1145) something in the ring
  wiped across his face; reframed from his left, outside the ropes, aimed at his head (checked on stills); those 23 frames
  re-render after the main pass. Watched f1146-1340 (glove squeeze, 1 s ghost insert, his reaction) and f2447-2566: clean.
  ETA ~00:15 UTC.

## 23:26 UTC: v206 complete, pushed (director review pending)
- All 1413 preview frames rendered on the final film and watched; 4 fps checklist pass on the assembled preview: clean.
  Blank-frame scan 0. Audio peak -6.76 dB, 4 kHz highpass mean -45.3 dB. No end card; small credit line over the last 2 s.
- Package 94.1 MB, md5 3b512cf1c6680e0c2939ce1cb0faa18e; factory-startup re-render vs preview RMSE 1.2-3.8 %. 2K 85.5 MB.
- The director session could not be messaged from here (platform refusal); this log is the report. Nothing sent to the client.
