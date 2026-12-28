# WTF-005_v202: build status log (director full audit, Dec 28 2026)
Branch `claude/wtf-005-v201` (folder v202; v201 is kept as delivered). Nothing sent to the client. No paid renders.

## 19:10 UTC Dec 28: v202 built from v201 with every audit item + MASTER_CHECKLIST (claude/beautiful-ptolemy-c5vrcq)
1. Label pills removed (MOTHER/BABY/GRANDBABY). Each generation's OWN outline glows neon in its own colour on its VO word
   (shell material reads a keyed per-object `glow`, 14-frame fades): baby on "smaller version" f140 and "baby" f356, the new
   grandbaby f620, all three staggered on "three generations" f800/818/836, mother on "the mother's body" f1149, all babies on
   "babies" f1275, the grandbabies on "babies of their own" f1376, recap on mother B f1470/1480/1490.
2. All rings removed (yellow/pink circles and the big white ring).
3. 2.0–10.5 s now intercuts MAIN in beats ≤ 2 s: micro f122–228 → MAIN leaning in, eyes widening (f229–316, 65 mm) → micro f317–438 →
   MAIN pulls back and glances at the monitor (f439–528) → micro close push on the division/grandbaby f529–646.
4. MAIN's hair darkened to near-black (base multiply #1e1813, no sheen, lower specular, weaker green monitor light).
5. No logo overlay, no end card. 6. Ending: MAIN back at the eyepieces, then he looks from the microscope to the monitor, camera moving;
   only the small one-line CC-BY credit (0.008×H, white 55 %, soft shadow, ~60 px from the bottom) over the last 2 s.
7. S4 (f647–791): he adjusts the focus at the eyepieces, then straightens up in surprise (jaw drop on "scientists") and points.
- Monitor feed stills re-rendered without tags (nested, crowding, all-three-glowing on "grandmother").
- SFX: tag ticks removed; knob clicks and cut whooshes added for the new beats (39 cues, peak −7.6 dBFS).
- Full preview render split: range 1 here, range 2 helper (started), ranges 3–4 helpers (start refused by a session limit, retrying).

## 21:50 UTC Dec 28: v202 preview done and watched
- Full preview rendered with the split protocol: ranges 1 and 4 here, ranges 2 and 3 by one helper (its other two starts were refused by a session limit).
- `WTF-005_v202_preview_540.mp4` (29.0 s, 870 frames, VO + SFX + captions) and `WTF-005_v202_preview_2K.mp4` (1440×2560, CRF 24, 28 MB:
  GitHub warned that the repo is near its size quota). Segments stay local except the helper's.
- Watched the full preview at 4 fps against MASTER_CHECKLIST:
  - **Hook:** 2 s of MAIN with a push-in.
  - **No screen holds** of more than 1 s (the monitor is in the room).
  - **MAIN:** in 6 beats, hair near-black, faces readable, no static holds (S4 now: focus, then a surprised look-up).
  - **No tags or rings:** only the generation glows on their words.
  - **Micro-only stretches:** none over 2 s except where the colony is the moving story beat (S5, burst/release).
  - **Ending:** on MAIN, from the microscope to the monitor, camera moving.
  - **Credits:** no logo, no end card; the small one-line credit over the last 2 s.
- Checks:
  - Style gate **PASS 5/5**.
  - Audio peak −7.6 dBFS, 4 kHz highpass mean −42.0 dB.
  - Limb check (every 6th frame): **0 hits**.
  - Package md5 b946e31c95c34968abc78fdb2f399059 (28.4 MB).
- Open for review: the S10 laugh opens the jaw (lower teeth show briefly, f1570–1630).
