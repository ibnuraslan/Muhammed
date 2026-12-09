import json, numpy as np, soundfile as sf, sys
from kokoro_onnx import Kokoro
K = Kokoro('km/model.onnx', 'km/voices.npz')
VOICE, SPEED, SR = 'bm_fable', float(sys.argv[1]) if len(sys.argv)>1 else 1.1, 24000
blocks = open('script.txt').read().strip().split('\n\n'); out=[]; t=0.0; shots=[]
def sil(s):
    global t; out.append(np.zeros(int(s*SR),np.float32)); t+=s
sil(.15)
for blk in blocks:
    for line in blk.strip().split('\n'):
        shot,text=line.split('|',1)
        a,_=K.create(text,voice=VOICE,speed=SPEED,lang='en-gb')
        i=np.where(np.abs(a)>.01)[0]; a=a[max(0,i[0]-200):i[-1]+400]
        st=t; out.append(a); t+=len(a)/SR
        shots.append({"shot":shot,"text":text,"vs":round(st,3),"ve":round(t,3)})
        sil(.06 if not text.endswith(('.','?')) else .14)
    sil(.12)
sil(1.0)
sf.write('vo.wav',np.concatenate(out),SR)
for k,s in enumerate(shots):
    s['start']=0.0 if k==0 else round(s['vs']-.12,3)
for k,s in enumerate(shots): s['end']=shots[k+1]['start'] if k+1<len(shots) else round(t,3)
json.dump({"duration":round(t,3),"shots":shots},open('timeline.json','w'),indent=0)
print('total',round(t,1))
for s in shots: print(s['shot'],round(s['end']-s['start'],2),s['text'])
