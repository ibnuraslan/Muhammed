import bpy, sys, math, os, random
from mathutils import Vector, Matrix
R = math.radians
P = "/home/user/Muhammed/blender/pipeline/"
exec(open(P + "anim_lib.py").read()); exec(open(P + "hand_poses.py").read())
out = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene; RAFT = bpy.data.objects["Raft"]; DECK = sc["DECK"]
# ---- eye fix (cornea transparent) for both characters
g = bpy.data.node_groups["EnhancedEye"]
Pn = next(n for n in g.nodes if n.type == "BSDF_PRINCIPLED"); OUTN = next(n for n in g.nodes if n.type == "GROUP_OUTPUT")
tl = [l for l in g.links if l.to_node == Pn and l.to_socket.name == "Transmission Weight"]; src = tl[0].from_socket if tl else None
for l in tl: g.links.remove(l)
Pn.inputs["Transmission Weight"].default_value = 0.0
ol = [l for l in g.links if l.from_node == Pn and l.to_node == OUTN][0]; osock = ol.to_socket; g.links.remove(ol)
tr = g.nodes.new("ShaderNodeBsdfTransparent"); mx = g.nodes.new("ShaderNodeMixShader")
if src: g.links.new(src, mx.inputs[0])
g.links.new(Pn.outputs[0], mx.inputs[1]); g.links.new(tr.outputs[0], mx.inputs[2]); g.links.new(mx.outputs[0], osock)
# ---- wardrobe: plain faded shirt (no print), faded navy trousers; rescuer: yellow oilskin overalls
def recolor(matname, col, rough=0.8, keep_tex_mult=True):
    m = bpy.data.materials[matname]; N = m.node_tree.nodes; L = m.node_tree.links; b = N["Principled BSDF"]
    for l in list(L):
        if l.to_node == b and l.to_socket.name == "Base Color": L.remove(l)
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    # fabric weave noise so it is not flat
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 180; nz.inputs["Detail"].default_value = 6
    bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.12; L.new(nz.outputs[0], bump.inputs["Height"])
    if not b.inputs["Normal"].is_linked: L.new(bump.outputs[0], b.inputs["Normal"])
    nz2 = N.new("ShaderNodeTexNoise"); nz2.inputs["Scale"].default_value = 6
    mxc = N.new("ShaderNodeMix"); mxc.data_type = 'RGBA'; mxc.inputs[0].default_value = 0.25
    mxc.inputs[6].default_value = (*col, 1); mxc.inputs[7].default_value = (col[0]*0.7, col[1]*0.7, col[2]*0.7, 1)
    L.new(nz2.outputs[0], mxc.inputs[0]); L.new(mxc.outputs[2], b.inputs["Base Color"])
cloth = [m.name for m in bpy.data.materials if m.name.startswith("Sailor.male_casualsuit04")][0]
# casualsuit04 = T-shirt + jeans in one material: colour by texture luminance -> keep texture but kill the print by desaturating + tint
m = bpy.data.materials[cloth]; N = m.node_tree.nodes; L = m.node_tree.links; b = N["Principled BSDF"]
dt = N["diffuseTexture"]
# separate shirt (upper UVs) from jeans using the texture's own colour: jeans are blue denim, shirt blue too -> use UV v
uv = N.new("ShaderNodeUVMap"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(uv.outputs[0], sp.inputs[0])
print("CLOTH", cloth, dt.image.name, dt.image.size[:])
dt.image.save_render if False else None
dt.image = bpy.data.images.load(os.path.abspath("tex/sailor_clothes.png"))
# Rescuer overalls -> yellow oilskin
rm = [m.name for m in bpy.data.materials if m.name.startswith("Rescuer.male_worksuit01")][0]
recolor(rm, (0.95, 0.62, 0.05), rough=0.45)
# canvas: plain sun-bleached canvas colour
cmat = bpy.data.materials["Canvas"]; N = cmat.node_tree.nodes
for n in N:
    if n.type == 'HUE_SAT': n.inputs["Saturation"].default_value = 0.0
    if n.type == 'MIX' and n.blend_type == 'MULTIPLY': n.inputs[7].default_value = (1.0, 0.86, 0.62, 1)
# water: deeper; underwater volume: less milky
wm = bpy.data.materials["Water"]
for n in wm.node_tree.nodes:
    if n.type == 'MIX' and n.data_type == 'RGBA' and tuple(n.inputs[6].default_value)[:3] == (0.01, 0.30, 0.42):
        pass
vm = bpy.data.materials["UnderVolume"]; pv = [n for n in vm.node_tree.nodes if n.type == 'PRINCIPLED_VOLUME'][0]
pv.inputs["Density"].default_value = 0.02; pv.inputs["Color"].default_value = (0.1, 0.45, 0.85, 1); pv.inputs["Absorption Color"].default_value = (0.02, 0.25, 0.55, 1)
pv.inputs["Anisotropy"].default_value = 0.6
# ---- characters: IK controls, hand limits, parent to raft
for nm in ("Sailor", "Rescuer"):
    rig = bpy.data.objects[nm]; Rg = make_human_ctrl(rig); add_hand_limits(rig)
    for s in "LR":
        pb = rig.pose.bones["lowerarm01." + s]; pb.use_ik_limit_x = True; pb.ik_min_x = R(-40); pb.ik_max_x = R(105)
bpy.data.objects["Sailor"].parent = RAFT
bpy.data.objects["Rescuer"].parent = bpy.data.objects["Boat"]
bpy.ops.wm.save_as_mainfile(filepath=out); print("SAVED", out)
