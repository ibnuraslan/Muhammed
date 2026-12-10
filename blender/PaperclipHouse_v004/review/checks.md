# PaperclipHouse_v004: checks on the packed file

Every check below was run on the final package, frames 1–2000. They ran on md5 `9194acde…`. The committed file (md5 `6ba82b0fdb4985adee14bf2b538f9949`) differs from it only in two broken drivers removed from a tool-chest lock. Their values were kept, and a re-render of 15 preview frames from the committed file is pixel-identical (13 frames) or within render noise (2 snow frames, RMSE under 0.2 %). The factory-startup check and the timed test frames below ran on the committed file itself.

| Check | Result |
|---|---|
| **FINGER SCAN** (`scripts/finger_scan.py`, every frame) | **PASS: 0 INSIDE, 0 NEAR.** The only fingertip contact in the film is S02, both hands resting on the counter top (f122–251, 260 hand-frames), at **1.49–1.69 mm** above it. |
| Hand gap (`scripts/hand_gap.py`, every frame) | **0 frames** where two people's hands come within 10 cm of each other |
| Person on screen (`scripts/person_check.py`, every frame) | **PASS.** The longest stretch with no person is **9 frames (0.15 s)**, a white flash. The limit is 42 frames (0.7 s). |
| Logo (`scripts/15_logos.py`, every frame) | The hero's T-shirt print is fully readable on **1,729 frames**, including **f125–247 in S02 (2.05 s straight, front-on and large)**, the S11 and S24 close-ups, and a 2.63 s run in S26. Also readable: the studio panels (S14, S21, S22) and the van side (S13). |
| `pipeline/body_prop_cross.py` (step 3; every P_* prop plus the kitchen counter) | **0 visible crossing frames** |
| `pipeline/clip_scan.py` (step 6) | **0 bad ranges** |
| `pipeline/qa_check.py` (step 6, beats.json) | EMPTY 7, INSIDE 9, CAMJUMP 18, PROPMOVE 4. None is a fault; see below. |
| `pipeline/limb_check.py` (step 2) | ARMBODY 426. None is a visible fault; see below. |

## Finger scan: method
- **Which points count as fingertips.** For every MPFB character and hand, the body is evaluated at render subdivision, which is what the camera sees. The fingertip set is every vertex whose dominant bone group is a distal finger bone (finger1–5-3), so it includes the tips and the pads.
- **What it measures against.** The signed distance runs to every other visible render mesh within 4 cm of the hand:
  - set pieces and props
  - other people's bodies and clothes
  - the character's own clothes

  The sign comes from the surface normal, so a negative value means the fingertip is inside the surface.
- **How a hand-frame is classed:**
  - **INSIDE:** below 0 mm
  - **CONTACT:** 0–3 mm
  - **NEAR:** 3–10 mm
- **v003 result.** The same scan found **779 INSIDE hand-frames**:
  - every handshake (S01, S03, S05, S15, S21, S27): fingers 20–30 mm inside the partner's hand or sleeve
  - S22: the Director's fingers through the clapper and his own jacket
  - S02: the "resting" hands floating 14–16 mm above the counter
- **The fixes,** all in `scripts/11_restage.py`:
  - The handshakes are re-staged as a no-contact deal: the hero gives a thumbs-up and nods, and the partner nods back.
  - The Director cues with a raised pointing hand.
  - The S02 hands are set down onto the counter.
- **Close-up crops.** These cover every hand contact in v004, both S02 hands at f128, f190 and f248, from the film angle and from the side: `finger_scan_S02_closeups.jpg`. The full per-frame data is in `finger_scan.json`.

## qa_check flags (none is a fault)
- **EMPTY 7** (f121, 895, 979, 1345, 1789, 1909): single frames inside a whip pan, where the lens points away from the people by design. `person_check` measures the longest stretch with nobody on screen at 9 frames.
- **INSIDE 9** (f1567–1615): the camera sits inside the sky-blue dome of the S24 explainer stage, by design (same as v003).
- **CAMJUMP 18:** the 18 set-up changes. Each now sits inside a whip pan (same set) or a white flash (new set), at most 10 frames (0.17 s).
- **PROPMOVE 4:** props laid out for the next shot, moved across a set-up change (hidden by the whip or flash). No prop moves on screen without a hand.

## limb_check
- **2-point hits:** the documented shoulder false positive (upperarm points next to the shoulder).
- **3–6-point hits:** only on the raised arms in the S08 keg party (f615–677) and the S28 V-arms reveal (f1945–1999). These are the same deltoid vertices that v003 documented. The watched preview shows every upper arm outside the chest.
- **No hits on the trade thumbs-ups:** the elbow is held clear of the body.
