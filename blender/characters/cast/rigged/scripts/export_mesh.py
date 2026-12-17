import bpy, numpy as np, sys
o=bpy.data.objects['leo_mesh']; me=o.data
n=len(me.vertices); co=np.empty(n*3,np.float32); me.vertices.foreach_get('co',co)
e=np.empty(len(me.edges)*2,np.int32); me.edges.foreach_get('vertices',e)
lt=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',lt)
np.savez(sys.argv[-1],co=co.reshape(-1,3),edges=e.reshape(-1,2),tris=lt.reshape(-1,3))
