"""PoolDrainTrap v005 stage D: retime every key onto the client VO (blender/briefs/batch3/vo/C10_VO.mp3) per beat.
blender -b anim.blend --python 05_retime.py -- vo/retime_C10.json vo/C10_VO.mp3 out.blend
Uses blender/pipeline/retime_to_vo.py (piecewise-linear warp per beat anchor), then starts the VO strip at
frame 1 + vo_offset_frames (0.5 s of the open before the first word)."""
import bpy, sys, json, runpy
a = sys.argv[sys.argv.index("--") + 1:]
cfg = json.load(open(a[0]))
_save = bpy.ops.wm.save_as_mainfile
bpy.ops.wm.save_as_mainfile = lambda **k: None          # run the pipeline warp, save after our strip offset
exec(open("/home/user/Muhammed/blender/pipeline/retime_to_vo.py").read())
bpy.ops.wm.save_as_mainfile = _save
sc = bpy.context.scene
for s in (sc.sequence_editor.strips if hasattr(sc.sequence_editor, "strips") else sc.sequence_editor.sequences):
    s.frame_start = 1 + cfg.get("vo_offset_frames", 0)
    print("VO strip at", s.frame_start, "ends", s.frame_final_end)
sc.frame_start, sc.frame_end = 1, cfg["end"]
bpy.ops.wm.save_as_mainfile(filepath=a[2])
print("RETIME_OK", a[2], sc.frame_end)
