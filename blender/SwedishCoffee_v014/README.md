# SwedishCoffee_v014: the from-scratch rebuild (batch 1, film 27), client fix: hats seated

**v014 = v013 plus ONE client fix (relayed by the director):** the guard's cocked hat and the king's crown sat above the heads. Their fit now reads the characters' real (shaped) scalp and hair. The inner rim follows the hair's cross-section all the way round, 3 mm off it. Each is held by a **Child Of constraint on the head bone** (the crown's gems too). Close renders from 4 angles at f1, f300 and f600 (guard) and f250, f450, f1460 and f1530 (king) show no gap: `review/hats_v014.jpg`. Nothing else changed: the same scripts and the same timing. The only edits are in `scripts/01_build.py` (the hat and crown fit) and `scripts/lib_people.py` (visibility keys also reach the head-held props).

**Status: PASS.** The client approved the v013 film except the hats. This version carries that one fix, watched in a full new preview and checked in close renders. Watch `review/preview.mp4` (the exact package, every 5th frame, with the VO) before rendering.

One continuous camera, no cuts, built to the client's VO (the v012 sync): frames **1–1995** at 60 fps (33.25 s).
Render sheet: `SETTINGS.md`. Credits: `CREDITS.md` (all CC0, no credit line needed). Scripts: `scripts/` (01 build, 02 animate, 03 package).

## The film (beats on the VO words)
1. **f1 "The twins were about to be executed":** the town square in front of the ochre palace. The twins stand shackled on the scaffold: red coat = the coffee twin, green coat = the tea twin. A Carolean guard with a halberd stands behind them. The camera pushes in.
2. **f143 "the king suddenly stopped it":** the king (blue coat, crown, white wig) steps to the balcony rail and raises his hand. The camera cranes up from the twins to him.
3. **f308 "hated coffee… poison":** he glares at his cup and shakes his head. A smoke skull forms in the steam, and he points at it.
4. **f541 "banned it across his kingdom":** the camera drops to the coffee stall. The guard kicks over a sack, beans pour into the street, and the merchant throws up her hands.
5. **f641 "instead of killing them":** the camera flies in through the palace window. The twins sit at a red-clothed table: three copper coffee pots by the red twin, three white teapots by the green twin.
6. **f807 / f936:** the red twin drinks coffee, then the green twin drinks tea (cups in the fingers, at the lips).
7. **f1056 "Two doctors watched them for years":** the camera looks past the two doctors writing in ledgers to the twins. A time-lapse cycles day and night, the candles burn down, the twins keep drinking and their hair turns grey.
8. **f1309 "both doctors died first":** a push into the desk candle, a 0.1 s warm flash, and out of a chapel candle. Two coffins with crosses and the doctors' ledgers. The grey twins mourn.
9. **f1433 "the king was assassinated":** a tilt up to the chandelier and down into the masked ball. A masked man behind the king fires a flintlock (flash), and the king clutches his chest and sinks to his knees. The dancers recoil.
10. **f1562 "the tea-drinking twin died":** a tilt up and down into the bedroom. Old green twin lies at peace under a blue blanket, eyes closed. Old red twin sits beside him.
11. **f1649 "the last survivor":** the old coffee twin picks up his coffee by the window, sips and smiles.
12. **f1835 "the ban on coffee was lifted":** the camera glides out of the window to the reopened stall: steaming pots, the DA KRAS FILMS sign, and people toasting with cups.

## Logo
DA KRAS FILMS (white on deep green) is on the coffee stall's sign board. It reads in full from **f1871 to f1995** (about 2.1 s), and briefly at f630–655.

## Render check: PASS
On the exact file `SwedishCoffee_v014_60fps.blend` (86.8 MB), opened with `blender --factory-startup -b`:
- No linked libraries, no unpacked images, and the VO sound is packed. The sound strip `VO` starts at frame 1.
- No drivers, no Python text blocks, no errors or warnings. The only console line is one deprecation notice from the check script itself.
- Camera `CAM_Film` (the only camera, no markers). 1080×1920 at 100 %, 60 fps, frames 1–1995, PNG to `//render/SwedishCoffee_v014_####.png`.
- Test frames rendered at full resolution on a 4-core CPU (no GPU), 24 adaptive samples plus OIDN: **f20 98.0 s, f900 92.3 s, f1700 106.2 s** (all 120 s or less). None is black, empty or pink.

## Review trail
`review/CHECK1.md`, `CHECK2.md`, `CHECK3.md` (with the fresh reviewer's grade) and `CHECK4.md` (final). The four mandatory check outputs are the `review/*.json` files.
