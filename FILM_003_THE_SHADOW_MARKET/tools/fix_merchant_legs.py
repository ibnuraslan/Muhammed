"""Graft lower legs + shoes from Merchant v1 onto Merchant v2 (whose trousers stop at mid-shin).
Run from the repo root:  python3 FILM_003_THE_SHADOW_MARKET/tools/fix_merchant_legs.py
Reads  02_Characters/raw/merchant_v2.glb (target) and merchant.glb (donor, v1).
Writes 02_Characters/raw/merchant_v2_fixed.glb (1.00 m tall, facing +X, z centred on 0).

Method
- v2 trouser ends: per leg, centre = mean of the bottom cap verts, ellipse half-axes from the ring just
  above the cap (z = -0.485).
- v1 donor: everything below z = CUT (mid-shin), both legs. Shoe region (below ANKLE) is scaled uniformly
  by SHOE_SCALE about the shin centre; the trouser part tapers from SHOE_SCALE at the ankle to the per-axis
  scale that matches v2's trouser end (x JOIN_FIT) at the cut, so v2's wide trouser leg flows down into a
  normal-sized shoe (a uniform 1.5x match would give clown shoes, ~20% of body height).
- The graft top overlaps OVERLAP up inside/over the v2 trouser end, so there is no gap.
- Trouser faces of the graft get a recoloured copy of the v1 atlas (per-channel mean/std transfer from
  v1 shin texels to v2 trouser texels); shoe faces keep v1's texture.
"""
import os, math
import bpy, bmesh
import numpy as np
from mathutils import Vector

FILM = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(FILM, "02_Characters", "raw")
CUT = -0.36          # v1 mid-shin cut height (v1 coat hem is at ~-0.33)
ANKLE = -0.435       # v1: below this is shoe
SHOE_SCALE = 1.18    # shoe ~15-16% of final height
LEN_SCALE = 0.95    # vertical scale of the trouser/shin part (tuned for legs ~50% of height)
JOIN_FIT = 1.03      # graft top slightly wider than v2's trouser end so it sleeves over it
OVERLAP = 0.022      # graft top sits this far above v2's trouser end


def load(fn):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(RAW, fn + ".glb"))
    o = [o for o in bpy.data.objects if o not in before and o.type == "MESH"][0]
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    o.select_set(False)
    return o


def verts(o):
    a = np.empty(len(o.data.vertices) * 3, np.float32)
    o.data.vertices.foreach_get("co", a)
    return a.reshape(-1, 3)


def tex_image(o):
    for n in o.data.materials[0].node_tree.nodes:
        if n.type == "TEX_IMAGE":
            return n.image


def img_array(img):
    w, h = img.size
    a = np.empty(w * h * 4, np.float32); img.pixels.foreach_get(a)
    return a.reshape(h, w, 4)


def sample_texels(o, vmask):
    """Texture colours at the loops of faces whose vertices are all in vmask."""
    me = o.data
    cv = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", cv)
    uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers.active.data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 2)
    sel = vmask[cv]
    img = img_array(tex_image(o)); h, w = img.shape[:2]
    u = np.clip((uv[sel, 0] % 1.0) * w, 0, w - 1).astype(int)
    v = np.clip((uv[sel, 1] % 1.0) * h, 0, h - 1).astype(int)
    return img[v, u, :3]


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    tgt = load("merchant_v2")
    T = verts(tgt)
    legs = {}
    for sg in (1, -1):
        cap = T[(T[:, 2] < -0.497) & (T[:, 1] * sg > 0) & (T[:, 0] > -0.13)]
        c = cap.mean(0)
        ring = T[(np.abs(T[:, 2] + 0.485) < 0.004) & (np.hypot(T[:, 0] - c[0], T[:, 1] - c[1]) < 0.05)]
        legs[sg] = dict(c=c, end=T[:, 2].min(), rx=(ring[:, 0].max() - ring[:, 0].min()) / 2,
                        ry=(ring[:, 1].max() - ring[:, 1].min()) / 2)
        print("v2 leg", sg, "centre", c.round(4), "half-axes", round(legs[sg]["rx"], 4), round(legs[sg]["ry"], 4))
    trouser_mask = np.zeros(len(T), bool)
    for sg, L in legs.items():
        trouser_mask |= (T[:, 2] < -0.47) & (np.hypot(T[:, 0] - L["c"][0], T[:, 1] - L["c"][1]) < 0.045)
    v2_tex = sample_texels(tgt, trouser_mask)

    don = load("merchant")
    D = verts(don)
    src = {}
    for sg in (1, -1):
        ring = D[(np.abs(D[:, 2] - CUT) < 0.004) & (D[:, 1] * sg > 0) & (np.abs(D[:, 1]) < 0.09) & (D[:, 0] < 0.04)]
        src[sg] = dict(c=(ring.min(0) + ring.max(0)) / 2, rx=(ring[:, 0].max() - ring[:, 0].min()) / 2,
                       ry=(ring[:, 1].max() - ring[:, 1].min()) / 2)
    shin_mask = (D[:, 2] < CUT) & (D[:, 2] > ANKLE + 0.01) & (np.abs(D[:, 1]) < 0.09)
    v1_tex = sample_texels(don, shin_mask)

    # --- cut the donor: keep only geometry below CUT
    bm = bmesh.new(); bm.from_mesh(don.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z >= CUT], context="VERTS")
    # --- reshape per leg
    for v in bm.verts:
        sg = 1 if v.co.y > 0 else -1
        S, L = src[sg], legs[sg]
        t = min(1.0, max(0.0, (v.co.z - ANKLE) / (CUT - ANKLE)))
        t = t * t * (3 - 2 * t)
        sx = SHOE_SCALE + t * (JOIN_FIT * L["rx"] / S["rx"] - SHOE_SCALE)
        sy = SHOE_SCALE + t * (JOIN_FIT * L["ry"] / S["ry"] - SHOE_SCALE)
        dz = v.co.z - CUT
        zank = ANKLE - CUT
        z = dz * LEN_SCALE if dz > zank else zank * LEN_SCALE + (dz - zank) * SHOE_SCALE
        v.co = Vector((L["c"][0] + (v.co.x - S["c"][0]) * sx,
                       L["c"][1] + (v.co.y - S["c"][1]) * sy,
                       L["end"] + OVERLAP + z))
    # --- recoloured trouser material
    img = img_array(tex_image(don))
    m1, s1 = v1_tex.mean(0), v1_tex.std(0) + 1e-4
    m2, s2 = v2_tex.mean(0), v2_tex.std(0)
    print("v1 shin rgb", m1.round(3), "-> v2 trouser rgb", m2.round(3))
    rec = img.copy(); rec[..., :3] = np.clip((img[..., :3] - m1) / s1 * s2 + m2, 0, 1)
    h, w = img.shape[:2]
    newimg = bpy.data.images.new("merchant_v2_trouser_ext", w, h, alpha=True)
    newimg.pixels.foreach_set(rec.ravel()); newimg.pack()
    mat = don.data.materials[0].copy(); mat.name = "merchant_v2_trouser_ext"
    for n in mat.node_tree.nodes:
        if n.type == "TEX_IMAGE":
            n.image = newimg
    don.data.materials.append(mat)
    top_z = legs[1]["end"] + OVERLAP
    ank_new = top_z + (ANKLE - CUT) * LEN_SCALE
    for f in bm.faces:
        f.material_index = 1 if f.calc_center_median().z > ank_new + 0.004 else 0
        f.smooth = True
    bm.to_mesh(don.data); bm.free()
    don.data.update()

    # --- join, normalise to 1.00 m, z centred
    bpy.ops.object.select_all(action="DESELECT")
    don.select_set(True); tgt.select_set(True); bpy.context.view_layer.objects.active = tgt
    bpy.ops.object.join()
    o = tgt; o.name = "merchant_v2_fixed"
    V = verts(o); lo, hi = V.min(0), V.max(0); H = hi[2] - lo[2]
    k = 1.0 / H
    V = (V - np.array([0, 0, (lo[2] + hi[2]) / 2])) * k
    o.data.vertices.foreach_set("co", V.ravel()); o.data.update()
    crotch = -0.05  # v2 crotch height (inner-leg split) in the original 1.0 m frame
    crotch_n = (crotch - (lo[2] + hi[2]) / 2) * k
    print(f"pre-normalise height {H:.4f} m; scale {k:.4f}")
    print(f"leg length (crotch->floor) / total = {(crotch_n + 0.5):.3f}")
    print(f"shoe length / total = {(SHOE_SCALE * 0.151 * k):.3f}")
    bpy.ops.export_scene.gltf(filepath=os.path.join(RAW, "merchant_v2_fixed.glb"), export_format="GLB",
                              use_selection=False, export_draco_mesh_compression_enable=False)


def render_sheet(S):
    """Before/after sheet: v2 front/side, fixed front/side/3-4, lineup vs Mara. Grey bg, ~440 px tall."""
    from PIL import Image, ImageDraw
    RAW_ = RAW
    H=440; W=300

    def reset():
        bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
        sc.render.engine="BLENDER_EEVEE"; sc.eevee.taa_render_samples=16
        sc.render.resolution_x=W; sc.render.resolution_y=H
        w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True
        bg=w.node_tree.nodes["Background"]; bg.inputs[0].default_value=(0.35,0.35,0.35,1); bg.inputs[1].default_value=0.6
        sc.view_settings.view_transform="Standard"
        for nm,d,e in [("key",(-1,-1.2,1.0),4.0),("fill",(1.3,-1,0.4),1.5),("rim",(0.3,1.5,1.2),3.0)]:
            L=bpy.data.lights.new(nm,"SUN"); L.energy=e; o=bpy.data.objects.new(nm,L); sc.collection.objects.link(o)
            o.rotation_euler=(Vector(d).normalized()*-1).to_track_quat("-Z","Y").to_euler()
    panels=[]
    for fn,views in [("merchant_v2",[("front",90),("side",0)]),("merchant_v2_fixed",[("front",90),("side",0),("3/4",55)])]:
        reset(); bpy.ops.import_scene.gltf(filepath=f"{RAW}/{fn}.glb")
        ms=[o for o in bpy.data.objects if o.type=="MESH"]
        pts=[o.matrix_world@Vector(c) for o in ms for c in o.bound_box]
        zlo=min(p.z for p in pts); zhi=max(p.z for p in pts)
        for v,az in views:
            sc=bpy.context.scene; c=bpy.data.cameras.new("c"); c.type="ORTHO"; c.ortho_scale=(zhi-zlo)*1.06*H/H
            c.sensor_fit="VERTICAL"
            o=bpy.data.objects.new("c",c); sc.collection.objects.link(o); a=math.radians(az)
            t=Vector((0,0,(zlo+zhi)/2)); o.location=t+Vector((math.sin(a)*10,-math.cos(a)*10,0))
            o.rotation_euler=(t-o.location).to_track_quat("-Z","Y").to_euler(); sc.camera=o
            p=f"{S}/{fn}_{v.replace('/','')}.png"; sc.render.filepath=p; bpy.ops.render.render(write_still=True)
            panels.append((("v2 (before) " if fn=="merchant_v2" else "fixed ")+v,p))
        # lineup: fixed merchant at 1.95 m next to Mara (v1 raw) at 1.65 m, same ground line
    reset(); top=0
    for fn,hgt,y in [("merchant_v2_fixed",1.95,-0.75),("mara",1.65,0.75)]:
        before=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f"{RAW}/{fn}.glb")
        new=[o for o in bpy.data.objects if o not in before]; bpy.context.view_layer.update()
        pts=[o.matrix_world@Vector(c) for o in new if o.type=="MESH" for c in o.bound_box]
        zlo=min(p.z for p in pts); zhi=max(p.z for p in pts); k=hgt/(zhi-zlo)
        for r in [o for o in new if o.parent is None]:
            r.scale*=k; r.location=r.location*k+Vector((0,y,-zlo*k))
    sc=bpy.context.scene; c=bpy.data.cameras.new("c"); c.type="ORTHO"; c.sensor_fit="VERTICAL"; c.ortho_scale=1.95*1.06
    o=bpy.data.objects.new("c",c); sc.collection.objects.link(o); o.location=(10,0,1.95/2); o.rotation_euler=(math.pi/2,0,math.pi/2); sc.camera=o
    sc.render.resolution_x=int(W*2.1); p=f"{S}/lineup.png"; sc.render.filepath=p; bpy.ops.render.render(write_still=True)
    panels.append(("fixed 1.95 m vs Mara 1.65 m",p))
    xs=[0]
    for _,p in panels: xs.append(xs[-1]+Image.open(p).size[0])
    sheet=Image.new("RGB",(xs[-1],H+30),(89,89,89)); d=ImageDraw.Draw(sheet)
    for i,(lab,p) in enumerate(panels):
        sheet.paste(Image.open(p).convert("RGB"),(xs[i],30)); d.text((xs[i]+10,8),lab,fill=(240,240,240))
    out=os.path.join(FILM,"review","merchant_legs_fix.png"); sheet.save(out); print("saved",out)


if __name__ == "__main__":
    import sys, tempfile
    if "--sheet-only" not in sys.argv:
        main()
    render_sheet(tempfile.mkdtemp())
