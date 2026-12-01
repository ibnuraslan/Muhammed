# PopeShot_v013: the from-scratch rebuild (batch 1, film 31)

Built from scratch to the client's VO (the v012 recording, 24.1 s). Frames **1–1475** at 60 fps, with one continuous camera.
- Render sheet: `SETTINGS.md`.
- Attribution: `CREDITS.md`.
- Scripts: `scripts/` (01 build, 02 animate, 03 package).
- Review notes: `review/CHECK1.md` to `CHECK4.md` (CHECK4: client fix 1, the Pope's sleeve and hand at the rail).
- **Watch `review/preview.mp4` before rendering.**

## The film
- **The square:** a sunny square with a double colonnade and a dome, and a crowd behind steel barriers on both sides.
  - Over the gunman's shoulder (the same man as in the cell), the pistol fires twice (f20, f44).
  - The Pope stands in the open white vehicle, waving, his right hand resting on its chrome rail. The vehicle carries the DA KRAS FILMS panel.
  - The camera chases the bullet in slow motion to his stomach.
- **The explainer:** inside a flash, the same bullet continues into a clean anatomy explainer on a blue gradient (skeleton, stomach and bowel, aorta).
  - It cuts its glowing path into the abdomen ("one in the stomach", f327).
  - A second path goes through the hand ("one in the hand", f387).
- **The collapse:** back in the square, he folds over, one hand pressed to his stomach. A security aide reaches over from the rear bench and holds his shoulder.
- **Surgery:** down from the theatre lamp. He lies under a drape, eyes closed. A masked surgeon stands beside him, and the ECG goes from ragged to steady.
- **The cell, years later:** he stands with the man who shot him. At "forgave" he lays his hand on the man's shoulder. The camera orbits them face to face.
- **The shrine:** he looks up at a painted statue of Mary wearing a gold crown. The camera cranes up to the crown, to a macro of the steel bullet set in its band.
- **"Guided it away from his vital organs":** the path glows again and curves past the aorta and the spine.
- **The ending:** the Pope before the crowned statue, raising his hand.

## Built for the client's lessons
- One model per character, all film.
- The Pope wears a white cassock, sash and zucchetto (separate loose garments with thickness, built off his body), on a real MakeHuman shirt and shoes.
- Everyone else wears real CC0 MakeHuman garments (jacket and jeans, suits, scrubs).
- No blood or wound close-ups. The bullet paths are shown only in the explainer.
- The fewest possible hand contacts. Each one is staged so it can be reached, and checked:
  - the rail grip
  - the hand on the stomach
  - the aide's hand on the shoulder
  - the Pope's hand on the man's shoulder
- Props: the pistol is Child Of the shooter's wrist. There is one bullet object for the whole film.
- The logo is on the vehicle's side panel, readable in f50–200 (2.5 s).

## Checks on this package (round 3)
- clip_scan: **0 bad ranges**.
- limb_check: only the documented near-shoulder points (upper arm) on the Pope's raised waving arm and his bracing arm, plus the zucchetto resting on his scalp (intended).
- qa_check, all by design:
  - EMPTY: the anatomy explainer and the crown macro have no people.
  - FILL: the crown macro.
  - CAMJUMP: the 7 set changes, each inside a full-frame flash.
  - PROPMOVE: the bullet in flight.
  - BACKHEAD: the over-the-shoulder opening (the Pope's face is in frame) and f877 (the Pope's face is in frame).
- body_prop_cross (round 2 run): the Pope's and the aide's shoes meet the vehicle floor and rear bench, below the vehicle's side panels.

Known residual: in the cell at f786–806, the Pope leans in close and his brow comes near the man's head. No intersection is found.

## Render check: PASS
On the exact file `PopeShot_v013_60fps.blend` (86 MB), opened with `blender --factory-startup -b` (log: `review/render_check.log`):
- No linked libraries, no unpacked images, no drivers and no scripts. The VO sound is packed.
- Camera `CAM_Film`, 1080×1920 at 100 %, 60 fps, frames 1–1475. Output is PNG to `//render/PopeShot_v013_####.png`, with the VO strip at frame 1.
- Cycles: 20 adaptive samples (minimum 10, threshold 0.05), OIDN, max 4 bounces.
- Test frames at full resolution on a 4-core CPU with no GPU:

  | Frame | Render time |
  |---|---|
  | f20 | **80 s** |
  | f740 | **84 s** |
  | f1440 | **72 s** |

  All are 120 s or less. None is black, empty or pink.
