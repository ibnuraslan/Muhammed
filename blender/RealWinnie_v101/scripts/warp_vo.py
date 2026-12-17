# warp_vo.py -- retime the built film onto the client VO: warps every object/data keyframe AND every NLA strip
# (bear / crow / child clips) through piecewise-linear anchors, sets the frame range and adds the VO strip.
# blender -b built.blend --python warp_vo.py -- anchors.json vo.mp3 out.blend
import bpy, sys, json
a = sys.argv[sys.argv.index("--") + 1:]
cfg = json.load(open(a[0])); VO, OUT = a[1], a[2]
FPS = cfg.get("fps", 60)
AN = [(o, n if n is not None else 1 + round(t * FPS)) for o, n, t in cfg["anchors"]]
def warp(x):
    if x <= AN[0][0]: return AN[0][1] + (x - AN[0][0])
    for (a0, b0), (a1, b1) in zip(AN, AN[1:]):
        if x <= a1: return b0 + (x - a0) * (b1 - b0) / (a1 - a0)
    return AN[-1][1] + (x - AN[-1][0])
# actions driven on the scene timeline (object / data level), not the clip actions used inside NLA strips
timeline = set()
for coll in (bpy.data.objects, bpy.data.cameras, bpy.data.lights, bpy.data.materials, bpy.data.curves, bpy.data.meshes):
    for idb in coll:
        ad = getattr(idb, "animation_data", None)
        if ad and ad.action: timeline.add(ad.action)
nk = 0
for act in timeline:
    for layer in act.layers:
        for strip in layer.strips:
            for cb in strip.channelbags:
                for fc in cb.fcurves:
                    prev = None
                    for kp in fc.keyframe_points:
                        x = round(warp(kp.co.x))
                        if prev is not None and x <= prev: x = prev + 1   # keep 1-frame cuts as 1-frame cuts
                        dl = kp.co.x - kp.handle_left.x; dr = kp.handle_right.x - kp.co.x
                        kp.co.x = x; kp.handle_left.x = x - dl * 0.7; kp.handle_right.x = x + dr * 0.7
                        prev = x; nk += 1
                    fc.update()
ns_ = 0
for o in bpy.data.objects:
    ad = o.animation_data
    if not ad: continue
    for tr in ad.nla_tracks:
        for st in sorted(tr.strips, key=lambda s: s.frame_start):
            s, e = st.frame_start, st.frame_end
            nsf, nef = warp(s), warp(e)
            st.scale = st.scale * (nef - nsf) / (e - s)
            st.frame_start_ui = nsf
            ns_ += 1
sc = bpy.context.scene
sc.frame_start, sc.frame_end = 1, cfg["end"]
se = sc.sequence_editor or sc.sequence_editor_create()
strips = se.strips if hasattr(se, "strips") else se.sequences
for s in list(strips): strips.remove(s)
strips.new_sound("VO", VO, channel=1, frame_start=1)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("WARP_OK keys", nk, "strips", ns_, "end", cfg["end"])
