"""Vehicles: hero hatchback, DA KRAS truck (Tripo cab + trailer), excavator, traffic swarm on lane paths."""
import bpy, bmesh, math, random, os
from hh_common import *
import hh_env as E

LOGO = os.path.join(os.path.dirname(ROOT), "assets", "brand", "DaKrasFilms_logo_dark.png")

def lights_material():
    """Shared head/tail light emission, strength keyed through node 'night'."""
    out = {}
    for nm, col in (("HeadLamp", (1.0, 0.95, 0.85)), ("TailLamp", (1.0, 0.05, 0.02))):
        m = bpy.data.materials.new(nm); m.use_nodes = True
        nt = m.node_tree; nt.nodes.clear()
        e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (*col, 1); e.name = "em"
        e.inputs[1].default_value = 2.0
        o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(e.outputs[0], o.inputs[0])
        out[nm] = m
    return out

def key_lamps(L, f, night):
    for nm, mx in (("HeadLamp", 60.0), ("TailLamp", 25.0)):
        s = L[nm].node_tree.nodes["em"].inputs[1]
        s.default_value = 2.0 + night * mx
        s.keyframe_insert("default_value", frame=f)

def tripo_vehicle(fname, name, length, c):
    o = import_glb(f"{TRIPO}/{fname}", c, name)
    s = length / 0.98
    o.scale = (s, s, s)
    bpy.context.view_layer.update()
    for ob in bpy.context.selected_objects:
        ob.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    return o

def add_lamps(parent, c, L, length, width, h_front, h_rear, name):
    """Emissive head/tail lamp cards at +X front / -X rear of a vehicle whose origin is bottom-centre."""
    hl = []
    for sy in (-1, 1):
        a = box(f"{name}_HL{sy}", (0.04, 0.22, 0.1), (length / 2 - 0.02, sy * (width / 2 - 0.25), h_front), c, L["HeadLamp"])
        b = box(f"{name}_TL{sy}", (0.04, 0.18, 0.1), (-length / 2 + 0.02, sy * (width / 2 - 0.2), h_rear), c, L["TailLamp"])
        for o in (a, b):
            o.parent = parent; hl.append(o)
    return hl

def build_hero_car(c, L):
    car = tripo_vehicle("hatchback.glb", "HeroCar", 3.75, c)
    root = bpy.data.objects.new("HeroCarRoot", None); c.objects.link(root)
    car.parent = root
    add_lamps(root, c, L, 3.75, 1.66, 0.72, 0.85, "HeroCar")
    return root, car

def build_truck(c, L):
    cab = tripo_vehicle("truck.glb", "TruckCab", 6.4, c)
    root = bpy.data.objects.new("TruckRoot", None); c.objects.link(root)
    cab.parent = root
    cab.location = (5.2, 0, 0)       # cab front at x = 5.2 + 3.2
    # trailer (white box with DA KRAS livery)
    white = simple_mat("TrailerWhite", (0.86, 0.87, 0.88), 0.35, 0.0)
    dark = simple_mat("TrailerChassis", (0.05, 0.05, 0.05), 0.6, 0.3)
    tl = 13.0
    body = box("TrailerBody", (tl, 2.55, 2.9), (-2.6, 0, 1.25 + 1.45), c, white, bevel=0.03); body.parent = root
    ch = box("TrailerChassis", (tl - 0.3, 1.0, 0.3), (-2.6, 0, 1.1), c, dark); ch.parent = root
    tyre = simple_mat("Tyre", (0.03, 0.03, 0.03), 0.8)
    for k, x in enumerate((-7.0, -8.35, -9.7)):
        for sy in (-1, 1):
            bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=0.5, radius2=0.5, depth=0.45)
            me = bpy.data.meshes.new("wheel"); bm.to_mesh(me); bm.free()
            w = bpy.data.objects.new(f"TrailerWheel_{k}_{sy}", me); c.objects.link(w); me.materials.append(tyre)
            w.parent = root; w.location = (x, sy * 1.05, 0.5); w.rotation_euler = (math.pi / 2, 0, 0)
    # logo decals on both sides (alpha logo on white)
    lm = image_mat("DaKrasLogo", LOGO, rough=0.4, alpha=True)
    lm.blend_method = "BLEND" if hasattr(lm, "blend_method") else None
    lw, lh = 8.0, 8.0 * 414 / 967
    for sy in (-1, 1):
        v = [(-lw / 2, 0, -lh / 2), (lw / 2, 0, -lh / 2), (lw / 2, 0, lh / 2), (-lw / 2, 0, lh / 2)]
        uvs = [(0, 0), (1, 0), (1, 1), (0, 1)]
        if sy > 0:   # far side: mirror so it reads correctly
            uvs = [(1, 0), (0, 0), (0, 1), (1, 1)]
        d = mesh_obj(f"TrailerLogo_{sy}", v, [(0, 1, 2, 3)], c, lm, uvs)
        d.parent = root; d.location = (-2.6, sy * 1.285, 2.75)
        if sy > 0:
            d.rotation_euler = (0, 0, math.pi); d.data.uv_layers[0].data  # facing +Y
    # top logo too (visible from the drone top-down)
    v = [(-lw / 2, -lh / 2, 0), (lw / 2, -lh / 2, 0), (lw / 2, lh / 2, 0), (-lw / 2, lh / 2, 0)]
    d = mesh_obj("TrailerLogo_top", v, [(0, 1, 2, 3)], c, lm, [(0, 0), (1, 0), (1, 1), (0, 1)])
    d.parent = root; d.location = (-2.6, 0, 4.16)
    add_lamps(root, c, L, 2 * 8.4, 2.5, 0.9, 1.0, "Truck")
    # fix lamp positions: head at cab front, tail at trailer rear
    for o in root.children:
        if "_HL" in o.name:
            o.location.x = 8.35
        if "_TL" in o.name:
            o.location.x = -9.15
    return root

def build_excavator(c):
    ex = tripo_vehicle("excavator.glb", "Excavator", 9.0, c)
    # split the upper structure (cab, boom, bucket) from the tracks so it can slew
    bpy.context.view_layer.objects.active = ex
    bpy.ops.object.mode_set(mode="EDIT")
    bm = bmesh.from_edit_mesh(ex.data)
    for v in bm.verts:
        v.select = v.co.z > 1.05
    for f in bm.faces:
        f.select = all(v.select for v in f.verts)
    bmesh.update_edit_mesh(ex.data)
    bpy.ops.mesh.separate(type="SELECTED")
    bpy.ops.object.mode_set(mode="OBJECT")
    upper = [o for o in bpy.context.selected_objects if o is not ex][0]
    upper.name = "ExcavatorUpper"
    root = bpy.data.objects.new("ExcavatorRoot", None); c.objects.link(root)
    ex.parent = root
    slew = bpy.data.objects.new("ExcavatorSlew", None); c.objects.link(slew)
    slew.parent = root; slew.location = (-0.6, 0, 1.05)
    upper.parent = slew; upper.location = (0.6, 0, -1.05)
    return root, slew

PALETTE = [(0.75, 0.76, 0.78), (0.05, 0.05, 0.06), (0.55, 0.05, 0.04), (0.9, 0.9, 0.88), (0.12, 0.2, 0.38),
           (0.35, 0.36, 0.37), (0.62, 0.58, 0.5), (0.08, 0.25, 0.15)]

def proxy_meshes(c, L):
    """Decimated hatchback copies tinted to several paints (+ a box truck) for traffic."""
    src = tripo_vehicle("hatchback.glb", "TrafficSrc", 4.1, c)
    dec = src.modifiers.new("dec", "DECIMATE"); dec.ratio = 0.12
    bpy.context.view_layer.objects.active = src
    bpy.ops.object.modifier_apply(modifier="dec")
    base_mat = src.data.materials[0]
    meshes = []
    for i, col in enumerate(PALETTE):
        me = src.data.copy(); me.name = f"TrafficCar_{i}"
        m = base_mat.copy(); m.name = f"TrafficPaint_{i}"
        nt = m.node_tree
        bsdf = [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"][0]
        if bsdf.inputs["Base Color"].links:
            s = bsdf.inputs["Base Color"].links[0].from_socket
            # body (mid-grey in the texture) gets the paint; dark glass/tyres stay dark
            mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
            mix.inputs["Factor"].default_value = 1.0
            nt.links.new(s, mix.inputs["A"]); mix.inputs["B"].default_value = (col[0] * 3.2, col[1] * 3.2, col[2] * 3.2, 1)
            nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
        me.materials.clear(); me.materials.append(m)
        meshes.append(me)
    bpy.data.objects.remove(src)
    # simple box van / lorry for variety
    vm = []
    for i, col in enumerate([(0.85, 0.85, 0.83), (0.15, 0.3, 0.55), (0.7, 0.45, 0.1)]):
        o = box("tmpvan", (7.5, 2.4, 2.6), (0, 0, 1.75), None, simple_mat(f"VanPaint_{i}", col, 0.4), bevel=0.05)
        cab = box("tmpcab", (1.8, 2.3, 2.2), (4.6, 0, 1.55), None, simple_mat(f"VanPaint_{i}", col, 0.4), bevel=0.08)
        win = box("tmpwin", (0.05, 2.0, 0.8), (5.52, 0, 2.1), None, simple_mat("VanGlass", (0.02, 0.03, 0.04), 0.05))
        wh = box("tmpwh", (8.0, 2.2, 0.9), (0.8, 0, 0.45), None, simple_mat("Tyre", (0.03, 0.03, 0.03), 0.8))
        for x in bpy.context.selected_objects:
            x.select_set(False)
        for x in (o, cab, win, wh):
            x.select_set(True)
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.join()
        me = o.data; me.name = f"TrafficVan_{i}"
        bpy.data.objects.remove(o)
        vm.append(me)
    return meshes, vm

PATH_LEN = 2 * E.XR

def build_traffic(c, L, rng, n_per_lane=11):
    """Cars on 6 lane paths, offsets baked later from a traffic clock. Returns list of car dicts."""
    car_meshes, van_meshes = proxy_meshes(c, L)
    paths = {}
    for side in (1, -1):
        for lane in range(3):
            paths[side, lane] = E.lane_path(f"LanePath_{'N' if side > 0 else 'S'}{lane}", side, lane, c)
    cars = []
    k = 0
    for (side, lane), path in paths.items():
        speed = [33.0, 28.0, 22.0][lane] * rng.uniform(0.95, 1.05)  # m/s
        n = n_per_lane
        for i in range(n):
            big = lane == 2 and rng.random() < 0.35
            me = rng.choice(van_meshes) if big else rng.choice(car_meshes)
            o = bpy.data.objects.new(f"Car_{k:03d}", me); c.objects.link(o)
            ln = 8.0 if big else 4.1
            if not big:
                add_lamps(o, c, L, 4.1, 1.7, 0.75, 0.85, o.name)
            else:
                add_lamps(o, c, L, 11.0, 2.4, 0.9, 1.0, o.name)
            con = o.constraints.new("FOLLOW_PATH"); con.target = path; con.use_curve_follow = True
            con.use_fixed_location = True; con.forward_axis = "FORWARD_X"
            phase = (i + rng.uniform(-0.3, 0.3)) / n
            cars.append(dict(obj=o, con=con, speed=speed, phase=phase, rank=rng.random(), side=side, lane=lane))
            k += 1
    return cars

def car_x(car, tau):
    """x position of a car at traffic-clock tau (seconds)."""
    u = (car["phase"] + tau * car["speed"] / PATH_LEN) % 1.0
    x = -E.XR + u * PATH_LEN
    return (x if car["side"] < 0 else -x), u

def bake_traffic(cars, tau_fn, density_fn, f0=1, f1=2560, step=3):
    """Bake each car's path offset from tau(f); visibility from density (switch only when the car is far away)."""
    for car in cars:
        o, con = car["obj"], car["con"]
        prev_u = None
        visible = None
        wraps = set()
        f = f0
        while f <= f1:
            x, u = car_x(car, tau_fn(f))
            if prev_u is not None and abs(u - prev_u) > 0.5:
                # wrapped: hold the old value, then jump (CONSTANT key so no sub-frame streak)
                con.offset_factor = prev_u; con.keyframe_insert("offset_factor", frame=f - 1)
                wraps.add(f - 1)
            con.offset_factor = u; con.keyframe_insert("offset_factor", frame=f)
            want = car["rank"] < density_fn(f)
            far = abs(x) > 140
            if visible is None:
                visible = want; vis(o, f, want)
                for ch in o.children:
                    vis(ch, f, want)
            elif want != visible and (far or density_fn(f) in (0.0,) or f in (174, 175)):
                visible = want; vis(o, f, want)
                for ch in o.children:
                    vis(ch, f, want)
            prev_u = u
            f += step
        for fc in fcurves(o):
            if fc.data_path.endswith("offset_factor"):
                for kp in fc.keyframe_points:
                    kp.interpolation = "CONSTANT" if int(round(kp.co.x)) in wraps else "LINEAR"

def bake_path_drive(obj, xy_fn, frames, z=0.0, yaw_fn=None):
    """Key location (and yaw from motion direction) of a vehicle root from a function f -> (x, y[, z])."""
    prev = None
    for f in frames:
        p = xy_fn(f)
        obj.location = (p[0], p[1], p[2] if len(p) > 2 else z)
        obj.keyframe_insert("location", frame=f)
        if yaw_fn:
            obj.rotation_euler = (0, 0, yaw_fn(f)); obj.keyframe_insert("rotation_euler", frame=f, index=2)
    set_interp(obj, "LINEAR")
