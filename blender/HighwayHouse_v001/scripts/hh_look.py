"""Reference look (blender/STYLE_REFERENCE_LOOK.md): bright, saturated, colourful, rim-lit characters."""
import bpy, math
from mathutils import Vector
from hh_common import fcurves, set_interp

def grade(sc, sat=1.22):
    vs = sc.view_settings
    vs.view_transform = "AgX"; vs.look = "AgX - Punchy"
    # client: 'faded' intro -> extra contrast (true blacks, bright highlights) via the view curve (no compositor needed)
    vs.use_curve_mapping = True
    cu = vs.curve_mapping.curves[3]
    cu.points[0].location = (0.0, 0.0); cu.points[1].location = (1.0, 1.0)
    cu.points.new(0.22, 0.16); cu.points.new(0.75, 0.82)
    vs.curve_mapping.update()
    # NOTE: the 5.2 compositor needs a GPU/EGL context (aborts headless), so the +sat grade is applied in post
    # (ffmpeg eq=saturation / PIL) on the rendered frames. See post_grade.py.
    sc.render.use_compositing = False

def recolor_cardigan(body, rgb=(0.72, 0.05, 0.04), z0=0.50, z1=0.87):
    """Grey knit cardigan -> bold colour. Mask: low saturation, mid value, rest-pose height band (Generated z)."""
    m = body.data.materials[0]; nt = m.node_tree; N = nt.nodes; L = nt.links
    bsdf = [n for n in N if n.type == "BSDF_PRINCIPLED"][0]
    src = bsdf.inputs["Base Color"].links[0].from_socket
    hsv = N.new("ShaderNodeSeparateColor"); hsv.mode = "HSV"; L.new(src, hsv.inputs[0])
    def cmp(sock, op, v):
        n = N.new("ShaderNodeMath"); n.operation = op; L.new(sock, n.inputs[0]); n.inputs[1].default_value = v; return n.outputs[0]
    def mul(a, b):
        n = N.new("ShaderNodeMath"); n.operation = "MULTIPLY"; L.new(a, n.inputs[0]); L.new(b, n.inputs[1]); return n.outputs[0]
    tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], sep.inputs[0])
    def ramp(sock, lo, hi, invert=False):
        n = N.new("ShaderNodeMapRange"); n.interpolation_type = "SMOOTHSTEP"; L.new(sock, n.inputs["Value"])
        n.inputs["From Min"].default_value = lo; n.inputs["From Max"].default_value = hi
        n.inputs["To Min"].default_value = 1.0 if invert else 0.0; n.inputs["To Max"].default_value = 0.0 if invert else 1.0
        return n.outputs["Result"]
    # smooth masks (hard thresholds left red speckles on near-black texels): dark, unsaturated, torso/arm band
    m_s = ramp(hsv.outputs[1], 0.22, 0.38, invert=True)
    m_v = ramp(hsv.outputs[2], 0.50, 0.70, invert=True)
    m_z = mul(ramp(sep.outputs[2], z0 - 0.03, z0 + 0.02), ramp(sep.outputs[2], z1 - 0.02, z1 + 0.03, invert=True))
    mask = mul(mul(m_s, m_v), m_z)
    # colour keeps the knit detail as shading: rgb * (0.55 + 1.6 * value)  (black texels still read as the colour)
    gain = N.new("ShaderNodeMath"); gain.operation = "MULTIPLY_ADD"; L.new(hsv.outputs[2], gain.inputs[0])
    gain.inputs[1].default_value = 1.6; gain.inputs[2].default_value = 0.55
    tint = N.new("ShaderNodeMix"); tint.data_type = "RGBA"; tint.blend_type = "MULTIPLY"; tint.inputs["Factor"].default_value = 1.0
    comb = N.new("ShaderNodeCombineColor"); L.new(gain.outputs[0], comb.inputs[0]); L.new(gain.outputs[0], comb.inputs[1]); L.new(gain.outputs[0], comb.inputs[2])
    L.new(comb.outputs[0], tint.inputs["A"]); tint.inputs["B"].default_value = (*rgb, 1)
    mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"
    L.new(mask, mix.inputs["Factor"]); L.new(src, mix.inputs["A"]); L.new(tint.outputs["Result"], mix.inputs["B"])
    L.new(mix.outputs["Result"], bsdf.inputs["Base Color"])

def warm_skin(body):
    m = body.data.materials[0]; b = [n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"][0]
    b.inputs["Subsurface Weight"].default_value = 0.08
    b.inputs["Subsurface Radius"].default_value = (0.6, 0.25, 0.12)
    b.inputs["Subsurface Scale"].default_value = 0.01

def rim_lights(sc, chars, C, step=4, energy=90.0):
    """One area rim light per character, opposite the camera behind the head, linked to that character only."""
    cam = sc.camera
    rims = []
    for rig, body in chars:
        L = bpy.data.lights.new("Rim_" + rig.name, "AREA"); L.energy = energy; L.size = 0.6
        L.color = (1.0, 0.92, 0.8)
        o = bpy.data.objects.new("Rim_" + rig.name, L); C.objects.link(o)
        o.visible_camera = False; o.visible_glossy = False   # an edge-on area light reads as a thin line in shot
        rc = bpy.data.collections.new("RimRecv_" + rig.name)
        rc.objects.link(body)
        try:
            o.light_linking.receiver_collection = rc
        except Exception as e:
            print("light linking failed", e)
        rims.append((o, rig, body))
    for f in range(sc.frame_start, sc.frame_end + 1, step):
        sc.frame_set(f)
        cp = cam.matrix_world.translation
        for o, rig, body in rims:
            hb = rig.pose.bones["mixamorig:Head"] if "mixamorig:Head" in rig.pose.bones else rig.pose.bones["head"]
            h = rig.matrix_world @ hb.head
            away = (h - cp); away.z = 0
            if away.length < 1e-3:
                away = Vector((0, 1, 0))
            away.normalize()
            p = h + away * 1.1 + Vector((0, 0, 0.7))
            o.location = p
            o.rotation_euler = (h - p).to_track_quat("-Z", "Y").to_euler()
            o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
            vis_on = not body.hide_render
            o.data.energy = energy if vis_on else 0.0
            o.data.keyframe_insert("energy", frame=f)
    for o, rig, body in rims:
        set_interp(o, "LINEAR"); set_interp(o.data, "CONSTANT")
    return rims


def brighten_facade(obj, cream=(0.96, 0.9, 0.78), amount=0.45):
    """Client: bright white/cream facade. Lighten the Tripo house albedo toward cream (keeps the texture detail)."""
    m = obj.data.materials[0]; nt = m.node_tree
    bsdf = [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"][0]
    if not bsdf.inputs["Base Color"].links:
        return
    src = bsdf.inputs["Base Color"].links[0].from_socket
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "SCREEN"
    mix.inputs["Factor"].default_value = amount
    nt.links.new(src, mix.inputs["A"]); mix.inputs["B"].default_value = (*cream, 1)
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
