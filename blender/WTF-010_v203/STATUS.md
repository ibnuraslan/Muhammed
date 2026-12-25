# WTF-010_v203 build status (earlier logs: ../WTF-010_v201/STATUS.md, ../WTF-010_v202/STATUS.md)

## 02:55 UTC Dec 25: director review of v202 = FAIL
1. Eyes read blank white with tiny pupils. Fix: bigger, warmer iris in the procedural eye ramp. Checked on close, medium and wide frames.
2. Torso-only framings at 15-15.75, 17.5-18, 19.25-19.75 and 22.75-25 s.
   - B7 push-in: steep top-down onto the dish.
   - Tweezers: side macro from -X, hand out of frame.
   - B10-to-tank: a hard reframe instead of the torso sweep.
   - At 15-15.75 s and 17.5-18 s the v202 frames show the strips with the microscope behind, and MAIN's whole head (looking down at the
     dish); no torso-only frame was found there.
3. The robot was a speck at 28.25-30 s. Fix: a close top view that follows the robot.
4. End card: 2 s card with the logo and credits (all CC0; no CC-BY assets exist in this film).
- Re-render of 597 preview frames started 02:53 (3 workers x 2 threads).
- 03:55: eye coat 1.0 -> 0.15 and iris x0.75 (at medium distance the coat reflected the aqua walls over the iris). Face frames re-queued; 481 frames left.

## 06:55 UTC: v203 DONE and WATCHED
- Re-rendered: every frame showing MAIN's head (eye fix) plus every frame whose camera changed (camera diff against the previous build).
  The rest is the watched v202 render.
- Extra transition fixes found while watching the first v203 assembly. Each move from MAIN's face to a macro now uses a hard reframe, like
  the director-accepted f1707/1708:
  - f628/629: dish -> MAIN at the microscope
  - f722/723: MAIN -> dish
  - f1155/1156: MAIN -> top-down
  - f1268/1269: dish -> MAIN
  - f1350/1351: MAIN -> dish
  - f1958/1959: strip macro -> MAIN

  The B6 dish shots and the dish views before f629 and f1269 were raised so the bench is behind the strips.
- The last caption now ends at 34.71 s, before the end card (it overlapped the card's first frame in the first assembly).
- Watched: the final MP4 at 0.2 s steps (`checks/preview_contact_*.jpg`) and the eye close-ups (`checks/eye_fix_before_after.jpg`).
- Known, left as is (MAIN's body only in the background, or under 0.25 s):
  - three fast camera whips of ~0.2 s (f85, f385, f973)
  - the dish view at f1351-1380, with his trousers blurred far behind
  - the race shots, with his arm behind the tank glass
- `WTF-010_v203_preview.mp4`: 1103 frames = 34.77 s film + 2 s end card, audio peak -6.1 dB, style_check PASS 4/5.
  `WTF-010_v203_2K.mp4`: 1440x2560. `WTF-010_v203_endcard_1080x1920.png`: the end card for the client's edit.
- Ready for director review. Nothing sent to the client.
