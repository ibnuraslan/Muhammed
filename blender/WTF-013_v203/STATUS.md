# WTF-013_v203: client rule (Dec 28) + director full audit on v202 (v201/v202 kept untouched)

## Dec 28
Applied in one version (read blender/briefs/MASTER_CHECKLIST.md, Dec 28):
1. **Physical scale.** The macro inserts are now separate close-ups: MAIN and the magnifier are only in the MAIN shots (hidden in
   the inserts), the inserts use a 55 mm macro framing with depth of field (f/40 at ~10 cm: subject sharp, background a soft green
   hedge), and the MAIN shots are human-scale 3/4 views (50–60 mm) in which the web is small and the bugs are specks beside his face.
   Hard cuts between shots (no whips through the set).
2. **Anchored web.** The web hangs between real bush branches: the left stem grows from the planter, the right stem from the ground
   (it used to start in mid-air) and now stops below his eye line (it crossed his face); the top anchor is on the arching branch.
   A dense clipped hedge stands behind him, so no open field.
3. **Hook clutter.** The hook is a human-scale push-in on MAIN at the bush; the wrapped victims are tiny on the web, and the victim
   beside the early crawl path was moved off it.
4. **15–20 s stillness.** The caterpillar chews before the spider comes, pulls in while it is inspected, comes out and looks round
   after the spider turns away; a MAIN cutaway (lifts his head, knowing look) at 18.1–19.3 s; then it chews on until the moth.
5. **The attack is shown.** Macro: A lunges, its mandibles clamp on B's head and chew, both tug, B recoils and shrinks, one of B's
   wings comes loose on "eat" and falls; then MAIN reacts (from f1562).
6. **No end card, no logo, no box.** The film ends on MAIN reacting with the camera pushing in; one small credit line
   (0.008×H, white 55 %, soft shadow, ~60 px above the bottom) over the last 2 s only.
- Also per the checklist: the spider is not on screen before the VO names it (it walks in from the top in S4); highlight = the
  subject's own outline glowing neon only while the VO names it (casing, body, heads, wings, legs, pile of victims), 0.3 s fades,
  no rings; one consistent dark hair look in every MAIN shot; MAIN close-ups at 55–60 mm.
- Audio: peak −6.9 dBFS, 4 kHz high-pass mean −42.4 dB (< −40), no bed, whooshes removed with the whips.
- Full re-render of all 850 preview frames (odd frames, 540×960, 6 spp) from the packed `WTF-013_v203_60fps.blend`
  (35.1 MB, md5 73ab372eaf6022737041444fc39b7a22) with the display curve 0.25→0.10 / 0.75→0.95 baked in (no post grade, so
  the client's render matches the preview).
- Style gate on `WTF-013_v203_preview.mp4`: **PASS 4/5** (saturation 0.585, contrast 0.200, brightness 0.523, cool sky 93 %;
  highlights 0.003 = exactly on the reference line, flagged low).
- Watched start to finish at 4 fps (contact pages): story order OK, ends on MAIN with the camera moving, credit line only in the last 2 s.
- Limb check: 0 hits (checks/limb_main.json).

## State
**ON HOLD pending director review.** Nothing sent to the client. Known: MAIN's face is backlit/dark in the hook and some reactions.
