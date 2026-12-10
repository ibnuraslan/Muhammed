"""C25 character helpers: MPFB build + face controls (lid droop, brow raise, smile)."""
import bpy, math
from mathutils import Vector, Euler
from bl_ext.user_default.mpfb.services.humanservice import HumanService

def build(name, age=0.2, hair="bob02", clothes=("female_casualsuit01",), skin="young_caucasian_female",
          gender=0.0, brows="eyebrow010", race=None, weight=0.5, height=0.5, muscle=0.5, shoes=True):
    before = set(bpy.data.objects)
    info = HumanService._create_default_human_info_dict()
    info["name"] = name
    info["phenotype"] = {"gender": gender, "age": age, "muscle": muscle, "weight": weight, "proportions": 0.5,
        "height": height, "cupsize": 0.5, "firmness": 0.5,
        "race": race or {"asian": 0.0, "caucasian": 1.0, "african": 0.0}}
    info["rig"] = "default"
    info["eyes"] = "high-poly/high-poly.mhclo"
    info["eyebrows"] = "%s/%s.mhclo" % (brows, brows)
    info["eyelashes"] = "eyelashes01/eyelashes01.mhclo"
    info["teeth"] = "teeth_base/teeth_base.mhclo"
    info["tongue"] = "tongue01/tongue01.mhclo"
    info["hair"] = "%s/%s.mhclo" % (hair, hair)
    cl = ["%s/%s.mhclo" % (c, c) for c in clothes]
    if shoes: cl.append("shoes02/shoes02.mhclo")
    info["clothes"] = cl
    info["skin_mhmat"] = "%s/%s.mhmat" % (skin, skin)
    info["skin_material_type"] = "ENHANCED_SSS"
    info["eyes_material_type"] = "MAKESKIN"
    s = HumanService.get_default_deserialization_settings(); s["subdiv_levels"] = 1
    HumanService.deserialize_from_dict(info, s)
    new = [o for o in bpy.data.objects if o not in before]
    rig = [o for o in new if o.type == 'ARMATURE'][0]
    for o in new:
        if 'eyelash' in o.name or 'eyebrow' in o.name: o.visible_glossy = False   # no lash reflections streaking across the wet eye
    lash = [o for o in new if 'eyelash' in o.name]
    if lash:
        lo = lash[0]; vg = {g.name: g for g in lo.vertex_groups}
        UPPER = {}
        for sd in ('L', 'R'):
            up = vg.get('orbicularis03.' + sd)
            if not up: continue
            ids = [v.index for v in lo.data.vertices if any(g.group == up.index and g.weight > 0.01 for g in v.groups)]
            UPPER[sd] = set(ids)
            up.add(ids, 1.0, 'REPLACE')
            for nm in ('head', 'orbicularis04.' + sd, 'eye.' + sd):
                if nm in vg: vg[nm].remove(ids)
        # lid rotates about the eye centre, so keeping every upper-lash vertex outside the eyeball radius
        # at rest keeps it outside at every lid angle (no lash cards seen through the cornea)
        eyeo = [o for o in new if 'high-poly' in o.name]
        if eyeo:
            from mathutils import Vector as _V
            ev = eyeo[0].data.vertices
            # tuck the eyeballs 4% inward so a lowered lid never cuts into the eyeball (dark streaks in the white)
            for sd in ('L', 'R'):
                ec0 = rig.data.bones['eye.' + sd].head_local
                for v in ev:
                    if (v.co - ec0).length < 0.02: v.co = ec0 + (v.co - ec0) * 0.96
            for sd in ('L', 'R'):
                ec = rig.data.bones['eye.' + sd].head_local
                pts = [v.co for v in ev if (v.co - ec).length < 0.02]
                if not pts: continue
                rad = max((p_ - ec).length for p_ in pts) + 0.0012
                for v in lo.data.vertices:
                    d = v.co - ec
                    if d.length < rad and v.index in UPPER.get(sd, ()):
                        v.co = ec + d.normalized() * rad
    for pb in rig.pose.bones: pb.rotation_mode = 'QUATERNION'
    return rig, new

def parts(rig):
    return {o.name.split('.', 1)[1] if '.' in o.name else o.name: o for o in rig.children}

def eye_fix(objs):
    """Kill refractive cornea transmission (black-hole eyes) on eye materials."""
    for o in objs:
        if o.type != 'MESH': continue
        for sl in o.material_slots:
            m = sl.material
            if not m or not m.use_nodes: continue
            trees = [m.node_tree] + [n.node_tree for n in m.node_tree.nodes if n.type == 'GROUP' and n.node_tree]
            for t in trees:
                for n in t.nodes:
                    if n.type == 'BSDF_PRINCIPLED':
                        tw = n.inputs.get('Transmission Weight')
                        if tw and (tw.default_value > 0 or tw.is_linked) and 'high-poly' in o.name:
                            for l in list(tw.links): t.links.remove(l)
                            tw.default_value = 0.0

def key_bone(rig, bone, frame, rot=None, loc=None):
    pb = rig.pose.bones[bone]
    pb.rotation_mode = 'XYZ'
    if rot is not None:
        pb.rotation_euler = Euler(rot, 'XYZ'); pb.keyframe_insert('rotation_euler', frame=frame)
    if loc is not None:
        pb.location = Vector(loc); pb.keyframe_insert('location', frame=frame)

# face controls --------------------------------------------------------------
# lid: 0 = normally open, 1 = fully closed.  droop baseline for ptosis ~0.55
LID_CLOSE_DEG = 40.0   # 40 deg closes the child lid fully (28 left a slit with lashes over the eyeball)
PTOSIS = set()   # rigs whose LEFT lid droops; the right eye opens normally unless the lids close
def lids(rig, frame, upper, side=('L', 'R')):
    for s in side:
        v = upper
        if rig.name in PTOSIS and s == 'R' and 0.0 < v < 0.9: v = 0.04
        key_bone(rig, 'orbicularis03.' + s, frame, rot=(math.radians(-LID_CLOSE_DEG * v), 0, 0))
    return
    for s in side:
        key_bone(rig, 'orbicularis03.' + s, frame, rot=(math.radians(-LID_CLOSE_DEG * upper), 0, 0))

def brows(rig, frame, raise_mm):
    for s in ('L', 'R'):
        for b in ('oculi01.', 'oculi02.'):
            key_bone(rig, b + s, frame, loc=(0, raise_mm / 1000.0 * 0.6, 0))
