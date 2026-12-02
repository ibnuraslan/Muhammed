# Documentary toolkit: cel-shaded "2D-3D" style

This toolkit produces the channel's history documentaries in its house style. The Laos and Czechoslovak Legion films were made with it. Read this file fully before starting.

## 1. Setup (run once per container)

```bash
pip install kokoro-onnx soundfile scipy numpy pillow
mkdir -p kokoro_model && curl -L -o kokoro_model/model.onnx https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
cp toolkit/kokoro/voices.npz kokoro_model/
for d in sfx sfx2; do mkdir -p toolkit/$d/wav; for f in toolkit/$d/*.*; do b=$(basename "${f%.*}"); ffmpeg -v error -y -i "$f" -ar 44100 -ac 1 toolkit/$d/wav/$b.wav; done; done
```

Work in a scratch directory. Copy `toolkit/three/` there, and add your own section files next to it. Serve it with `python3 -m http.server 8765` from inside the `three` directory. If the container restarts, start the server again.

Chromium and Playwright are already installed (`require('playwright')`).

## 2. Pipeline

### Script

Split the narration into one line per shot, in the format `shot_name|sentence`. Separate paragraphs with a blank line. Write all numbers out as words: "nineteen sixty-one", "fifty-eight". Strip every citation link.

### Narration

- Voice: **bm_fable**, speed 1.0, `lang='en-gb'`.
- Use `audio/build_vo_example.py` as the template. Change VOICE to bm_fable and the paths to `kokoro_model/`, and set the pronunciation replacements.
- The script outputs `vo_full.wav` and `timeline.json`, which lists each shot's start and end times.
- Keep the pauses short. The client hates long gaps, which make the narration feel robotic.

### Scenes

All rendering uses three.js MeshToonMaterial through `lib3.js`.

1. Write one shared module for sets and props, plus one module for maps (see `examples/laos/lao.js`, `laosets.js`, `laomaps.js`).
2. Split the timeline into about 5 section files, `xx1.js` to `xx5.js`. Each exports `RANGE = {from, to}`, `SHOTS = {cueIndex: (t, lt, d) => {...}}` and `build(cues)`.
3. Open each section at `film3.html?sec=N&tl=<timeline.json>&pre=xx`.

Study the Laos examples closely. They show the expected density and quality.

### Test frames

```bash
node tfr.js <sec> <outdir> <frames...>
```

Edit `tfr.js` so its URL uses your timeline file and prefix. Then look at the test frames before you render anything.

### Render

```bash
node cap3.js <sec> <outdir> 4 all
```

This renders 1920×1080 at 24 fps. It skips frames that already exist, so to re-render a shot, delete its frames and run it again.

### Review

This step is mandatory, because the client will not review the film themselves.

1. Build contact sheets of every second of the film:
   ```bash
   python3 revsheet.py <outdir> <timeline> rv/s 0 <seconds>
   ```
2. Inspect every sheet for the defects listed under the quality rules below.
3. Fix each defect, re-render the affected frames, and spot-check the result.

### Audio mix

Narration, plus period-appropriate music generated procedurally, plus sound effects from `toolkit/sfx*/wav`. Use `audio/audio_laos_example.py` as the template. Keep the narration clearly on top.

### Encode

```bash
ffmpeg -framerate 24 -i out/%05d.jpg -i mix.wav -c:v libx264 -crf 20 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart final_720p.mp4
```

Add `-vf scale=1280:720` to that command. Also make a copy under 95 MB for git, with `-crf 27` and `-preset slow`.

### Thumbnail

1280×720. Take a strong frame and add 2–3 lines of huge Anton text (`audio/Anton.ttf`, `audio/mk.py`) in yellow (255,214,90) and white, with a black stroke. Place the text high enough that it is not hugging the bottom edge.

## 3. The client's quality rules

These are lessons from the client's feedback. Breaking them causes rework.

- No intro or title card. The film opens straight on the first scene.
- Every cue gets its own composed scene with motion. Never reuse a 60–90 second block of scenes for the rest of the film. The client wants many scenes with plenty happening: cinematic camera moves, characters acting, and effects such as smoke, fire and snow.
- The style is cel-shaded 3D (toon materials, painted skies, outlines) mixed with 2D overlays: maps, documents, captions and stat cards. Avoid photo-real looks and AI-looking imagery.
- The physics must be correct:
  - Feet stand on the ground; nobody floats or sinks.
  - Nothing clips through anything else: limbs through walls or sandbags, trains through people, and so on.
  - Objects never float in the air.
  - Flags sit at the top of their poles and are attached.
  - People board through open doors.
  - Nobody walks on water.
  - River and water surfaces don't flicker.
  - The camera never sits inside geometry.
- Faces need eyes, and hats must not cover them.
- Text:
  - Every caption needs a dark backing plate.
  - Text never overflows its paper or sign.
  - Text is readable at 720p.
  - Use the Cinzel font for captions.
- Visuals must match the narration in each shot, including season, place, era, uniforms and flags.
- Check for black frames and stale frames, then check every second of the film.

## 4. Deliverables

When the film is finished, commit these to your branch in `<topic>-video/`:

- `<topic>.mp4`, the copy under 95 MB
- `thumbnail.jpg`
- `title.txt`, containing 3 title options and a description
- `src/`, containing all section and set files, the timeline and the audio script

Then push. Report back with the branch name and the paths.
