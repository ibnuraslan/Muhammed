# FIC-002_v204 status

**2026-12-28 23:20 UTC: v204 READY FOR DIRECTOR REVIEW.** Not sent to the client.

- Inputs: the director's FULL AUDIT of the v202 preview (items 1–9), plus the client rules of Dec 28 (no logo card, outline-glow highlights
  only while the VO names the subject, strict story order). Everything is in one version; see README "v204 changes".
- Build: film32 → retime (anchors: beat B8 now starts on "his daughter", VO 1197) → film33. SFX re-mixed to the new anchors (peak −6.0 dB).
- Checked by projection (every preview frame), so nobody appears before the VO introduces them: soup woman from 529 ("woman" at 533),
  chef from 221 ("chef" at 229), red car from 2213 ("another car" at 2177). The party guest is in frame from 1255, during "surprises him",
  0.18 s before "with a birthday party".
- Highlights on, per the projection dump (VO frame windows, fades included): menu 75–147, cloches 241–297, soup 595–657,
  cake 823–889 / 1375–1453, "no" 947–1017, banner 1281–1337, crumb 1851–1947, red light 2143–2193, receipt 2445–2517 / 2603–2697.
- Test renders (half size) of every changed beat were checked during the build: menu name, MAIN holding to "the chef", the reaction
  cut, the fork cut, hands on the wheel while driving, the crash from outside + side-on impact, the airbag, the crumpled wreck, the officer
  searching, the gloved pickup, the reading shot and the push-in ending.
- Re-render: 1026 of 1391 preview frames changed (camera, highlights, visibility, menu, the retimed party beat, the bite, the whole car
  sequence and ending); the other 365 are the watched v202 frames.
- Rendered: 1026 changed frames, then two more rounds after watching. (1) The end of the receipt close-up drifted into a dark blur
  of the officer's sleeve: that camera now holds still. (2) In the over-the-shoulder read his arm and shoulder hid the receipt footer:
  replaced with his point of view, the receipt in his gloved hand, "FINAL MEAL CONFIRMED" readable. The last 146 frames (VO 2491–2781)
  were re-rendered from the final build (film43).
- Watched the whole assembled preview (VO + SFX + captions + credit line) at 4 fps (director rule) on contact pages
  (`checks/v204_watch4fps_p1-4.jpg`). Duration 46.37 s, audio peak −6.0 dB, 4 kHz high-pass mean −43.3 dB. 2K 73.3 MB (CRF 21).
- Package (from film43): 172.8 MB → `.part0` + `.part1`; sha256 verified on reassembly. Factory-startup check clean: 1080×1920, 60 fps, frames
  1–2781, 64 spp, nothing unpacked. Render check of 2 frames at half size with the final settings (wreck f2305, receipt POV
  f2621 → `checks/v204_rc_*.jpg`): crumple, gloves, receipt text and the restaurant name all render.

## Known limits / flags
- After the pickup, the empty seat stays on screen for about 0.3 s before the cut to his POV (it reads as "the receipt is taken").
- MAIN's hair is still grey for the father, 20 years later (story). The Dec 28 checklist asks for dark hair: director's call.
- The party guest (SECOND) enters frame 0.18 s before "with a birthday party", during "surprises him".
- During the pickup close-up, the officer's body is placed off frame so his gloved arm can reach the seat through the window. Only the
  forearm and glove are seen.
- The credit line is 0.0056×H, not 0.008×H: the 12 author names don't fit the frame width at 0.008×H (as in v203).
