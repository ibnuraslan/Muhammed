#!/bin/bash
# usage: rebuild.sh Film  -> builds fin/Film/Film_2K_1440x2560.mp4 from its pushed 540 render + archived captions
S=/tmp/claude-0/s/865554997644/scratchpad; F=$1; cd $S
REFS="claude/beautiful-ptolemy-c5vrcq claude/render540-group10 claude/render540-group1 claude/render540-group2 claude/render540-group3 claude/render540-group4 claude/render540-group5 claude/render540-group6 claude/render540-group7 claude/render540-group8 claude/render540-group9 claude/batch3-c06-penguin-returns claude/batch3-c08-war-dog claude/batch3-c15-floating-crosswalk claude/batch3-c17-gorilla-reunion claude/batch3-c18-jungle-soldier claude/batch3-c19-spider-bite"
for r in $REFS; do P=$(gh api "repos/ibnuraslan/Muhammed/git/trees/$r?recursive=1" --jq ".tree[].path" 2>/dev/null | grep "/${F}_540x960_30fps.mp4$\|^render540/${F}_540x960_30fps.mp4$" | head -1); [ -n "$P" ] && { REF=$r; break; }; done
[ -z "$P" ] && { echo "NOTFOUND $F"; exit 1; }
SHA=$(gh api repos/ibnuraslan/Muhammed/commits/$REF --jq .sha)
[ "$F" = RaisedByDogs ] && SHA=$(gh api "repos/ibnuraslan/Muhammed/commits?sha=$REF&path=$P&per_page=2" --jq '.[1].sha')
mkdir -p fin/$F && cp /home/user/Muhammed/finals_archive/$F/* fin/$F/ 2>/dev/null
curl -sfL "https://github.com/ibnuraslan/Muhammed/raw/$SHA/$P" -o fin/$F/src.mp4 || { echo DLFAIL; exit 1; }
[ "$F" = EscapeArtist ] && { ffmpeg -loglevel error -y -i fin/$F/src.mp4 -filter_complex "[0:v]split[a][b];[a][b]freezeframes=first=626:last=627:replace=625[v]" -map "[v]" -map 0:a -c:v libx264 -crf 14 -preset fast -c:a copy fin/$F/s2.mp4 && mv fin/$F/s2.mp4 fin/$F/src.mp4; }
[ -f fin/$F/vo.words.json ] || { ffmpeg -loglevel error -y -i fin/$F/src.mp4 -vn -ac 1 -ar 16000 fin/$F/vo.mp3 && timeout 170 /opt/venv/whisper/bin/python -I tools/tr.py fin/$F/vo.mp3 >/dev/null; mkdir -p /home/user/Muhammed/finals_archive/$F; cp fin/$F/vo.words.json /home/user/Muhammed/finals_archive/$F/; }
CRF=20 python3 tools/fin540.py fin/$F - "$2" 2>&1 | tail -1
rm -f fin/$F/src.mp4 fin/$F/mix.wav
ls -la fin/$F/${F}_2K_1440x2560.mp4 | awk '{print $5}'; echo "$REF $SHA"
