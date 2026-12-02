import json,sys
d=json.load(open('/home/user/Muhammed/dutch-video/src/tl_dutch.json'))['shots']
# print frame numbers for given cue indices at fraction
for a in sys.argv[1:]:
    i,f=(a.split('@')+['0.5'])[:2]; s=d[int(i)]; print(int((s['start']+(s['end']-s['start'])*float(f))*24), end=' ')
