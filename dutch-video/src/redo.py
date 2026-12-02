# usage: redo.py sec cue cue ...   -> delete those cues' frames and re-render them
import json, os, sys, subprocess
S = os.path.dirname(os.path.abspath(__file__)); d = json.load(open(S + '/three/tl_dutch.json'))['shots']
sec = sys.argv[1]; n = 0
for c in map(int, sys.argv[2:]):
    import math; a, b = math.ceil(d[c]['start'] * 24 - 1e-6), math.ceil(d[c]['end'] * 24 - 1e-6)
    for f in range(a, b):
        p = f'{S}/out/{f:05d}.jpg'
        if os.path.exists(p): os.remove(p); n += 1
print('deleted', n)
subprocess.run(f'cd {S}/three && PRE=dx node cap3.js {sec} ../out 4 all', shell=True)
