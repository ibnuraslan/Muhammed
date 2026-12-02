#!/bin/bash
# Rebuild the git-ignored assets/ folder (all CC0): MakeHuman base mesh/rig (GitHub raw), targets (PyPI makehuman 1.3.2),
# MakeHuman system assets (clothes, hair), MPFB texture masks. Poly Haven models download on first use (lib/ph.py).
set -e; cd "$(dirname "$0")"; T=$(mktemp -d)
R=https://raw.githubusercontent.com/makehumancommunity/makehuman/master/makehuman/data
mkdir -p $T/src/3dobjs $T/src/rigs $T/src/eyes/high-poly
for p in 3dobjs/base.obj rigs/default.mhskel rigs/default_weights.mhw eyes/high-poly/high-poly.mhclo eyes/high-poly/high-poly.obj; do curl -s -o $T/src/$p $R/$p; done
pip download -q --no-deps makehuman==1.3.2 -d $T && (cd $T && unzip -q -o makehuman-1.3.2-py3-none-any.whl 'makehuman/data/targets.npz')
python3 lib/mh_compile.py $T/src $T/makehuman/data/targets.npz assets/makehuman
curl -sL -o $T/sys.zip https://files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip
mkdir -p $T/sys && unzip -q -o $T/sys.zip -d $T/sys
python3 - "$T/sys" <<'PY'
import sys,os,glob,shutil; sys.path.insert(0,'lib'); import mh_compile as M
src=sys.argv[1]; out="assets/makehuman"
for kind in ("clothes","hair"):
    for d in glob.glob(f"{src}/{kind}/*"):
        n=os.path.basename(d); od=f"{out}/{kind}/{n}"; f=glob.glob(d+"/*.mhclo")
        if not f: continue
        M.compile_mhclo(f[0], od); pn=os.path.splitext(os.path.basename(f[0]))[0]
        if pn!=n: os.replace(f"{od}/{pn}.mhpxy", f"{od}/{n}.mhpxy")
        for x in os.listdir(d):
            if not x.endswith(('.obj','.mhclo','.thumb')): shutil.copy(f"{d}/{x}", od)
        mm=[x for x in os.listdir(d) if x.endswith('.mhmat')]
        if mm and mm[0]!=n+'.mhmat': shutil.copy(f"{d}/{mm[0]}", f"{od}/{n}.mhmat")
shutil.copytree(f"{src}/skins", f"{out}/skins", dirs_exist_ok=True)
PY
D=~/.config/blender/5.2/extensions/user_default/mpfb; mkdir -p $D
curl -sL -o $T/mpfb.zip "https://extensions.blender.org/download/sha256:c075b3e9b94b8e5556a5f03f4653602d02ea306de08126e8f55ed6dee28a2dad/add-on-mpfb-v2.0.18.zip" && unzip -q -o $T/mpfb.zip -d $D
echo done
