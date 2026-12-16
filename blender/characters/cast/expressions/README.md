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

## Keys (use ONE expression key at a time, BLINK can be mixed with any)
| Key | What moves |
|---|---|
| NEUTRAL | Relaxes the sculpted grin: the higher mouth corner is pulled down (at most 3.5 mm). |
| REGRET_SAD | NEUTRAL + corners down, inner brows up, upper lids 30 % lowered, slight chin pout. Reads with head down. |
| SURPRISE | NEUTRAL + brows up, lids a touch wider, jaw opens about 4.5 mm (rotation about a hinge under the ears). A material mask (`mouth_gap` attribute × driven `MouthOpen` value) darkens the stretched lip line. |
| ANGRY | NEUTRAL + brows down and in, lips pressed, slight squint. |
| BIG_SMILE | Half NEUTRAL + both corners up and out, cheeks up, lower lids up. |
| BLINK | Upper lids down (at most 5.6 mm) and lower lids up until they meet. |

## Rules built in
- Only the head moves. The mask is 1 from the chin up and 0 at the neck pivot, and it is limited to the head sphere. Every move is also local, around a landmark.
- UVs are never touched, so the paint travels with the skin.
- Every vertex moves at most 6 mm (real-world mm; the scale comes from the pupil distance, taken as 63 mm).
- Moves follow the face surface only gently. Depth corrections are clamped to 0.8 mm, so the moves never follow cliffs, lid folds or nostrils (that tore the earlier tests).
- Mouth sculpted OPEN (teeth showing, e.g. Benny): the jaw split is placed just above the lower lip, inside the dark interior, so the teeth never stretch.

## Limits (be honest with the client)
- The expression is partly PAINTED into the Tripo texture (Leo's smirk creases, Benny's open laugh with teeth). A 6 mm geometry-only change cannot remove a painted expression.
  - On Leo, NEUTRAL, SAD and SMILE are subtle.
  - On Benny, every key except SURPRISE and BLINK still reads as "laughing".
  - Strong expressions need a re-texture (or a Tripo regeneration from a neutral-face image).
- BLINK compresses the painted eye into a lash line. It reads as closed at film distance but is not a modelled eyelid.
