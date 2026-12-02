# narration: bm_fable en-gb, one shot per line -> vo_full.wav + tl_dutch.json
import json, sys, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
KM = sys.argv[1] if len(sys.argv) > 1 else 'kokoro_model'
K = Kokoro(f'{KM}/model.onnx', f'{KM}/voices.npz')
VOICE, SPEED, SR = 'bm_fable', 1.0, 24000
blocks = open('script.txt').read().strip().split('\n\n')
out = []; t = 0.0; shots = []
def sil(s):
    global t; out.append(np.zeros(int(s * SR), np.float32)); t += s
PRON = [('Schoonhoven', 'Skonehoven'), ('Gouda', 'Howda'), ('Woerden', 'Voorden'), ('Zwammerdam', 'Zwammerdahm'), ('Bodegraven', 'Boada-grahven'),
        ('Rijnland', 'Rine-land'), ('Munster', 'Mewnster'), ('Overijssel', 'Over-eye-sel')]
for bi, blk in enumerate(blocks):
    for li, line in enumerate(blk.strip().split('\n')):
        shot, text = line.split('|', 1)
        sp = text
        for k, v in PRON: sp = sp.replace(k, v)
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
json.dump({"duration": round(t, 3), "shots": shots}, open('tl_dutch.json', 'w'), indent=0)
print('total', round(t, 1), 's  shots', len(shots))
