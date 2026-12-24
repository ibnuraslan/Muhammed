# C26 MosquitoPrinter v203 status

## Dec 24 2026: v203 build (director review of v202: FAIL)
Fixes in progress:
1. Audio: SFX another 3 dB down (-6 dB vs v201 cue levels), lab clicks at 0:01.6-0:02 lowered further, peak limited to -6.5 dBFS
   (measured -6.4 dB after AAC). 4 kHz band at 0:02 now -39 dB (v202: -36 dB), loudest 0.5 s window -36 dB (v202: -33 dB).
2. Mid-film credit line removed; new 2 s end card (frames 2191-2310) with all credits.
3. S12 (0:31.2-0:33.2) merged into one continuous push on the whole mosquito on the leaf (no empty line / lone nozzle frames),
   deeper focus so no soft leg crosses the lens.
4. Ending: 13c is now a push-in on MAIN and the woman (she stands closer), then the end card.
Range re-render: 167 preview frames (S12, 13c, end card) at ~32 s/frame per worker, 3 workers, ETA ~30 min.
