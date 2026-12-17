import numpy as np, re, sys
def rot(axis, a):
    c,s=np.cos(a),np.sin(a); n=len(a); R=np.zeros((n,3,3)); 
    i={'X':0,'Y':1,'Z':2}[axis]; j,k=[x for x in range(3) if x!=i]
    R[:,i,i]=1; R[:,j,j]=c; R[:,k,k]=c; R[:,j,k]=-s; R[:,k,j]=s
    if i==1: R[:,j,k]=s; R[:,k,j]=-s
    return R
def load(path):
    txt=open(path).read().split('MOTION')
    toks=txt[0].split('\n'); joints=[]; stack=[]; cur=None
    for line in toks:
        t=line.split()
        if not t: continue
        if t[0] in ('ROOT','JOINT'): cur={'name':t[1],'parent':stack[-1] if stack else -1,'ch':[]}; joints.append(cur)
        elif t[0]=='End': cur={'name':'_end','parent':stack[-1],'ch':[],'end':True}; joints.append(cur)
        elif t[0]=='{': stack.append(len(joints)-1)
        elif t[0]=='}': stack.pop()
        elif t[0]=='OFFSET': joints[-1]['off']=np.array(list(map(float,t[1:4])))
        elif t[0]=='CHANNELS': joints[-1]['ch']=t[2:]
    m=txt[1].strip().split('\n'); nf=int(m[0].split()[1]); ft=float(m[1].split()[-1])
    data=np.array([list(map(float,l.split())) for l in m[2:2+nf]])
    return joints,data,ft
def fk(joints,data,names=None):
    nf=len(data); col=0; G={}; Rw={}
    for ji,j in enumerate(joints):
        L=np.tile(np.eye(3),(nf,1,1)); t=np.tile(j.get('off',np.zeros(3)),(nf,1))
        for c in j['ch']:
            v=data[:,col]; col+=1
            if c.endswith('position'): t=t.copy(); t[:,'XYZ'.index(c[0])]+= v - (j['off']['XYZ'.index(c[0])] if False else 0)
            else: L=L@rot(c[0],np.radians(v))
        if j['parent']<0: Rw[ji]=L; G[ji]=t
        else:
            p=j['parent']; G[ji]=G[p]+np.einsum('nij,nj->ni',Rw[p],t); Rw[ji]=Rw[p]@L
    idx={j['name']:i for i,j in enumerate(joints)}
    return G,Rw,idx
