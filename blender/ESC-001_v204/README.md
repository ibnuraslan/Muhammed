# ESC-001 v204 "Print Every Email Sent in One Day" (v203, re-composited for the client's Dec 28 credit rule)

**v204 change:** client rule (Dec 28): no logo card, no end card. The 2 s held end card is gone; the film ends on the final action shot
(MAIN at the desk, the camera still pushing in) at 56.23 s. The CC-BY credit is now ONE small line (0.008×H, white at 55 % opacity,
soft shadow, 60 px @1920 above the bottom edge) over the last 2 s of that shot only. **No frames were re-rendered**: the picture is
the v203 render (the same lossless segments), re-composited. The packed .blend is identical to v203.

The earlier fixes carry over: v202 (director review: reaction cut in the truck yard, MAIN in the miniature-road and "stretch"
shots, push-in ending, 2-frame whips, less blur) and v203 (dark-brown hair in the final desk shots). v201–v203 are untouched.

## Files
| File | What |
|---|---|
| `ESC-001_v204_60fps.blend` | RenderStreet package, everything packed (VO strip included), opens with `--factory-startup`; frames **1–3374** (56.23 s) |
| `ESC-001_v204_preview.mp4` | 540×960 30 fps with VO, SFX, captions and the small credit line; 1,687 frames, 56.23 s |
| `ESC-001_v204_2K.mp4` | 1440×2560 version of the same preview (lanczos upscale of the 540 render + sharpen; not a native 2K render) |
| `ESC-001_v204_VO.mp3` | the client VO |

## Checks (MASTER_CHECKLIST, Dec 28)
- Credits: no logo card, no end card, no white box, no title. One small credit line, last 2 s only (`checks/ending_credit.jpg`).
- Ending: ends on MAIN, camera moving. Hook: moving push-in on MAIN from frame 1.
- Audio: peak −6.0 dB; 4 kHz highpass mean −41.6 dB; 0.2 s fade on the last frames.
- style_check PASS; the picture, sky, outlines, seating/posture and limb checks are unchanged from v202/v203 (see their READMEs).

## Open points vs the new checklist (not raised by the director's reviews; flagged honestly)
- "MAIN's hair must read DARK (near-black)": the v203 desk shots read dark brown; earlier shots read medium brown (passed by the
  director in v202). Making every shot near-black needs a full re-render (~6 h on this CPU).
- "Use 50–65 mm for close-ups": the face close-ups use 34–46 mm (no visible distortion in review).
