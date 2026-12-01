# Check 2: FAIL (own watch + fresh reviewer)

The check 2 preview (pushed) showed the round-1 fixes, but most of the remaining faults came from one root cause:
the Ocean modifier tile grew only in +X/+Y from its origin, so there was NO water around the iceberg. This caused:
- the underwater ice and the tan "seabed" (the far-plane hole) at 3.3-8.0 s and 23.5 s;
- the flat lavender night sea, with the liner's red bottom showing above "the water" at 11.3-12.6 s;
- the hull and the berg reading as fused (no waterline anywhere near the berg).

Fixed in round 2: the tile is re-centred on (0,-60), so it covers the ship, the debris and the berg.

Other round-2 fixes:
- 0.0-0.8: his face was hidden by the hat. Now he looks out at the berg first, then down into the finder.
- 0.0-1.4: his right hand was at his chin. Now it stays on the camera.
- The name board was cut at 1.17 s. Now it is held whole until the whip, about 1.6 s.
- 3.5-7.6 s, the macro: 20 m off the cliff, with the sea and the sky in frame and a faster dolly. The sun now comes from the side, so the cliff face is lit.
- 8.6-9.9: the deck chairs stood upright on the water. Now they float capsized, half under.
- 10.9-11.3: the empty sky tilt. It is lower, and the moon is in frame.
- 12.7-13.6: the low-poly ice chunks. Now they are smaller and faceted.
- 13.8-14.0: the waist-height frame in the darkroom. Now the camera rises straight up over the tray and tilts to his face in 8 frames. The camera is also lower, so the hat brim no longer hides his face.
- 15.6-16.8: the second expert was cut by the frame edge, and the first had straight arms. Both are framed now, he leans deeper, and his elbows are bent.
- 17.0-20 s: no band-to-streak match, and a near-static shot. Now the camera dollies level at the band height from the stern past the bow, with the streak on the enlargement on the same line.
- The funnel bands that read as a "face" are removed.
- 22-24: the orbit was slow. Now it is wider and faster.

Note: the preview MP4 ends at 23.95 s because watch_pages.sh uses -shortest and the VO is 23.95 s long. The film itself is 1464 frames (24.4 s).
