# WTF-014_v205: build status (director final review of v204: FAIL -> fixes; v204 untouched)

## 10:30 UTC, Dec 29: v205 built, affected ranges re-rendering
| # | Note (v204) | Fix in v205 |
|---|---|---|
| 1 | Hook: the boy lies calm and smiling | New face shape keys built on the boy mesh from measured landmarks (eyes y +-0.029 z 1.230, brows z 1.248, mouth z 1.176): **Wince** (eyes squeezed, brows down and in, mouth corners down) pulsing 0.75-1.0 through the hook; the camera now looks down onto his face and pushes in; hands clutching under the blanket (pulsing bump) and knees drawn up. A visible-hands clutch was tried with a new arm rig, but the decimated arm tore when bent onto the belly, so it was dropped (simplify rule) |
| 2 | Mass contents read as toy blobs | Rebuilt as recognisable stylised parts: a curled spine of 15 vertebrae (body + spinous process each, tapering), a tiny hand (forearm, palm, four fingers and a thumb) with a pink nail on every fingertip, three loose tiny nails, and a real hair tuft of 70 fine wavy strands. Each glows along its own outline on its word |
| 3 | Distorted wide-lens close-ups of MAIN | Every MAIN close-up is now 60 mm and pulled back to a medium close-up (>= 1.3 m) |
| 4 | Ring borders around the monitor icons | Icons redrawn without circles; they glow along their own edge on their word |
| 5 | Static ending | The boy's eyes open (EyesClosed -> open f2058-2076), he turns his head to MAIN and smiles (Smile f2084-2104); MAIN leans in and rests his right hand on the boy's shoulder (f2098 on, a small pat at f2122-2134); camera pushing in to the last frame |
- Re-rendered: film frames 1-451, 745-1289, 1403-1599, 1647-1781, 1871-2169 (camera, boy, parts and icons); all other frames reused from v204 (same scene there).

## 11:25 UTC, Dec 29: v205 PREVIEW DONE AND WATCHED
- Re-rendered ranges watched on contact pages; the final MP4 watched at 4 fps (`checks/final_mp4_4fps_page*.jpg`).
- style_check PASS 5/5; peak -6.0 dB; 4 kHz highpass mean -42.2 dB. Known items in README.md.
- Status for FINAL_PACKAGES.md: ON HOLD pending the director's review (not edited from this session).
