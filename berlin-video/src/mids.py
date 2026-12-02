import json,sys
S=json.load(open('tl_berlin.json'))['shots']; a,b=int(sys.argv[1]),int(sys.argv[2]); fr=float(sys.argv[3]) if len(sys.argv)>3 else .5
print(' '.join(str(int((S[i]['start']+(S[i]['end']-S[i]['start'])*fr)*24)) for i in range(a,b+1)))
