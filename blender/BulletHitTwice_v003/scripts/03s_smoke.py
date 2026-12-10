"""BulletHitTwice v003 stage C2 (director, v002 review): the aftermath smoke.
v002 left the blast's surface blobs (Smoke00-12, Fire*, FireCore*) hanging, static, over the aftermath shots after the
black: a lumpy brown "clay" cloud for ~3 s. v003 hides those blobs while the frame is black (E["BLACK"]) and puts in
their place a soft, translucent smoke column over the broken stump that rises, expands and thins out to nothing over
~1.5 s, then is hidden. The blast phase itself (BLAST..BLACK) is unchanged.
blender -b c2.blend --python 03s_smoke.py -- c3.blend"""
import bpy, sys, json, math, random
from mathutils import Vector
OUT = sys.argv[sys.argv.index("--") + 1:][0]
sc = bpy.context.scene; O = bpy.data.objects
E = json.loads(sc["E"])
BLACK, T0 = E["BLACK"], E["BLACK_END"]          # 1612 (frame goes black), 1624 (picture back)
FADE = 92                                        # ~1.5 s at 60 fps: thinned out to nothing
T1 = T0 + FADE + 12                              # hidden (density already 0)

def vis(o, f, show):
    o.hide_render = not show; o.hide_viewport = not show
    o.keyframe_insert("hide_render", frame=f); o.keyframe_insert("hide_viewport", frame=f)
    ad = o.animation_data
    for layer in ad.action.layers:
        for strip in layer.strips:
            for cb in strip.channelbags:
                for fc in cb.fcurves:
                    if fc.data_path.startswith("hide"):
                        for k in fc.keyframe_points: k.interpolation = 'CONSTANT'

# 1. the old static blobs go while the screen is black
OLD = [o for o in O if o.name.startswith(("Smoke", "Fire")) and not o.name.startswith("SmokeW")]
for o in OLD: vis(o, BLACK + 2, False)

# 2. the smoke material, on camera-facing soft sprites (v003 tests: a Principled Volume read grainy at 9 samples and
#    cost 122 s/frame; closed translucent spheres stacked past the 12 transparent bounces and went opaque grey).
#    One transparent layer per puff: grey-brown, round soft falloff to nothing at the rim, churning 4D noise breaks it
#    into wisps, per-puff opacity "dens" is keyed.
m = bpy.data.materials.new("M_SmokeColumn"); m.use_nodes = True; nt = m.node_tree
for n in list(nt.nodes): nt.nodes.remove(n)
out = nt.nodes.new("ShaderNodeOutputMaterial")
pb = nt.nodes.new("ShaderNodeBsdfPrincipled")
pb.inputs["Base Color"].default_value = (0.42, 0.37, 0.32, 1); pb.inputs["Roughness"].default_value = 1.0
tr = nt.nodes.new("ShaderNodeBsdfTransparent")
mx = nt.nodes.new("ShaderNodeMixShader")
tc = nt.nodes.new("ShaderNodeTexCoord")
ln = nt.nodes.new("ShaderNodeVectorMath"); ln.operation = 'LENGTH'; nt.links.new(tc.outputs["Object"], ln.inputs[0])
fo = nt.nodes.new("ShaderNodeMapRange"); fo.interpolation_type = 'SMOOTHERSTEP'
fo.inputs["From Min"].default_value = 1.0; fo.inputs["From Max"].default_value = 0.15     # 0 at the rim, 1 at the centre
nt.links.new(ln.outputs["Value"], fo.inputs["Value"])
nz = nt.nodes.new("ShaderNodeTexNoise"); nz.noise_dimensions = '4D'
nz.inputs["Scale"].default_value = 1.6; nz.inputs["Detail"].default_value = 5.0; nz.inputs["Roughness"].default_value = 0.6
nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
W = nz.inputs["W"]
nm = nt.nodes.new("ShaderNodeMapRange"); nm.inputs["From Min"].default_value = 0.30; nm.inputs["From Max"].default_value = 0.68
nt.links.new(nz.outputs["Fac"], nm.inputs["Value"])
at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_type = 'OBJECT'; at.attribute_name = "dens"
m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY'; nt.links.new(fo.outputs["Result"], m1.inputs[0]); nt.links.new(nm.outputs["Result"], m1.inputs[1])
m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = 'MULTIPLY'; nt.links.new(m1.outputs[0], m2.inputs[0]); nt.links.new(at.outputs["Fac"], m2.inputs[1])
m3 = nt.nodes.new("ShaderNodeClamp"); nt.links.new(m2.outputs[0], m3.inputs["Value"])
nt.links.new(m3.outputs[0], mx.inputs["Fac"]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(pb.outputs[0], mx.inputs[2])
nt.links.new(mx.outputs[0], out.inputs["Surface"])
# the churn: noise W runs linearly through the shot
for f, w in ((BLACK, 0.0), (T1, (T1 - BLACK) / 60.0 * 0.45)):
    W.default_value = w; W.keyframe_insert("default_value", frame=f)
for layer in nt.animation_data.action.layers:
    for strip in layer.strips:
        for cb in strip.channelbags:
            for fc in cb.fcurves:
                for k in fc.keyframe_points: k.interpolation = 'LINEAR'

# 3. the puffs: a column over the broken stump, wider and fuller near the top, rising faster than it spreads
col = bpy.data.collections.get("FX") or sc.collection
bpy.ops.mesh.primitive_plane_add(size=2.0)
base = bpy.context.active_object; me = base.data; me.name = "SmokeColumnPuff"; bpy.data.objects.remove(base)
me.materials.append(m)
random.seed(905)
STEM = Vector((0.0, 0.0, 1.12))                  # inside the splintered top of the stump (spikes z 1.04-1.34)
WIND = Vector((0.0, 0.35, 0.0))                   # a slight drift across the frame (camera looks along +x)
N = 9
CAMP = {}
for f in range(BLACK + 2, T1 + 1, 4):
    sc.frame_set(f); CAMP[f] = sc.camera.matrix_world.translation.copy()
PUFFS = []
for i in range(N):
    h = i / (N - 1)                               # 0 at the stump, 1 at the top of the column
    o = bpy.data.objects.new("SmokeCol%02d" % i, me); col.objects.link(o); PUFFS.append(o)
    o.visible_shadow = False                      # sprites cast no shadow
    dt = o.constraints.new('DAMPED_TRACK'); dt.target = sc.camera; dt.track_axis = 'TRACK_Z'     # always face the lens
    a = random.uniform(0, 2 * math.pi); sp = 0.1 + 1.1 * h
    p0 = STEM + Vector((math.cos(a) * sp, math.sin(a) * sp, 0.15 + 5.4 * h))
    r0 = 0.55 + 1.85 * h
    vz = 0.55 + 0.9 * h                           # m/s
    grow = 1.35 + 0.35 * h
    dens0 = 0.9 - 0.35 * h
    f_end = T0 + int(FADE * (0.80 + 0.20 * (1 - h)))   # the top thins first, the stem lasts the full ~1.5 s
    o["dens"] = 0.0
    vis(o, 1, False); vis(o, BLACK + 2, True); vis(o, T1, False)
    for f in range(BLACK + 2, T1 + 1, 4):
        t = (f - BLACK) / 60.0
        u = min(1.0, max(0.0, (f - T0) / (f_end - T0)))
        q = p0 + Vector((0, 0, vz * t + 0.25 * t * t)) + WIND * t * (0.5 + h)
        o.location = q + (CAMP[f] - q).normalized() * 1.25        # sprite stands in front of the stump, never cuts the wood
        s = r0 * (1.0 + (grow - 1.0) * min(1.0, t / 1.6))
        o.scale = (s, s, s)
        o["dens"] = dens0 * (1.0 - u * u * (3 - 2 * u)) if f < f_end else 0.0
        o.keyframe_insert("location", frame=f); o.keyframe_insert("scale", frame=f)
        o.keyframe_insert('["dens"]', frame=f)
cy = sc.cycles

print("LOG smoke column", N, "puffs, frames", BLACK + 2, "->", T1, "fade by", T0 + FADE)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("SMOKE_OK", OUT)
