import sys, os, shutil, time, bpy, mathutils
from landmarks import *; import landmarks as LM, refine as RF
key=sys.argv[1]; TX='/home/claude/gz/tex/'; OUT=f'/home/claude/gz/out/{key}/'; t0=time.time()
shutil.rmtree(OUT,ignore_errors=True); os.makedirs(OUT+'Textures')
o=prep(key); o['lmk']=[]; o['sm']={'cota':('Seats_Grey','Metal_Red'),'miami':('Teal','Metal_White'),'lasvegas':('Metal_Dark','Metal_Dark'),'buddh':('Orange','Metal_White'),'zandvoort':('Orange','Metal_White'),'jeddah':('Teal','Metal_White')}.get(key,('Seats_Grey','Metal_White'))
o['maxtrees']={'lasvegas':2600,'miami':2200,'hungaroring':4200,'zandvoort':3600,'madrid':3200,'mexico':3400}.get(key,2600)
rep=RF.refine(key,o['tr']) if key in('cota','miami','lasvegas','montreal','baku') else None
sepm=RF.separate(o['tr']) if key=='baku' else 0.
if key=='buddh': auto_corners(o)
pit_line(o)
import five as FV
if key in FV.KEYS: FV.before(o)
import verge as VG, aerial as AE
if key=='miami': o['run']=[(a,b,sd,d0,d1+7.,ty) for a,b,sd,d0,d1,ty in o['run']]
o['c'].setdefault('accent',{'interlagos':'#2c7a48','miami':'#2aa5ad','jeddah':'#17805c'}.get(key,'#1f97a8'))
if key=='lasvegas': o['run']=[(a,b,sd,d0,30. if ty=='a' else d1,ty) for a,b,sd,d0,d1,ty in o['run']]   # escape roads straight on at the 90-degree corners
if key=='monaco': o['tun']=tuple((v-o['T']['monaco_sh'])%o['T']['len']*o['tr'].L/o['T']['len'] for v in(623,979)); o['named']=('Chapelle Sainte-Dévote','Cathédrale Notre-Dame-Immaculée','Palais princier de Monaco','Musée Océanographique'); o['lights']=[]
if key=='baku': o['run']=[(a,b,sd,d0,26. if ty=='a' else d1,ty) for a,b,sd,d0,d1,ty in o['run']]
o['vg']=VG.Verge(o,key); corridor(o); FV.tidy_walls(o) if key in FV.KEYS else None; sc=Scene(); col=[]
o['g']=Ground(o['tr'],o['dem'],o['B'],step={'interlagos':4.5,'cota':6.,'monaco':4.,'zandvoort':5.,'hungaroring':6.,'mexico':6.,'madrid':6.,'jeddah':6.}.get(key,8.),pit=(o['p'],o['py'],o['pitW']),margin={'jeddah':400,'zandvoort':600,'hungaroring':480,'madrid':430,'mexico':430,'lasvegas':620,'cota':340,'miami':330,'monaco':430}.get(key,520),synth=(lambda x,z:2.2*np.sin(np.asarray(x)/310)*np.cos(np.asarray(z)/270)+1.2*np.sin(np.asarray(x)/97+1)+4) if key=='buddh' else None) if key!='jeddah' else Ground(o['tr'],None,o['B'],step=6.,pit=(o['p'],o['py'],o['pitW']),margin=400,synth=lambda x,z:np.zeros(np.shape(x))+3.6)
if key=='monaco': import monaco as MC; MC.pre(o)
import extras as EX; EX.after_ground(o)
if key in FV.KEYS: FV.after_ground(o)
ribbons(o,sc); wear(o,sc); walls(o,sc,col); pits(o,sc,col); FV.pit_outer(o,sc,col) if key in FV.KEYS else None; grid_gantry(o,sc); FV.bowls(o,sc) if key in FV.KEYS else None; stands(o,sc); terrain(o,sc); o['vg'].write(OUT+'Textures/'); macro(o,OUT+'Textures/TerrainMacro_A.jpg'); streets(o,sc); buildings(o,sc); getattr(LM,key)(o,sc); EX.finish(o,sc); parked(o,sc); trees(o,sc); EX.growth(o,sc); furniture(o,sc)
M=sc.merged(); tr=o['tr']; print('geometry',round(time.time()-t0),'s',sum(len(f) for _,f,_ in M.values()),'tris',o['bcount'])
# ---- colliders: one height source, same vertices as the visible surface
def concat(names): 
    V=[];F=[];n=0
    for (ob,mt),(v,f,u) in M.items():
        if ob in names: V.append(v);F.append(f+n);n+=len(v)
    return np.vstack(V),np.vstack(F)
RC=concat(('Road','Verge','Shoulder','PitLane')); WC=(np.vstack([v for v,f in col]),np.vstack([f+k for (v,f),k in zip(col,np.cumsum([0]+[len(v) for v,f in col])[:-1])]))
M[('Road_Collider','')]=(*RC,np.zeros((len(RC[0]),2))); M[('Wall_Collider','')]=(*WC,np.zeros((len(WC[0]),2)))
# ---- blender
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; S.unit_settings.system='METRIC'
EM={'LightPanel':((1,.95,.86),14),'LightRed':((1,.03,.02),8 if not o['c']['night'] else 14),'LightGreen':((.05,1,.2),3),'NeonPink':((1,.08,.45),9),'NeonCyan':((.05,.75,1),9),'NeonAmber':((1,.55,.13),9)}
FLAT={'FlagRed':((.55,.015,.025,1),.7),'FlagYellow':((.85,.52,.02,1),.7),'BlueGlassRail':((.35,.5,.58,.35),.05),'CabinGlass':((.25,.35,.45,.5),.05),'FountainMist':((.85,.92,1,.22),.6),'MarinaWater':((.05,.36,.55,1),.05),'Bark':((.17,.115,.075,1),.85),'FlagGreen':((.02,.25,.05,1),.6),'Marble':((.80,.78,.73,1),.3),'BalloonBlue':((.02,.06,.32,1),.25),'PoolWater':((.03,.42,.62,1),.04),'PoolTile':((.45,.75,.82,1),.3),'YachtWhite':((.86,.87,.88,1),.12),'YachtNavy':((.012,.025,.07,1),.08),'YachtGrey':((.32,.34,.36,1),.15),'YachtGlass':((.012,.016,.02,1),.05),'SunPad':((.75,.70,.60,1),.8),'GoldLeaf':((.62,.40,.10,1),.3),'WindowDark':((.03,.04,.05,1),.08),'BalconySlab':((.74,.72,.67,1),.6),'AwningRed':((.42,.02,.03,1),.8),'ChapelCream':((.72,.60,.40,1),.85),'TunnelStripe':((.55,.04,.05,1),.4),'OldStone':((.43,.35,.24,1),.9),'OldStoneDark':((.27,.21,.14,1),.92),'CarWhite':((.72,.72,.70,1),.25),'CarSilver':((.36,.37,.38,1),.25),'CarBlack':((.02,.02,.022,1),.2),'CarRed':((.38,.02,.02,1),.25),'CarBlue':((.03,.07,.22,1),.25),'CarGlass':((.015,.02,.025,1),.06),'Tyre':((.02,.02,.02,1),.85)}
mats={}; used=set()
def tex(nt,f,cs='sRGB'):
    if f not in used: shutil.copy(TX+f,OUT+'Textures/'+f) if not f.startswith(('TerrainMacro','Verge')) else 0; used.add(f)
    im=bpy.data.images.get(f) or bpy.data.images.load(OUT+'Textures/'+f); im.colorspace_settings.name=cs; n=nt.nodes.new('ShaderNodeTexImage'); n.image=im; return n
def find(b): return next((b+e for e in('.png','.jpg') if os.path.exists(TX+b+e)),None)
ALPHA={'CatchFence','Leaves','LeavesDry','Cypress','PalmFrond','CrowdRow','GrassCard','IronRail','WearLine','WearPatch','WearCrack'}
def material(nm):
    if nm in mats: return mats[nm]
    m=bpy.data.materials.new(nm); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; mats[nm]=m
    if nm in EM: c,s=EM[nm]; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Emission Color'].default_value=(*c,1); b.inputs['Emission Strength'].default_value=s; return m
    if nm in FLAT: c,r=FLAT[nm]; b.inputs['Base Color'].default_value=(*c[:3],1); b.inputs['Alpha'].default_value=c[3]; b.inputs['Roughness'].default_value=r; return m
    a=nm+'_A.jpg' if nm=='TerrainMacro' or nm.startswith('Verge') else find(nm+'_A')
    if a: t=tex(nt,a); nt.links.new(t.outputs['Color'],b.inputs['Base Color']); 
    if nm in('TerrainMacro',) or nm.startswith('Verge'):   # same as URP detail maps: fine scanned grain over the ground colour
        uvn=nt.nodes.new('ShaderNodeUVMap'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(700,700,1) if nm=='TerrainMacro' else (o['vg'].segn*tr.ds/2.6,2*VG.D/2.6,1); nt.links.new(uvn.outputs[0],mp.inputs[0]); q=tex(nt,'GroundDetail_N.png','Non-Color'); nt.links.new(mp.outputs[0],q.inputs[0]); k=nt.nodes.new('ShaderNodeNormalMap'); k.inputs['Strength'].default_value=.55; nt.links.new(q.outputs['Color'],k.inputs['Color']); nt.links.new(k.outputs['Normal'],b.inputs['Normal'])
        if nm=='TerrainMacro': g_=tex(nt,'GroundDetail_A.jpg','Non-Color'); nt.links.new(mp.outputs[0],g_.inputs[0]); mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='OVERLAY'; mx.inputs[0].default_value=.8; nt.links.new(t.outputs['Color'],mx.inputs[6]); nt.links.new(g_.outputs['Color'],mx.inputs[7]); nt.links.new(mx.outputs[2],b.inputs['Base Color'])
    if nm in ALPHA: nt.links.new(t.outputs['Alpha'],b.inputs['Alpha']); b.inputs['Roughness'].default_value=.75
    n=find(nm+'_N')
    if n: q=tex(nt,n,'Non-Color'); k=nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(q.outputs['Color'],k.inputs['Color']); nt.links.new(k.outputs['Normal'],b.inputs['Normal'])
    b.inputs['Roughness'].default_value={'Asphalt_Track':.72,'Asphalt_Pit':.8,'Asphalt_Runoff':.85,'TerrainMacro':.95,'Water':.04,'Facade_Glass':.16,'Facade_BlueGlass':.14}.get(nm,.65); b.inputs['Metallic'].default_value={'Metal_Galv':.8,'Copper':.4}.get(nm,0)
    ms=find(nm+'_MS')
    if ms and nm!='TerrainMacro': shutil.copy(TX+ms,OUT+'Textures/'+ms); 
    if nm.startswith('Facade'):   # glass vs wall smoothness
        q=tex(nt,ms,'Non-Color'); inv=nt.nodes.new('ShaderNodeInvert'); nt.links.new(q.outputs['Alpha'],inv.inputs['Color']); nt.links.new(inv.outputs['Color'],b.inputs['Roughness'])
    e=find(nm+'_E')
    if e and (o['c']['night'] or nm in('LEDScreens','SphereLED')): q=tex(nt,e); nt.links.new(q.outputs['Color'],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value={'SphereLED':.85,'LEDScreens':2.6,'AdBoards':.5,'Facade_Pit':1.5}.get(nm,1.1)
    elif e: shutil.copy(TX+e,OUT+'Textures/'+e)
    return m
objs={}
for (ob,mt),d in M.items(): objs.setdefault(ob,[]).append((mt,d))
def coll(n): 
    c=bpy.data.collections.get(n) or bpy.data.collections.new(n)
    if c.name not in S.collection.children: S.collection.children.link(c)
    return c
GR={'Road':'01_Surface','Verge':'01_Surface','Runoff':'01_Surface','Kerbs':'01_Surface','Markings':'01_Surface','RoadWear':'11_RoadWear','PitKerbs':'01_Surface','PitLane':'01_Surface','Road_Collider':'00_Collision','Wall_Collider':'00_Collision'}
def group(n): 
    if n in GR: return GR[n]
    for p,g in(('Walls','02_Barriers'),('Fence','02_Barriers'),('PitWall','03_Pits'),('PitBuilding','03_Pits'),('Gantry','03_Pits'),('Stands','04_Grandstands'),('Buildings','05_Buildings'),('Terrain','06_Terrain'),('Shoulder','06_Terrain'),('Streets','06_Terrain'),('Water','06_Terrain'),('Bridges','06_Terrain'),('Trees','07_Vegetation'),('Grass_c','07_Vegetation'),('Furniture','08_Trackside'),('Cars_c','08_Trackside'),('Floodlights','08_Trackside')):
        if n.startswith(p): return g
    return '09_Landmarks'
stats={}; parents={}
for n,parts in objs.items():
    V=np.vstack([d[0] for _,d in parts]); F=[];MI=[];U=np.vstack([d[2] for _,d in parts]); k=0
    for j,(mt,d) in enumerate(parts): F.append(d[1]+k); MI.append(np.full(len(d[1]),j)); k+=len(d[0])
    F=np.vstack(F); MI=np.concatenate(MI); a,b,c=V[F[:,0]],V[F[:,1]],V[F[:,2]]; good=np.linalg.norm(np.cross(b-a,c-a),axis=1)>1e-8; F,MI=F[good],MI[good]
    use,inv=np.unique(F,return_inverse=True); V,U=V[use],U[use]; F=inv.reshape(-1,3)
    # pivot at the cell centre keeps float precision and lets Unity cull; surface/collision stay at the world origin
    g=group(n); piv=np.zeros(3) if g in('00_Collision','01_Surface') else np.array([*(V.min(0)+V.max(0))[[0]]/2,V[:,1].min(),*(V.min(0)+V.max(0))[[2]]/2]).round(2); W=V-piv
    me=bpy.data.meshes.new(n); B=np.c_[W[:,0],-W[:,2],W[:,1]]; me.vertices.add(len(B)); me.vertices.foreach_set('co',B.ravel().astype(np.float32)); me.loops.add(F.size); me.polygons.add(len(F)); Fb=F   # det: (x,-z,y) is a proper rotation of (x,y,z)
    me.loops.foreach_set('vertex_index',Fb.ravel().astype(np.int32)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,3,dtype=np.int32)); me.polygons.foreach_set('material_index',MI.astype(np.int32))
    if g!='00_Collision': uv=me.uv_layers.new(name='UV0'); uv.data.foreach_set('uv',U[Fb.ravel()].ravel().astype(np.float32))
    if n=='Road': q=me.uv_layers.new(name='UV1_Lap'); nr=len(o['roadgrid']); u1=np.stack(np.broadcast_arrays(np.linspace(0,1,9)[None],(np.arange(nr)/(nr-1))[:,None]),-1).reshape(-1,2); q.data.foreach_set('uv',u1[Fb.ravel()].ravel().astype(np.float32))
    for mt,_ in parts: 
        if mt: me.materials.append(material(mt))
    me.update(calc_edges=True); me.validate()
    if any((n,mt) in sc.nrm for mt,_ in parts):
        Nv=np.vstack([np.vstack(sc.nrm[(n,mt)]) if (n,mt) in sc.nrm else np.zeros((len(d[0]),3)) for mt,d in parts])[use]; Nb=np.c_[Nv[:,0],-Nv[:,2],Nv[:,1]]; me.normals_split_custom_set_from_vertices(Nb.tolist())
    if g=='01_Surface' or n.startswith(('Terrain','Sphere_')): me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
    ob=bpy.data.objects.new(n,me); C=coll(g); C.objects.link(ob); ob.location=(piv[0],-piv[2],piv[1])
    if '_LOD' in n:
        base=n.rsplit('_LOD',1)[0]
        if base not in parents: e=bpy.data.objects.new(base,None); C.objects.link(e); e.location=ob.location; parents[base]=e
        ob.parent=parents[base]; ob.matrix_parent_inverse=mathutils.Matrix.Identity(4); ob.location=ob.location-parents[base].location
        if n.endswith('1'): ob.hide_render=True; ob.hide_set(True)
    if g=='00_Collision': ob.hide_render=True; ob.hide_set(True)
    stats[n]=(len(me.vertices),len(me.polygons),len(parts))
# ---- game data in the build's own tracks.json schema
s6=np.arange(0,tr.L,6.); s6=np.arange(len(s6))*tr.L/len(s6); ii=s6/tr.ds; a=ii.astype(int)%tr.n; f=(ii%1)[:,None]; b=(a+1)%tr.n; cxy=tr.P[a]*(1-f)+tr.P[b]*f; ey=tr.y[a]*(1-f[:,0])+tr.y[b]*f[:,0]
sv=np.unwrap(tr.s[o['pi']],period=tr.L); mid=sv[len(sv)//2]; sv=sv-tr.L*round(mid/tr.L); pr=[[round(float(v),2) for v in(p[0],p[1],y+.006,s)] for p,y,s in zip(o['p'],o['py'],sv)]; ps=o['pitside']
dz=[]; st=np.abs(gaussian_filter1d(tr.k,6,mode='wrap'))<1/600.; j=0
R=[]; k=np.where(~st)[0]
for p,q in zip(k,np.r_[k[1:],k[0]+tr.n]):
    L=(q-p)*tr.ds
    if L>480: R.append((L,p*tr.ds,q*tr.ds))
R=sorted(sorted(R)[-2:],key=lambda x:x[1]); dz=[[round((x[1]-90)%tr.L),round((x[1]+110)%tr.L),round((x[2]-70)%tr.L)] for x in R]
gid={'cota':'usa','miami':'miami','lasvegas':'lasvegas','buddh':'india','interlagos':'brazil','montreal':'canada','baku':'azerbaijan','monaco':'monaco','jeddah':'saudiarabia','madrid':'madrid','zandvoort':'netherlands','hungaroring':'hungary','mexico':'mexico'}[key]
near_=lambda v:[round(float(x),2) for x in np.interp(s6,tr.s,v,period=tr.L)]
def surf(q):
    g=o['vg'].g; r=[]
    for j in np.round(s6/tr.ds).astype(int)%tr.n: m=int((o['B'][q][j]-tr.W[0])//2)+1; r.append(''.join(str(g[j,int(round(((1 if q else -1)*(tr.W[0]+1+2*k)+VG.D)/.5))]) for k in range(min(m,26))))
    return r
data={'id':gid,'name':o['c']['name'],'short':o['c']['short'],'country':o['c']['country'],'gp':o['c']['gp'],'isNight':o['c']['night'],'ps':1,'gravel':o['c']['kind']=='perm','scen':o['c']['scen'],'blurb':'','halfW':o['c']['W'],'bar':round(float(np.median(np.r_[o['B'][0],o['B'][1]])),1),
 'ctrl':[[round(float(v),2) for v in q] for q in cxy],'elev':[[round(float(s),1),round(float(y),3)] for s,y in zip(s6,ey)],'pitSide':ps,'pitPath':[[round(float(s)),round(float(abs(d)),1)] for s,d in zip(sv[::10],o['pd'][::10])],'pitWall':[10.5,13.0],'pitEnd':int(sv[-1]),'pitRouteW':round(float(o['pitW']),2),'pitRoute':pr,'drs':dz,'sectors':[int(tr.L*.34),int(tr.L*.67)],
 '_new_wallL':near_(o['B'][0]),'_new_wallR':near_(o['B'][1])}
# surface beside the road for grip / rumble: one digit every 2 m from the road edge outward, up to the wall
_vg=o['vg']; _ci=[int(round(x*n_c/len(data['ctrl']))) for n_c in [o['tr'].n] for x in range(len(data['ctrl']))]
def _codes(sg,wall): 
    out=[]
    for a_,w_ in zip(_ci,wall):
        ds_=np.arange(o['tr'].W[0]+1.,max(w_,o['tr'].W[0]+1.01),2.); out.append(''.join(str(int(v)) for v in _vg.g[a_%o['tr'].n,np.round((sg*ds_+60)/.5).astype(int).clip(0,240)]))
    return out
data['_new_line']=[round(float(o['line'][a_%o['tr'].n]),2) for a_ in _ci]; data['_new_surfL']=_codes(-1,data['_new_wallL']); data['_new_surfR']=_codes(1,data['_new_wallR'])
json.dump({gid:data},open(OUT+f'{key}_track_data.json','w'),separators=(',',':')); json.dump({'frame':'Unity world: x east, y up, z north','floodlights':[[l[0],l[1],-l[2]] for l in o['lights']],'trees':[[t[0],t[1],-t[2],t[3],t[4]] for t in o.get('treelist',[])]},open(OUT+f'{key}_placements.json','w'),separators=(',',':'))
rp={'circuit':o['c']['name'],'lap_m':round(float(tr.L),1),'official_m':tr.official,'elev_range_m':round(float(np.ptp(tr.y)),2),'max_grade_pct':round(float(np.abs(np.diff(tr.y)).max()/tr.ds*100),2),'line_fix':rep,'carriageways_moved_apart_m':round(sepm,1),'buildings':o['bcount'],'tris_LOD0':int(sum(v[1] for k,v in stats.items() if not k.endswith('_LOD1') and 'Collider' not in k)),'tris_LOD1':int(sum(v[1] for k,v in stats.items() if not k.endswith('_LOD0') and 'Collider' not in k)),'objects':len(stats),'submeshes':int(sum(v[2] for k,v in stats.items() if not k.endswith('_LOD1'))),'materials':len(mats),'trees':len(o.get('treelist',[])),'parked_cars':o.get('ncars',0),'generated_infill_houses':o.get('infill',0),'barrier_from_map_share':o['railshare'],'extra':{k:o[k] for k in('sphere','tower','stadium','marina') if k in o},'stats':stats}
json.dump(rp,open(OUT+f'{key}_report.json','w'),indent=1,default=float); print({k:v for k,v in rp.items() if k!='stats'})
# ---- exports
FB=OUT+'FBX/'; os.makedirs(FB); kw=dict(use_selection=True,axis_forward='Z',axis_up='Y',apply_scale_options='FBX_SCALE_ALL',bake_space_transform=True,mesh_smooth_type='OFF',path_mode='RELATIVE',use_mesh_modifiers=False,add_leaf_bones=False,bake_anim=False,object_types={'MESH','EMPTY'})
for ob in bpy.data.objects: ob.hide_set(False)
for C in S.collection.children:
    bpy.ops.object.select_all(action='DESELECT')
    for ob in C.objects: ob.select_set(True)
    bpy.ops.export_scene.fbx(filepath=FB+f'{key}_{C.name}.fbx',**kw)
    if C.name[:2] in('00','01'): os.makedirs(OUT+'OBJ',exist_ok=True); bpy.ops.wm.obj_export(filepath=OUT+f'OBJ/{key}_{C.name}.obj',export_selected_objects=True,forward_axis='NEGATIVE_Z',up_axis='Y',export_materials=C.name[:2]=='01',path_mode='RELATIVE',export_triangulated_mesh=True)
for ob in bpy.data.objects:
    if ob.name.endswith('_LOD1') or 'Collider' in ob.name: ob.hide_set(True)
import re as _re
for f in os.listdir(FB):   # standard axis metadata (vertices are already in the final frame), so Unity adds no extra rotation
    b=open(FB+f,'rb').read(); 
    for k in(b'CoordAxisSign',b'FrontAxisSign'): i=b.index(k); j=b.index(b'I',i+len(k)+15); assert abs(int.from_bytes(b[j+1:j+5],'little',signed=True))==1; b=b[:j+1]+(1).to_bytes(4,'little')+b[j+5:]
    open(FB+f,'wb').write(b)
S['gz_night']=o['c']['night']; bpy.ops.wm.save_as_mainfile(filepath=OUT+key+'.blend',relative_remap=True,compress=True); print('blend',round(time.time()-t0),'s')
pickle.dump({'P':tr.P,'y':tr.y,'T':tr.T,'Rt':tr.Rt,'W':tr.W,'B':o['B'],'ds':tr.ds,'n':tr.n,'pitside':ps,'p':o['p'],'py':o['py'],'sphere':o.get('sphere'),'bank':tr.bank},open(OUT+'../'+key+'_dbg.pkl','wb'))
