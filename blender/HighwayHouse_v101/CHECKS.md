# HighwayHouse_v101: checks and review record

**Preview.** `preview/HighwayHouse_v101_preview_540x960_30fps.mp4` (42.9 s, every 2nd film frame, VO + library SFX, preview-only captions, **no frame stamp**).
It was rendered with Cycles at 8 spp + OIDN from the delivered scene and watched start to finish on all 26 contact pages.

**Provenance.** The preview is spliced from ranges rendered while fixes landed. Each range comes either from the final file or from a build that differs from it only outside that range.
- S2 (frame 301), S3/S4 (681), S5 (1001), S6 (1301), S7 (1501) and S8 (1801): spot frames re-rendered from the final file match the preview. Mean difference is 0.03–1.65/255, which is render noise.
- S1, the S4 aerial end, S9 and S10: rendered from the final file.
- The 0.5 s tail (2545–2574) was rendered from the final file. Frames 2401 and 2541 re-rendered from that file are pixel-identical (difference 0.0).
- The frame-number stamp the preview script burned in was removed from the frames with an 84×20 px fill at the bottom-left edge, so it does not reach the action or the captions. `scripts/preview_540.py` now has the stamp off.

## Gates
| Check | Result |
|---|---|
| `style/style_check.py` on the preview | **PASS 5/5**: saturation 0.44, vivid 35 %, contrast 0.213, highlights 4.4 %, cool blue in 64 % of frames |
| Body checks (`scripts/04_checks.py`, step 6, ports clip_scan/limb_check/body_prop_cross to these rigs) | No arm-through-arm hits. Arm-to-torso hits are shoulder and sleeve seam vertices (see below). Seat contact on the kitchen chair (29 vertices, intended). A one-frame brush of Leo's left side against the open door leaf at 517, not visible in the preview. |
| Package | Opens in factory-startup Blender 5.2.2, frames 1–2543, 10 camera markers, every image and the sound packed, 88 MB |

Arm-to-torso hits in detail:
- **Benny:** a constant baseline of about 307–323 hits that is the same in his rest pose. His arms are fused to the suit in the source mesh, so this is not a pose fault.
- **Leo:** about 10–60 vertices at the sleeve/armpit seam. Close renders show no visible penetration.

## Faults fixed after watching the moving preview
- **S3:** Leo slid sideways (a linear key on location), and the door leaf swung out onto the porch. The door is now open inward and Leo walks into the doorway.
- **Foot IK drift between shots:** Leo's leg rose through all of S7 and the end of S9. Every channel is now held at each shot cut.
- **Arms:** they were rotated into the thighs by an inward-abduction sign error. The seated hands hovered (they now rest on the table), the chair was turned backwards, and the dish rack hid Leo.
- **S4:** the crane had empty dirt frames and a lens blocker from the excavator.
- **S6:** the gesture folded across his belly (it now opens toward the house), Leo was cropped, and fence pickets blocked the lens.
- **S7:** no traffic was visible. It is restaged from the house side, with the first car arriving on "traffic", then a stream and the DA KRAS FILMS truck.
- **S8:** reframed so the window, truck logo, frame and Leo are all in shot.
- **S9:** the service-road asphalt was stretched, and Leo was too small in frame.
- **S10:** the crane-up passed through empty grass. It now swings straight onto the ring.

## Director review fixes (Dec 17, 00:25 review)
- **S5 tunnel walk:** shallower crouch with a longer planted stride and relaxed arm swing, framed waist-up from the front (45 mm), so the knees are out of frame. A camera bake bug (the camera drifted ahead of Leo) is fixed. The tunnel point lights sat at head height and made his head glow; during S5 only they move to the side wall, so S9 is unchanged. Footstep SFX are re-synced to the new foot plants.
- **S8 kitchen:** Leo sits in front of the window, so the DA KRAS FILMS truck passes behind him, the picture frame is on the wall beside him (his head turns to it as it falls) and the floor is real wood planks (Poly Haven `wood_floor`, CC0). Tighter framing, less ceiling.
- Only S5 (917–1213) and S8 (1647–1889) were re-rendered, from the final file. The final file differs from the earlier builds only inside those two ranges.

## Known limits (not faults the checks flag)
- Faces are the fixed Tripo expression. Emotion is staged with head angle, posture and framing.
- Leo in the car (S10) is hard to see: the hatchback has dark glass and a minimal interior, so the "looks back" beat reads mainly from S9.
- About 0.1 s of sky during the S5 swing to the house and about 0.2 s of grass slope during the S10 turn. Both are under the 0.25 s limit.
- The SFX are now real CC0 recordings from the studio library. They were trimmed to their hits automatically and were not listened to by a person here, so give them a listen.
- The walks are procedural keys with planted feet (no mocap is available offline here). In S5 Leo is backlit and darker as he nears the bright pipe exit.
