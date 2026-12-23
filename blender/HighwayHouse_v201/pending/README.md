# Pending (not in the shipped files)
`seating_fixes.patch`: seating/posture and grip fixes for S9–S14. They are checked on the build but not rendered, because the
re-render was stopped for the audio-only delivery.
- Chair scaled to 0.8 (seat 0.47 m) and the car to 1.12. The pelvis rests on the plinth, chair and car seat surfaces.
- Box carry: hands keyed with the box every 3 frames, palms flat on the side walls. The photo frame starts S12
  lifted clear of the box rim (the 2069 key is CONSTANT across the cut).
- body_prop_cross on the fixed build: 0 visible crossings on plinth, chair, table, box and frame. The car leg crossings
  are all hidden by the bodywork.
To ship them: `git apply blender/HighwayHouse_v201/pending/seating_fixes.patch`, rebuild set.blend and film.blend,
re-render f1485–2543, re-assemble the preview and 2K with `mix_audiofix`, re-package, watch, and push as a new version.
