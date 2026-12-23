"""Independent check: re-imports the exported FBX files from disk and drives the exported game data over them."""
import sys,bpy,json,glob,os,math,numpy as np
from mathutils import Vector; from mathutils.bvhtree import BVHTree
key=sys.argv[1]; D=f'/home/claude/gz/out/{key}/'; bpy.ops.wm.read_factory_settings(use_empty=True); R={}
for f in sorted(glob.glob(D+'FBX/*.fbx')): bpy.ops.import_scene.fbx(filepath=f,axis_forward='Z',axis_up='Y',use_manual_orientation=True)
ms=[o for o in bpy.data.objects if o.type=='MESH']; R['fbx_files']=len(glob.glob(D+'FBX/*.fbx')); R['meshes']=len(ms)
rep=json.load(open(D+f'{key}_report.json')); R['meshes_expected']=rep['objects']; bpy.context.view_layer.update()
def tris(o): m=o.matrix_world; return [m@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons]
def bvh(sel):
    V=[];F=[];own=[];k=0
    for o in sel: v,f=tris(o); F+=[tuple(i+k for i in q) for q in f]; own+=[o.name]*len(f); V+=v; k+=len(v)
    return BVHTree.FromPolygons(V,F),own
N={o.name:o for o in ms}; R['nan_verts']=sum(int(~np.isfinite(np.array([v.co for v in o.data.vertices])).all()) for o in ms[:60]); R['no_uv']=[o.name for o in ms if not o.data.uv_layers and 'Collider' not in o.name]
miss=set(); 
for im in bpy.data.images:
    if im.source=='FILE' and not os.path.exists(bpy.path.abspath(im.filepath)): miss.add(im.name)
R['missing_textures']=sorted(miss); R['images']=len(bpy.data.images)
g=list(json.load(open(D+f'{key}_track_data.json')).values())[0]; c=np.array(g['ctrl']); e=np.array(g['elev'])[:,1]; n=len(c); L=np.hypot(*(np.roll(c,-1,0)-c).T).sum(); R['lap_from_ctrl_m']=round(float(L),1)
T=np.roll(c,-1,0)-np.roll(c,1,0); T/=np.linalg.norm(T,axis=1,keepdims=True); Rt=np.c_[-T[:,1],T[:,0]]; W=g['halfW']
B=lambda x,y,zs:Vector((x,-zs,y))     # sim (x east, z south) -> Blender
col,_=bvh([N['Road_Collider']]); road,_=bvh([N['Road']]); allg,own=bvh([o for o in ms if not o.name.endswith('_LOD1') and 'Collider' not in o.name]); wall,_=bvh([N['Wall_Collider']])
er=[];ec=[];cover=[];holes=0;down=Vector((0,0,-1))
for i in range(n):
    for d in np.linspace(-W+.35,W-.35,7):
        x,z=c[i]+Rt[i]*d; h=road.ray_cast(B(x,e[i]+1.5,z),down); k=col.ray_cast(B(x,e[i]+1.5,z),down)
        if h[0] is None or k[0] is None: holes+=1; continue
        er.append(h[0].z-e[i]); ec.append(k[0].z-e[i]); a=allg.ray_cast(B(x,e[i]+1.5,z),down); nm=own[a[2]]
        if nm not in('Road','Markings') and a[0].z-e[i]>.03: cover.append((i*6,round(float(d),1),nm,round(a[0].z-e[i],2)))
R['road_vs_data_max_cm']=round(100*float(np.abs(er).max()),2); R['collider_vs_data_max_cm']=round(100*float(np.abs(ec).max()),2); R['holes']=holes; R['samples']=len(er); R['things_covering_road']=cover[:8]; R['n_covering']=len(cover)
up=0; 
_m=N['Road_Collider'].matrix_world.to_3x3()
for p in N['Road_Collider'].data.polygons: up+=(_m@p.normal).z>0
R['collider_faces_up_pct']=round(100*up/len(N['Road_Collider'].data.polygons),2)
dw=[];nw=0; PR=np.array(g['pitRoute'])[:,[0,1]]; pits=[np.hypot(*(PR-c[i]).T).min()<60 for i in range(n)]; psd=1 if g['pitSide']>0 else -1
for i in range(n):
    for sg,k in((-1,'_new_wallL'),(1,'_new_wallR')):
        r=Vector((Rt[i][0]*sg,-Rt[i][1]*sg,0)); h=wall.ray_cast(B(c[i][0],e[i]+.6,c[i][1]),r,120)
        if h[0] is None: nw+=1
        elif not(pits[i] and sg==psd): dw.append(h[3]-g[k][i])
dw=np.array(dw); R['wall_vs_data_p95_m']=round(float(np.percentile(np.abs(dw),95)),2); R['wall_nearer_than_data_max_m']=round(float(-dw.min()),2); R['no_wall_rays']=nw; R['min_wall_clearance_m']=round(float(min(min(g['_new_wallL']),min(g['_new_wallR']))-W),2)
ob=[]
for i in range(n):
    for d in(-W+1,-W/2,0,W/2,W-1):
        for h in(.7,2.,4.5):
            p=c[i]+Rt[i]*d; q=c[(i+1)%n]+Rt[(i+1)%n]*d; a,b=B(p[0],e[i]+h,p[1]),B(q[0],e[(i+1)%n]+h,q[1]); v=b-a; r=allg.ray_cast(a,v.normalized(),v.length)
            if r[0] is not None: ob.append((i*6,round(float(d),1),h,own[r[2]]))
R['objects_on_track']=len(ob); R['objects_on_track_eg']=ob[:8]
ro=[];rh=0;rs=[];nr=0; soft=('RoadWear','PitKerbs','Verge','Kerbs','PitLane','Markings','Road','Shoulder','Grass_c')
for i in range(n):
    for sg,k in((-1,'_new_wallL'),(1,'_new_wallR')):
        if pits[i] and sg==psd: continue
        b0,b1=g[k][i],g[k][(i+1)%n]
        if b0<W+2.5: continue
        for f in(.25,.55,.85):
            d0=W+(b0-W-.9)*f; d1=W+(b1-W-.9)*f; p=c[i]+Rt[i]*sg*d0; q=c[(i+1)%n]+Rt[(i+1)%n]*sg*d1; nr+=1
            h=col.ray_cast(B(p[0],e[i]+2,p[1]),down)
            if h[0] is None: rh+=1
            else: rs.append(h[0].z-e[i])
            t=allg.ray_cast(B(p[0],e[i]+2,p[1]),down)
            if t[0] is not None and not own[t[2]].startswith(soft): ro.append((i*6,round(sg*d0,1),own[t[2]],round(t[0].z-e[i],2)))
            a=B(p[0],e[i]+.8,p[1]); v=B(q[0],e[(i+1)%n]+.8,q[1])-a
            if v.length<14:
                r=allg.ray_cast(a,v.normalized(),v.length)
                if r[0] is not None and not own[r[2]].startswith(soft): ro.append((i*6,round(sg*d0,1),own[r[2]],'side'))
R['runoff_samples']=nr; R['runoff_holes']=rh; R['runoff_height_vs_road_max_m']=round(float(np.abs(rs).max()),2) if rs else 0; R['runoff_obstacles']=len(ro); R['runoff_obstacles_eg']=ro[:10]
P=np.array(g['pitRoute']); ep=[]; 
for x,z,y,s in P: h=col.ray_cast(B(x,y+1,z),down); ep.append(abs(h[0].z-y) if h[0] else 9)
R['pit_vs_data_max_cm']=round(100*float(np.max(ep)),1); R['pit_worst']=[(int(i),round(100*float(ep[i]),1),round(float(P[i][3]),2)) for i in np.argsort(ep)[::-1][:6]]; R['pit_n']=len(ep); R['pit_missing']=int(sum(q>8 for q in ep))
po=[]; soft2=soft+('Terrain',)
for i in range(3,len(P)-3):
    a=P[i][:2]; b=P[i+1][:2]; t=(b-a); l=np.hypot(*t)
    if l<.05: continue
    t/=l; nn=np.array([-t[1],t[0]])
    for q in(-1.5,0,1.5):
        for hh in(.35,.9,2.):
            r=allg.ray_cast(B(a[0]+nn[0]*q,P[i][2]+hh,a[1]+nn[1]*q),Vector((t[0],-t[1],0)),l+.3)
            if r[0] is not None and own[r[2]] not in('Gantry',): po.append((i,q,hh,own[r[2]]))
R['pit_obstacles']=len(po); R['pit_obstacles_eg']=po[:6]
json.dump(R,open(D+f'{key}_validation.json','w'),indent=1,default=str); print(key,json.dumps(R,default=str))
