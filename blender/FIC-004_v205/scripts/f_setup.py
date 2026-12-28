# ---- stage 1: scene, world, the five sets, cast
from hlib import *
import assets as A, sets as S, chars, perf, char as CH
V = Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; vl = bpy.context.view_layer; OB = bpy.data.objects
FEND = 3715; sc.frame_start, sc.frame_end = 1, FEND; sc.render.fps = 60; sc.render.engine = 'CYCLES'
FONT = os.path.join(HERE, '..', '..', 'assets', 'fonts', 'Montserrat-ExtraBold.ttf')
BRAND = os.path.join(HERE, '..', '..', 'assets', 'brand')
def U(n): return os.path.join(UI, n)
O1, O2, O3, O4, O5 = V((0, 0, 0)), V((100, 0, 0)), V((0, 100, 0)), V((100, 100, 0)), V((200, 0, 0))
C_CLIN, CL = S.clinic(O1, UI, FONT)
C_HOSP, HO = S.hospital(O2, UI, FONT)
C_ST, ST = S.street(O3, UI, FONT)
C_PENT, PE = S.penthouse(O4, UI, FONT, BRAND)
C_DRM, DR = S.dream(O5, UI, FONT)
# chair orientations (chairs face -Y at rz=0: rz = yaw + 90)
CL['SrcChair'].rotation_euler.z = math.radians(270); CL['RcpChair'].rotation_euler.z = math.radians(270)
HO['chair'].rotation_euler.z = math.radians(180); HO['chair'].location = O2 + V((-0.72, -0.86, 0))
if PE['chair']: PE['chair'].rotation_euler.z = math.radians(180)
# ---- world: city HDRI (street sky + penthouse windows); interiors are closed boxes
w = bpy.data.worlds.new('World'); sc.world = w; w.use_nodes = True; N = w.node_tree.nodes; L = w.node_tree.links
t = N.new('ShaderNodeTexEnvironment'); t.image = bpy.data.images.load(os.path.join(A.PH, 'hdri', 'canary_wharf_2k.hdr'))
mp_ = N.new('ShaderNodeMapping'); tc = N.new('ShaderNodeTexCoord'); L.new(tc.outputs['Generated'], mp_.inputs['Vector']); L.new(mp_.outputs[0], t.inputs[0])
mp_.inputs['Rotation'].default_value = (0, 0, math.radians(30))
L.new(t.outputs[0], N['Background'].inputs[0]); N['Background'].inputs[1].default_value = 1.0
# ---- cast
C_CH = coll('CHAR')
FROOT, FRIG, FBODY, FIK = chars.father(os.path.join(RIGD, 'Main_rig.blend'), C_CH)
RROOT, RRIG, RBODY, RIK = chars.rich(os.path.join(RIGD, 'Second_rig.blend'), C_CH)
DAD = perf.Actor('dad', FROOT, FRIG, FBODY, FIK, FEND)
VIC = perf.Actor('vic', RROOT, RRIG, RBODY, RIK, FEND)
DAD_MESH = [o for o in bpy.data.collections['Grafter'].objects if o.type == 'MESH']
VIC_MESH = [o for o in bpy.data.collections['Rich'].objects if o.type == 'MESH']
# ghost silhouettes for shot 7 (baked standing poses, adults only), made before any animation exists
import cast as CS
C_GH = coll('GHOSTS')
def ghost_mat():
    m = bpy.data.materials.new('GhostM'); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; N.remove(N['Principled BSDF'])
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
    e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (*srgb('#6FEFFF'), 1); e.inputs[1].default_value = 5.0
    tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader')
    mr = N.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = 0.25; mr.inputs['To Max'].default_value = 1.0; L.new(lw.outputs['Facing'], mr.inputs['Value'])
    fac = N.new('ShaderNodeValue'); fac.name = 'GHOST_FADE'; fac.outputs[0].default_value = 1.0
    mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; L.new(mr.outputs['Result'], mu.inputs[0]); L.new(fac.outputs[0], mu.inputs[1])
    L.new(mu.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], N['Material Output'].inputs['Surface']); return m
GHM = ghost_mat()
GHOSTS = []
for k, (rig, meshes, pose) in enumerate(((FRIG, DAD_MESH, {'LeftArm': (0, 0, 62), 'RightArm': (0, 0, -62), 'Spine': (8, 0, 0), 'Neck': (14, 0, 0)}),
                                          (RRIG, VIC_MESH, {'LeftArm': (0, 0, 58), 'RightArm': (0, 0, -64), 'Head': (-6, 12, 0)}),
                                          (FRIG, DAD_MESH, {'LeftArm': (0, 0, 66), 'RightArm': (0, 0, -55), 'Spine': (-4, 10, 0), 'Head': (4, -10, 0)}))):
    for bn, e in pose.items():
        pb = rig.pose.bones['mixamorig:' + bn]; pb.rotation_mode = 'XYZ'; pb.rotation_euler = [math.radians(x) for x in e]
    vl.update()
    g = CS.bake_pose(rig, meshes, f'Ghost{k}', C_GH, decimate=0.25)
    g.data.materials.clear(); g.data.materials.append(GHM); g.visible_shadow = False; g.hide_render = True; GHOSTS.append(g)
    for pb in rig.pose.bones: pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.rotation_euler = (0, 0, 0)
    vl.update()
print('SETUP_DONE')
