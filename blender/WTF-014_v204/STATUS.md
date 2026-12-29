# WTF-014_v204: build status (client rule Dec 28 + director full audit of v203 + MASTER_CHECKLIST)

## 22:20 UTC, Dec 28: v204 built, full preview render started (v203 untouched)
| # | Note | Fix in v204 |
|---|---|---|
| client | No logo card / end card / white box / DA KRAS FILMS title | All removed (gantry label, monitor bezel logo, credits box). Film ends on the final action shot (36.15 s) |
| client | Credit = ONE small line, ~0.008xH, white 55 %, soft shadow, ~60 px from the bottom, last 2 s | `endcard.py` now draws exactly that line (CC0 SFX authors; the film has no CC-BY assets) |
| 1 | Green circle highlights | All rings removed. Highlight = the subject's OWN neon outline: edge-glow layers on the screen graphics (skeleton, womb, twins, tumour, icons) and inverted-hull rims on the 3D parts (limbs, hair, nails, spine) and the OR ruler, fading in/out ~0.3 s on the word |
| 2 | DA KRAS FILMS logos on monitors and scanner | Removed everywhere |
| 3 | Dark credits box over a static boy | Deleted. The end is MAIN (the doctor) at the boy's bedside, the boy turning his head to him, camera pushing in through the last frame; the small credit line over the last 2 s |
| 4 | Hook: no pain | The boy writhes (head rolls), knees drawn up and hands clutching his stomach under the blanket (blanket shape keys), push-in; settles when the scan starts |
| 5 | Surgery shown as MAIN pointing at a monitor | New OR next door (whip-cut in/out): a draped boy behind an anaesthesia screen, surgical lamps, MAIN in scrubs lifts the covered mass in a kidney dish with both hands on the rim and sets it on the Mayo stand by a ruler (non-graphic) |
| 6 | Unreadable parts | Clear stylised parts on a deeper cut face: a dark hair tuft, three pink nails, a 12-disc ivory mini spine, two small limb buds; each rim glows on its word |
| 7 | Full-screen graphics > 1 s | No full-screen monitor shots at all now: the monitor stays ~70 % of the frame with the room around it, and two-shots with MAIN elsewhere |
| 8 | Frozen MAIN; MAIN should be the doctor | Scrubs (blue top + trousers). Acting: head beats + an open-hand gesture to the tray in both reverse two-shots, a point at the womb graphic, nods |
| 9 | Tray close-up without a character | Tray-only stretch now ~1.2 s before MAIN's reverse two-shot (f745-815) |
| checklist | Close-ups 50-65 mm; MAIN's hair near-black | FACE close-ups at 55 mm; hair base colour mixed to near-black (low sheen) |
- Render: 1085 preview frames, 2 workers x 2 threads, ETA ~00:10 UTC.

## 00:25 UTC, Dec 29: v204 PREVIEW DONE AND WATCHED
- All 1085 preview frames rendered here and watched on contact pages; the final MP4 watched at 4 fps.
- End framing fixed during the render (MAIN's head was cropped at f2125+; f2065-2169 re-rendered).
- style_check PASS 5/5; peak -6.0 dB; 4 kHz highpass mean -42.2 dB; limb check 0 hits. Known items in README.md.
- Status for FINAL_PACKAGES.md: ON HOLD pending the director's review (not edited from this session).
