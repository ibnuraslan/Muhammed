# WTF-016_v203 "Their Own Photo Was Hanging in the Vacation Rental"
Vertical 1080×1920, 60 fps, Cycles, timed to the client VO. Plan: `blender/director/plans/WTF-016_PLAN.md`. Log: `STATUS.md`.
v203 = rebuilt from scripts (not a patch of v202) for the client rule of Dec 28 and the director's 12-point full audit.

Cast: MAIN (father), WOMAN (elder daughter) + a recoloured WOMAN copy (second daughter, coral), CHILD_TEE (son), OLDER (rental owner),
SECOND (photographer); the family ten years younger in the photo/beach = copies of the same rigs (same clothes → recognisable).

Rebuild (scratch assets: rigs + glb + Poly Haven, see `scripts/build.py` header):
1. `blender -b --factory-startup --python scripts/build.py -- ASSETS PHOTO_DIR photo` (renders the print + masks; `scripts/make_glow.py`).
2. `blender -b --factory-startup --python scripts/build.py -- ASSETS PHOTO_DIR OUT.blend`
3. `scripts/package.py` → `scripts/dedupe.py` → `scripts/slim.py` (size pass: decimates dense meshes nothing frames closely, drops the
   shoulder correctives, shares identical meshes with object-linked materials) = the package.
4. `render_range.sh` per range → `scripts/assemble.sh segments OUT.mp4 [540|1440]`.

Shots (film frames): S1 1–193 the family walks in with suitcases (camera dollies back with them) · S2 194–431 MAIN notices, over his
shoulder onto the print · S3a 432–500 push into the print, MAIN's young self outlined · S3b 501–592 live beach: young MAIN's face ·
S3c 593–658 MAIN today · S4 659–790 both daughters lean in to the photo · S5a/b 791–868 the brother outlined, live close-up · S6 869–936
the son today · S7a 937–1000 the girls in the water (outlined) · S7b 1001–1079 the daughters laugh · S8 1080–1200 MAIN puts the phone to
his ear · S9 1201–1262 the owner answers · S10a/b 1263–1410 the photographer flies the drone from the beach, the drone over the beach ·
S11 1411–1513 the owner hangs the print in an empty rental · S12 1514–1630 over the photographer's shoulder: the RC screen, shutter flash ·
S13 1631–1786 drone POV descending on the family · S14 1787–1876 the family in the room, push in on MAIN · S15 1877–1960 the house exterior ·
S16a 1961–2040 MAIN's realisation · S16b 2041–2220 pull back from the daughters to the whole family in front of the photo (credit line last 2 s).
