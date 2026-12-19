"""FILM_004 review renders (Blender 5.2, background).

blender -b -P render_review.py -- <job.json>

job.json:
{ "out": "path.png", "res": [w, h], "engine": "EEVEE"|"CYCLES"|"WORKBENCH", "samples": 32,
  "bg": [r,g,b], "cam": {"type": "ORTHO"|"PERSP", "loc": [x,y,z], "target": [x,y,z], "ortho": 10, "lens": 50},
  "items": [ {"glb": "...", "height": 1.8, "loc": [x,y,0], "rotz": 0, "eyes": {...optional}} ,
             {"human_bar": 1.5, "loc": [x,y,0]} ],
  "sun": {"rot": [deg,deg,deg], "strength": 3}, "fill": 0.6 }
Each GLB is scaled so its bounding-box height equals "height" and stood on z=0 (feet), centred at loc.
"""
import bpy, sys, json, math
from mathutils import Vector

job = json.load(open(sys.argv[sys.argv.index("--") + 1]))

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene


def import_glb(path, height, loc, rotz=0.0):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    root = bpy.data.objects.new("root_" + path.split("/")[-1], None)
    sc.collection.objects.link(root)
    for o in new:
        if o.parent is None:
            o.parent = root
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in new if o.type == "MESH" for c in o.bound_box]
    mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    s = height / (mx.z - mn.z)
    c = (mn + mx) / 2
    # move centre to origin, feet to 0, then scale/rotate/place via the root
    for o in new:
        if o.parent is root:
            o.location -= Vector((c.x, c.y, mn.z))
    root.scale = (s, s, s)
    root.rotation_euler = (0, 0, math.radians(rotz))
    root.location = Vector(loc)
    for o in new:
        if o.type == "MESH":
            for m in o.data.materials:
                if m and m.node_tree:
                    for n in m.node_tree.nodes:
                        if n.type == "BSDF_PRINCIPLED":
                            n.inputs["Roughness"].default_value = 0.75
                            if "Specular IOR Level" in n.inputs:
                                n.inputs["Specular IOR Level"].default_value = 0.25
    return root, s


def emissive(name, col, strength):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs[0].default_value = (*col, 1)
    e.inputs[1].default_value = strength
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(e.outputs[0], o.inputs[0])
    return m


def flat(name, col):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = 0.9
    return m


for it in job["items"]:
    if "glb" in it:
        root, s = import_glb(it["glb"], it["height"], it.get("loc", [0, 0, 0]), it.get("rotz", 0))
        # optional glowing eye orbs, given in normalised model space (fraction of height, root local after scale)
        for i, e in enumerate(it.get("eyes", [])):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=e["r"], location=e["p"])
            orb = bpy.context.object
            orb.data.materials.append(emissive("eye", e.get("col", [1.0, 0.62, 0.22]), e.get("str", 25)))
            bpy.ops.object.shade_smooth()
            orb.parent = root
            orb.matrix_parent_inverse = root.matrix_world.inverted()
            l = bpy.data.lights.new("eyeglow", "POINT")
            l.color = e.get("col", [1.0, 0.62, 0.22])
            l.energy = e.get("light", 0)
            if l.energy:
                lo = bpy.data.objects.new("eyeglow", l)
                sc.collection.objects.link(lo)
                lo.location = Vector(e["p"]) + Vector((0, -e["r"] * 2, 0))
    elif "human_bar" in it:
        h = it["human_bar"]
        # simple human silhouette: capsule body + sphere head, red
        x, y, _ = it["loc"]
        mat = flat("scale_human", (0.75, 0.08, 0.05))
        bpy.ops.mesh.primitive_cylinder_add(radius=h * 0.12, depth=h * 0.82, location=(x, y, h * 0.41))
        bpy.context.object.data.materials.append(mat)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=h * 0.075, location=(x, y, h * 0.91))
        bpy.context.object.data.materials.append(mat)

# ground (shadow catcher look: same as bg, slightly darker)
bg = job.get("bg", [0.86, 0.83, 0.77])
bpy.ops.mesh.primitive_plane_add(size=2000, location=(0, 0, 0))
g = bpy.context.object
g.data.materials.append(flat("ground", [c * 0.92 for c in bg]))
if job.get("no_ground"):
    g.hide_render = True

# world
w = bpy.data.worlds.new("w")
sc.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (*bg, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = job.get("fill", 0.6)

# key sun
sun = job.get("sun", {"rot": [50, 0, 35], "strength": 3.0})
ld = bpy.data.lights.new("key", "SUN")
ld.energy = sun["strength"]
ld.angle = math.radians(8)
ld.color = sun.get("col", [1.0, 0.95, 0.86])
lo = bpy.data.objects.new("key", ld)
sc.collection.objects.link(lo)
lo.rotation_euler = [math.radians(a) for a in sun["rot"]]
if job.get("rim"):
    r = job["rim"]
    lr = bpy.data.lights.new("rim", "SUN")
    lr.energy = r["strength"]
    lr.color = r.get("col", [0.7, 0.8, 1.0])
    ro = bpy.data.objects.new("rim", lr)
    sc.collection.objects.link(ro)
    ro.rotation_euler = [math.radians(a) for a in r["rot"]]

# camera
cj = job["cam"]
cd = bpy.data.cameras.new("cam")
cd.type = cj.get("type", "ORTHO")
cd.ortho_scale = cj.get("ortho", 10)
cd.lens = cj.get("lens", 50)
cd.clip_end = 5000
co = bpy.data.objects.new("cam", cd)
sc.collection.objects.link(co)
co.location = cj["loc"]
d = Vector(cj["target"]) - Vector(cj["loc"])
co.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
sc.camera = co

# render settings
sc.render.resolution_x, sc.render.resolution_y = job["res"]
sc.render.resolution_percentage = 100
sc.view_settings.view_transform = "Standard"
sc.view_settings.look = job.get("look", "None") if job.get("look") else "None"
eng = job.get("engine", "EEVEE")
if eng == "CYCLES":
    sc.render.engine = "CYCLES"
    sc.cycles.samples = job.get("samples", 48)
    sc.cycles.use_denoising = True
    sc.cycles.device = "CPU"
    sc.cycles.max_bounces = 4
elif eng == "WORKBENCH":
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.display.shading.color_type = "TEXTURE"
    sc.display.shading.light = "STUDIO"
else:
    sc.render.engine = "BLENDER_EEVEE"
    sc.eevee.taa_render_samples = job.get("samples", 32)
sc.render.film_transparent = bool(job.get("transparent"))
sc.render.filepath = job["out"]
sc.render.image_settings.file_format = "PNG"
bpy.ops.render.render(write_still=True)
print("WROTE", job["out"])
