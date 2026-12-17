# Cast facial expressions (shape keys, head only)

`make_expressions.py` adds facial-expression shape keys to any Tripo cast GLB (one fused, textured, unrigged mesh).

```
blender -b --python make_expressions.py -- --glb ../models/leo_hartley.glb --name leo
blender -b --python make_expressions.py -- --glb ../models/benny_walsh_suit.glb --name benny
```
Needs `pip install mediapipe` for the system `python3`, plus `libegl1` (`apt-get install -y libegl1 libgles2`).
`face_landmarker.task` is the MediaPipe Face Landmarker model (Apache-2.0), kept here so runs work offline.
A full run with renders takes about 17 min on 4 CPU cores (2 min build, 14 renders at about 1 min each). Add `--no-render` to build only.

## Output
- `<name>_expressions.blend` is about 200 MB. GitHub refuses files over 100 MB, and Git LFS uploads are blocked from the build container.
  So the repo stores it as `<name>_expressions.blend.part00..02` plus a `.sha256` file. Rebuild it with:
  `cat leo_expressions.blend.part* > leo_expressions.blend && sha256sum -c leo_expressions.blend.sha256`
  It contains:
  - `<name>_BODY`: everything below a cut ring under the neck.
  - `<name>_HEAD`: the head, parented to the body. It holds the shape keys. Same UVs, material and custom normals, so the seam does not show.
  - `HEAD_PIVOT`: an empty at the top of the neck. Tripo models have no bones, so this stands in for the head bone.
- Lights, camera and sky-blue gradient world as used for the sheet.
- `<name>_contact_sheet.png` (+ `_small.jpg`) shows ORIGINAL and the 6 keys, front and 3/4, at 1080 px per tile.
- `renders/<name>_<KEY>_{front,34}.png`
- `<name>_landmarks.json`: the 478 MediaPipe landmarks in world space and the mm scale.

## Pipeline (v2, after the client review of Dec 16)
1. Detect 478 landmarks on the untouched model. Render ORIGINAL for comparison.
2. **True neutral base** (moves of up to 25 mm, smooth falloffs, nose protected):
   - A sculpted-open mouth is closed: the upper lip comes down, the jaw comes up, and the painted interior is squeezed into the lip line.
   - The mouth line is levelled through its centre and the corners are brought to rest. A grin wider than about 0.4 × the pupil distance is narrowed. Raised cheeks are lowered.
   - Nasolabial and smile folds are relaxed by Laplacian smoothing. Vertices that glTF duplicated along UV seams are welded during smoothing, so no cracks open.
   - The neutral shape becomes the mesh Basis.
3. **Texture COPY** (`<name>_basecolor_neutral.png`, `<name>_normal_neutral.png`, packed in the .blend; the GLB is untouched):
   - The mouth interior and teeth are inpainted with OpenCV, and a lip crease is painted where the lips now meet.
   - Painted smile creases are softened in the colour and normal maps.
   - All filtering stays inside the UV islands (gutter texels never bleed in).
4. Re-detect the landmarks on the neutral.
5. Build the keys as deltas from the neutral (cap 12 mm per vertex), then render the contact sheet.

## Keys (Basis = true neutral; use ONE expression key at a time, BLINK can be mixed with any)
| Key | What moves |
|---|---|
| NEUTRAL | Identical to Basis (the true neutral). Kept so every film uses the same key names. |
| REGRET_SAD | Corners down 8 mm, inner brows up 7 mm, upper lids 40 % lowered, chin pout. |
| SURPRISE | Brows up 6–7.5 mm, lids wider, jaw opens about 9 mm (rotation about a hinge under the ears). A material mask (`mouth_gap` attribute × driven `MouthOpen` value) darkens the opening. |
| ANGRY | Brows down 6.5 mm and in 2.5 mm, lips pressed, corners down, squint. |
| BIG_SMILE | Corners up 10 mm and out 5 mm, cheeks up 6 mm, lower lids up (closed-mouth grin). |
| BLINK | Upper lids down (at most 5.6 mm) and lower lids up until they meet. |

## Rules built in
- Only the head moves. The mask is 1 from the chin up and 0 at the neck pivot, and it is limited to the head sphere. Every move is also local, around a landmark.
- UVs are never touched, so the paint travels with the skin.
- Expression keys move each vertex at most 12 mm (real-world mm; the scale comes from the pupil distance, taken as 63 mm). The neutral base moves each vertex at most 25 mm.
- Moves follow the face surface only gently. Depth corrections are clamped to 0.8 mm, so the moves never follow cliffs, lid folds or nostrils (that tore the earlier tests).
- Mouth sculpted OPEN (teeth showing, e.g. Benny): the jaw split is placed just above the lower lip, inside the dark interior, so the teeth never stretch.

## Limits (seen in the 1080 px close-ups)
- The neutral is a repair of a sculpted and painted expression, not a re-model.
- **Leo:** a faint ridge and highlight remain where the deep smirk fold was (left cheek). There is a small notch at his left inner brow on REGRET_SAD and a hairline line at that brow on ANGRY. These read at close-up only, not at 540 px.
- **Benny:**
  - The closed mouth keeps small dark corner shadows (the old mouth-bag pockets, collapsed by smoothing).
  - The lips are fuller and less defined than a modelled mouth.
  - SURPRISE's opening shows stretched, darkened lip texture, not teeth or tongue.
- **BLINK** squeezes the painted eye into a lash line. It reads as closed but is not a modelled eyelid.
- The texture edits live in a copied image, packed in the .blend. The GLB and its textures are untouched.

## Cast status (all models, neutral-first v2, reviewed at 540 px and in 1080 px close-ups)
Sheets: `<name>_contact_sheet_small.jpg` (full: `<name>_contact_sheet.png`). Only Benny (suit) and Leo have their .blend in the repo (as parts).
For any other model, rebuild with `make_expressions.py` (about 2 min with `--no-render`). GLBs are on branch `claude/beautiful-ptolemy-c5vrcq`.

| Model | Verdict | Notes |
|---|---|---|
| benny_walsh_suit | NEEDS REGEN (director, Dec 16) | The closed mouth looks twisted/lumpy: the laugh was too big to close. Needs a neutral-face regeneration |
| leo_hartley | OK | Faint ridge where the smirk fold was; small brow notch on SAD at close range |
| benny_walsh | NEEDS REGEN | Same open laugh as the suit version; the sheet is kept for reference only |
| mia_chen | NEEDS REGEN (gate: asymmetric at 540 px) | The closed mouth leaves an asymmetric bulge at her left corner, visible in 3/4 |
| harold_pickett | OK | Mouth under the moustache: SAD/SMILE carried by the moustache and brows; SURPRISE opening slightly blocky at its right end |
| frank_doyle | OK, limited | Grin is sculpted deep into cheeks and jowls, so NEUTRAL still smiles; ANGRY/SMILE are mild |
| cole_maddox | OK | Tiny dark speck under the chin in 3/4 SURPRISE |
| adam_shah | NOT close-up ready | A hair lock lies on his right brow and deforms with SAD/SURPRISE/ANGRY; the right brow bends into an "M" on SURPRISE. Fine at wide/phone size only |
