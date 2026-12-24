# WTF-022_v201 build status

## 08:52 UTC (T+0)
- Brief, rules, script and VO read. VO 33.96 s, transcribed (vo/words.json, 93 words). Director sub-agent started.
## 09:10 UTC
- Director plan written and audited (blender/director/plans/WTF-022_PLAN.md). Build retimed to the real word timestamps.
- Built: teal lab with windows to an aqua cloudless sky, Poly Haven CC0 props, a procedural cryostat (frost that creeps,
  vapour, clamps, shutter, pump flywheel, gauge, viewport, logo plate), a control console with a big green button,
  a microscope bench; the macro trap (superconductor disc, coils with a rotating glow chase, gold sphere that lifts off and
  spins up to a streak, field rings, lit gap, sound-wave rings, marker dot); a hair-vs-sphere stage; in-world number holograms.
- MAIN = the lead scientist (the Grafter rig from C32, hair/skin fix). Screen share ~45% of the film.
## 09:30 UTC
- Full low-res watch pass (350 frames). Faults found and fixed: box-origin bug (animated boxes and holo panels moved around
  the world origin), a macro stage floor that z-fought the lab floor (black band), zero-strength emission rendering black,
  camera inside the chamber (S10) and ending on the back of MAIN's head, glassy sphere, cluttered rings in S11,
  holo panel frame drawn as a white line, hair comparison at different depths, button press through the panel top
  (limb check), static S9/S12.
- The director session could not be messaged from here (cross-session send refused), so this session renders all ranges.
## 09:48 UTC
- Final preview render started from the packed file: 540x960, odd frames (30 fps), 8 spp + OIDN, 2 workers x 2 threads.
  Measured ~14 s/frame per worker on lab shots (~7 s/frame overall), ~5 s on macro shots. ETA ~11:50 UTC.
