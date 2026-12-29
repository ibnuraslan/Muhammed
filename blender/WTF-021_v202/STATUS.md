# WTF-021_v202: build status (from v201, director full audit + client rules of Dec 28)

## 10:05–10:55 UTC Dec 29
- Read the director's audit (8 points), the client rule on end cards/credits and blender/briefs/MASTER_CHECKLIST.md (Dec 28).
- Changes (all in `scripts/`):
  1. Hair near-black: Main_Hair albedo × 0.22 (HueSat value), sheen 0.12, specular 0.32.
  2. Logos removed: no sticker on the laptop lid, plain array label.
  3. Exposure −0.15 → −1.62 EV (mean luma ≈ 105 on the check sheet, p2 ≈ 20: real blacks).
  4. Physics: the bead never leaves the space above the array; bead 1.2 → 2.6 cm. Cameras moved to MAIN's right side so
     the bead column (with the array under it) sits beside him, never in front of his body; the ruler moved behind the array.
  5. 5.4–7.0 s: open hands either side of the bead, 15 cm away, palms facing it, following it as it drifts (no contact).
  6. Obstacle beat: the bead comes down to 10 cm above the block, directly behind it; higher cameras so the block, the bead and
     the rings bending around the block read above the rail.
  7. Waves: rings only on the VO lines about the waves/beam (8.2–16.6, 17.0–19.3, 27.3–32.6 s), lower alpha; node discs only
     12.4–16.8 and 30.45 s →; no pulse rings, no ripple on the grid. Highlights = neon outline of the subject's own silhouette
     (inverted-hull shell), fade 0.3 s, only while named: bead ("ball", "object", "objects" ×2), array ("speakers"),
     block ("obstacles", "obstruction").
  8. Ending: push-in on MAIN while the bead drifts; credit = one small line (0.008×H, white 55 %, soft shadow, 60 px from the
     bottom) over the last 2 s only. No end card.
  Also: face close-ups at 50 mm; right palm on the bench 25–30 s; audio 4 kHz high-pass mean −43.2 dB, peak −7.0 dB.
- Split render: this session (1–518) + 3 helper sessions (519–1036, 1037–1554, 1555–2070; near-lossless H.264 segments for
  the repo quota). One own-range fault (2.3–3.4 s bead over his typing hand) re-framed before the range was finished.

## 11:00–13:10 UTC — review of every range, targeted fixes (each re-rendered only over its changed span; spans checked bone-for-bone and camera-for-camera against the previous build)
1. 2.3–3.4 s: the bead sat over his typing hand → camera low behind the array, bead in clear air.
2. 5.4–7.0 s: palms on either side read as holding the bead → both open palms on his side, 13 cm away.
3. 7.4–12 s: his right palm on the bench put his forearm behind the bead → right arm relaxed.
4. 8.1–8.7 s and 13.8–15.6 s: headless torso in the background → cameras from his left; the ruler hidden 13.45–15.6 s
   (off screen at both switch points) so it never crosses the lens.
5. 10.8–12.2 s: rail bar filling the frame, forehead cut → re-framed with his face.
6. 15.4–16.6 s: torso-only pass on the way to his face → intermediate key keeps his head in frame.
7. 27.6–34.5 s: forehead cut, bead hidden behind the laptop → front-right three-quarter (bead + MAIN), push-in ending.
- Draft cut (all segments): mean luma 105.6, p2 18 (real blacks), clip 0 %, colourfulness 67.6; audio peak −7.0 dB,
  4 kHz high-pass mean −43.2 dB.
