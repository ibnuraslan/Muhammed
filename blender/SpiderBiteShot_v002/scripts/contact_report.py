"""Summarise contact_scan.py CSVs: python3 contact_report.py out.md scan_*.csv
A hand is 'on' a surface in a frame when its lowest part (palm or any finger) is within 3 mm of it (or below).
Reports per hand: contact frames, frames below the surface (any part < 0), the lowest gap, and the finger gaps."""
import csv, sys, collections
out = sys.argv[1]; rows = []
for p in sys.argv[2:]:
    rows += list(csv.DictReader(open(p)))
num = lambda v: None if v == "" else float(v)
H = collections.defaultdict(list)
for r in rows:
    parts = {k: num(r[k]) for k in ("palm", "f1", "f2", "f3", "f4", "f5")}
    vals = [v for v in parts.values() if v is not None]
    if not vals: continue
    H[(r["char"], r["side"])].append((int(r["frame"]), min(vals), parts, r["surfaces"]))
L = ["| Hand | Frames scanned near a surface | Frames resting on it (lowest part <= 3 mm) | Frames with any part below the surface | Lowest gap (mm) | Finger gaps on resting frames, min..max mm (thumb, index, middle, ring, little) |",
     "|---|---|---|---|---|---|"]
worst = []
for (ch, s), xs in sorted(H.items()):
    xs.sort()
    rest = [x for x in xs if x[1] <= 3.0]
    below = [x for x in xs if x[1] < 0.0]
    lo = min(xs, key=lambda x: x[1])
    fr = []
    for k in ("f1", "f2", "f3", "f4", "f5"):
        v = [x[2][k] for x in rest if x[2][k] is not None]
        fr.append("%.1f..%.1f" % (min(v), max(v)) if v else "--")
    L.append("| %s %s | %d | %d (f%s-%s) | %d | %.2f (f%d, %s) | %s |" % (ch, s, len(xs), len(rest), rest[0][0] if rest else "-", rest[-1][0] if rest else "-",
             len(below), lo[1], lo[0], lo[3], ", ".join(fr)))
    worst += [(x[1], ch, s, x[0], x[3]) for x in below]
worst.sort()
L.append("")
L.append("Frames with any part below a surface: %d" % len(worst))
for w in worst[:40]:
    L.append("- %s %s f%d: %.2f mm (%s)" % (w[1], w[2], w[3], w[0], w[4]))
open(out, "w").write("\n".join(L) + "\n"); print("\n".join(L))
