# ESC-005_v205 status

v205 = v203/v204 timeline + pack v15 (scripts fix_v13 → fix_v14 → fix_v15 on pack v12), for the director's full audit
(Dec 28) plus the Dec 28 client rules (no end card; outline-glow highlights; story order). v201–v204 untouched.

## 19:40 UTC Dec 28
1. MAIN wears his plain yellow tee (the logo layer of the shirt material bypassed).
2. In-scene DA KRAS FILMS boxes/sign: the tower-base plaque is now plain dark grey.
3. No end card / multi-line credit block: one small CC-BY line over the last 2 s of the final shot (as v204).
4. No giant MAIN on the Earth: during both globe stretches MAIN stays in the terminal; the globe shots show the queue
   ribbon / route lines with no person; intercuts are MAIN reacting in the terminal (≤ 2 s each, 55 mm, head moves,
   faces lit by a soft key that rides with the camera only in those shots).
5. Generations in 3D: by stands 1–6 in the queue row: (1) the pregnant woman, (2) she with her toddler, (3) the child
   grown up, (4) he with his own child, (5) that child grown up, (6) she with her toddler. Children are the kids_nl
   CHILD models. Each group's OWN outline glows neon (rim on its silhouette, colours kept) only while the VO names it,
   0.3 s fades. No rings anywhere.
6. The flat 2,500,000 KM counter is gone.
7. Static fixed: f1546–1645 the camera arcs round MAIN; the finale arcs and pushes in onto MAIN, who points.
- Story order (VO first): counter states land on their words ('1 YEAR', '5,000,000,000+', '160+ YEARS'), stands 1–2,
  '100 GATES', the walk trail, bike, boat and badges appear on their VO lines.
- Also fixed: the two duplicate walkers' broken skin/hair material copies (they rendered white, mannequin-like).
- Full re-render done; extra fixes found while watching: camera snap at f1646 (arc now eases back), black void behind MAIN in the f2791 close-up (new angle), finale lens push (MAIN stayed small at 22-28 mm). Those frames re-rendered from the final pack (sha256 in pack_full.sha256).

## 23:50 UTC Dec 28: v205 delivered to the branch (nothing sent to the client)
- Final preview (60.8 s, no end card, one small CC-BY line over the last 2 s) watched at 4 fps against
  MASTER_CHECKLIST.md; 2K 87 MB. style_check PASS 5/5; audio peak −6.6 dB; near-empty scan 0 frames.
- Kids assets: the kids_nl CHILD models were decimated and packed into the .blend (gen_figures.py reads
  assets_kids/kids_lowpoly.blend when rebuilding; that helper file is not committed, it is rebuilt from
  blender/characters/kids_nl/*.glb on claude/beautiful-ptolemy-c5vrcq).
- Not changed: the 100-gate corridor (f2329–2455) has queues but no MAIN for ≈ 2 s; the globe-only shots are ≤ 2.2 s.
