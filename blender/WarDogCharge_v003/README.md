# WarDogCharge_v003: delivery package (fixes the round-6 review of v001/v002)

A vertical Zack-D-style film (1080×1920, 60 fps, Cycles, one continuous camera), frames **1–1760** (29.3 s), timed to the
client voiceover (28.6 s). Built from `WarDogCharge_v002` (untouched); `v001` is untouched too.

## Files
| File | What it is |
|---|---|
| `WarDogCharge_v003_60fps.blend` | The render package (84 MB): compressed, every texture and the VO packed, one baked camera |
| `WarDogCharge_v003_VO.mp3` | The client voiceover, also packed in the .blend as a sound strip at frame 1 |
| `beats.json` | Word-timed beats the film is built to |
| `review/preview.mp4` | Low-res moving preview (every 5th frame, with VO) rendered from this exact package |
| `review/STATUS.md` | The review record: every round-6 fault and how v003 fixes it |
| `SETTINGS.md` | The farm render sheet and the render-check timings |
| `CREDITS.md` | Third-party asset credits (CC BY 4.0 / CC0), with ready-to-paste credit lines |

## What changed from v002
- The landing: the dog lands clear of the kneeling runner (runner moved), the camera watches the landing from over the north-east wall.
- B5 reads as an attack: higher, wider view over the wall, the dog lunges and rears at the gunner, who flinches; the gun is knocked over.
- No push into the slot under the plank (no sandbag filling the lens); the dog stays in frame through B2–B4.
- B10: the dog guards 1.6 m from the kneeling prisoner (was 1.15) and the camera cranes up and over the dog's side, so the dog's body never crosses the prisoner's legs on screen.
- The graze is a dark red streak in the fur (it was a red disc on a white dressing that read as a flag); the plain dressing appears only at the ceremony.
- Motion-blur shutter 0.35 → 0.25; the camera swings at f290–396 and f1240–1300 are slower.
- Render budget: 14 spp for f360–720 and 12 spp for the eye macro (f1480–1527), every image over 1024 px scaled to 1024. All checked frames are under 120 s on CPU.

## Rebuild
```
B=/opt/blender/blender-5.2.2-linux-x64/blender; S=scripts
$B -b --factory-startup --python $S/00_dog_prep.py -- <assets>/dog.glb <assets>/dog_prep.blend
$B -b --python $S/01_build.py -- <assets> <polyhaven> A.blend                     # the set, people, props (GLBs from Sketchfab, see CREDITS.md)
$B -b A.blend --python $S/02_animate.py -- B.blend WarDogCharge_v003_VO.mp3     # animation + the one camera
$B -b B.blend --python $S/03_shrink.py -- <abs path>/WarDogCharge_v003_VO.mp3 C.blend
$B -b C.blend --python ../pipeline/package_for_farm.py -- WarDogCharge_v003_60fps.blend
```

## Known notes
- The medal pinning (f1526–1641): the handler's hand is on the dog's harness as he pins the medal. The round-6 review marked this "ceremony contact, to confirm with the client"; it is kept.
