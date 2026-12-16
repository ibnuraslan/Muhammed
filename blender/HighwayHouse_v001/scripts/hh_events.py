"""Prop events, vehicles passes, excavator, neighbours, shake, lights sweeps, DOF, render settings."""
import bpy, math, random
from mathutils import Vector, Matrix, Euler
from hh_common import *
import hh_env as E
import hh_vehicles as VH
from hh_story import hold, FEND, lin, ease_pts, pchip
import hh_shots as SH

R_ = math.radians
FLOOR, YARD, ROOF = SH.FLOOR, SH.YARD, SH.ROOF

def key_static(o, f, loc, rot=(0, 0, 0)):
    o.rotation_mode = "XYZ"
    o.location = loc; o.rotation_euler = rot
    o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)

def hand_off(t=(0, 0.07, -0.04), rx=0.0, ry=0.0, rz=0.0):
    return Matrix.Translation(t) @ Euler((R_(rx), R_(ry), R_(rz)), "XYZ").to_matrix().to_4x4()

def props_timeline(pr, OM, OF, P, H):
    env, card, folded, folded2 = pr["envelope"], pr["card"], pr["folded"], pr["folded2"]
    # envelope: official (left hand) -> step -> OM right hand -> folded -> under the table leg
    hold(env, OF.a, "mixamorig:LeftHand", 228, 478, offset=hand_off((0.09, 0.08, -0.03), rx=90))
    hold(card, OF.a, "mixamorig:RightHand", 228, 462, offset=hand_off((-0.07, 0.07, -0.025), rx=90))
    sc0 = bpy.context.scene; sc0.frame_set(507)
    pbr = OM.a.rig.pose.bones["mixamorig:RightHand"]
    Mh = OM.a.rig.matrix_world @ pbr.matrix @ hand_off((0.0, 0.08, -0.03), rx=90)
    ex, ey = Mh.translation.x, Mh.translation.y
    key_static(env, 479, (ex, ey, FLOOR + 0.004), (0, 0, R_(20)))
    key_static(env, 506, (ex, ey, FLOOR + 0.004), (0, 0, R_(20)))
    hold(env, OM.a, "mixamorig:RightHand", 507, 596, offset=hand_off((0.0, 0.08, -0.03), rx=90))
    hold(folded, OM.a, "mixamorig:RightHand", 597, 648, offset="copy:Envelope")
    vis_ranges(env, [(228, 596)])
    vis_ranges(card, [(228, 470), (2381, 2536)])
    # the card goes back into the envelope when he pushes it away (hidden), reappears in S12
    leg = (1.72, -2.20, FLOOR + 0.006)
    key_static(folded, 649, leg, (0, 0, R_(30)))
    key_static(folded, 1674, leg, (0, 0, R_(30)))
    key_static(folded, 1690, (leg[0] + 0.012, leg[1] - 0.01, leg[2]), (0, 0, R_(32)))        # nudged by the truck
    key_static(folded, 2016, (leg[0] + 0.012, leg[1] - 0.01, leg[2]), (0, 0, R_(32)))
    key_static(folded, 2032, (leg[0] + 0.18, leg[1] - 0.10, leg[2]), (0, 0, R_(55)))         # slides fully out
    key_static(folded, 2203, (leg[0] + 0.18, leg[1] - 0.10, leg[2]), (0, 0, R_(55)))
    vis_ranges(folded, [(597, 2250)])
    vis_ranges(folded2, [(2300, 2380)])
    # glow on the money / vibration beats (card emission)
    cm = bpy.data.materials["OfferCard"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    for f, v in ((1, 0), (262, 0), (275, 0.35), (340, 0.35), (360, 0.1), (2380, 0.05), (2440, 0.3), (2470, 0.3), (2500, 0.1)):
        cm.default_value = v; cm.keyframe_insert("default_value", frame=f)
    em = bpy.data.materials["EnvelopeRed"].node_tree.nodes["Principled BSDF"]
    em.inputs["Emission Color"].default_value = (1.0, 0.55, 0.1, 1)
    for f, v in ((1, 0), (2020, 0), (2032, 0.8), (2060, 0.8), (2080, 0.0), (1736, 0.0), (1690, 0.6), (1725, 0.6), (1680, 0.0)):   # 1680: no glow drift through S10 (was interpolating up from f1)
        em.inputs["Emission Strength"].default_value = v; em.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
    # bowl + chopsticks (S10)
    hold(pr["bowl"], OM.a, "mixamorig:LeftHand", 1453, 1870, offset=hand_off((0, 0.07, -0.06), rx=180))
    hold(pr["chopsticks"], OM.a, "mixamorig:RightHand", 1453, 1695, offset=hand_off((0.0, 0.02, -0.03), rx=-25))
    key_static(pr["chopsticks"], 1696, (1.62, -1.75, 1.225), (0, 0, R_(-60)))      # dropped on the table when he lunges
    vis_ranges(pr["bowl"], [(1453, 1870)]); vis_ranges(pr["chopsticks"], [(1453, 1870)])
    for c in pr["bowl"].children:
        vis_ranges(c, [(1453, 1870)])
    for c in pr["chopsticks"].children:
        vis_ranges(c, [(1453, 1870)])
    # egg: on the wall shelf from S10 start, rolls off at the truck pass, lands in his palm at 1717
    sc = bpy.context.scene
    sc.frame_set(1717)
    pb = OM.a.rig.pose.bones["mixamorig:RightHand"]
    Mh = OM.a.rig.matrix_world @ pb.matrix @ hand_off((0, 0.06, -0.05))
    tgt = Mh.translation
    egg = pr["egg"]
    key_static(egg, 1450, (H["xf"] - 0.1, -0.62, 1.66))
    key_static(egg, 1688, (H["xf"] - 0.1, -0.62, 1.66))
    key_static(egg, 1702, (H["xf"] - 0.1, -0.98, 1.66), (R_(-200), 0, 0))
    mid = Vector(((H["xf"] - 0.1 + tgt.x) / 2, (-0.98 + tgt.y) / 2, 1.55))
    key_static(egg, 1710, tuple(mid), (R_(-300), 0, 0))
    key_static(egg, 1716, tuple(tgt), (R_(-340), 0, 0))
    hold(egg, OM.a, "mixamorig:RightHand", 1717, 1870)
    vis_ranges(egg, [(1450, 1870)])
    vis_ranges(pr["eggshelf"], [(1, FEND)])
    # photo frame: on the table, falls face-down at 1765, picked up into the box in S11
    fr = pr["photo"]
    key_static(fr, 1, (1.62, -0.95, 1.225), (0, 0, R_(-90)))
    key_static(fr, 1758, (1.62, -0.95, 1.225), (0, 0, R_(-90)))
    key_static(fr, 1768, (1.62, -0.95, 1.225), (0, R_(-90) * 0 , R_(-90)))
    fr.rotation_euler = (R_(-90), 0, R_(-90)); fr.keyframe_insert("rotation_euler", frame=1772)
    key_static(fr, 1772, (1.62, -0.95, 1.225), (R_(-90), 0, R_(-90)))
    key_static(fr, 2099, (1.62, -0.95, 1.225), (R_(-90), 0, R_(-90)))
    vis_ranges(fr, [(1, 2120)])
    for c in fr.children:
        vis_ranges(c, [(1, 2120)])
    # packing box on the table (S11/S12)
    bxs = pr["boxsrc"]
    box_root = instance_of(bxs, "PackBox", bxs.users_collection[0], (1.27, -1.25, 1.225), (0, 0, R_(8)))
    mn, mx = bbox_world([o for o in box_root.children_recursive])
    hgt = mx.z - mn.z
    s = 0.36 / max(1e-3, max(mx.x - mn.x, mx.y - mn.y))
    box_root.scale = (s, s, s)
    bpy.context.view_layer.update()
    mn, mx = bbox_world([o for o in box_root.children_recursive])
    box_root.location.z += 1.225 - mn.z
    bpy.context.view_layer.update()
    mn, mx = bbox_world([o for o in box_root.children_recursive])
    box_top = mx.z
    for o in [box_root] + list(box_root.children_recursive):
        vis_ranges(o, [(2056, 2250)])
    # boxes on the hero car roof
    car_boxes = []
    for k, (dx, dy, dz, rz) in enumerate(((-0.5, 0.0, 0, 5), (0.35, 0.05, 0, -8), (-0.1, 0.0, 0.36, 12))):
        b = instance_of(bxs, f"CarBox{k}", bxs.users_collection[0], (0, 0, 0), (0, 0, R_(rz)), s)
        car_boxes.append((b, dx, dy, dz))
    for o in [bxs] + list(bxs.children_recursive):
        o.hide_render = True; o.hide_viewport = True
    # bag visible only in the tunnel walk
    for o in [pr["bag"]] + list(pr["bag"].children_recursive):
        vis_ranges(o, [(880, 1205)])
    return box_top, car_boxes

# ------------------------------------------------------------------ vehicles
def lane_xy(x, side, lane):
    return (x, E.edge_y(x, side, E.lane_center_v(lane)))

def drive(root, side, lane, x_of_f, frames, z=E.DZ):
    """Key a vehicle root along a lane: x(f); heading from the lane tangent."""
    for f in frames:
        x = x_of_f(f)
        x2 = x + (0.5 if side < 0 else -0.5)
        p = lane_xy(x, side, lane); q = lane_xy(x2, side, lane)
        yaw = math.atan2(q[1] - p[1], q[0] - p[0])
        root.location = (p[0], p[1], z); root.keyframe_insert("location", frame=f)
        root.rotation_euler = (0, 0, yaw); root.keyframe_insert("rotation_euler", frame=f)
    for fc in fcurves(root):
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"

def truck_passes(truck):
    root = truck
    root.rotation_mode = "XYZ"
    passes = [
        ((1, 176), -1, 1, lambda f: -22 + (f - 1) * 0.42),        # S1 south, +X, right under the opening camera
        ((1250, 1372), 1, 1, lambda f: 34 - (f - 1250) * 0.42),   # S8 north, -X, behind him on the roof
        ((1590, 1830), 1, 2, lambda f: 82 - (f - 1590) * 0.45),   # S10 north: headlight in the window, then the shake
        ((1975, 2062), 1, 2, lambda f: 22 - (f - 1975) * 0.45),   # S11 rumble at night
        ((2425, FEND), -1, 2, lambda f: -36 + (f - 2425) * 0.42), # S12 south (seen from the crane / top-down)
    ]
    vis(root, 0, False)
    for (a, b), side, lane, xf in passes:
        drive(root, side, lane, xf, range(a, b + 1, 4))
        for o in [root] + list(root.children_recursive):
            vis(o, a, True); vis(o, b + 1, False)

def excavator_anim(ex_root, slew):
    ex_root.rotation_mode = "XYZ"; slew.rotation_mode = "XYZ"
    key_static(ex_root, 600, (12.3, -1.6, YARD), (0, 0, math.pi))
    key_static(ex_root, 760, (12.3, -1.6, YARD), (0, 0, math.pi))
    key_static(ex_root, 788, (16.0, -2.8, YARD), (0, 0, math.pi + 0.4))
    for f, a in ((600, 70), (648, 60), (662, -8), (664, -5), (690, -5), (704, 40), (718, 15), (732, 45), (746, 10), (760, 40)):
        slew.rotation_euler = (0, 0, R_(a)); slew.keyframe_insert("rotation_euler", frame=f)
    for o in [ex_root] + list(ex_root.children_recursive):
        vis_ranges(o, [(630, 789)])

def hero_car(car_root, car_boxes, CAR):
    car_root.rotation_mode = "XYZ"
    key_static(car_root, 1, (CAR[0], CAR[1], YARD + 0.01), (0, 0, 0))
    key_static(car_root, 2538, (CAR[0], CAR[1], YARD + 0.01), (0, 0, 0))
    for f in range(2540, FEND + 1, 1):
        t = (f - 2538) / 60.0
        car_root.location = (CAR[0] + 0.5 * 4.0 * t * t, CAR[1], YARD + 0.01); car_root.keyframe_insert("location", frame=f)
    for b, dx, dy, dz in car_boxes:
        b.parent = car_root; b.location = (dx, dy, 1.55 + dz)
    for o in [car_root] + list(car_root.children_recursive):
        vis_ranges(o, [(2240, FEND)])

def neighbours(C, house):
    """Neighbour houses in the paddies (pre-construction), demolished during the time-lapse."""
    rub_m = ph_material("dry_ground_01", 1.0, "Rubble")
    spots = [(-62, 38, 0.6, 0.9), (55, 58, 2.2, 1.0), (78, -52, -0.8, 0.95), (-50, -60, 1.3, 1.05), (-95, 5, 0.2, 1.0)]
    out = []
    import bmesh
    for k, (x, y, rz, s) in enumerate(spots):
        n = bpy.data.objects.new(f"Neighbour_{k}", house.data); C.objects.link(n)
        n.location = (x, y, 0); n.rotation_euler = (0, 0, rz); n.scale = (s, s, s)
        f_demo = 676 + 14 * k
        n.keyframe_insert("scale", frame=f_demo)
        n.scale = (s, s, 0.06); n.keyframe_insert("scale", frame=f_demo + 10)
        vis_ranges(n, [(200, f_demo + 10)])
        rb = bpy.data.objects.new(f"Rubble_{k}", bpy.data.meshes.new(f"Rubble_{k}")); C.objects.link(rb)
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=4.5)
        rnd = random.Random(k)
        for v in bm.verts:
            v.co.z = max(0.0, v.co.z) * 0.35 + rnd.uniform(-0.25, 0.25)
            v.co.x *= rnd.uniform(0.85, 1.15)
        bm.to_mesh(rb.data); bm.free()
        rb.data.materials.append(rub_m); rb.location = (x, y, 0)
        vis_ranges(rb, [(f_demo + 6, 720)])
        # dust puff (soft emissive-free translucent spheres that grow and fade)
        out.append(n)
    return out

def interior_shake(P, pr):
    """S10 truck pass: table walks, tea set rattles, bulb swings; S4 wobble; S11 table jump."""
    t = P["table"]; t.rotation_mode = "XYZ"
    base = t.location.copy(); r0 = t.rotation_euler.copy()
    def tk(f, dx=0.0, dy=0.0, rx=0.0, ry=0.0):
        t.location = (base.x + dx, base.y + dy, base.z); t.keyframe_insert("location", frame=f)
        t.rotation_euler = (r0.x + R_(rx), r0.y + R_(ry), r0.z); t.keyframe_insert("rotation_euler", frame=f)
    tk(1)
    # S4: wobble when he leans on it, steady after the shim (f648)
    for f, rx in ((560, 0), (564, 0.9), (569, -0.7), (574, 0.5), (579, -0.35), (585, 0.2), (592, 0)):
        tk(f, rx=rx)
    # S10 shake f1668-1820 (8 Hz-ish), table walks 1 cm
    rnd = random.Random(7)
    for f in range(1666, 1824, 4):
        amp = math.sin(math.pi * (f - 1666) / 158)
        tk(f, dx=0.006 * amp * rnd.uniform(-1, 1) + 0.01 * (f - 1666) / 158, dy=0.004 * amp * rnd.uniform(-1, 1),
           rx=0.5 * amp * rnd.uniform(-1, 1), ry=0.5 * amp * rnd.uniform(-1, 1))
    tk(1826, dx=0.01)
    # S11 night truck: the table jumps
    for f, dx, rx in ((2018, 0.01, 0), (2022, 0.014, 1.2), (2027, 0.016, -0.8), (2032, 0.018, 0.3), (2036, 0.018, 0)):
        tk(f, dx=dx, rx=rx)
    # tea set rattles with the table
    ts = pr["teaset"]; ts.rotation_mode = "XYZ"; tb = ts.location.copy(); tr = ts.rotation_euler.copy()
    ts.keyframe_insert("location", frame=1); ts.keyframe_insert("rotation_euler", frame=1)
    for f in range(1666, 1824, 3):
        amp = math.sin(math.pi * (f - 1666) / 158)
        ts.location = (tb.x + 0.004 * amp * rnd.uniform(-1, 1) + 0.01 * (f - 1666) / 158, tb.y + 0.004 * amp * rnd.uniform(-1, 1), tb.z + 0.002 * amp * abs(rnd.uniform(-1, 1)))
        ts.rotation_euler = (tr.x, tr.y, tr.z + R_(2.5) * amp * rnd.uniform(-1, 1))
        ts.keyframe_insert("location", frame=f); ts.keyframe_insert("rotation_euler", frame=f)
    ts.location = (tb.x + 0.01, tb.y, tb.z); ts.keyframe_insert("location", frame=1826)
    # bulb swing (decaying pendulum) after the truck
    piv = P["bulb_pivot"]; piv.rotation_mode = "XYZ"
    piv.keyframe_insert("rotation_euler", frame=1)
    for f in range(1676, 1900, 6):
        a = 7.0 * math.exp(-(f - 1676) / 90.0) * math.sin(2 * math.pi * (f - 1676) / 72.0)
        piv.rotation_euler = (R_(a), R_(0.4 * a), 0); piv.keyframe_insert("rotation_euler", frame=f)
    piv.rotation_euler = (0, 0, 0); piv.keyframe_insert("rotation_euler", frame=1906)

def headlight_sweeps(C):
    """S11: headlights of passing cars sweep the ceiling through the window (spot light outside, moving)."""
    L = bpy.data.lights.new("HeadSweep", "SPOT"); L.energy = 0; L.spot_size = R_(35); L.color = (1.0, 0.95, 0.85)
    o = bpy.data.objects.new("HeadSweep", L); C.objects.link(o)
    o.rotation_mode = "XYZ"
    for f in range(1, FEND, 40):
        pass
    sweeps = [(1895, 1935), (1945, 1980), (1990, 2040)]
    L.keyframe_insert("energy", frame=1)
    for a, b in sweeps:
        for f, u in ((a, 0.0), (b, 1.0)):
            y = -6.0 + 9.0 * u
            o.location = (9.0, y, 6.5); o.keyframe_insert("location", frame=f)
            d = Vector((0.0, -1.2, 3.4)) - Vector(o.location)
            o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler(); o.keyframe_insert("rotation_euler", frame=f)
        L.energy = 0; L.keyframe_insert("energy", frame=a - 1)
        L.energy = 6000; L.keyframe_insert("energy", frame=a + 4)
        L.energy = 6000; L.keyframe_insert("energy", frame=b - 4)
        L.energy = 0; L.keyframe_insert("energy", frame=b + 1)
    return o
