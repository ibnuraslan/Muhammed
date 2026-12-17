"""Fire FX check (lib/fx_fire.py): candle, torch (wall sconce), brazier and hearth on a dark stone set,
painted look (test mode). Renders a close-up of each kind at several frames + one wide frame, then a sheet.

Usage: python3 tools/fx_fire_check.py OUTDIR [samples]
Env:   FRAMES=1,4,8,12   RES=480x540 (close-ups; the wide is 2x wide)
"""
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))

import bpy  # noqa: E402

KINDS = ["candle", "torch", "brazier", "hearth"]


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    import env_tools as et
    import fx_fire
    from env_tools import Batch, srgb
    from look import toon
    sc = bpy.context.scene
    C = et.collection("SET")
    Ca = et.collection("FX")
    Cl = et.collection("LIGHTS")
    w = bpy.data.worlds.new("W")
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.04, 0.04, 0.045, 1)
    bg.inputs["Strength"].default_value = 0.3
    stone = et.masonry(toon("Chk_Stone", srgb("#6E6860"), srgb("#16161A"), rim_amt=0.05, paint=0.2),
                       brick_w=0.9, row_h=0.4, mortar=0.012, var=0.14, bump=0.2, streaks=False)
    iron = toon("Chk_Iron", srgb("#1B1C20"), (0.006, 0.006, 0.008), hi=(0.3, 0.32, 0.36), rim_amt=0.3)
    wood = toon("Chk_Wood", srgb("#4A3426"), (0.02, 0.012, 0.01), rim_amt=0.2)
    wax = toon("Chk_Wax", srgb("#D8CBB0"), srgb("#5A4A3A"), rim_amt=0.2)
    b = Batch()
    b.box((0, 0.6, 2.0), (12, 0.4, 4.0))          # back wall
    b.box((0, -2, -0.1), (12, 6, 0.2))            # floor
    b.box((3.4, 0.1, 0.9), (2.4, 0.6, 1.8))       # hearth surround block
    b.finish("Wall", stone, C)
    hb = Batch()
    hb.box((3.4, -0.25, 0.08), (1.8, 0.7, 0.16))   # hearth floor
    hb.box((3.4, 0.0, 0.05 + 0.55), (1.7, 0.02, 1.1))
    hb.finish("Hearth_Back", toon("Chk_Soot", (0.03, 0.025, 0.022), (0.005, 0.005, 0.005)), C)
    ir = Batch()
    # candle on a stand
    ir.cyl((-3.3, -0.3, 0.45), 0.12, 0.9, r2=0.05, seg=10)
    ir.cyl((-3.3, -0.3, 0.92), 0.1, 0.04, seg=10)
    cw = Batch()
    cw.cyl((-3.3, -0.3, 1.04), 0.035, 0.2, seg=10)
    cw.finish("Candle_Wax", wax, C)
    # sconce
    ir.box((-1.3, 0.38, 1.6), (0.3, 0.04, 0.5))
    ir.box((-1.3, 0.2, 1.48), (0.06, 0.38, 0.06), rot=(-25, 0, 0))
    ir.cyl((-1.3, 0.05, 1.62), 0.06, 0.18, r2=0.13, seg=8)
    # brazier
    for k in range(3):
        import math
        a = math.radians(k * 120 + 30)
        ir.box((0.8 + 0.2 * math.cos(a), -0.4 + 0.2 * math.sin(a), 0.5), (0.05, 0.05, 1.0))
    ir.cyl((0.8, -0.4, 1.1), 0.18, 0.3, r2=0.48, seg=12)
    ir.finish("Iron", iron, C)
    lg = Batch()
    for k, (dx, rz) in enumerate(((-0.3, 12), (0.25, -8), (0.0, 80))):
        lg.cyl((3.4 + dx, -0.25, 0.24), 0.08, 0.9, rot=(0, 90, rz), seg=8)
    lg.finish("Logs", wood, C)
    fx_fire.make_flame("F_Candle", (-3.3, -0.3, 1.14), kind="candle", seed=1, coll=Ca, light_coll=Cl)
    fx_fire.make_flame("F_Torch", (-1.3, 0.05, 1.7), kind="torch", seed=2, coll=Ca, light_coll=Cl)
    fx_fire.make_flame("F_Brazier", (0.8, -0.4, 1.22), kind="brazier", seed=3, coll=Ca, light_coll=Cl, shadow=True)
    fx_fire.make_flame("F_Hearth", (3.4, -0.25, 0.28), kind="hearth", seed=4, width=1.3, coll=Ca, light_coll=Cl,
                       shadow=True)
    cams = {}
    for nm, (loc, look, lens) in {
        "candle": ((-3.0, -1.2, 1.25), (-3.3, -0.3, 1.13), 50),
        "torch": ((-0.9, -1.6, 1.85), (-1.3, 0.05, 1.82), 50),
        "brazier": ((1.1, -3.0, 1.9), (0.8, -0.4, 1.45), 50),
        "hearth": ((3.6, -3.0, 0.9), (3.4, -0.2, 0.55), 40),
        "wide": ((0.0, -7.5, 1.6), (0.0, 0.0, 1.0), 28),
    }.items():
        cams[nm] = et.camera("CAM_" + nm, C, lens, loc, look)
    ls = et.ink_exclude_setup(sc, Ca)
    return sc, cams, ls


def main():
    out = sys.argv[1]
    samples = int(sys.argv[2]) if len(sys.argv) > 2 else 12
    os.makedirs(out, exist_ok=True)
    frames = [int(f) for f in os.environ.get("FRAMES", "1,4,8,12").split(",")]
    rx, ry = (int(v) for v in os.environ.get("RES", "480x540").split("x"))
    sc, cams, _ = build()
    from style import setup_look
    setup_look(sc, test=True)
    sc.eevee.taa_render_samples = samples
    sc.render.image_settings.file_format = "PNG"
    sc.render.resolution_percentage = 100
    times = []
    for f in frames:
        sc.frame_set(f)
        for k in KINDS:
            sc.camera = cams[k]
            sc.render.resolution_x, sc.render.resolution_y = rx, ry
            sc.render.filepath = os.path.join(out, f"{k}_{f:03d}.png")
            t = time.time()
            bpy.ops.render.render(write_still=True)
            times.append(time.time() - t)
    sc.frame_set(frames[0])
    sc.camera = cams["wide"]
    sc.render.resolution_x, sc.render.resolution_y = 960, 540
    sc.render.filepath = os.path.join(out, "wide.png")
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print("RENDER_S closeup avg", round(sum(times) / len(times), 1), "wide", round(time.time() - t, 1))
    from PIL import Image, ImageDraw
    pad = 6
    W = len(KINDS) * (rx + pad) + pad
    wide = Image.open(os.path.join(out, "wide.png")).convert("RGB")
    wide = wide.resize((W - 2 * pad, int((W - 2 * pad) * 540 / 960)))
    H = pad + len(frames) * (ry + 18 + pad) + wide.size[1] + pad + 18
    sheet = Image.new("RGB", (W, H), (16, 16, 18))
    d = ImageDraw.Draw(sheet)
    for r, f in enumerate(frames):
        for c, k in enumerate(KINDS):
            x, y = pad + c * (rx + pad), pad + r * (ry + 18 + pad)
            d.text((x + 3, y + 3), f"{k}  frame {f}", fill=(230, 220, 200))
            sheet.paste(Image.open(os.path.join(out, f"{k}_{f:03d}.png")).convert("RGB"), (x, y + 18))
    y = pad + len(frames) * (ry + 18 + pad)
    d.text((pad + 3, y + 3), "wide, frame %d" % frames[0], fill=(230, 220, 200))
    sheet.paste(wide, (pad, y + 18))
    p = os.path.join(out, "fire_sheet.png")
    sheet.save(p)
    print("SHEET", p)


if __name__ == "__main__":
    main()
