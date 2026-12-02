import json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
K = Kokoro('../kokoro_model/model.onnx', '../kokoro_model/voices.npz')
VOICE, SPEED, SR = 'bm_fable', 1.0, 24000
blocks = open('script.txt').read().strip().split('\n\n')
out = []; t = 0.0; shots = []
REP = [("Champ d'Asile", 'Shon dah-zeel'), ('demi-soldes', 'demmy-solds'), ('Les Invalides', 'Lay zan-vah-leed'), ('Grande Armée', 'Grond Armay'), ('Lallemand', 'Lal-mon'),
       ('Louis-Philippe', 'Louie Phileep'), ('Louis the Eighteenth', 'Louie the Eighteenth'), ('Loire', 'Lwar'), ('Ney', 'Nay'), ('Michel', 'Mee-shell'), ('Saint Helena', 'Saint Hel-eena'), ('Bonapartist', 'Bona-partist')]
def sil(s):
    global t; out.append(np.zeros(int(s * SR), np.float32)); t += s
for bi, blk in enumerate(blocks):
    for li, line in enumerate(blk.strip().split('\n')):
        shot, text = line.split('|', 1)
        sp = text
        for k, v in REP: sp = sp.replace(k, v)
        a, _ = K.create(sp, voice=VOICE, speed=SPEED, lang='en-gb')
        i = np.where(np.abs(a) > .01)[0]; a = a[max(0, i[0] - 240):i[-1] + 500]
        st = t; out.append(a); t += len(a) / SR
        shots.append({"shot": shot, "text": text, "start": round(st - .25, 3), "vs": round(st, 3), "ve": round(t, 3)})
        sil(.12)
    sil(.2)
sil(2.5)
sf.write('vo_full.wav', np.concatenate(out), SR)
for k in range(len(shots)): shots[k]["end"] = shots[k + 1]["start"] if k + 1 < len(shots) else round(t, 3)
shots[0]['start'] = 0.0
json.dump({"duration": round(t, 3), "shots": shots}, open('timeline.json', 'w'), indent=0)
print('total', round(t, 1), 's  shots', len(shots))
