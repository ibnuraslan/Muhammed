# WTF-003_v205: status (director final review of v204)
Source versions v201–v204 untouched. Branch `claude/wtf-003-v201`. Nothing sent to the client. No paid renders.

| Review note (v204) | v205 |
|---|---|
| 1. MAIN's hair light brown in the kitchen and the bed | near-black in every shot: base colour #120D0B with only 8 % of the texture, sheen 0, metallic 0, specular 0.3. C33/WTF-022's `hairfix.py` was read: it adds strand detail (not colour); C33's near-black YOUNG hair is a strand system for another rig, so the same principle (dark melanin-like base, no white sheen) is applied to MAIN's hair material. |
| 2. 3.5 s clamp-only stretch, floating white ruler | ruler removed; the cutaway runs f236–357 (2.0 s), then a whip to MAIN asleep under the drape, the camera gliding from his face to the sutured abdomen ("inside his body", f358–463), then the ward |
| 3. arm deforming into the torso while clutching the stomach | re-posed: the palm rests on his right side of the stomach, held 7–9 cm out, the elbow pulled out to the side (pole outward). Cast limb check on every kitchen frame (f572–966, step 2): 0 hits (`checks/limb_Main_kitchen.json`) |
| 4. near-empty green-wall frame at 0:16.0 | whips no longer pan in on arrival: each set change leaves with a 1–2 frame pan and arrives straight on its subject (no bare-wall frames) |
- Re-rendered: every frame with MAIN in view (hair), the changed camera frames and the cutaway/insert window f236–470 (601 preview frames).
- Everything else as v204: neon edge glow on the steel clamp only while the VO names it (0.3 s fades), no rings, no logos, no end card,
  one small credit line over the last 2 s, story order matches the VO, audio peak −6.6 dB.
- Open: colour grade only in the MP4s (not in the .blend) → ON HOLD for a farm render; the S10 wall clock is out of frame.
