"""Per-part graphics list for the editor (CapCut): every post overlay with its timecode, template, text and target.
Estimated timecodes (140 wpm); rerun after retiming to the recorded VO.
    python3 graphics_list.py            -> tristate/graphics/lists/TRISTATE_P#_graphics.txt + .csv"""
import os, json, csv, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import ov as OV

D = json.load(open(os.path.join(ROOT, "shots", "shots.json")))
OUT = os.path.join(HERE, "lists"); os.makedirs(OUT, exist_ok=True)


def tc(s):
    return f"{int(s // 60):02d}:{s % 60:05.2f}"


for pn, P in D.items():
    rows = []
    for r in P["rows"]:
        if not r["ov"]:
            continue
        name, kw = OV.parse(r["ov"])
        text = kw.get("text") or kw.get("name") or kw.get("value") or kw.get("pin") or " / ".join(kw.get("items", [])) or \
            (f'{kw.get("day", "")} {kw.get("year", "")}'.strip())
        sub = kw.get("role") or kw.get("sub") or kw.get("unit") or ""
        photo = "PHOTO NEEDED (real photo only)" if name == "person" and not kw.get("photo") else ""
        rows.append([r["id"], tc(r["t0"]), tc(r["t0"] + r["dur"]), name, text, sub, photo, (r["vo"] or "")[:60]])
    with open(os.path.join(OUT, f"TRISTATE_P{pn}_graphics.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["shot", "in", "out", "template", "text", "sub", "asset", "vo cue"]); w.writerows(rows)
    with open(os.path.join(OUT, f"TRISTATE_P{pn}_graphics.txt"), "w", encoding="utf-8") as f:
        f.write(f"TRI-STATE PART {pn} - graphics list (post overlays; estimated timecodes, retime to VO)\n\n")
        for x in rows:
            f.write(f"{x[1]}-{x[2]}  {x[0]:7s} {x[3]:10s} {x[4]}" + (f"  |  {x[5]}" if x[5] else "") + (f"  [{x[6]}]" if x[6] else "") + "\n")
    print(pn, len(rows))
