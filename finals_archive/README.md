# Finals archive: how to rebuild any delivered 2K final

Every delivered film has two durable parts:
1. Its **540x960 render** (pushed to GitHub on a `claude/render540-group*` or `claude/batch3-*` branch).
   Those branches are permanent; a render is never lost.
2. Its **finishing data**, kept here per film: `vo.words.json` (corrected caption timings) and,
   where needed, `credit.txt` (CC-BY line shown 10–5 s before the end).

Rebuild a 2K final (about 2 minutes per film):
  mkdir -p fin/<Film> && cp finals_archive/<Film>/* fin/<Film>/
  curl -sfL https://github.com/ibnuraslan/Muhammed/raw/<commit>/<path>/<Film>_540x960_30fps.mp4 -o fin/<Film>/src.mp4
  python3 finals_archive/tools/fin540.py fin/<Film> - "<sfx cues>"
(Set S in fin540.py to the scratch folder that holds sfx/.)
