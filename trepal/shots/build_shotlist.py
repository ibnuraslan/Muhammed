"""Build trepal/SHOTLIST.md (+ shots.json, shots.csv) from shots_data.py.
The VO segment of each shot is sliced out of trepal/vo/TREPAL_Pn_VO.txt itself (never retyped), and the slices are
checked to rebuild the file exactly. Timing: 140 wpm, +0.25 s per sentence stop, +0.5 s after a paragraph break, NV shots use their own length.
    python3 build_shotlist.py"""
import os, re, json, csv, math
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
from shots_data import PARTS

WPM = 140.0
CUT_MAX = 3.0   # ENGAGEMENT_RULES: cut every 1.5-3 s; longer VO shots get extra angles (b, c) of the same action
BANGLE = {
    "CIN": ["B: reverse 3/4 insert on the action, push-in", "C: high wide crane-down on the same moment"],
    "MAC": ["B: rack focus to the second detail, micro push", "C: top-down macro slide"],
    "EXP": ["B: slab rotates 45 deg, fast push on the lit item", "C: pull up to the full slab"],
    "MAP": ["B: zoom to the pin, labels pop"], "PHO": ["B: slow push on the photo detail"],
    "2D": ["B: hold"]}
PARA_PAUSE = 0.5
SENT_PAUSE = 0.25   # natural pause after . ? ! ; :
SETS = {
    "HTL": "Florida resort hotel, 1989: exterior with royal palms + porte-cochere (night/day), lobby + front desk",
    "MMW": "Murder-mystery weekend banquet room: round tables, candles, small stage + chaise, side table with booklets",
    "ALT": "Alturas lots: Carr house (cream block ranch, carport, screen porch, mailbox, converted garage) and the Trepal house next door, hedge line, orange-grove rows, sandy road",
    "CRH": "Carr house interior: living room, screen porch, bedroom window, back door",
    "CRK": "Carr kitchen 1988: wood cabinets, linoleum, fridge, counter, the 8-bottle carrier (generic glass cola bottles, no logo)",
    "TRX": "Trepal house exterior: ranch house, front door + path, detached garage, for-sale post, moving boxes",
    "TRH": "Trepal house interior: home office (1980s PC, dot-matrix), living room, dining table, bookshelf",
    "TGA": "Trepal detached garage: workbench + drawers, pegboard, shelves of glassware/chem set, bench bottle capper",
    "HOS": "Hospital 1988-89: entrance + ambulance, ward, children's ward, ICU, corridor, doctor's office + lightbox",
    "LAB": "Clinical / FBI lab: benches, AA spectrometer, strip-chart, evidence stands, magnifier",
    "SHF": "Polk County Sheriff's office: detectives' desks, evidence board, interview room",
    "CRT": "Courtroom 1991 (Bartow area): bench, jury box, witness stand, exhibits table; appellate court",
    "DOJ": "Government office: desk, the 1997 OIG report",
    "PRS": "Florida State Prison exterior (generic): fences, lights",
    "EXP": "Explainer slab: top-down, dark blue-grey, pale pawns/tiles, key item #E3FF00",
    "MAC": "Extreme macros on props from the sets",
    "MAP": "Stylised Florida map card (Natural Earth), yellow pins",
    "PHO": "Real-photo slot (REAL photos only; empty + labelled if not sourced)",
    "2D": "Post-only card (disclaimer, quote, outro)",
}


def words(t):
    return len(re.findall(r"[\w'’%-]+", t))


def build():
    out = {}
    for pn, P in PARTS.items():
        txt = open(os.path.join(ROOT, "vo", f"TREPAL_P{pn}_VO.txt"), encoding="utf-8").read()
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
            n = max(1, math.ceil(dur / CUT_MAX)) if seg else 1
            cuts = [dict(id=sid + "abcd"[i], t0=round(t + dur * i / n, 2), dur=round(dur / n, 2),
                         cam=(sh["cam"] if i == 0 else BANGLE[sh["kind"]][(i - 1) % len(BANGLE[sh["kind"]])])) for i in range(n)]
            rows.append(dict(cuts=cuts, id=sid, t0=round(t, 2), dur=round(dur, 2), vo=seg, words=words(seg), **{k_: sh[k_] for k_ in ("set", "kind", "cam", "act", "ov", "sfx")}))
            t += dur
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
        w = csv.writer(f); w.writerow(["id", "cuts", "start", "dur", "set", "kind", "camera", "action", "overlay", "sfx", "vo"])
        for pn, P in out.items():
            for r in P["rows"]:
                w.writerow([r["id"], len(r["cuts"]), fmt(r["t0"]), r["dur"], r["set"], r["kind"], r["cam"], r["act"], r["ov"], r["sfx"], r["vo"]])
    L = []
    tot = sum(P["total"] for P in out.values()); n = sum(len(P["rows"]) for P in out.values()); nc = sum(len(r['cuts']) for P in out.values() for r in P['rows'])
    L += ["# Trepal film: shot list v1 (for hub review)", "",
          f"10 parts, **{n} shots / {nc} cuts**, about **{fmt(tot)}** at 140 wpm (estimated; retime to the recorded VO).",
          "Generated by `trepal/shots/build_shotlist.py` from `shots_data.py`. Each shot's VO is sliced out of "
          "`trepal/vo/TREPAL_Pn_VO.txt` and the slices are checked to rebuild every file exactly: **no word of the narration is changed**.", "",
          "## Rules applied", "",
          "- Look: STYLE_V2 (diorama in a black void, amber-gold world, faceless pale-clay figures in natural late-1980s Florida clothing, cool key + warm rim, one RED accent). "
          "Explainers (EXP) use the Engagement-rules slab: dark blue-grey, key object #E3FF00.",
          "- Pacing: every VO shot longer than 3 s is split into b/c angles of the same action, so a cut lands every 1.5-3 s. "
          "Hook = P1-01 to P1-11 (the hotel, the game, the dead neighbour), ending on a hard stop to black, then the two-part disclaimer. No intro or title; outro only (P10 end).",
          "- Kinds alternate (CIN cinematic / EXP explainer / MAC macro / MAP / PHO real photo / 2D post card).",
          "- RED accent only on: the threatening letter's margin, the tampered caps, the brown bottle from the drawer, the capper, the threat chip.",
          "- Accuracy: the poisoning was never witnessed and is never staged. Nobody is shown handling the family's bottles; the only figure near a bottle is an anonymous "
          "dark pawn on the explainer slab labelled 'never witnessed' (P9-03). No speculation on Trepal's cause of death. Bottles are generic glass, no logo, no contour shape.",
          "- People: faceless figures, medium/wide only, no face close-ups, no arms behind the body; real people's faces appear only as REAL photos in PHO slots.",
          "- Documents: illustrative recreations with blurred text; the real wording (the booklet quote) is an overlay in post.",
          "- 0 clipping: every animated shot gets the per-frame clip check before the final render.", "",
          "## Photo slots (real photos only, to source)", "",
          "George Trepal (P1-06, P10-15), Peggy Carr (P2-11), Roger Martz (P9-13), Susan Goreck (P10-19). Empty and labelled until a real, usable photo is found.", "",
          "## Reusable sets", "", "| Code | Set |", "|---|---|"]
    L += [f"| {k} | {v} |" for k, v in SETS.items()]
    L += ["", "## Summary per part", "", "| Part | Title | Shots | Words | Est. length |", "|---|---|---|---|---|"]
    for pn, P in out.items():
        L.append(f"| P{pn} | {P['title']} | {len(P['rows'])} | {P['words']} | {fmt(P['total'])} |")
    for pn, P in out.items():
        L += ["", f"## Part {pn}: {P['title']}  ({len(P['rows'])} shots, {fmt(P['total'])})", "",
              "| ID | Start | Dur | VO | Set / kind | Camera (cuts) | Action | Overlay (post) | SFX |", "|---|---|---|---|---|---|---|---|---|"]
        for r in P["rows"]:
            vo = r["vo"].replace("|", "/") if r["vo"] else "*(no VO)*"
            cell = lambda x: (x or "").replace("|", "/").replace("\n", " ")
            L.append(f"| {r['id']} | {fmt(r['t0'])} | {r['dur']:.1f} | {cell(vo)} | {r['set']} / {r['kind']} | {' / '.join(c['id'][-1] + ': ' + cell(c['cam']) + f" ({c['dur']:.1f}s)" for c in r['cuts']) if len(r['cuts']) > 1 else cell(r['cam'])} | "
                     f"{cell(r['act'])} | {('`' + cell(r['ov']) + '`') if r['ov'] else ''} | {cell(r['sfx'])} |")
    open(os.path.join(ROOT, "SHOTLIST.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print(f"{n} shots, {fmt(tot)}")
    for pn, P in out.items():
        d = [r["dur"] for r in P["rows"] if r["vo"]]
        print(f"P{pn}: {len(P['rows'])} shots {sum(len(r['cuts']) for r in P['rows'])} cuts {fmt(P['total'])} mean {sum(d)/len(d):.1f}s max {max(d):.1f}s min {min(d):.1f}s")


if __name__ == "__main__":
    write(build())
