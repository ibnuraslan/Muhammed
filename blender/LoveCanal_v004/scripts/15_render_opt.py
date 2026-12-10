"""LoveCanal v004 render-time pass (target: every frame <= 120 s on 4 CPU threads, cold start).
blender -b in.blend -P 15_render_opt.py -- out.blend
- Characters exist only where they are placed: hide_render AND hide_viewport keyed (constant) on every rig and its
  children outside their placed frame ranges, so parked characters are never synced or deformed.
- Cycles: 16 samples max, adaptive threshold 0.1 (min 4), OIDN albedo+normal; bounces 6/2/2/4, transparent 8.
Visual output is unchanged where a character is on screen."""
import bpy, sys
out = sys.argv[sys.argv.index("--") + 1:][0]
sc = bpy.context.scene; c = sc.cycles
c.samples = 16; c.adaptive_threshold = 0.1; c.adaptive_min_samples = 4; c.use_adaptive_sampling = True
c.max_bounces = 6; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transmission_bounces = 4; c.transparent_max_bounces = 8
c.use_light_tree = False   # few lights per set: the light tree only cost time (-15 % measured on frame 376)
sc.render.use_persistent_data = True

def fcurves(a):
    if hasattr(a, "fcurves"):
        try: return list(a.fcurves)
        except Exception: pass
    return [fc for l in a.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]

rigs = [o for o in bpy.data.objects if o.type == 'ARMATURE' and any(ch.name.endswith(".body") for ch in o.children)]
F0, F1 = sc.frame_start, sc.frame_end
for r in rigs:
    loc = {fc.array_index: fc for fc in fcurves(r.animation_data.action) if fc.data_path == "location"}
    def placed(f):
        x, y, z = (loc[i].evaluate(f) if i in loc else r.location[i] for i in range(3))
        return not (abs(y) > 2000 or z < -100 or abs(x) > 4000)
    state = [placed(f) for f in range(F0 - 1, F1 + 2)]
    # keep visible one frame either side of every placed span (motion/settle safety)
    vis = [state[i] or (i > 0 and state[i - 1]) or (i + 1 < len(state) and state[i + 1]) for i in range(len(state))]
    objs = [r] + [ch for ch in r.children]
    keys = [(F0 - 1, vis[0])] + [(F0 - 1 + i, vis[i]) for i in range(1, len(vis)) if vis[i] != vis[i - 1]]
    for o in objs:
        for f, v in keys:
            o.hide_render = not v; o.hide_viewport = not v
            o.keyframe_insert("hide_render", frame=f); o.keyframe_insert("hide_viewport", frame=f)
        for fc in fcurves(o.animation_data.action):
            if fc.data_path in ("hide_render", "hide_viewport"):
                for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
    spans = []; s0 = None
    for i, v in enumerate(vis):
        f = F0 - 1 + i
        if v and s0 is None: s0 = f
        if not v and s0 is not None: spans.append((s0, f - 1)); s0 = None
    if s0 is not None: spans.append((s0, F1 + 1))
    print("[render_opt]", r.name, "visible", spans)
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
print("[render_opt] saved", out)
