"""Build review/creature_c_v2.png and review/characters_v2.png from raw/*.glb (python3 make_sheets_v2.py [creature|characters]).
Each panel is a separate Blender render (render_review.py); PIL composes and labels.
"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
REV = os.path.join(HERE, "..", "review")
TMP = os.environ.get("SHEET_TMP", "/tmp/f004_sheets")
BL = os.environ.get("BLENDER", "/opt/blender/blender-5.2.2-linux-x64/blender")
os.makedirs(TMP, exist_ok=True)
try:
    FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)
    FONT_S = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 17)
    FONT_B = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 28)
except OSError:
    FONT = FONT_S = FONT_B = ImageFont.load_default()

BG = [0.86, 0.85, 0.82]
SUN = {"rot": [55, 0, -35], "strength": 3.2}


def render(name, job):
    out = os.path.join(TMP, name + ".png")
    job = dict(job, out=out)
    jp = os.path.join(TMP, name + ".json")
    json.dump(job, open(jp, "w"))
    if not os.path.exists(out) or os.environ.get("FORCE"):
        r = subprocess.run([BL, "-b", "-P", os.path.join(HERE, "render_review.py"), "--", jp],
                           capture_output=True, text=True)
        if "WROTE" not in r.stdout:
            print(r.stdout[-3000:], r.stderr[-2000:])
            raise SystemExit("render failed: " + name)
    print("ok", name)
    return Image.open(out).convert("RGB")


def creature():
    W, H = 600, 780
    human = {"glb": f"{RAW}/rowan_v2b.glb", "height": 1.5, "loc": [7.5, -6, 0], "rotz": -90}
    rows = [
        ("beast_c", "C v1 (director pick, reference)"),
        ("beast_c2a", "C2a  text: cliff shoulders, horns, amber eyes"),
        ("beast_c2b", "C2b  text: closest to C - beak mask, ribs, gold eyes"),
        ("beast_c2c", "C2c  image_to_model of Blender kitbash of C"),
    ]
    cols = ["front", "side", "3/4 low (1.5 m boy at feet)", "face close-up (night key)"]
    sheet = Image.new("RGB", (W * 4 + 40, 90 + len(rows) * (H + 50)), (236, 233, 226))
    d = ImageDraw.Draw(sheet)
    d.text((20, 18), "FILM_004  HOLLOW BEAST  variant C development v2  -  30 m standing, red figure / boy = 1.5 m human",
           fill=(20, 20, 20), font=FONT_B)
    for ci, c in enumerate(cols):
        d.text((20 + ci * W + 10, 60), c, fill=(60, 60, 60), font=FONT)
    for ri, (m, label) in enumerate(rows):
        glb = f"{RAW}/{m}.glb"
        base = {"glb": glb, "height": 30, "loc": [0, 0, 0], "rotz": -90}
        jobs = [
            dict(res=[W, H], engine="EEVEE", samples=24, bg=BG, sun=SUN, fill=0.8,
                 cam={"type": "ORTHO", "loc": [0, -300, 15.5], "target": [0, 0, 15.5], "ortho": 33},
                 items=[base, human]),
            dict(res=[W, H], engine="EEVEE", samples=24, bg=BG, sun={"rot": [55, 0, 60], "strength": 3.2}, fill=0.8,
                 cam={"type": "ORTHO", "loc": [300, 0, 15.5], "target": [0, 0, 15.5], "ortho": 33},
                 items=[base, dict(human, loc=[2, -8.5, 0], rotz=0)]),
            dict(res=[W, H], engine="EEVEE", samples=24, bg=BG, sun=SUN, fill=0.8,
                 cam={"type": "PERSP", "loc": [-12.5, -18.5, 1.8], "target": [0, 0, 14.5], "lens": 22},
                 items=[dict(base, glow={"strength": 3, "sat": 0.66, "val": 0.82}), dict(human, loc=[-3.5, -7, 0], rotz=-125)]),
            dict(res=[W, H], engine="EEVEE", samples=32, bg=[0.13, 0.14, 0.17], fill=0.2,
                 sun={"rot": [60, 0, -30], "strength": 1.6, "col": [0.85, 0.9, 1.0]},
                 rim={"rot": [70, 0, 150], "strength": 3.5, "col": [0.6, 0.75, 1.0]},
                 cam={"type": "PERSP", "auto_head": {"frac": 0.2, "ofs": [-5, -20, -1.5], "depth": 4,
                                                      "tofs": [0, 0, -2.2]}, "lens": 60},
                 items=[dict(base, glow={"strength": 6, "sat": 0.66, "val": 0.82})]),
        ]
        y = 90 + ri * (H + 50)
        for ci, j in enumerate(jobs):
            im = render(f"cr_{m}_{ci}", j)
            sheet.paste(im, (20 + ci * W, y))
        d.text((24, y + H + 10), label, fill=(20, 20, 20), font=FONT)
    out = os.path.join(REV, "creature_c_v2.png")
    sheet.save(out)
    print("SHEET", out)


def secondary():
    """lineup of the secondary cast from prompts_secondary.json (only those with a raw/sec_<name>.glb)."""
    js = json.load(open(os.path.join(HERE, "prompts_secondary.json")))
    cast = [(f"sec_{k}", v["h"], k.replace("_", " ")) for k, v in js.items()
            if not k.startswith("_") and os.path.exists(f"{RAW}/sec_{k}.glb")]
    lineup(cast, "secondary_v1.png", "FILM_004  secondary cast v1  -  front at design heights (grid 0.5 m); faces below")


def lineup(cast, outname, title, disp=None):
    disp = disp or {}
    PW, PH = 380, 760
    FW, FH = 380, 420
    sheet = Image.new("RGB", (PW * len(cast) + 40, 100 + PH + 60 + FH + 70), (236, 233, 226))
    d = ImageDraw.Draw(sheet)
    d.text((20, 18), title, fill=(20, 20, 20), font=FONT_B)
    top = 80
    ppm = PH / 2.1
    for k in range(5):
        yy = top + PH - int(k * 0.5 * ppm)
        d.line([(20, yy), (20 + PW * len(cast), yy)], fill=(200, 196, 188), width=1)
        d.text((22, yy - 20), f"{k * 0.5:.1f} m", fill=(130, 130, 130), font=FONT_S)
    for i, (n, h, label) in enumerate(cast):
        it = {"glb": f"{RAW}/{n}.glb", "height": h, "loc": [0, 0, 0], "rotz": -90}
        render(f"ch_{n}_f", dict(res=[PW, PH], engine="EEVEE", samples=24, bg=[236 / 255, 233 / 255, 226 / 255],
                                 no_ground=True, transparent=True, sun=SUN, fill=0.9,
                                 cam={"type": "ORTHO", "loc": [0, -50, 1.05], "target": [0, 0, 1.05], "ortho": 2.1},
                                 items=[it]))
        rgba = Image.open(os.path.join(TMP, f"ch_{n}_f.png")).convert("RGBA")
        sheet.paste(rgba, (20 + i * PW, top), rgba)
        d.text((24 + i * PW, top + PH + 8), f"{label} {disp.get(n, h):.2f} m", fill=(20, 20, 20), font=FONT_S)
        fim = render(f"ch_{n}_face", dict(res=[FW, FH], engine="EEVEE", samples=32, bg=[0.2, 0.2, 0.22], fill=0.35,
                                          no_ground=True, sun={"rot": [65, 0, -40], "strength": 3.0},
                                          rim={"rot": [70, 0, 140], "strength": 2.5, "col": [0.7, 0.8, 1.0]},
                                          cam={"type": "PERSP", "auto_head": {"frac": 0.16, "ofs": [-0.35, -1.6, 0.0],
                                               "depth": 0.25, "tofs": [0, 0, -0.04], "xhalf": 0.3}, "lens": 85},
                                          items=[it]))
        sheet.paste(fim, (20 + i * PW, top + PH + 50))
    out = os.path.join(REV, outname)
    sheet.save(out)
    print("SHEET", out)


def final_cast():
    cast = [("rowan_v2c_4k", 1.50, "Rowan (locked v2c)"), ("elara_v2_4k", 1.65, "Elara"),
            ("varen_v1_4k", 1.85, "Capt. Varen"), ("varen_v2_4k", 1.85, "Varen alt"),
            ("guard_gate_v2", 2.08, "Gate guard"), ("guard_cavalry_2k", 1.78, "Cavalry guard"),
            ("guard_veteran_2k", 1.82, "Veteran guard"), ("sec_guard_elite", 1.78, "Elite guard")]
    lineup(cast, "characters_v3.png", "FILM_004  main cast v3 (rigged versions)  -  front at design heights (grid 0.5 m); faces below",
           disp={"guard_gate_v2": 1.80})


def characters():
    cast = [  # name, glb, height, label
        ("rowan_v1", 1.50, "Rowan v1 (ref)"),
        ("rowan_v2", 1.50, "Rowan v2"),
        ("rowan_v2b", 1.50, "Rowan v2b (reject)"),
        ("rowan_v2c", 1.50, "Rowan v2c semi-real"),
        ("elara_v2", 1.65, "Elara v2"),
        ("varen", 1.85, "Capt. Varen"),
        ("guard_gate_v2", 2.08, "Gate guard v2 (spear)"),
        ("guard_gate_v2b", 1.80, "Gate guard v2b (reject)"),
        ("guard_cavalry", 1.78, "Cavalry guard"),
        ("guard_veteran", 1.82, "Veteran guard"),
    ]
    PW, PH = 380, 760
    FW, FH = 380, 420
    sheet = Image.new("RGB", (PW * len(cast) + 40, 100 + PH + 60 + FH + 70), (236, 233, 226))
    d = ImageDraw.Draw(sheet)
    d.text((20, 18), "FILM_004  characters v2  -  front, scaled to design heights (grid 0.5 m); face close-ups below",
           fill=(20, 20, 20), font=FONT_B)
    top = 80
    # height grid: ortho 2.1 m over PH px
    ppm = PH / 2.1
    for k in range(5):
        yy = top + PH - int(k * 0.5 * ppm)
        d.line([(20, yy), (20 + PW * len(cast), yy)], fill=(200, 196, 188), width=1)
        d.text((22, yy - 20), f"{k * 0.5:.1f} m", fill=(130, 130, 130), font=FONT_S)
    for i, (n, h, label) in enumerate(cast):
        it = {"glb": f"{RAW}/{n}.glb", "height": h, "loc": [0, 0, 0], "rotz": -90}
        im = render(f"ch_{n}_f", dict(res=[PW, PH], engine="EEVEE", samples=24, bg=[236 / 255, 233 / 255, 226 / 255],
                                      no_ground=True, transparent=True, sun=SUN, fill=0.9,
                                      cam={"type": "ORTHO", "loc": [0, -50, 1.05], "target": [0, 0, 1.05], "ortho": 2.1},
                                      items=[it]))
        rgba = Image.open(os.path.join(TMP, f"ch_{n}_f.png")).convert("RGBA")
        sheet.paste(rgba, (20 + i * PW, top), rgba)
        d.text((24 + i * PW, top + PH + 8), f"{label} { {"guard_gate_v2": 1.80}.get(n, h):.2f} m (body)" if n == "guard_gate_v2" else f"{label} {h:.2f} m", fill=(20, 20, 20), font=FONT_S)
        fy = top + PH + 50
        fim = render(f"ch_{n}_face", dict(res=[FW, FH], engine="EEVEE", samples=32, bg=[0.2, 0.2, 0.22], fill=0.35,
                                          no_ground=True,
                                          sun={"rot": [65, 0, -40], "strength": 3.0},
                                          rim={"rot": [70, 0, 140], "strength": 2.5, "col": [0.7, 0.8, 1.0]},
                                          cam={"type": "PERSP", "auto_head": {"frac": 0.16, "ofs": [-0.35, -1.6, 0.0],
                                                                              "depth": 0.25, "tofs": [0, 0, -0.04], "xhalf": 0.3},
                                               "lens": 85},
                                          items=[it]))
        sheet.paste(fim, (20 + i * PW, fy))
    out = os.path.join(REV, "characters_v2.png")
    sheet.save(out)
    print("SHEET", out)


if __name__ == "__main__":
    what = sys.argv[1:] or ["creature", "characters"]
    if "creature" in what:
        creature()
    if "characters" in what:
        characters()
    if "secondary" in what:
        secondary()
    if "final" in what:
        final_cast()
