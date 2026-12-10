Verdict: PASS

# C13 "He Injected Himself With Snake Venom For 20 Years", VenomMan_v002, independent QC round 3

Source reviewed: the moving preview (every 5th frame at 270x480) from `scratchpad/prev2`, rendered from `b2.blend`. I read all 10 contact pages and zoomed in on key frames: 1-46, 81-111, 1066-1086, 1251-1271, 1371-1481, 1481-1546 (dots), 1546-1621 (tilts), 1616-1651 (strike), 1996-2026 and 2246-2296. I also used a frame-difference pass across all 461 samples to measure how fast the camera moves.
Limitation: the preview samples every 5th frame. I could not count the strike frame by frame, and I could not see texture finer than about 2 px.

## The 8 director items

1. **Yard snakes: PASS (with polish notes)**
   - No snake head appears anywhere in 1361-1691 except the rattlesnake strike. The mamba and cobra are bodies only at his feet (1401-1451), and the rattlesnake glide shows the body and tail with no head (1556-1601).
   - Mamba dots: there are none at 1481. Two dots are present at 1491, so they appear at about 1487-1491. Cobra dots: four dots at 1516-1521.
   - His face reacts from 1511 to 1546, with a scowl and then a hard look.
   - Rattlesnake: the body glides through 1556-1601. The camera goes to the forearm at 1616-1626. A blurred head enters bottom right at 1631 and bites the forearm at 1636, then is gone by 1641. Because it shows in two samples, the dart lasts at least 6 frames.
   - The rattlesnake adds two new dots (6 in total at 1641-1686). The wince runs about 1638-1668, about 30 frames or 0.5 s, and the grin follows at 1671-1686.
   - The cobra in the yard is brown and cream with bands.
   - The mamba is a pale sage colour rather than olive, and no scale texture is visible at preview resolution (1406-1451 reads like a smooth hose). The material does contain a Voronoi scale texture with bump (`M_SnakeMamba`), so check it on a full-resolution still. Polish.
2. **Camera: PASS (marginal)**
   - No ghosting or doubled images anywhere, the frames are sharp, and the flash cards (321-336, 736-751, 1346-1361, 1686-1701, 1861-1876) hide the cuts cleanly.
   - Measured moves: 86-121 (about 35 f), 1061-1101 (about 40 f), 1236-1281 (about 45 f), 1876-1926, 1941-1981 and 2001-2046 (40+ f each). All are fine.
   - The yard tilts sit on the limit: 1386-1416 (face to feet, about 25 f), 1451-1481 (about 30 f), 1546-1571 (face to feet, about 25 f) and 1591-1621 (about 25 f).
   - 1546 to 1551 starts at nearly full speed with almost no ease-in, so it feels like a quick tilt rather than a slow move. These are not whip pans, but they are the fastest moves in the film.
3. **Right hand on hip in the yard: PASS.** From 1371 to 1686 his right hand stays on his hip/lower back with the elbow out, and the forearm is visible (1381, 1391, 1481, 1526, 1656). It is not in his lap. In 1481-1546 and 1641-1686 the elbow is cut by the left frame edge, but the arm still reads.
4. **Counter: PASS.**
   - The counter reads 001 at 116-196, then 344 to 43x while he injects at 1086-1146. It reads 67x and 690 at 1261-1266 and hits **700 at 1271**, after the injection at 1201-1251, which is the 3rd dose after "So he kept doing it". It holds 700 until the flash at 1346.
   - He is fully in frame beside the counter at 1086-1126 and 1271-1346.
   - Minor: the counter is cut off at the right edge during the camera moves (1076-1081, 1131-1146, 1256-1261).
5. **Opening cobra: PASS (marginal).** The mouth is open wide facing camera from frame 1 to 31, with no visible movement. That is about 31 frames (about 0.52 s) before the strike starts at about 33-36. It is just over the minimum. The open mouth reads as a grey, mechanical wedge rather than a pink mouth with fangs (see polish).
6. **Injections: PASS.**
   - Every injection shot shows his face and the arm: 151-321, 901-960, 1046-1071, 1086-1126 (wide) and 1201-1251.
   - "DA KRAS FILMS" is uncropped at 121-246, 801-1046, 1151-1246 and 1381-1406.
   - It is cropped at 251-321, 756-796 and 1251-1346 ("A KRAS / LMS"), which is acceptable because it is uncropped elsewhere.
7. **Lab and map ending: PASS.**
   - The microscope is in frame from 1926 to 1966.
   - The map entry is clean: the camera pulls back from the map at 1996 and reveals the researcher's hand (2001), then both people. Nothing pops in.
   - No snake appears in 1871-2300 (the MapCobra/MapMamba/MapRattle objects exist in the blend but are never seen).
   - His whole head is visible from 2031 to the end (cut at 2011-2026 during the pull-back).
   - Both faces look up from 2221, and both look at camera at 2246-2296.
   - At 2296 the researcher is fully in frame on the right.
8. **Shirt at the crotch: PASS.** At 1381-1406, 1466-1481 and 1611-1686 the red shirt hem stops at the waist and the denim crotch is visible between the thighs. It does not look like a leotard. The hem is a soft red-to-blue gradient band rather than a crisp edge (see polish).

## BLOCKING faults

None found. Every director item passes on what I can see. Two items are only just over their limits and should be strengthened if the next pass is cheap: the yard tilts (item 2) and the 0.52 s cobra mouth hold (item 5).

## Polish (would not cause the client to reject, but worth fixing)

1. **Yard tilts (1386-1416, 1546-1571, 1591-1621):** they reach about 25 f with a hard start. 1546 to 1551 jumps straight to full speed. Add ease-in and stretch them to 30+ f.
2. **Snake head design:** the cobra head in the opening close-ups (36-86) and the rattlesnake head at 1636 are silver/grey wedges that read like a blade or a stapler rather than a mouth. At 1636 the rattlesnake body is a rigid vertical pole with no S-curve.
3. **Mamba:** pale sage and smooth at preview resolution. Make it darker olive and confirm the scales on a full-resolution still. The cobra tail at 1441-1451 tapers into a dashed, aliased sliver.
4. **Empty headroom in the ending (2051-2296):** the top 40-45% of the frame is bare purple wall while both figures sit in a thin band. Lower the camera or tilt it down. The map dome cuts both figures at the chest in the final hold.
5. **Cropping in moves:** the researcher's face is cut at the top at 1881-1886. A cropped white box with "FI..." sits at the right edge at 2056-2200. His face is out of frame at 41-106 during venom collection, where only his arm and torso show. That is acceptable, but he is anonymous for the first 2 s of the VO.
6. **Shirt hem:** a blurry red/blue gradient band at the waist in every seated yard shot. The short-sleeve upper arm on the hip side looks oversized, like a balloon (1376-1391).
7. **Bloodstream tail (676-731):** about 55 frames of an empty vessel with no antibodies before the flash. It is a little dead, but it is covered by the VO.
8. **Lab wide hold (1281-1346):** about 65 frames of a static wide shot with a small figure doing nothing next to the 700 counter. It is acceptable as the counter payoff but feels long.
9. **Lab table coil (1071-1146, 1251-1346):** a large striped snake coil with no visible head sits in the foreground. It is harmless but oversized next to him.

No intersections, broken anatomy, pops or ghosting were found at sample resolution, beyond the items above.
