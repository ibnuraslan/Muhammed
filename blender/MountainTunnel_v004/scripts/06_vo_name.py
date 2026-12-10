"""Name the packed voiceover after this version (same audio bytes as MountainTunnel_v004_VO.mp3; v003 carried the v002 name).
blender -b final_tidy.blend --python 06_vo_name.py
After package_for_farm.py (which remaps relative paths on save-as), the packed file's sound path is set again to
//MountainTunnel_v004_VO.mp3 and saved with relative_remap=False (see README build order)."""
import bpy
for s in bpy.data.sounds:
    if "_VO" in s.name:
        s.name = "MountainTunnel_v004_VO.mp3"
        s.filepath = "//MountainTunnel_v004_VO.mp3"
        assert s.packed_file
        print("VO_RENAMED", s.name, s.filepath)
bpy.ops.wm.save_mainfile()
