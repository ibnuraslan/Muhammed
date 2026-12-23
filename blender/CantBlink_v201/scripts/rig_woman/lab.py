import numpy as np
from scipy.spatial import cKDTree
co=np.load('m_co.npy'); h,S,V=np.load('m_hsv.npy').T
z,x,y=co[:,2],co[:,0],co[:,1]
L=np.full(len(co),-1)
shirt=(h>30)&(h<70)&(S>0.5)&(V>0.6)
trou=(S<0.16)&(V>0.8)&(h>25)&(h<55)
skin=(h<33)&(S>0.18)&(S<0.7)&(V>0.55)
dark=V<0.56
# collar top on the midline
collar=np.percentile(z[shirt&(np.abs(y)<0.03)&(x>0)&(z<0.87)],99.5); print('collar',collar)
headm=(z>collar+0.004)&~(shirt&(z<0.86))
hx=x[headm&skin].max(); print('face front x',hx)
hair=headm&dark&((z>0.918)|(x<hx-0.04))
L[headm]=8; L[hair]=3
# feet
foot=(z<0.04)|((z<0.09)&~trou&~shirt)
L[foot&(y>0)]=7; L[foot&(y<=0)]=6
# arms/hands: skin below collar, above 0.3
arm=(~headm)&(~foot)&skin&(z>0.3)
for sg,ar,hd in ((1,5,10),(-1,4,9)):
    m=arm&(np.sign(y)==sg)
    tip=z[m].min(); wz=tip+0.098; print('side',sg,'tip',tip,'wrist',wz)
    L[m&(z>=wz)]=ar; L[m&(z<wz)]=hd
L[(L<0)&shirt&(~headm)]=0
nk=skin&(z>0.75)&(np.abs(y)<0.07)&~headm; L[nk]=8; print('neck fix',nk.sum())
lg=(L<0)&(~headm)&(z<0.62)&trou
L[lg&(y>0)]=2; L[lg&(y<=0)]=1
# fill unlabeled by nearest labeled (iterate)
lab=L>=0; print('unlabeled',(~lab).sum())
t=cKDTree(co[lab][::2]); d,i=t.query(co[~lab],k=1); L[~lab]=L[lab][::2][i]
np.save('m_labels.npy',L.astype(np.int32))
print(np.bincount(L))
