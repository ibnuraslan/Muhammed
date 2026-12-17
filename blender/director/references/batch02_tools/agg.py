import json,sys,numpy as np
D="/tmp/claude-0/s/332575555829/scratchpad/data/"
vs=sys.argv[1:]
P=lambda x:(len(x), *[round(float(np.percentile(x,q)),1) for q in (10,25,50,75,90)]) if len(x) else (0,)
bd=[];bc=[];bo=[];br=[];tr=[];ta=[];tp=[];ex=[];exk={};gd=[];cs=[];ls=[];ftr=0;nb=0;ce=[];pan90=[];flow=[]
for v in vs:
    a=json.load(open(D+v+"_an.json"))
    bd+=[b['dur60'] for b in a['blinks']]; bc+=[b['close60'] for b in a['blinks']]; bo+=[b['open60'] for b in a['blinks']]
    ftr+=a['face_tracked_s']; nb+=len(a['blinks'])
    tr+=[t['dur60'] for t in a['head_turns']]; ta+=[abs(t['amp_deg']) for t in a['head_turns']]; tp+=[t['peakvel_at'] for t in a['head_turns']]
    e=[x for x in a['expr_changes'] if abs(x['delta'])>=0.25 and x['what']!='jaw']; ex+=[x['trans60'] for x in e]
    for x in e: exk.setdefault(x['what'],[]).append(x['trans60'])
    gd+=[g['dur60'] for g in a['gestures']]
    cs.append(a['cam_static_frac']); ls.append(a['longest_static_s']); ce.append(a.get('caption_interval_s')); pan90.append(a['cam_pan_widths_per_s_p50_p90'][1]); flow.append(a['flow_median'])
    a['_ex_per_s']=len(e)/max(a['face_tracked_s'],1e-3)
    print(v, f"dur {a['dur']:.1f} facetrk {a['face_tracked_s']} blinks {len(a['blinks'])} ({a['blink_rate_per_min']}/min) turns {len(a['head_turns'])} ({len(a['head_turns'])/max(a['face_tracked_s'],1e-3)*60:.0f}/min tracked) expr/s {a['_ex_per_s']:.2f} gest/s {len(a['gestures'])/a['dur']:.2f} flowmed {a['flow_median']} static {a['cam_static_frac']} longest {a['longest_static_s']} cap {a.get('caption_interval_s')}")
print("blink dur60 n,p10,25,50,75,90",P(bd),"close",P(bc),"open",P(bo),"rate/min overall",round(nb/max(ftr,1e-3)*60,1))
print("turn dur60",P(tr),"amp",P(ta),"peakvel_at",P(tp))
print("expr trans60",P(ex)); print({k:P(v)[:4] for k,v in exk.items()})
print("gesture dur60",P(gd))
print("static frac",P(cs),"longest static s",P(ls),"caption interval",P([c for c in ce if c]),"pan p90",P(pan90),"flow med",P(flow))
