import json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
K = Kokoro('../kokoro/model.onnx', '../kokoro/voices.npz')
VOICE, SPEED, SR = 'am_fenrir', 0.95, 24000
blocks = open('script.txt').read().strip().split('\n\n')
out = []; t = 0.0; shots = []
def sil(s):
    global t; out.append(np.zeros(int(s * SR), np.float32)); t += s
for bi, blk in enumerate(blocks):
    for li, line in enumerate(blk.strip().split('\n')):
        shot, text = line.split('|', 1)
        if shot == 'title':
            shots.append({"shot": "title", "text": text, "start": 0.0, "vs": 0, "ve": 0}); sil(4.5); continue
        sp = text
        for k, v in [('Laos', 'Louse'), ('Viengxay', 'Veeyeng-sai'), ('Hmong', 'Mong'), ('Ho Chi Minh', 'Ho Chee Min'), ('Pathet', 'Pah-tet'), ('Nachat', 'Nah-chat')]: sp = sp.replace(k, v)
        a, _ = K.create(sp, voice=VOICE, speed=SPEED, lang='en-us')
        i = np.where(np.abs(a) > .01)[0]; a = a[max(0, i[0] - 240):i[-1] + 500]
        st = t; out.append(a); t += len(a) / SR
        shots.append({"shot": shot, "text": text, "start": round(st - .25, 3), "vs": round(st, 3), "ve": round(t, 3)})
        sil(.12)
    sil(.18)
sil(2.5)
sf.write('vo_full.wav', np.concatenate(out), SR)
for k in range(len(shots)): shots[k]["end"] = shots[k + 1]["start"] if k + 1 < len(shots) else round(t, 3)
shots[0]['start'] = 0.0
json.dump({"duration": round(t, 3), "shots": shots}, open('timeline.json', 'w'), indent=0)
print('total', round(t, 1), 's  shots', len(shots), ' types', len(set(s['shot'].split(':')[0] for s in shots)))
