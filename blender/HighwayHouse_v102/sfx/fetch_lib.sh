#!/usr/bin/env bash
# Fetch every library clip that sfx_map.json uses (and only those) from the CC0 SFX library
# on branch claude/sfx-library into sfx/lib_raw/ (git-ignored). Skips files already present.
# usage: bash fetch_lib.sh
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p lib_raw
python3 -c "import json;[print(v['src']) for k, v in json.load(open('sfx_map.json')).items() if not k.startswith('_')]" | sort -u | while read -r p; do
  out="lib_raw/${p//\//_}"
  [ -s "$out" ] && continue
  echo "fetch $p"
  gh api -H "Accept: application/vnd.github.raw" "repos/ibnuraslan/muhammed/contents/sfx_library/$p?ref=claude/sfx-library" > "$out.tmp"
  mv "$out.tmp" "$out"
done
echo "lib_raw: $(ls lib_raw | wc -l) files"
