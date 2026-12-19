"""Orthographic true-height line-up of the final characters (arms-down pose, one ground line, 0.25 m grid).
    python3 FILM_003_THE_SHADOW_MARKET/tools/final/lineup.py
Out: review/characters_final_lineup.png"""
import os, sys
os.environ.setdefault("PAINT_VERSION", "1")
import bpy
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, HERE)
import paint_look_test as PL  # noqa
import check_character as CC  # noqa

FILM = PL.FILM
FINAL = os.path.join(FILM, "02_Characters", "final")
HEROES = ["officer", "mara", "elias", "merchant"]
MINORS = ["baker", "butcher", "pedestrian", "waiter", "crowd_a", "crowd_b", "crowd_c", "crowd_d"]
PXM = 300  # pixels per metre


def row(names, out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    y = 0.0; placed = []
    for n in names:
        with bpy.data.libraries.load(os.path.join(FINAL, n + ".blend"), link=False) as (src, dst):
            dst.collections = [c for c in src.collections if c == n.upper()]
        col = dst.collections[0]; sc.collection.children.link(col)
        rig = bpy.data.objects[n + "_rig"]; ob = bpy.data.objects[n]
        CC.apply_pose(rig, CC.pose_defs()["arms_down"][0], 0.0)
        rig.hide_render = True
        dg = bpy.context.evaluated_depsgraph_get()
        ev = ob.evaluated_get(dg)
        ys = [(ob.matrix_world @ v.co).y for v in ev.data.vertices]
        w0, w1 = min(ys), max(ys)
        rig.location.y = y - w0 + 0.15
        placed.append((n, y - w0 + 0.15, ob["height_m"]))
        y += (w1 - w0) + 0.3
    bpy.context.view_layer.update()
    PL.setup_world(sc)
    PL.setup_lights(Vector((0, 0, 1)), 2)
    PL.setup_render(sc, kuwahara=3, ink=True)
    sc.eevee.taa_render_samples = 8
    H = 2.4
    c = bpy.data.cameras.new("ortho"); c.type = "ORTHO"; c.ortho_scale = max(y, H)
    o = bpy.data.objects.new("ortho", c); sc.collection.objects.link(o); sc.camera = o
    o.location = (10, y / 2, H / 2 if y < H else y / 2 * 0 + H / 2)
    o.rotation_euler = (1.5708, 0, 1.5708)
    sc.render.resolution_x = int(y * PXM); sc.render.resolution_y = int(H * PXM)
    c.ortho_scale = y if y > H else H
    o.location.z = H / 2
    sc.render.line_thickness = 0.8
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)
    return placed, y, H


def main():
    from PIL import Image, ImageDraw
    rows = []
    for names, tag in ((HEROES, "heroes"), (MINORS, "minors")):
        p = os.path.join(FILM, "review", "final_checks", f"_lineup_{tag}.png")
        rows.append((tag, p) + row(names, p))
    Wm = max(r[3] for r in rows)
    W = int(Wm * PXM) + 90
    Ht = sum(int(r[4] * PXM) + 50 for r in rows) + 50
    S = Image.new("RGB", (W, Ht), (22, 24, 28)); d = ImageDraw.Draw(S)
    d.text((10, 10), "FILM 003 - final characters - ORTHOGRAPHIC true-height line-up (arms-down pose from the rig), "
           "one ground line, grid 0.25 m", fill=(240, 220, 180))
    yo = 40
    for tag, p, placed, wy, H in rows:
        im = Image.open(p).convert("RGB"); S.paste(im, (80, yo))
        hpx = int(H * PXM)
        for k in range(0, int(H / 0.25) + 1):
            z = yo + hpx - int(k * 0.25 * PXM)
            d.line([(70, z), (80 + im.size[0], z)], fill=(90, 110, 115) if k % 4 else (150, 170, 170))
            d.text((8, z - 6), f"{k * 0.25:.2f} m", fill=(200, 200, 200))
        for n, yc, h in placed:
            x = 80 + int(yc * PXM)
            d.text((x - 30, yo + hpx + 6), f"{n} {h:.2f} m", fill=(240, 220, 180))
            zt = yo + hpx - int(h * PXM)
            d.line([(x - 25, zt), (x + 25, zt)], fill=(255, 120, 80))
        yo += hpx + 50
        os.remove(p)
    out = os.path.join(FILM, "review", "characters_final_lineup.png")
    S.save(out); print("LINEUP", out)


if __name__ == "__main__":
    main()
