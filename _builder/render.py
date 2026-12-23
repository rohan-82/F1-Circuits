"""python3 render.py key name:s:mode[:d[:h[:look]]] ... ; mode chase|heli|x,y,z>x,y,z"""
import sys,bpy,pickle,math,numpy as np,mathutils
key=sys.argv[1]; bpy.ops.wm.open_mainfile(filepath=f'/home/claude/gz/out/{key}/{key}.blend'); S=bpy.context.scene; D=pickle.load(open(f'/home/claude/gz/out/{key}_dbg.pkl','rb')); n=D['n']; night=S.get('gz_night',False) and not __import__('os').environ.get('DAY')
S.render.engine='CYCLES'; S.cycles.device='CPU'; S.cycles.samples=int(__import__('os').environ.get('SPP','24')); S.cycles.use_denoising=True; S.cycles.max_bounces=4; S.cycles.transparent_max_bounces=24; S.cycles.use_adaptive_sampling=True; S.cycles.adaptive_threshold=.06
S.render.resolution_x,S.render.resolution_y=(1280,720); S.render.resolution_percentage=int(__import__('os').environ.get('PCT','75')); S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.render.image_settings.file_format='JPEG'; S.render.image_settings.quality=92
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; nt=w.node_tree; bg=nt.nodes['Background']
if night:
    S.view_settings.view_transform='Khronos PBR Neutral'; S.view_settings.look='None'
    bg.inputs[0].default_value=(.030,.030,.046,1); bg.inputs[1].default_value=1.; S.view_settings.exposure=.1
    P=[o for o in bpy.data.objects if o.name=='Floodlights']
    import json; J=json.load(open(f'/home/claude/gz/out/{key}/{key}_placements.json'))['floodlights']; ld=bpy.data.lights.new('fl','SPOT'); ld.energy=26000; ld.spot_size=math.radians(150); ld.spot_blend=.6; ld.color=(1,.95,.86); ld.shadow_soft_size=.5
    LT=[(x,z,y) for x,y,z in J]
else:
    sky=nt.nodes.new('ShaderNodeTexSky'); 
    try: sky.sky_type='MULTIPLE_SCATTERING'
    except Exception: pass
    sky.sun_elevation=math.radians({'buddh':34,'cota':40}.get(key,46)); sky.sun_rotation=math.radians(215); sky.sun_size=math.radians(.6)
    if key=='buddh': 
        for a,v in(('aerosol_density',3.),('dust_density',4.)): 
            if hasattr(sky,a): setattr(sky,a,v)
    nt.links.new(sky.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=.11; S.view_settings.exposure=-.45

for m in bpy.data.materials:   # thin leaves let light through (as a foliage shader does in-engine)
    if m.name.startswith(('Leaves','Cypress','PalmFrond','GrassCard')) and m.use_nodes:
        t=m.node_tree; p=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED'); o_=next(x for x in t.nodes if x.type=='OUTPUT_MATERIAL'); tx=p.inputs['Base Color'].links[0].from_socket; al=p.inputs['Alpha'].links[0].from_socket; nn=t.nodes.new('ShaderNodeNewGeometry').outputs['True Normal']
        tr_=t.nodes.new('ShaderNodeBsdfTranslucent'); t.links.new(tx,tr_.inputs[0]); mx=t.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value=.45; t.links.new(p.outputs[0],mx.inputs[1]); t.links.new(tr_.outputs[0],mx.inputs[2]); tp=t.nodes.new('ShaderNodeBsdfTransparent'); m2=t.nodes.new('ShaderNodeMixShader'); t.links.new(al,m2.inputs[0]); t.links.new(tp.outputs[0],m2.inputs[1]); t.links.new(mx.outputs[0],m2.inputs[2]); t.links.remove(p.inputs['Alpha'].links[0]); p.inputs['Alpha'].default_value=1; t.links.new(m2.outputs[0],o_.inputs[0])
if key=='monaco':
    import json; TL=json.load(open(f'/home/claude/gz/out/{key}/{key}_placements.json'))['floodlights']; tl=bpy.data.lights.new('tl','AREA'); tl.energy=1500; tl.size=5; tl.size_y=1.; tl.shape='RECTANGLE'; tl.color=(1,.95,.87)
    for x,h_,z in TL: q_=bpy.data.objects.new('tl',tl); q_.location=(x,z,h_); S.collection.objects.link(q_)
if __import__('os').environ.get('BACK'):
    for m in bpy.data.materials:
        if m.use_nodes and not m.name.startswith(('CatchFence','Leaves','Cypress','Palm','Crowd')): t=m.node_tree; o_=next(x for x in t.nodes if x.type=='OUTPUT_MATERIAL'); s_=o_.inputs[0].links[0].from_socket; g_=t.nodes.new('ShaderNodeNewGeometry'); e_=t.nodes.new('ShaderNodeEmission'); e_.inputs[0].default_value=(1,0,1,1); e_.inputs[1].default_value=3; x_=t.nodes.new('ShaderNodeMixShader'); t.links.new(g_.outputs['Backfacing'],x_.inputs[0]); t.links.new(s_,x_.inputs[1]); t.links.new(e_.outputs[0],x_.inputs[2]); t.links.new(x_.outputs[0],o_.inputs[0])
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); S.collection.objects.link(co); S.camera=co; cam.clip_end=9000; cam.clip_start=.1
def b(p): return mathutils.Vector((p[0],-p[2],p[1]))
def at(i,d,h): i=int(i)%n; p=D['P'][i]+D['Rt'][i]*d; return np.array([p[0],D['y'][i]+h,p[1]])
made=[]
for a in sys.argv[2:]:
    f=a.split(':'); nm=f[0]
    if '>' in f[1]: A,B=[np.array([float(v) for v in q.split(',')]) for q in f[1].split('>')]; cam.lens=float(f[2]) if len(f)>2 else 32
    else:
        i=float(f[1])/D['ds']; mode=f[2] if len(f)>2 else 'chase'; d=float(f[3]) if len(f)>3 else 0; h=float(f[4]) if len(f)>4 else (2.1 if mode=='chase' else 38); la=float(f[5]) if len(f)>5 else (32 if mode=='chase' else 150); A,B=at(i,d,h),at(i+la/D['ds'],d*.4,1.0 if mode=='chase' else 0); cam.lens=26 if mode=='chase' else 28
    for o in made: bpy.data.objects.remove(o)
    made=[]
    if night:
        for l in sorted(LT,key=lambda q:(q[0]-A[0])**2+(q[1]-A[2]*-1*-1)**2 if 0 else (q[0]-A[0])**2+(-q[1]-A[2])**2)[:26]: q=bpy.data.objects.new('fl',ld); q.location=(l[0],l[1],l[2]-.6); S.collection.objects.link(q); made.append(q)
    co.location=b(A); co.rotation_euler=(b(B)-b(A)).to_track_quat('-Z','Y').to_euler(); S.render.filepath=f'/home/claude/gz/out/r_{key}_{nm}.jpg'; bpy.ops.render.render(write_still=True); print('done',nm,flush=True)
