# v013 check 1 (first full build): FAIL, fixing in round 2
`review/preview.mp4`: every 5th frame, 270x480, with the VO. I watched all 6 pages (295 frames).

VO timing: the client's v012 recording (24.1 s), word times from pocketsphinx (`vo_words.txt`; Whisper's model host is blocked here).
Frames 1-1475. Beats: 1 shot / 233 "Two bullets" / 327 stomach / 387 hand / 439 collapsed / 554 surgery / 696 forgave / 877 face to face / 1182 crown / 1265 vital organs.

## Reads well
- The square: the gunman over the shoulder, two muzzle flashes (f20, f44), the Pope waving in the open white vehicle, the colonnade and dome, crowd both sides.
  The DA KRAS FILMS panel on the vehicle reads in f50-200 (2.5 s).
- Anatomy: the bullet path into the abdomen between the bowel loops (f327), the second path through the hand (f387), and later the path passing beside the aorta and spine.
- Theatre: the Pope under a drape, the ECG going from irregular to steady.
- Cell: the Pope's hand on the man's shoulder at "forgave", the face-to-face orbit, both faces readable.
- Shrine: the painted statue with the crown, a crane to the crown, a bullet macro (f1176-1201), and the statue's face.

## Faults found (fixing in round 2)
1. The zucchetto shows a dark rim line all film. Seat it lower and close its underside.
2. f446-536 collapse: the Pope's face is hidden (top of the head to camera) and the aide's face is cut at the top-left edge. clip_scan flags the aide's arms inside his own body (lean too deep) and the Pope's stomach hand sinking.
3. f566-646 theatre: the surgeon's head is cut at the frame edge, and the limb check shows his yaw flipped. Turn him to face the table and widen the framing.
4. f541-551 and f1036-1051: about 0.25-0.35 s of sky or window with no face before two flashes. Shorten both.
5. f1066-1131 and f1411-1475: the Pope is small at the right edge. Bring the camera closer to him so the ending is a clear shot of the Pope before the crowned statue.
6. f775: the Pope's hand passes through the shooter on its way to the shoulder (clip_scan). Route it in front.
7. Crowd: two crowd members' alarm hands and AideB's raised hands have forearms inside their own chests (limb_check). Move them out.
