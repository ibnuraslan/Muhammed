# ESC-001 v203 "Print Every Email Sent in One Day" (v202 + dark-brown hair in the final desk shots)

**v203 change (director review of v202):** MAIN's hair read grey/silver in the final REPLY/desk shots and on the end card. From the desk cut
(VO f3191, 53.2 s) to the end, the hair albedo is multiplied by a warm dark brown and its sheen and specular are lowered, so it reads dark brown
like the rest of the film. Only those 92 preview frames were re-rendered; the first 48 s of the preview are bit-identical to v202.

v201 and v202 are untouched. The v202 fixes below are carried over. Every other frame is identical to v201: a per-frame
state diff of camera, character root, 10 bones, face keys and shutter found 505 changed preview frames, and only those were re-rendered.

## Director review of v201 → fixes (carried over from v202) (times are v203 preview times)
| Note | Fix |
|---|---|
| ~6 s truck field with no character | The yard aerial now lasts ~1.5 s (15.5–17.0 s), then cuts to MAIN at the dock looking up and out in awe (17.1–18.0 s) |
| Near-empty frames: tiny trucks on the floor | The ground-level miniature road (21.2–22.5 s) frames MAIN crouched by the DC pin, head to toe, with the convoy at his feet |
| Near-empty "it could stretch" | The camera is in front of MAIN from the start of the walk (25.0 s on): his face, the truck line and the trail |
| Static ending under the credit line | Slow push-in on MAIN at the desk from 54.5 s, and the 2 s credit end card zooms in slowly (no frozen frames) |
| Heavy blur at 0:08–0:10.75 | Shot-join whips cut from 8 to 2 frames; motion-blur shutter 0.5 → 0.18 over the fast desk/tower/pallet-bay moves |

## Files
| File | What |
|---|---|
| `ESC-001_v203_60fps.blend` | RenderStreet package, everything packed (VO strip included), opens with `--factory-startup`; frames **1–3374** |
| `ESC-001_v203_preview.mp4` | 540×960 30 fps with VO, SFX, captions and the 2 s credit end card (58.2 s). Watched start to finish |
| `ESC-001_v203_2K.mp4` | 1440×2560 version of the same preview (lanczos upscale of the 540 render + sharpen; not a native 2K render) |
| `ESC-001_v203_VO.mp3` | the client VO |
| SETTINGS.md / CREDITS.md / TIMING.md / STATUS.md | render settings / asset credits / beat timing / build log |

## Checks (on the exact packed file / delivered preview)
- Watched the delivered preview start to finish as contact pages (699 frames at 12 fps, captions burned in).
- style_check: PASS 5/5. Audio: peak −6.0 dBFS, no constant bed (unchanged from v201).
- Rig limb check (every 6th frame, 563 frames): 3 frames, all intended contacts: the fingertip on the pedestal top during the
  button press (f1183) and the fingers on the chair armrests as he stands (f2365–2371). Seating and posture rules hold.
- All director rules from v201 still apply: no glowing outlines, aqua cloudless sky, credit only on the end card, dynamic push-in hook.
- Full-res render check: the render settings and scene are unchanged from v201, whose 3 test frames passed (see the v201 README).
