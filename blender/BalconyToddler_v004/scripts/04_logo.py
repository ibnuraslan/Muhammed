"""BalconyToddler v004: second DA KRAS FILMS placement - white logo printed on the green shop sign
over the ground-floor shop (the street beats look at it). The cafe-sign logo from v003 stays.
blender -b in.blend --python 04_logo.py -- out.blend"""
import bpy, sys, math
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else None
src = bpy.data.objects["Logo_CafeSign"]
img = bpy.data.images.load("/home/user/Muhammed/blender/assets/brand/DaKrasFilms_logo_white.png", check_existing=True)
img.pack()
m = src.active_material.copy(); m.name = "Logo_ShopSign_mat"
tex = next(n for n in m.node_tree.nodes if n.type == 'TEX_IMAGE'); tex.image = img
o = bpy.data.objects.new("Logo_ShopSign", src.data.copy())
for c in src.users_collection: c.objects.link(o)
o.data.materials.clear(); o.data.materials.append(m)
sign = bpy.data.objects["ShopSign"]
H = 0.50; W = H * 967 / 414                     # keep the logo's proportions
o.rotation_euler = (math.radians(90), 0, 0)     # faces the street (-Y)
o.scale = (W / src.dimensions.x * src.scale.x, H / src.dimensions.y * src.scale.y, 1)
o.location = (sign.location.x - sign.dimensions.x / 2 + W / 2 + 0.07, -0.1035, sign.location.z)   # left half of the sign (in the S03 wide)   # 3.5 mm in front of the sign face
bpy.context.view_layer.update()
print("[logo] Logo_ShopSign", tuple(round(v, 3) for v in o.dimensions), "at", tuple(round(v, 3) for v in o.location))
if OUT: bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); print("[logo] saved", OUT)
