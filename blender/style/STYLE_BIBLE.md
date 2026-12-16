# STYLE BIBLE: the reference channel's look, MEASURED (Dec 16 2026)
Source: all 12 reference shorts from the client's Drive, every second measured (`measurements/*.json`, `stats.py`),
plus 47 reference frames in `reference_frames/`. **Gate: `python3 blender/style/style_check.py <preview.mp4>` must PASS
before any preview is shown to the client.** It is a mandatory check, like the hand and clip scans.

## 1. The numbers (median per video, then the median across the 12)
| Metric | Reference | Our C32 (rejected) | Meaning |
|---|---|---|---|
| Mean saturation | **0.39** (0.25–0.57) | 0.27–0.29 | Ours is ~30% greyer. This is the "dull" the client sees. |
| Vivid pixels (sat>0.5) | **32%** of the frame | 11–14% | Theirs has 2–3× more strongly coloured area. |
| Contrast (luma std) | **0.20** | 0.17–0.18 | Ours is flatter. |
| Bright highlights (luma>0.85) | **0.8%** | **0.0%** | Ours has no sun glints or speculars, so it looks matte and dead. |
| Mean brightness | **0.39** | 0.32–0.40 | About right. Brightness is NOT the problem. |
| Frames with a saturated cool blue/teal | **59%** of frames | **0–5%** | Their signature: blue sky, cyan backdrop or teal walls in most shots. |
| Sky colour (when visible) | teal-cyan **#54ACB3–#729EA8**, studio backdrop **#6BB4CD**, open sky **#17B2E4–#31B7E8** | slate grey-blue #7E8FA8 | Ours is a desaturated slate. |

## 2. The look in words (from the reference frames)
1. **Orange-and-teal colour scheme everywhere.** Environments lean cool cyan/teal: sky, painted walls (clinic, diner),
   water, the presenter backdrop. People, skin and props are warm (red shirts, orange, tan skin, gold, food).
   The warm subject on a cool backdrop is why everything "stands out".
2. **Cyan studio backdrop** (#6BB4CD radial gradient, brighter behind the subject) for explainers and thought scenes.
3. **Saturated but clean.** No beige or grey-dominated frames. Greens are rich, reds are strong, whites are clean.
4. **Real highlights:** speculars on skin, metal, glass, water and food. Sun glints. Nothing matte-grey.
5. **Close framing:** the subject fills 50–80% of the frame, wide lens close to the subject, shallow DOF on close-ups,
   motion blur on fast moves.
6. **Characters:** realistic but slightly stylised, with appealing faces and readable expressions. Bold single-colour
   clothes (the red t-shirt is a recurring signature).
7. **Interiors** are painted in colour (teal, blue, mint), not beige. They're bright, with practical lights and dense props.

## 3. How to hit it in Blender (starting settings, then tune until style_check passes)
- View transform AgX, look **Punchy**. Then a post grade: saturation ×1.35–1.45 and an S-curve (contrast +10–15%).
- Sky: Nishita/HDRI tinted toward #31B7E8, or a gradient world #6BB4CD centre to #3FA0C8 edge for studio scenes.
- Sun strength high enough to clip about 1% of pixels (glints). Specular 0.5, roughness 0.3–0.5 on hero props.
- Paint environments cool (teal/cyan/blue walls, blue sky), dress characters and props warm.
- No haze or volumetric fog unless the story needs it.

## 4. Process
Run `style_check.py` on the first lit test frames of every film, again on the preview, and again on the final.
A FAIL means: do not show it to the client. Calibration: 10 of 12 reference videos score 4–5/5 (Taxi 3, Chipotle 2: darker interiors). Our rejected C32 scored 0/5.
