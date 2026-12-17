#!/bin/bash
# rig_cast_member.sh NAME EXPRESSIONS_BLEND LANDMARKS_JSON OUT_DIR
# Full pipeline for one cast member: neutral-face blend (from cast/expressions/make_expressions.py)
#   -> light real-scale mesh + facial shape keys -> joints -> skeleton + weights -> <name>_rigged.blend
# Needs: Blender 5.2, system python3 with numpy + scipy (pip install scipy).
set -e
NAME=$1; EXPR=$2; LM=$3; OUT=${4:-.}
B=${BLENDER:-/opt/blender/blender-5.2.2-linux-x64/blender}
S=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$OUT"
"$B" -b "$EXPR" --python "$S/build_base.py" -- --landmarks "$LM" --name "$NAME" --out "$OUT/${NAME}_base.blend"
"$B" -b "$OUT/${NAME}_base.blend" --python "$S/export_mesh.py" -- "$OUT/${NAME}_mesh.npz"
python3 "$S/find_joints.py" "$OUT/${NAME}_mesh.npz" "$OUT/${NAME}_base_landmarks.json" "$OUT/${NAME}_joints.json"
"$B" -b "$OUT/${NAME}_base.blend" --python "$S/build_rig.py" -- "$OUT/${NAME}_joints.json" "$OUT/${NAME}_joints_handlabels.npz" "$OUT/${NAME}_rigged.blend"
echo "done: $OUT/${NAME}_rigged.blend"
