# Shot-by-shot staging for 11_stage.py (exec'd there). Frames are the v003/VO frames (beats.json), unchanged.
# copy_acting(name, src_frame, f0, f1, at=(x, y), face=yaw_deg, head_pitch=deg)   set_cam(f0, f1, [(f, cam, aim, lens)])

# S01 1-143 "A statue of Jesus suddenly started leaking": macro on the toes as the drop swells, then a quick
# (0.23 s) whip round the right of the feet to a reverse angle from beside the cross: the wet feet in the foreground,
# the first believers below looking up at them (faces to camera).
WOMAN_AT = dict(at=(0.20, -1.20), face=104)     # the first believer, close below the feet (S01, S03, S02)
copy_acting("Woman", 350, 1, 143, **WOMAN_AT)
for n in FIRST3[1:]: copy_acting(n, 350, 1, 143)
set_cam(1, 143, [(1, (0.12, -1.10, 1.58), (0.02, -0.48, 1.47), 50),
                 (20, (0.08, -1.04, 1.56), (0.02, -0.48, 1.46), 50),
                 (27, (0.55, -0.80, 1.45), (0.02, -0.70, 1.45), 26),
                 (34, (0.63, -0.17, 1.22), (-0.06, -0.98, 1.50), 16),
                 (143, (0.61, -0.19, 1.25), (-0.06, -1.00, 1.52), 17)])
# S03 144-264 "what people believed was holy water": the statue on the cross, the first believers below it
copy_acting("Woman", 420, 144, 264, **WOMAN_AT)
for n in FIRST3[1:]: copy_acting(n, 420, 144, 264)
# S02 265-349 "from its feet": low reverse angle from beside the cross, the drop falls past the camera onto the wet
# plinth in the foreground, the believers beyond look up at the feet
copy_acting("Woman", 470, 265, 349, **WOMAN_AT)
for n in FIRST3[1:]: copy_acting(n, 470, 265, 349)
set_cam(265, 349, [(265, (0.64, -0.14, 0.58), (-0.03, -0.95, 0.90), 16),
                   (349, (0.62, -0.16, 0.54), (-0.03, -0.95, 0.88), 17)])
# S07 563-626 "collecting the water": low reverse angle, the red cup on the plinth fills, the crowd beyond
for n in CROWD: copy_acting(n, 480, 563, 626)
set_cam(563, 626, [(563, (0.62, -0.13, 0.62), (-0.03, -0.97, 0.64), 17),
                   (626, (0.60, -0.15, 0.60), (-0.03, -0.97, 0.63), 18)])
# S14F 1213-1350 "and leaking from the statue": the dripping feet in the foreground, the crowd looking up beyond
for n in CROWD: copy_acting(n, 350, 1213, 1350)
set_cam(1213, 1350, [(1213, (-0.62, -0.16, 1.20), (0.15, -0.92, 1.45), 17),
                     (1350, (-0.60, -0.20, 1.24), (0.16, -0.96, 1.46), 18)])

# S10 911-983 "and discovered a bathroom pipe": in v003 the caretaker walked out THROUGH the investigator (bodies
# crossing, 957-977, then an empty room). He now stays beside him with his own S09 acting.
copy_acting("CrowdM5", 838, 911, 983)
# S11 984-1049 "had caused a drain": low camera at the back wall, the drain wells up in the foreground,
# the investigator and the caretaker look down at it
copy_acting("Investigator", 809, 984, 1049, at=(60.72, -0.45), face=106, head_pitch=14)
copy_acting("CrowdM5", 809, 984, 1049, at=(59.98, -0.50), face=64, head_pitch=14)
set_cam(984, 1049, [(984, (60.50, 0.95, 0.42), (60.42, -0.30, 0.51), 15),
                    (1049, (60.48, 0.88, 0.41), (60.42, -0.30, 0.51), 15.5)])
# S12 1050-1122 "to overflow": 3/4 from the lower left, the orange coupling drips, he looks up at it
copy_acting("Investigator", 809, 1050, 1122, at=(60.85, 0.50), face=136, head_pitch=-15)
set_cam(1050, 1122, [(1050, (59.75, 0.05, 1.45), (60.66, 0.84, 1.79), 18),
                     (1122, (59.85, 0.15, 1.47), (60.66, 0.84, 1.79), 19)])
# S13 1123-1212 "Moisture was traveling through the wall": tilt down the damp streak between the two men talking
copy_acting("Investigator", 830, 1123, 1212, at=(60.85, 0.50), face=170)
copy_acting("CrowdM5", 830, 1123, 1212, at=(59.75, 0.42), face=10)
set_cam(1123, 1212, [(1123, (60.30, -0.85, 1.60), (60.30, 1.10, 1.60), 20),
                     (1212, (60.30, -0.80, 1.40), (60.30, 1.10, 0.60), 21)])
