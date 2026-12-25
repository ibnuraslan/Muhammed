# ---- stage 1: scene, sets at far offsets, cast, props, world
from hlib import *
import assets as A, hairfix, wardrobe, char as CH, perf, cast
import set_booth, set_office, set_street, set_apartment, set_bank, set_rally
V = Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; vl = bpy.context.view_layer; OB = bpy.data.objects
FEND = 6113; sc.frame_start, sc.frame_end = 1, FEND; sc.render.fps = 60; sc.render.engine = 'CYCLES'
FONT = os.path.join(HERE, '..', '..', 'assets', 'fonts', 'Montserrat-ExtraBold.ttf')
BRAND = os.path.join(HERE, '..', '..', 'assets', 'brand')
def U(n): return os.path.join(UI, n)
BO, OO, SO, AO, KO, RO = V((0, 0, 0)), V((200, 0, 0)), V((0, 200, 0)), V((200, 200, 0)), V((400, 0, 0)), V((400, 200, 0))
ui = dict(wall=sorted(glob.glob(U('ad_*.png'))), emp_monitor=U('emp_monitor.png'), pad_idle=U('pad_idle.png'), elev=U('elev_atlas.png'),
          city=U('city.png'), city_evening=U('city_evening.png'), city_street=U('city_street.png'), game=U('game.png'), billboard=U('billboard.png'),
          laptop0=U('laptop_search.png'), banner=U('banner.png'), placard=sorted(glob.glob(U('placard_*.png'))), whiteboard=U('whiteboard.png'))
C_BOOTH, CAMS, HB = set_booth.build(BO, BRAND)
bpy.ops.mesh.primitive_plane_add(size=1, location=BO + V((0, 0, 5.2))); bc = bpy.context.active_object; bc.name = 'BoothCeiling'; bc.scale = (14, 14, 1)
link_to(bc, C_BOOTH); bc.data.materials.append(mat_basic('BoothCeilM', '#0A0A0B', rough=0.9))
C_OFF, OFF = set_office.build(OO, ui, FONT)
C_ST, ST = set_street.build(SO, ui)
C_APT, APT = set_apartment.build(AO, ui)
C_BANK, BANK = set_bank.build(KO, FONT)
C_RALLY, RALLY = set_rally.build(RO, FONT, ui)
# ---- cast
C_CH = coll('CHAR')
GROOT, RIGO, BODY = CH.append_grafter(RIG, C_CH)
hairfix.apply(); wardrobe.add_restpos(OB['Main_Body']); wardrobe.add_restpos(OB['Main_Shirt']); wardrobe.lead()
MAIN = bpy.data.collections['Grafter']
# DOUBLE (own materials, suit)
C_DBL, DRIG, DMP = wardrobe.make_double(MAIN, 'Dbl'); C_CH.children.link(C_DBL)
DROOT = OB.new('Dbl_ROOT', None); C_CH.objects.link(DROOT); off = DRIG.location.copy(); DRIG.parent = DROOT; DRIG.location = off
DBODY = OB['Dbl_Body']
# supporting rigs share one set of per-object-driven materials (copied once from the LEAD's)
C_SUPSRC, SUPSRC, SUPMP = cast.duplicate_rig(MAIN, 'Sup')
for o in SUPMP.values():
    if o.type == 'MESH':
        for s in o.material_slots:
            if s.material and not s.material.name.startswith('Sup_'):
                nm = 'Sup_' + s.material.name.split('_', 1)[-1]
                s.material = bpy.data.materials.get(nm) or s.material.copy()
                s.material.name = nm
SUPM = cast.support_materials('Sup_')
def make_support(name, look):
    c, rig, mp = cast.duplicate_rig(C_SUPSRC, name); C_CH.children.link(c)
    root = OB.new(name + '_ROOT', None); C_CH.objects.link(root); off = rig.location.copy(); rig.parent = root; rig.location = off
    cast.set_look(list(mp.values()), **cast.LOOKS[look])
    body = next(o for o in mp.values() if o.name.endswith('_Body'))
    return root, rig, body, list(mp.values())
SUPA = make_support('SupA', 'emp')        # EMP in the office, friend (cafe) and street man (street): looks keyed per shot
G1 = make_support('G1', 'guard'); G2 = make_support('G2', 'guard')
# extras library (baked posed snapshots) uses the source support rig, kept hidden
for o in SUPMP.values(): o.hide_render = True; o.hide_viewport = True
ACT = {}
def mk_actor(key, root, rig, body):
    ikt = CH.add_ik(rig, C_CH)
    for s_ in ('R', 'L'): ikt[s_][2].pole_angle = 0.0
    ACT[key] = perf.Actor(key, root, rig, body, ikt, FEND); return ACT[key]
LEAD = mk_actor('lead', GROOT, RIGO, BODY)
DBL = mk_actor('dbl', DROOT, DRIG, DBODY)
EMP = mk_actor('supa', SUPA[0], SUPA[1], SUPA[2])
GD1 = mk_actor('g1', G1[0], G1[1], G1[2]); GD2 = mk_actor('g2', G2[0], G2[1], G2[2])
# guard caps (in-house: crown + brim, Child Of the head bone later) and gloves (dark skin multiplier on hands is enough at OOF)
# ---- world: HDRI for reflections and sky (interiors are closed boxes)
w = bpy.data.worlds.new('World'); sc.world = w; w.use_nodes = True; N = w.node_tree.nodes; L = w.node_tree.links
t = N.new('ShaderNodeTexEnvironment'); t.image = bpy.data.images.load(os.path.join(A.PH, 'hdri', 'wide_street_01_2k.hdr'))
mp_ = N.new('ShaderNodeMapping'); tc = N.new('ShaderNodeTexCoord'); L.new(tc.outputs['Generated'], mp_.inputs['Vector']); L.new(mp_.outputs[0], t.inputs[0])
mp_.inputs['Rotation'].default_value = (0, 0, math.radians(60))
L.new(t.outputs[0], N['Background'].inputs[0]); N['Background'].inputs[1].default_value = 0.8
# street sun lights only the street + characters (light linking)
C_SUNRX = bpy.data.collections.new('SunReceivers'); C_SUNRX.children.link(C_ST); C_SUNRX.children.link(C_CH); C_SUNRX.children.link(C_RALLY)
ST['sun'].light_linking.receiver_collection = C_SUNRX
print('SETUP_DONE')
