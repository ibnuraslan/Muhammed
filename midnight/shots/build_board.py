"""Build a part's storyboard: annotated frames, contact sheet, PDF, shot list (.md/.csv/.json).
    python3 shots/build_board.py 1 <raw frames dir>"""
import sys, os, json, csv, importlib, textwrap
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
part = int(sys.argv[1]); raw = sys.argv[2]
mod = importlib.import_module(f"p{part}")
out = os.path.join(HERE, "..", "review", f"p{part}"); os.makedirs(os.path.join(out, "frames"), exist_ok=True)
F = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"; FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
f_id, f_vo, f_tx = ImageFont.truetype(FB, 22), ImageFont.truetype(F, 17), ImageFont.truetype(F, 14)
WPM = 140.0
BV = os.environ.get("BOARD_V", "v1")
rows, t = [], 0.0
for (sid, vo, kind, setn, cam, act, ov, sfx) in mod.SHOTS:
    w = len(vo.split())
    dur = round(max(1.5, w / WPM * 60 + 0.25), 2) if w else 5.0
    rows.append(dict(id=sid, start=round(t, 2), dur=dur, vo=vo, kind=kind, set=setn, camera=cam, action=act, overlay=ov, sfx=sfx))
    t += dur
json.dump(rows, open(os.path.join(HERE, f"p{part}_timing.json"), "w"), indent=1)
with open(os.path.join(HERE, f"MIDNIGHT_P{part}_SHOTLIST.csv"), "w", newline="") as fh:
    wr = csv.DictWriter(fh, fieldnames=list(rows[0])); wr.writeheader(); wr.writerows(rows)
md = [f"# Midnight Part {part}: shot list ({len(rows)} shots, est. {t:.0f} s at {WPM:.0f} wpm)\n",
      "| # | t (s) | dur | VO | kind / set | camera | action | overlay (post) | SFX |", "|---|---|---|---|---|---|---|---|---|"]
for r in rows:
    md.append(f"| {r['id']} | {r['start']:.1f} | {r['dur']:.1f} | {r['vo'] or '(no VO: disclaimer plate)'} | {r['kind']} / {r['set']} | {r['camera']} | {r['action']} | {r['overlay']} | {r['sfx']} |")
open(os.path.join(HERE, f"MIDNIGHT_P{part}_SHOTLIST.md"), "w").write("\n".join(md) + "\n")
cards = []
for r in rows:
    im = Image.open(os.path.join(raw, r["id"] + ".png")).convert("RGB").resize((960, 540))
    im.save(os.path.join(out, "frames", r["id"] + ".jpg"), quality=90)
    c = Image.new("RGB", (960, 540 + 170), (18, 18, 20)); c.paste(im, (0, 0)); d = ImageDraw.Draw(c)
    d.text((14, 550), f"{r['id']}   {r['start']:.1f}s  +{r['dur']:.1f}s   {r['kind'].upper()} · {r['set']}", font=f_id, fill=(227, 255, 0))
    y = 582
    for line in textwrap.wrap("VO: " + (r["vo"] or "(none: two-part disclaimer card over this plate, post)"), 98)[:2]:
        d.text((14, y), line, font=f_vo, fill=(235, 235, 230)); y += 21
    for lab in ("camera", "action"):
        for line in textwrap.wrap(f"{lab.upper()}: {r[lab]}", 118)[:1]:
            d.text((14, y), line, font=f_tx, fill=(170, 170, 165)); y += 18
    d.text((14, y), textwrap.shorten(f"OVERLAY: {r['overlay'] or '-'}   SFX: {r['sfx']}", 130), font=f_tx, fill=(170, 170, 165))
    cards.append(c)
# contact sheet (5 columns, thumbnails)
cw, ch = 480, 355; cols = 5; n = len(cards); rr = (n + cols - 1) // cols
sheet = Image.new("RGB", (cols * cw, rr * ch + 60), (10, 10, 12)); d = ImageDraw.Draw(sheet)
d.text((16, 16), f"MIDNIGHT · Part {part} storyboard {BV} · {n} shots · est. {t:.0f} s", font=f_id, fill=(227, 255, 0))
for i, c in enumerate(cards):
    sheet.paste(c.resize((cw - 8, ch - 8)), ((i % cols) * cw + 4, 60 + (i // cols) * ch + 4))
sheet.save(os.path.join(out, "contact_sheet.jpg"), quality=85)
sheet.resize((sheet.width // 2, sheet.height // 2)).save(os.path.join(out, "contact_sheet_small.jpg"), quality=80)
# PDF: 4 cards per A4-landscape-ish page
pages = []
for k in range(0, n, 4):
    pg = Image.new("RGB", (1940, 1440), (10, 10, 12))
    for j, c in enumerate(cards[k:k + 4]):
        pg.paste(c, ((j % 2) * 970 + 5, (j // 2) * 720 + 5))
    pages.append(pg)
pages[0].save(os.path.join(out, "storyboard.pdf"), save_all=True, append_images=pages[1:], resolution=150)
print("ok", n, round(t, 1))
