import sys,os,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy
from common import *
import characters as C
sc=reset()
poses=sys.argv[1].split(',')
x=0
for i,p in enumerate(poses):
    for j,n in enumerate(['elias','mara','merchant','officer']):
        a=C.add_char(n,(0,0,0),rot=-90 if 'side' not in sys.argv else 0,pose_name=p)
        a.location.x=i*4.8+j*1.1; a.location.z=-C.DROP.get(p,0)*a['H']
plane((0,0,0),(60,60),mat('g',(0.3,0.3,0.3)))
world((0.4,0.45,0.55),1)
light('SUN',(0,0,10),(1,0.95,0.9),3,rot=(40,0,-60))
n=len(poses)
W=n*4.8; camera((W/2-2.2,-W*1.05,1.0),(W/2-2.2,0,0.9),35); sc.render.resolution_x=1280; sc.render.resolution_y=720
for a in bpy.data.objects:
    if a.name.startswith('L'): pass
sc.render.filepath=os.environ.get('POSE_OUT','/tmp/animatic_pose.png')
t=time.time();bpy.ops.render.render(write_still=True);print('T',time.time()-t)
