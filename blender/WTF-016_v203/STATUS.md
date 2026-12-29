# WTF-016_v203: build status log
Branch `claude/wtf-016-v201`. Nothing has been sent to the client. No paid renders. v201/v202 untouched.

## Inputs
- CLIENT RULE (Dec 28): no logo card, no end card, no white box, no 'DA KRAS FILMS' title, ever; the film ends on the final action shot;
  CC-BY credit = ONE small line (0.008×H, white 55 %, soft shadow, ~60 px from the bottom) over the last 2 s of that shot only.
- DIRECTOR FULL AUDIT (12 points) + `blender/briefs/MASTER_CHECKLIST.md` (branch claude/beautiful-ptolemy-c5vrcq).

## What changed (audit point → v203)
1. Hook: the family (MAIN, both daughters, the son) walks in through the door with two trolley suitcases; IK walk with planted feet,
   wheels on the floor; the camera dollies back with them (S1 f1–193). Footsteps cued at the measured foot plants + wheel rolls.
2. DA KRAS FILMS plaque, doormat logo and the vintage suitcase removed. No logo anywhere.
3. All rings removed (yellow rings, red rings, the swim ring and the foam rings). Highlights = neon outline on the person's own
   silhouette: in the print (glow from a mask render of that person) and live (view-facing rim emission added to their own materials),
   only while the VO names them, ~0.3 s fades.
4. Push into the print until the swimmer is clearly MAIN, then a match-cut to the live beach: young MAIN's face (moustache, near-black hair),
   same yellow shirt as today (S3a/S3b), then MAIN today (S3c).
5. Both daughters (WOMAN + the coral-shirt sister) lean in close to the photo, medium profile shot with the photo in frame (S4), laugh (S7b).
6. The son: in the room (S6, close) and recognisable in the photo/live beach (S5a outline, S5b close).
7. MAIN raises the phone to his ear (S8); cut to the owner (OLDER) answering in his study (S9).
8. The photographer (SECOND) flies the drone from the beach, RC in both hands (S10a); the drone over the beach (S10b).
9. The owner hangs/levels the print in an empty rental (S11), hands on the frame.
10. Flat HUD removed: over the photographer's shoulder onto the RC screen in his hands, shutter flash on "captured" (S12).
11. The house exterior (S15), then MAIN's realisation (S16a) and the daughters looking from the photo to each other (S16b).
12. No logo/end card: the film ends on the family in front of the photo with the camera pulling back; only the small credit line 35.0–37.0 s.

## Checks
- Package: 91.5 MB (md5 71dbadd8641175d51001ea476777f217); everything packed; opens with --factory-startup; f1–2220, 1080×1920, 60 fps.
  Size pass (`scripts/slim.py`): 9 cast figures did not fit under 95 MB → dense meshes that are never framed closely decimated (UV/weights kept),
  shoulder correctives dropped on all figures (MAIN never had working ones), identical meshes shared with object-linked materials;
  the son's mesh and young MAIN (face close-ups) kept at full / 60 % density. Verified in stills rendered from the package.
- Audio: peak −6.6 dBFS; SFX far under the VO (SFX-only mean −43 dB vs VO −23 dB); 4 kHz high-pass mean −45 dB; visible sources only.
- Motion proxy (270×480, every 4th frame, all 2220 frames) watched start to finish (11 contact pages), then fixed: OLDER's free arm reached
  sideways in S9 (IK influence ramp), decimation broke the son's face UVs (kid mesh now undecimated), shared meshes had swapped materials
  (coral shirt / outline / teal trolley lost), S4/S7b camera behind the daughters, S10a framed sky only, S10b empty sea + sun glare,
  S12 RC screen too small, S13 drone POV nearly static, S14/S16b wide shots too similar → S14 push-in on MAIN, S16b pull-back reveal.

## Render + review (Dec 29, 12:47–14:20 UTC)
- Split render: 4 helper sessions (A 1–443, B 445–887, C 889–1331, D 1333–1775; A and C hit their disk allowance once and resumed from
  their saved frames) + this session (E 1777–2220). After watching E, the last move was widened so the coral-shirt daughter is in the
  final frame (audit point 12): package rebuilt (only S16b camera keys differ; frames elsewhere verified pixel-identical), f2041–2220
  re-rendered and spliced. Final package md5 71dbadd8641175d51001ea476777f217 (91.5 MB).
- **Watched every frame**: contact pages of all 1110 preview frames (5 segments × 5 pages) + the assembled 540 at 2 fps with captions and
  grade + the credit line at full 2K size. Previews: `WTF-016_v203_preview_540.mp4` (540×960, 37.0 s) and `WTF-016_v203_preview_2K.mp4`
  (1440×2560, 37.0 s, 60.8 MB).
- Style gate: the old assembly grade scored 3/5 on this film (saturation 0.293, contrast 0.182) → grade raised to
  `eq=contrast=1.36:saturation=1.75:gamma=0.86` → **PASS 5/5** on both previews (checked for clipping by eye).
- Audio peak −6.3 dBFS in the AAC previews (−6.6 in mix.wav). Captions end 35.22 s; the credit line runs 35.0–37.0 s at the bottom (no overlap).
- Limb check on the package (every 12th frame, in frustum; props PhoneM/PhoneO/RC/CanvasFrame): MAIN 0, WOMAN 0, second daughter 0,
  SECOND 0; OLDER 6 sampled frames f1201–1261 (`R_arm>torso`, 100–200 upper-arm vertices sinking into the bulky cardigan at the armpit
  while the phone is at his ear). Not visible in any rendered frame of S9 (watched); noted for the director.
- **Open items for the director's review**: (1) MAIN's phone reads as a thin dark bar while it is raised (edge-on) in S8;
  (2) a small sleeve fold on MAIN's raised shoulder in S8; (3) S2 is a 3 s slow push over MAIN's shoulder onto the print (back of his head);
  (4) S10a: the photographer stands with the RC, the drone itself is seen in S10b, not in his shot; (5) the outline in the print shots
  (S3a/S5a) is a soft glow band about 1/40 of the frame wide.
- Nothing sent to the client. No paid renders.
