"""Build tristate/SHOTLIST.md (+ shots.json, shots.csv) from shots_data.py.
The VO segment of each shot is sliced out of tristate/vo/TRISTATE_Pn_VO.txt itself (never retyped), and the slices are
checked to rebuild the file exactly. Timing: 140 wpm, +0.25 s per sentence stop, +0.5 s after a paragraph break, NV shots use their own length.
    python3 build_shotlist.py"""
import os, re, json, csv, math
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
from shots_data import PARTS
try:
    from shots_data import BALT, NOSPLIT
except ImportError:
    BALT, NOSPLIT = {}, set()

WPM = 140.0
PARA_PAUSE = 0.5
SENT_PAUSE = 0.25   # natural pause after . ? ! ; :
SETS = {
    "TSP": "Tri-State property, Noble GA: crematory building + chimney stack, office door, storage sheds, burial vaults, hearse, van, propane tank, pines, tree line, drive, lake",
    "PRT": "Propane bobtail truck (rear tank, hose reel, cab)",
    "SHD": "Storage building interior: shelving, pallets, covered shapes, tags, wooden box",
    "CRE": "Crematory interior: retort / cremation chamber (furnace), control panel, worn chamber floor",
    "HOM": "Family homes: living room shelf with urn, kitchen table (opening the urn, no top-down)",
    "FUN": "Funeral home: chapel with casket, arrangement office desk, garage / loading bay",
    "GOV": "Georgia state office (emergency declaration)",
    "MRG": "Temporary morgue: tents, refrigerated trailer, gurneys, body bags with tags, flood lights",
    "LAB": "Forensic lab: examination table, trays of cremated material (grey granules), rivet, surgical wire, magnifier, microscope",
    "LAK": "The lake: underwater camera boat, pumps and hoses draining it, exposed lakebed, tree stump",
    "CRT": "Walker County courtroom: bench, defence table, gallery of families",
    "OFF": "Offices: sheriff's desk, FBI office secretary desk, phone, EPA",
    "PRI": "Prison exterior / gate (2016 release)",
    "GBI": "Investigator's desk with a monitor showing a generic remains page (no real page copy)",
    "EXP": "Explainer slab: top-down, dark blue-grey, small clay figures/models, key object #E3FF00",
    "MAP": "Stylised 3D relief map GA/TN/AL with yellow pins",
    "2D": "Post card only (disclaimer)",
}


MAX_SHOT = 3.4
ALT = {
    "CIN": ["REVERSE ANGLE, slow push", "CUT CLOSER, side 3/4, drift R", "LOW ANGLE, crane up", "HIGH 3/4, slide L"],
    "EXP": ["TOP-DOWN, push closer on the key object", "TOP-DOWN, slide to the next element"],
    "MAC": ["MACRO, second detail, rack focus", "MACRO, slide along"],
    "MAP": ["MAP, push in closer on the pin"],
    "2D": ["-"],
}


def split_seg(seg, dur):
    """Split a long VO segment into pieces of <= MAX_SHOT s at punctuation (else word boundaries), durations
    proportional to word counts (pauses stay with the piece they follow)."""
    n = math.ceil(dur / MAX_SHOT)
    if n <= 1:
        return [(seg, dur)]
    ws = seg.split(" ")
    if len(ws) < 2 * n:
        n = max(1, len(ws) // 2)
        if n <= 1:
            return [(seg, dur)]
    cuts = []
    for i in range(1, n):
        target = len(ws) * i / n
        best = None
        for j in range(1, len(ws)):
            sc = abs(j - target) - (1.6 if re.search(r"[,.;:]$", ws[j - 1]) else 0)
            if j in cuts or (cuts and j <= cuts[-1] + 1):
                continue
            if best is None or sc < best[0]:
                best = (sc, j)
        cuts.append(best[1])
    parts = []; prev = 0
    for c in cuts + [len(ws)]:
        parts.append(" ".join(ws[prev:c])); prev = c
    tot = sum(words(p) for p in parts) or 1
    return [(p, dur * words(p) / tot) for p in parts]


def words(t):
    return len(re.findall(r"[\w'’%-]+", t))


def build():
    out = {}
    for pn, P in PARTS.items():
        txt = open(os.path.join(ROOT, "vo", f"TRISTATE_P{pn}_VO.txt"), encoding="utf-8").read()
        body = txt.strip()
        cur = 0; rows = []; t = 0.0; k = 0
        for sh in P["shots"]:
            k += 1
            sid = f"P{pn}-{k:02d}"
            if sh["end"] is None:
                seg = ""; dur = sh["dur"]; para = False
            else:
                j = body.find(sh["end"], cur)
                if j < 0:
                    raise SystemExit(f"{sid}: end snippet not found after cursor: {sh['end']!r}")
                e = j + len(sh["end"])
                raw = body[cur:e]; cur = e
                para = "\n" in body[cur:cur + 3] or cur >= len(body)
                seg = raw.strip()
                dur = words(seg) * 60.0 / WPM + (PARA_PAUSE if para else 0.0) + SENT_PAUSE * len(re.findall(r"[.?!;:](?=\s|$|[\u201d\"])", seg))
            pieces = split_seg(seg, dur) if (seg and sid not in NOSPLIT) else [(seg, dur)]
            for pi, (pseg, pdur) in enumerate(pieces):
                base = {k_: sh[k_] for k_ in ("set", "kind", "cam", "act", "ov", "sfx")}
                if pi:
                    bid = sid + "bcd"[pi - 1]
                    if bid in BALT:
                        base.update(BALT[bid])
                    else:
                        base["cam"] = ALT[sh["kind"]][(k + pi) % len(ALT[sh["kind"]])]
                        base["act"] = "Cutaway: " + sh["act"]
                    base["ov"] = ""
                rows.append(dict(id=sid + ("" if pi == 0 else "bcd"[pi - 1]), t0=round(t, 2), dur=round(pdur, 2), vo=pseg,
                                 words=words(pseg), **base))
                t += pdur
        rest = body[cur:].strip()
        if rest:
            raise SystemExit(f"P{pn}: VO left uncovered: {rest[:80]!r}")
        # exact rebuild check: joining the slices (whitespace-normalised) gives the file back
        rebuilt = " ".join(r["vo"] for r in rows if r["vo"])
        if re.sub(r"\s+", " ", rebuilt) != re.sub(r"\s+", " ", body):
            raise SystemExit(f"P{pn}: rebuilt VO differs from file")
        out[pn] = dict(title=P["title"], rows=rows, total=round(t, 2), words=words(body), cold=P.get("cold_open_until"))
    return out


def fmt(s):
    return f"{int(s // 60)}:{s % 60:04.1f}"


def write(out):
    J = os.path.join(HERE, "shots.json"); json.dump(out, open(J, "w"), indent=1, ensure_ascii=False)
    with open(os.path.join(HERE, "shots.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["id", "start", "dur", "set", "kind", "camera", "action", "overlay", "sfx", "vo"])
        for pn, P in out.items():
            for r in P["rows"]:
                w.writerow([r["id"], fmt(r["t0"]), r["dur"], r["set"], r["kind"], r["cam"], r["act"], r["ov"], r["sfx"], r["vo"]])
    L = []
    tot = sum(P["total"] for P in out.values()); n = sum(len(P["rows"]) for P in out.values())
    L += ["# Tri-State film: shot list v1 (for hub review)", "",
          f"7 parts, **{n} shots**, about **{fmt(tot)}** at 140 wpm (estimated; retime to the recorded VO).",
          "Generated by `tristate/shots/build_shotlist.py` from `shots_data.py`. Each shot's VO is sliced out of "
          "`tristate/vo/TRISTATE_Pn_VO.txt` and the slices are checked to rebuild every file exactly: **no word of the narration is changed**.", "",
          "## Rules applied", "",
          "- Look: STYLE_V2 (diorama sets falling to black, amber-gold world light, faceless pale-clay mannequins in natural clothes, cool key + warm rim, one accent). Real scanned assets (Poly Haven CC0) and real PBR textures; no primitive stand-ins. Every frame: lit subject fills the frame.",
          "- Pacing: cuts every 1.5–3 s on VO phrases; hook = first ~10 s ending on a hard stop (P1-04).",
          "- Kinds alternate (CIN / EXP / MAC / MAP / 2D); never three similar shots in a row.",
          "- Sensitivity: real victims. Remains only as covered shapes, sheets, body bags, tags and containers. No gore, no decomposition.",
          "- People: faceless egg-head mannequins, no face close-ups, natural poses (no crossed or behind-back arms). Real people are never re-created: person cards take REAL photos only, else the slot stays empty and is listed for the hub.",
          "- No burned-in text: every overlay (date, tag, place, person, phrase, number, map labels, disclaimer) is a post layer.",
          "- Disclaimer: two-part card after the teaser (P1-18). No intro; outro only at the end of P7.", "",
          "## Reusable sets", "", "| Code | Set |", "|---|---|"]
    L += [f"| {k} | {v} |" for k, v in SETS.items()]
    L += ["", "## Summary per part", "", "| Part | Title | Shots | Words | Est. length |", "|---|---|---|---|---|"]
    for pn, P in out.items():
        L.append(f"| P{pn} | {P['title']} | {len(P['rows'])} | {P['words']} | {fmt(P['total'])} |")
    for pn, P in out.items():
        L += ["", f"## Part {pn}: {P['title']}  ({len(P['rows'])} shots, {fmt(P['total'])})", "",
              "| ID | Start | Dur | VO | Set / kind | Camera | Action | Overlay (kit) | SFX |", "|---|---|---|---|---|---|---|---|---|"]
        for r in P["rows"]:
            vo = r["vo"].replace("|", "/") if r["vo"] else "*(no VO)*"
            cell = lambda x: (x or "").replace("|", "/").replace("\n", " ")
            L.append(f"| {r['id']} | {fmt(r['t0'])} | {r['dur']:.1f} | {cell(vo)} | {r['set']} / {r['kind']} | {cell(r['cam'])} | "
                     f"{cell(r['act'])} | {('`' + cell(r['ov']) + '`') if r['ov'] else ''} | {cell(r['sfx'])} |")
    open(os.path.join(ROOT, "SHOTLIST.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print(f"{n} shots, {fmt(tot)}")
    for pn, P in out.items():
        d = [r["dur"] for r in P["rows"] if r["vo"]]
        print(f"P{pn}: {len(P['rows'])} shots {fmt(P['total'])} mean {sum(d)/len(d):.1f}s max {max(d):.1f}s min {min(d):.1f}s")


if __name__ == "__main__":
    write(build())
