# Reference breakdown: "Earring back buried in the earlobe" (competitor, 12M views)
File: `EarringBuried_competitor_12M.mp4`: 23.55 s, 720×1280, 30 fps, H.264, HE-AAC stereo 48 kHz.
Method: 4 fps contact sheets (0.25 s per tile, 94 tiles) cross-checked against the 2 fps sheet. Colour was measured on
8 downscaled frames (Python/PIL HSV). Scene detection ran at thresholds 0.25 and 0.08, plus silencedetect and volumedetect.
Whisper is NOT installed in this container, so the transcript comes from the burned-in captions, which are word-for-word
2–3 word groups covering the whole film. It has not been verified by ear: run whisper in a session that has it before the VO is locked.

## 1. Transcript (from the captions, with the caption on-screen times)
> The back of your earring can get buried inside your earlobe, even though it's much wider than the hole.
> You see, if you slide it too far up the post, it pinches your earlobe between the back and the stud.
> And over time, that pressure can break the skin, letting the back sink in.
> As your earlobe swells, it can cover the two gold loops on the back.
> And when you take the stud out, the whole back can stay buried under your skin.

Corrections to the director's 2 fps reconstruction: the line is "**even though it's** much wider than the hole" (not
"It's much wider…"), and "**take the** stud out" (not "pull the"). There are 66 words in 23.5 s, about 2.8 words/s (fast and dense).

| Caption | on (s) | Caption | on (s) |
|---|---|---|---|
| The back | 0.00 | it pinches | 8.25 |
| of your earring | 0.50 | your earlobe | 8.75 |
| can get | 1.00 | between the back | 9.25 |
| buried inside | 1.50 | and the stud | 10.00 |
| your earlobe | 2.25 | And over time | 11.00 |
| even though it's | 3.25 | that pressure | 12.00 |
| much wider | 3.75 | can break | 12.50 |
| than the hole | 4.25 | the skin | 13.00 |
| You see | 5.50 | letting the back | 14.00 |
| if you | 6.00 | sink in | 14.50 |
| slide it | 6.25 | As your | 15.75 |
| too far | 6.75 | earlobe swells | 16.00 |
| up the post | 7.25 | it can cover | 17.00 |
| | | the two | 17.50 |
| | | gold loops | 18.00 |
| | | on the back | 18.50 |
| | | And when you | 19.50 |
| | | take the | 19.75 |
| | | stud out | 20.00 |
| | | the whole back | 21.00 |
| | | can stay buried | 21.75 |
| | | under your skin | 22.50–23.55 |

Audio: mean −17.0 dB, peak −3.8 dB. silencedetect (−35 dB, 0.12 s) finds no silences, so a music or ambience bed runs
under the whole VO. There are no audible SFX gaps to measure.

## 2. Shot-by-shot
"Cut" means a hard cut that scene detection found. Everything else is a continuous move, a peel wipe or a soft match.
Scene detection (thr 0.08) finds **only 2 hard cuts: 3.27 s and 19.50 s**. Everything else is camera motion inside one
continuous space, the peel wipe or a quick re-angle that the eye reads as motion, not a cut.

| # | Time (s) | View | Camera | Device / deformation | Caption |
|---|---|---|---|---|---|
| 1 | 0.00–0.75 | Side profile of the lobe, front stud (blue gem) frame-left, back frame-right, hair hanging below | slow push-in, slight orbit | **Yellow glow outline on the back** pops on at about 0.25 s (holds about 0.5 s) | The back / of your earring |
| 2 | 0.75–3.25 | Rear of the lobe, dead-on at the piercing, back filling about 20% of the frame | whip-orbit 90° to behind, then a steady push-in (about 1.6× over 2.5 s) | Glow fades over 0.3 s. **The back sinks**: the skin crater closes from a wide pit to a pinhole, with radial pucker wrinkles and a red inflamed halo; only the post tip is left at 3.0 s | can get / buried inside / your earlobe |
| 3 | 3.27–4.75 | CUT to a side profile, lobe in **cross-section** (front half cut away), post running horizontally | slow push and tilt | Cross-section: pink dermis rim, granular dermal papillae, yellow-orange fat globules, red branching vessels. The back sits outside, at its normal width, to show "wider than the hole" | even though it's / much wider / than the hole |
| 4 | 4.75–5.25 | same | drift | **Peel-close**: the skin wipes diagonally from lower-left over the section, like a flap closing | than the hole |
| 5 | 5.25–7.75 | 3/4 rear, the back pressed onto the skin | orbit about 40° plus a push to a near-frontal view of the back | **Pressure rings**: concentric ripple dimples spread out around the back as it slides up the post | You see / if you / slide it / too far / up the post |
| 6 | 7.75–10.0 | Wide side profile: the whole lobe, gem stud left, back right | pull-back and slight orbit (opens the frame for "between") | The lobe is squeezed between the two parts | it pinches / your earlobe / between the back |
| 7 | 10.0–11.0 | same, slight push to frame-left | push toward the stud | **Glow outline on the stud** (about 0.75 s) | and the stud |
| 8 | 11.0–11.5 | same | push | **Peel-open**: a diagonal wipe from lower-left peels the skin off to reveal the section | And over time |
| 9 | 11.5–14.0 | Cross-section, full lobe | slow push, slight orbit left | Pressure: the back presses into the rim | that pressure / can break / the skin |
| 10 | 14.0–15.75 | Cross-section | small pan | **Glow outline on the back** (14.25–15.0). **The back translates INTO the section** (about 8 px/frame) and the dermis rim deforms | letting the back / sink in |
| 11 | 15.75–16.25 | Cross-section to skin | push | **Peel-close** with a diagonal wipe from lower-left | As your / earlobe swells |
| 12 | 16.25–19.25 | Rear macro of the piercing (like shot 2) | push-in, slight roll | **Swelling**: a red halo grows and the crater closes over the two gold loops until only a tiny stub is left | it can cover / the two / gold loops / on the back |
| 13 | 18.75–19.5 | pull-out to a side profile | fast pull-back and orbit | context reset | on the back |
| 14 | 19.5–23.55 | CUT to the cross-section, the back fully enclosed in a red-brown pocket inside the dermis | slow push-in (about 1.3×) and slight orbit | **The stud withdraws** to frame-left (20.0–21.0, the post slides out of the section). The back is left inside its pocket, a 'trapped' read, with no outline. The film ends on the hold-and-push | And when you … under your skin |

**Camera-change cadence:** the camera is never static. A new framing or major move direction comes at 0.75, 3.27, 4.75,
5.25, 7.75, 10.0, 11.0, 14.0, 15.75, 16.25, 18.75 and 19.5 s, so **12 changes in 23.5 s = one every ≈1.9 s on average**
(median gap 1.0 s, shortest 0.5 s). Inside each segment there is a constant push or drift (about 5–15% scale change per second).
The client hears this as "changes every half second": the peel wipes, the outline pops and the deformation make the
change of state about **every 0.5–0.75 s**, even when the framing only drifts.

**Highlight devices:** (a) a yellow (#F5F020-ish) emissive outline plus inner glow on the subject object, 3 times,
each 0.5–0.9 s, popping on in 2–3 frames and fading in about 6. (b) The cross-section "peel": a diagonal hard-edged wipe from lower-left,
used 4 times (2 opens, 2 closes, about 0.5 s each). The skin side reads as a flap sweeping across.

**Deformation beats:** 0.75–3.25 (sink and close), 5.25–7.75 (pressure rings), 14.0–15.75 (sink in the section),
16.25–19.25 (swell over the loops).

## 3. Colour (measured)
| t (s) | mean S | mean V | backdrop teal (avg) | teal % of frame | skin (avg, lit) |
|---|---|---|---|---|---|
| 0.3 | 0.58 | 0.62 | #2D707D | 14 | #CE8A67 |
| 2.0 | 0.62 | 0.73 | #518F96 | 2 | #D57B5A |
| 5.5 | 0.64 | 0.56 | #1C6070 | 22 | #A56544 |
| 7.0 | 0.64 | 0.64 | #296E76 | 13 | #CD7F59 |
| 9.0 | 0.59 | 0.57 | #2C6F7C | 13 | #C3815F |
| 12.5 | 0.63 | 0.63 | #2B6F7D | 19 | #CC7554 |
| 17.0 | 0.61 | 0.65 | #185E69 | 18 | #CB7F5C |
| 22.0 | 0.67 | 0.59 | #236875 | 22 | #CA6E4F |
Median: **S ≈ 0.62, V ≈ 0.63**. The backdrop is a **dark desaturated teal, about #2B6F7B** (it glows lighter near the subject, about #518F96).
Skin hue is about 18–22° (warm orange-peach, #CC7F5C), going redder (#D0705A) in the inflamed halo. Gold reads #E0A030 to #FFD060.
Cross-section: dermis #E85A70, fat globules #F5B060, vessels #B02030.

## 4. Why it works (principles)
- One object, one question ("how can something wider than the hole get inside?"). Every shot is about that object.
- The x-ray peel answers the hidden half of the question, and it returns at the climax (the back trapped in its pocket).
- The outline says "this word = this object" at the exact syllable.
- Deformation is the drama: skin slowly closing over metal is uncomfortable and holds the eye (the "can't look away" factor) without any gore.
- Macro scale makes a 1 cm subject fill a phone screen; pores and wrinkles sell the realism.

## 5. Do NOT copy
The exact blue-gem stud design, the exact cross-section illustration layout (left-cut lobe, papillae dots on the right rim) and
the exact wipe angle and shot order. We keep the structure and the facts, and redesign the look.
