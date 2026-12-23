"""does anything hover? every low point of buildings, stands, trees, cars, walls and landmarks is dropped onto the ground meshes"""
import sys,bpy,numpy as np,json
from mathutils.bvhtree import BVHTree
from scipy.spatial import cKDTree
key=sys.argv[1]; bpy.ops.wm.open_mainfile(filepath=f'/home/claude/gz/out/{key}/{key}.blend')
GN=('Terrain','Shoulder','Verge','Road','PitLane','Streets','Water','Kerbs','Quay','PitKerbs','Marina','PitWall')
def mesh(o):
    m=o.data; n=len(m.vertices); v=np.empty(n*3,np.float32); m.vertices.foreach_get('co',v); v=v.reshape(-1,3); M=np.array(o.matrix_world); v=v@M[:3,:3].T+M[:3,3]; m.calc_loop_triangles(); t=np.empty(len(m.loop_triangles)*3,np.int32); m.loop_triangles.foreach_get('vertices',t); return v,t.reshape(-1,3)
G=[];T=[];k=0; R={}
objs=[o for o in bpy.data.objects if o.type=='MESH']
for o in objs:
    if o.name.startswith(GN) and 'Collider' not in o.name: v,t=mesh(o); G.append(v);T.append(t+k);k+=len(v)
bvh=BVHTree.FromPolygons(np.vstack(G).tolist(),np.vstack(T).tolist())
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
for o in objs:
    if o.name.startswith(GN) or 'Collider' in o.name or o.name.endswith('LOD1'): continue
    c=o.name.split('_c')[0].split('_LOD')[0]
    if c in('Fence','Markings','RoadWear','Yachts','Gantry','Floodlights','Furniture','Grass'): continue
    v,t=mesh(o); r=np.round(v/.02).astype(np.int64); _,inv=np.unique(r,axis=0,return_inverse=True); inv=inv.ravel(); n=inv.max()+1; tt=inv[t]; g=coo_matrix((np.ones(len(tt)*2),(np.r_[tt[:,0],tt[:,1]],np.r_[tt[:,1],tt[:,2]])),(n,n)); nc,lab=connected_components(g,False); lv=lab[inv]
    ordr=np.lexsort((v[:,2],lv)); first=ordr[np.r_[True,np.diff(lv[ordr])>0]]; mx=np.full(nc,-1e9); np.maximum.at(mx,lv,v[:,2])
    lo=v[first]; allv=cKDTree(v[:,:2])
    for i,p in enumerate(lo):
        h=bvh.ray_cast((float(p[0]),float(p[1]),float(p[2])+60.),(0,0,-1)); 
        if h[0] is None: gap=99.
        else: gap=float(p[2]-h[0].z)
        if c=='Buildings' and (abs(mx[lv[first[i]]]-p[2]-4.5)<.05 or mx[lv[first[i]]]-p[2]<3): continue
        if c=='Trees' and mx[lv[first[i]]]-p[2]<5.5: continue
        if gap>.35:   # held up by another part of the same object?
            j=allv.query_ball_point(p[:2],2.6 if c!='Buildings' else 1.5); 
            sup=c!='Buildings' and any(lv[q]!=lv[first[i]] and v[q,2]<p[2]-.2 for q in j)
            if c=='Buildings' and any(lv[q]!=lv[first[i]] and v[q,2]<p[2]-.2 for q in j): sup=True
            if not sup: R.setdefault(c,[]).append((round(gap,1),[round(float(x)) for x in(p[0],-p[1],p[2])],round(float(mx[lv[first[i]]]-p[2]),1)))
print(key,{c:(len(x),sorted(x,reverse=True,key=lambda a:a[0])[:5]) for c,x in R.items()})
