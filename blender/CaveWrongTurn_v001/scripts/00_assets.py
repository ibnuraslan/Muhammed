"""CaveWrongTurn v001 stage 0: fetch the source assets (run with python3 -I).
python3 -I 00_assets.py <work_dir>
  <work_dir>/ph      Poly Haven CC0 textures/models (pipeline/fetch_polyhaven.py)
  <work_dir>/models  the CC-BY cement mixer (pipeline/find_models.py, Objaverse mirror of Sketchfab 6994b7287ecb4cd39b0917ec9fb49196)
Then: blender -b --python 01_build.py -- <work_dir>/ph build.blend
      blender -b build.blend --python 02_animate.py -- anim.blend ../beats.json
      blender -b anim.blend --python 03_package.py -- <package_dir>
      python3 05_sfx.py ../beats.json ../CaveWrongTurn_v001_VO.mp3 ../review/sfx_mix.wav vo_sfx.wav"""
import sys, os, subprocess
W = os.path.abspath(sys.argv[1]); PIPE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "pipeline")
fp = os.path.join(PIPE, "fetch_polyhaven.py"); fm = os.path.join(PIPE, "find_models.py")
subprocess.run([sys.executable, "-I", fp, os.path.join(W, "ph"), "2k", "cliff_side", "rock_face", "brown_mud_rocks_01"], check=True)
subprocess.run([sys.executable, "-I", fp, os.path.join(W, "ph"), "1k", "boulder_01"], check=True)
subprocess.run([sys.executable, "-I", fm, "get", os.path.join(W, "objv"), os.path.join(W, "models"), "mixer=6994b7287ecb4cd39b0917ec9fb49196"], check=True)
print("ASSETS_READY", W)
