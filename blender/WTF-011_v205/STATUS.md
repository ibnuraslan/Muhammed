# WTF-011_v205: client rule (Dec 28) + director full audit of v204 + MASTER_CHECKLIST (claude/beautiful-ptolemy-c5vrcq)
v201-v204 kept untouched. Full re-render of all 1086 preview frames (single worker, ~3.5 h local CPU), every frame watched on contact
pages at 15 fps (above the checklist's 4 fps), segment joins checked.

## Director audit, item by item
1. **Sneak (0:01-2):** MAIN crouch-walks (bent knees, low hips, leaning), looks around, pushes the hatch and ducks under.
2. **Phone (0:03-5.25):** OLDER's phone is larger, blue-cased, with a lit call screen, clearly in his hand at his ear.
3. **Officers (0:05.5-6.75):** two uniformed officers (navy uniforms, peaked caps, flashlights whose beams light the hatch, then MAIN)
   force the hatch; one shoves it open with his palm. YOUNG is still NOT READY on claude/cast-nl-rigs (jacket breaks apart), so the
   officers are SECOND and WOMAN in uniform, both seen from behind; they become the father and mother later, off camera.
4. **Rings:** all removed. "Through the floor" is MAIN looking up and listening, with the floor's own outline glowing cyan (1548-1630).
5. **WOMAN frozen arm:** gone. She walks over, turns to her husband (SECOND, who walks in at 1400) and they talk with small gestures and
   body movement. The officer torch pose no longer leaks into her arm (hand key at 1150), and the bill stays in her hand.
6. **Daughter:** the kids-cast child now has long dark hair and a pink skirt, so she reads as a girl (still a static mesh with a sway).
7. **Logo boxes:** the DA KRAS FILMS print is removed (plain cardboard box).
8. **Frozen MAIN:** he walks to watch the cable and looks up (17.75-19 s); during the second burst he flinches, steps back, his
   hands waver and he looks between the hatch and the ceiling (27-29.25 s).
9. **Ending:** no logo card, no end card. The film ends on the moving shot of MAIN under the family, with ONE small credit line
   ("3D assets: Poly Haven (CC0) | SFX: CC0"; font 0.008xH, white 55%, soft shadow, ~60 px at 1920 from the bottom) over the last 2 s.
10. **35-36 s:** the final shot keeps moving (pull-back plus lateral drift to the end).

## Checklist extras
- Sky aqua per spec (#2CD3D9 top, #B8D8E0 glow), no clouds. No stray outlines; the floor glow is the only highlight, on its VO.
- Upstairs walls now pale sky-blue, steeper contrast curve. **Style gate: PASS 4/5** (saturation, vivid, contrast 0.187, highlights;
  cool-blue frames 6% is the one low metric).
- Audio: peak -6.1 dB; 4 kHz high-pass mean -42.1 dB (< -40). No end-card padding.
- Files: `WTF-011_v205_preview_540.mp4` (36.2 s), `WTF-011_v205_2K_1440x2560.mp4` (67 MB), packed `.blend` 5 parts + sha256 (380.7 MB).
- Known limits: MAIN is seen from behind in the console/kitchen shots; the second burst (27 s) has the beams but no officers on screen.
- Status: preview + 2K watched end to end. Nothing sent to the client; no paid renders.
