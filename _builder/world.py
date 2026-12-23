from circuit import *
from shapely.prepared import prep as shp_prep
def polys(e):
    out=[r for a,r in e['r'] if a=='o']; inn=[r for a,r in e['r'] if a=='i']; res=[]
    for r in out:
        if len(r)<3: continue
        try: p=Polygon(r,[h for h in inn if len(h)>=3 and Polygon(r).buffer(0).contains(Point(h[0]))]).buffer(0)
        except Exception: p=Polygon(r).buffer(0)
        res+= [q for q in (p.geoms if hasattr(p,'geoms') else [p]) if q.area>2]
    return res
def ring(r): r=np.array(r.coords)[:-1]; return r
def macro(o,path):
    """ground albedo map from OSM land use (0.6 m/px), so everything beyond the verge reads as the real place"""
    g=o['g']; c=o['c']; S=4096; w=(g.nx-1)*g.step; h=(g.nz-1)*g.step; k=S/max(w,h); im=np.zeros((int(h*k),int(w*k),3),np.uint8); im[:]=[int(c['base'][i:i+2],16) for i in(1,3,5)]
    T=lambda r:((np.asarray(r)-[g.x0,g.z0])*k*8).round().astype(np.int32)
    col={'grass':(98,118,62),'wood':(62,80,42),'scrub':(108,108,66),'parking':(98,98,100),'pave':(150,146,138),'water':(58,96,112),'river':(58,96,112),'sand':(205,184,140),'constr':(150,128,98),'comm':(132,126,116),'indus':(128,126,122),'resid':(128,128,104),'golf':(90,126,60),'pitch:acrylic':(52,96,140),'pitch:':(92,120,66),'pitch:grass':(92,126,62),'wet':(80,100,70),'rock':(140,126,108),'runoffA':(92,92,96),'gravel':(196,176,136)}
    if c['kind']=='street' and o['key']=='lasvegas': col.update({'comm':(112,108,102),'grass':(92,104,58)})
    if o['key']=='madrid': col.update({'comm':(158,144,112),'resid':(134,132,108)})
    if o['key']=='jeddah': col.update({'comm':(168,150,122),'resid':(160,144,118),'scrub':(150,136,100)})
    order=['resid','comm','indus','constr','wood','scrub','sand','golf','grass','pitch:','pitch:grass','pitch:acrylic','pave','parking','water','runoffA']
    for q in order:
        for e in o['osm']:
            if e['c']==q and 'r' in e:
                for p in polys(e):
                    cv2.fillPoly(im,[T(p.exterior.coords)],col[q],cv2.LINE_AA,3)
                    if q=='parking' and p.area>600:   # real bays, painted
                        c4=np.array(p.minimum_rotated_rectangle.exterior.coords)[:4]; a,b=c4[1]-c4[0],c4[3]-c4[0]; 
                        if np.hypot(*a)<np.hypot(*b): a,b=b,a
                        la,lb=np.hypot(*a),np.hypot(*b); u,v=a/la,b/lb; m=np.zeros(im.shape[:2],np.uint8)
                        for r0 in np.arange(3,lb-5,16.5):
                            for off in(0,5.2):
                                for t in np.arange(0,la,2.7): A=c4[0]+u*t+v*(r0+off); cv2.line(m,*[tuple(int(z) for z in T(z)) for z in(A,A+v*4.8)],255,1,cv2.LINE_AA,3)
                        mm=np.zeros_like(m); cv2.fillPoly(mm,[T(p.exterior.coords)],255,cv2.LINE_AA,3); al=(np.minimum(m,mm)/255*.55)[...,None]; im[:]=(im*(1-al)+205*al).astype(np.uint8)
    for e in o['osm']:
        q=e['c']
        if q.startswith('hw:') and 'r' in e:
            t=q[3:].split(':')[0]; w_=HW.get(t,2.2 if t in('footway','path','cycleway','pedestrian','steps') else 0)
            if t=='raceway': w_=9 if c['kind']!='street' else 0
            if w_:
                cc=(74,75,79) if w_>3 else (168,162,150)
                for a,r in e['r']:
                    if a=='l': cv2.polylines(im,[T(r)],False,cc,max(1,int(w_*k)),cv2.LINE_AA,3)
        if q=='river': 
            for a,r in e['r']:
                if a=='l': cv2.polylines(im,[T(r)],False,col['river'],max(1,int(3*k)),cv2.LINE_AA,3)
    r=np.random.default_rng(3); f=im.shape[:2]; n1=cv2.resize(r.standard_normal((f[0]//40,f[1]//40)).astype(np.float32),f[::-1],interpolation=cv2.INTER_CUBIC); n2=cv2.resize(r.standard_normal((f[0]//4,f[1]//4)).astype(np.float32),f[::-1],interpolation=cv2.INTER_CUBIC); n3=r.standard_normal(f).astype(np.float32)
    im=(im*(1+.055*n1+.05*n2+.035*n3)[...,None]).clip(0,255).astype(np.uint8); 
    import aerial
    if o['key'] in aerial.ID:   # real public-domain aerial photo (USGS National Map)
        ph,x0,z0,r=aerial.load(o['key']); xs=(np.arange(im.shape[1])+.5)/k+g.x0; zs=(np.arange(im.shape[0])+.5)/k+g.z0; mx,my=np.meshgrid(((xs-x0)/r-.5).astype(np.float32),((zs-z0)/r-.5).astype(np.float32)); q=cv2.remap(ph,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT).astype(np.float32)[...,::-1]; q=q+(q-cv2.GaussianBlur(q,(0,0),1.6))*.7; g_=q.mean(2,keepdims=True); q=((g_+(q-g_)*(1.7 if o['key']!='miami' else .75))-128)*(1.18 if o['key']!='miami' else .8)+88; im=q.clip(0,255).astype(np.uint8); o['photo']=im; o['photok']=k
    cv2.imwrite(path,im[...,::-1],[1,92]); return im
def terrain(o,sc):
    g=o['g']; tr=o['tr']; V=np.stack([g.X,g.low,g.Z],-1).reshape(-1,3); w=(g.nx-1)*g.step; h=(g.nz-1)*g.step; M=max(w,h); U=np.stack([(g.X-g.x0)/w,1-(g.Z-g.z0)/h],-1).reshape(-1,2); F=grid_faces(g.nz,g.nx)
    # split in tiles for culling
    ci=(F[:,0]//g.nx)//48; cj=(F[:,0]%g.nx)//48
    for a in np.unique(ci):
        for b in np.unique(cj):
            m=(ci==a)&(cj==b); 
            if m.any(): f=F[m]; u,inv=np.unique(f,return_inverse=True); sc.add(f'Terrain_{a}{b}','TerrainMacro',V[u],inv.reshape(-1,3),U[u],up=True)
    # distant skirt with real far relief
    q=5200; st=130 if o['key']!='monaco' else 65; ax=np.arange(-q,q+1,st)+g.x0+w/2; az=np.arange(-q,q+1,st)+g.z0+h/2; X,Z=np.meshgrid(ax,az)
    if o['dem']: a,x0,z0,s=dgrid(o['dem']['far']); a=gaussian_filter(a,1.5); Y=map_coordinates(a,[(Z-z0)/s,(X-x0)/s],order=1,mode='nearest')+g.far
    else: Y=g.base(X,Z)+g.far
    dx=np.maximum(np.maximum(g.x0-X,X-g.x0-w),0); dz=np.maximum(np.maximum(g.z0-Z,Z-g.z0-h),0); d=np.hypot(dx,dz); e=map_coordinates(g.low,[np.clip((Z-g.z0)/g.step,0,g.nz-1),np.clip((X-g.x0)/g.step,0,g.nx-1)],order=1); t=smooth(d/900); Y=(e-6*(d<st*1.0)-1.5)*(1-t)+Y*t
    if o.get('sea') is not None: import shapely; m=shapely.contains_xy(o['sea'].buffer(45),np.c_[X.ravel(),Z.ravel()]).reshape(X.shape); Y=np.where(m,-14.,np.maximum(Y,o.get('seay',-1.7)+.7))
    g.farg=(ax[0],az[0],st,Y)
    Fq=grid_faces(len(az),len(ax)); Fq=Fq[~(d.ravel()[Fq]<=0).all(1)]
    sc.add('TerrainFar','Hillside' if o['key']=='monaco' else o['c']['grass'] if o['key']!='lasvegas' else 'Dirt',np.stack([X,Y,Z],-1),Fq,np.stack([X,Z],-1)/(9. if o['key']!='monaco' else 260.),up=True)
def streets(o,sc):
    tr=o['tr']; g=o['g']; key_mad=o['key']=='madrid'
    if o['key']=='monaco': return   # steep, tightly packed streets stay in the ground texture: no strips to float or clip
    for e in o['osm']:
        t=e['c'][3:].split(':')[0] if e['c'].startswith('hw:') else ''
        if t not in HW or t in('service','living_street'): 
            if t!='service': continue
        if o.get('photo') is not None and not (e.get('br') or (e.get('ly') or 0)>0): continue   # already in the photo
        br=e.get('br') or (e.get('ly') or 0)>0; mj=key_mad and t.startswith(('motorway','trunk')); lf=(lambda s_,r_:np.interp(s_,*o['lift'][id(r_)]) if id(r_) in o['lift'] else s_*0-99.); br=mj or br
        w=HW[t]/2
        for a,r in e['r']:
            if a!='l' or len(r)<2: continue
            L=np.r_[0,np.cumsum(np.hypot(*np.diff(r,axis=0).T))]; 
            if L[-1]<8: continue
            n=max(2,int(L[-1]/6)+1); s=np.linspace(0,L[-1],n); p=np.c_[np.interp(s,L,r[:,0]),np.interp(s,L,r[:,1])]; d,i,off=tr.near(p[:,0],p[:,1])
            if d.min()>(420 if t!='service' else 130): continue
            q=(off>0).astype(int); lim=np.array([o['B'][x][j] for x,j in zip(q,i)]); tn=np.gradient(p,axis=0); tn/=np.linalg.norm(tn,axis=1,keepdims=True)+1e-9; nr=np.c_[-tn[:,1],tn[:,0]]
            y=g.h(p[:,0],p[:,1])+.10
            if (mj and (lf(s,r)>y+.35).any()) or not mj and br and d.min()<lim.max()+12 and o['key']!='lasvegas' and (t in('motorway','motorway_link','primary','secondary','trunk','tertiary') or key_mad and t=='trunk_link'):
                j=np.argmin(d); top=tr.y[i[j]]+7.2-(np.maximum(d-lim-14,0)*.075 if o['key']=='madrid' else 0); y=np.maximum(y,top if not mj else lf(s,r)); ok=np.ones(n,bool)   # flyover above the circuit
                for sg in(-1,1): 
                    E=p+nr*sg*(w+.3); V=np.stack([np.c_[E[:,0],y-1.3,E[:,1]],np.c_[E[:,0],y+.95,E[:,1]]],1); U=np.stack([np.c_[s/3,s*0],np.c_[s/3,s*0+.75]],1); F=grid_faces(n,2); sc.add('Bridges','Concrete',V,F,U); sc.add('Bridges','Concrete',V,F[:,::-1],U)
                Vb=np.stack([np.c_[(p+nr*u*(w+.3))[:,0],y-1.3,(p+nr*u*(w+.3))[:,1]] for u in(-1,1)],1); F=grid_faces(n,2); sc.add('Bridges','Concrete',Vb,F,np.zeros((n,2,2)));sc.add('Bridges','Concrete',Vb,F[:,::-1],np.zeros((n,2,2)))
                for k in range(0,n,5):
                    if d[k]>lim[k]+2: 
                        for u in(-.6,.6): z=p[k]+nr[k]*u*w; sc.tube('Bridges','Concrete',(z[0],y[k]-9,z[1]),(z[0],y[k]-1.2,z[1]),.6,n=10)
            else: ok=d>lim+w+1.2; br=br and not mj
            V=np.stack([np.c_[(p+nr*u*w)[:,0],y,(p+nr*u*w)[:,1]] for u in(-1,0,1)],1); 
            if not (br and (y.max()>g.h(p[:,0],p[:,1]).max()+3 or key_mad and (y-g.h(p[:,0],p[:,1])).max()>.6)): 
                for j in range(3): V[:,j,1]=g.h(V[:,j,0],V[:,j,2])+.10
            if not br: ok=ok&(np.ptp(V[...,1],axis=1)<1.1)&(np.abs(np.gradient(V[:,1,1]))/np.maximum(np.hypot(np.gradient(V[:,1,0]),np.gradient(V[:,1,2])),.1)<.28)
            U=np.zeros((n,3,2)); U[...,0]=[0,.5,1]; U[...,1]=s[:,None]/12; F=grid_faces(n,3).reshape(2,n-1,2,3)[:,ok[:-1]&ok[1:]].reshape(-1,3); sc.add('Streets','Street' if t!='service' else 'Asphalt_Runoff',V,F,U,up=True)
    for e in o['osm']:
        if e['c'] in('water',) and o['key']!='monaco' and 'pond' not in o:
            for p in polys(e):
                d=tr.near(*p.centroid.coords[0])[0][0]
                if p.area<60 or d>900: continue
                bd=tr.near(*np.array(p.exterior.coords).T); 
                if (bd[0]<16).any(): continue
                y=g.h(*ring(p.exterior).T).min()+.12
                pd=p.buffer(0).difference(corrpoly(o)); 
                for p in (list(pd.geoms) if hasattr(pd,'geoms') else [pd]):
                  if p.geom_type!='Polygon' or p.area<40: continue
                  rs=[ring(p.exterior)]+[ring(h) for h in p.interiors]; v,f=poly_tri(rs); sc.add('Water','Water',np.c_[v[:,0],np.full(len(v),y),v[:,1]],f,v/14,up=True)
    if 'pond' in o:
        import five as FV
        for q,y in o['pond']: FV.surface(o,sc,q.buffer(2.5),y,'Water',14.)
def corrpoly(o,pad=2.5):
    if ('corrp',pad) not in o:
        from shapely.ops import unary_union
        tr=o['tr']; n=tr.n; I=np.arange(0,n,3); L=tr.P-tr.Rt*(o['B'][0]+pad)[:,None]; R=tr.P+tr.Rt*(o['B'][1]+pad)[:,None]; o[('corrp',pad)]=unary_union([Polygon([L[i],L[(i+3)%n],R[(i+3)%n],R[i]]).buffer(.05) if Polygon([L[i],L[(i+3)%n],R[(i+3)%n],R[i]]).is_valid else Polygon([L[i],L[(i+3)%n],R[(i+3)%n],R[i]]).convex_hull for i in I])
    return o[('corrp',pad)]
LVH={'The Palazzo':None,'Wynn Las Vegas':187,"Harrah's Las Vegas":None,'The Venetian Las Vegas':None,'Flamingo Las Vegas':None,'Grand Prix Plaza':0,'Sphere':0,'Eiffel Tower':0,'Paris Balloon':0,'Arc de Triomphe':32,'Hard Rock Las Vegas Guitar Tower':60}
def buildings(o,sc):
    tr=o['tr']; g=o['g']; key=o['key']; Bx=o.get('Bx',o['B']); o['bh']={}
    if key=='monaco': import monaco as MC
    cnt=dict(real=0,typ=0,dropped=0); rng=np.random.default_rng(5); o['bpoly']=[]; pb=o.get('used_pit')
    if 'pitbld' in o: b,d,nr,L,_=o['pitbld']; pb=Polygon([b-nr*14,b+d*L-nr*14,b+d*L+nr*20,b+nr*20])
    for e in o['osm']:
        if e['c']!='b' or e.get('k') in('grandstand','stands','carport'): continue
        nm=e.get('n','') or ''; k=str(e.get('k')); part=k.startswith('part:')
        if nm in('Sphere','Grand Prix Plaza','Eiffel Tower','Paris Balloon','Qız Qalası') or (key=='baku' and nm in('Tower 1','Tower 2','Tower 3')) or k=='stadium' and key=='miami': continue
        for p,tk in ([(q,None) for q in polys(e)] if key!='monaco' else [z for q in polys(e) for z in MC.split(o,q)]):
            c=p.centroid.coords[0]
            if key=='monaco' and (nm in o['named'] or MC.is_lm(o,p)): continue
            if key=='cota' and (e.get('h') or 0)>40: o['towerpos']=np.array(c); continue
            if key=='cota' and nm=='Germania Insurance Amphitheater': continue
            d=tr.near(*c)[0][0]; H=e.get('h') or (e['l']*3.6+1 if e.get('l') else None); real=H is not None
            if d>o['c']['tmax'] and (H or 0)<60: continue
            q=np.array(p.exterior.segmentize(2.).coords); dd,i,off=tr.near(q[:,0],q[:,1]); lim=np.array([Bx[int(a>0)][j] for a,j in zip(off,i)]); base0=e.get('mh') or ((e['ml']*3.6) if e.get('ml') else 0)
            # keep real frontages: trim to the corridor instead of deleting the building
            if tk=='up': base0=8.3
            if tk!='up' and (dd<lim+1.4).any():
                if base0>6 or k=='bridge': pass
                else:
                    J=np.unique(np.concatenate([np.arange(j-12,j+13) for j in i[dd<lim+1.4]]))%tr.n; cut=None
                    pr=[Polygon([tr.at(j,-(Bx[0][j]+1.6))[[0,2]],tr.at(j+1,-(Bx[0][(j+1)%tr.n]+1.6))[[0,2]],tr.at(j+1,Bx[1][(j+1)%tr.n]+1.6)[[0,2]],tr.at(j,Bx[1][j]+1.6)[[0,2]]]).buffer(.05) for j in J]
                    from shapely.ops import unary_union
                    p2=p.difference(unary_union(pr)); p2=max(p2.geoms,key=lambda a:a.area) if hasattr(p2,'geoms') and len(p2.geoms) else p2
                    if p2.is_empty or p2.area<.45*p.area or p2.area<20: cnt['dropped']+=1; continue
                    p=p2
            if pb is not None and p.intersects(pb) and p.intersection(pb).area>.2*p.area: cnt['dropped']+=1; continue
            if any(p.intersects(u) for u in o['used']): cnt['dropped']+=1; continue
            if nm=='Biosphère': H=21.   # pavilion inside the dome; the mapped 62 m is the dome itself
            if H is None:
                A=p.area; H=LVH.get(nm) or {'house':4.6,'detached':5,'shed':3,'garage':3,'roof':5,'static_caravan':3.4,'apartments':10,'residential':10,'hotel':16 if A<4000 else 24,'retail':8,'commercial':10,'industrial':9,'parking':16,'office':18,'construction':12}.get(k.replace('part:',''),5 if A<150 else 8 if A<1200 else 13)
            cnt['real' if real else 'typ']+=1; H=max(H,2.4); 
            if key=='monaco':
                if not real: H={'house':8,'yes':13 if p.area>250 else 9,'apartments':22 if p.area>300 else 15,'residential':20}.get(k,H)+rng.uniform(-2.5,2.5)
                if tk and p.centroid.distance(Point(367,-261))<130: H=27.
                H=H+8.3 if tk=='up' and H<20 else H
            if base0>=H: base0=0
            rs=[ring(p.exterior)]+[ring(h) for h in p.interiors]; y0=float(g.h(rs[0][:,0],rs[0][:,1]).min()); y1=float(g.h(rs[0][:,0],rs[0][:,1]).max())
            if d<60: y0=min(y0,tr.y[tr.near(*c)[1][0]]-.5)
            if tk=='up': y0=float(tr.y[tr.near(*c)[1][0]]); y1=y0
            if tk=='side': y0=min(y0,float(tr.y[tr.near(*c)[1][0]])); y1=y0
            kk=k.replace('part:',''); bc=str(e.get('bc') or '').lower(); 
            if key=='monaco': m=('Facade_MonWhite' if (H>34 or tk or rng.random()<.22) else ['Facade_MonCream','Facade_MonOchre','Facade_MonPink','Facade_MonCream','Facade_Belle'][int(rng.integers(5))]) if kk!='parking' else 'Facade_Parking'
            elif 'Parking' in nm or kk=='parking': m='Facade_Parking'
            elif kk in('house','detached','shed','garage','static_caravan','outbuilding') or (p.area<330 and H<7.5): m='Facade_House'
            elif kk in('industrial','warehouse') or 'Pabell' in nm: m='Facade_Industrial'
            elif any(w in nm for w in('Venetian','Venezia','Palazzo','Campanile','Forum')) and H>9: m='Facade_Venetian'
            elif 'Bellagio' in nm and H>9: m='Facade_Bellagio'
            elif any(w in nm for w in('Caesar','Augustus','Julius','Octavius','NOBU')) and H>9: m='Facade_Caesars'
            elif any(w in nm for w in('Paris','Boulevard At','Horseshoe')) and H>9: m='Facade_Paris'
            elif any(w in nm for w in('Flamingo','Harrah','LINQ','Cromwell')) and H>14: m='Facade_Flamingo'
            elif any(w in nm for w in('Wynn','Encore')): m='Facade_Bronze'
            elif key=='baku' and H<=32: m='Facade_Old'
            elif any(w in nm for w in('Cosmopolitan','Elara','Signature','Meridian','Platinum','Wells Fargo','Guitar')) or kk=='office': m='Facade_BlueGlass'
            elif key in('lasvegas','miami','baku') and H<=22 and p.area>1500: m='Facade_Casino'
            elif H>22: m='Facade_HotelWhite' if (bc in('white',) or 'Caesar' in nm or 'Tower' in nm and 'Venet' not in nm and 'Venez' not in nm and 'Palazzo' not in nm or rng.random()<.35) and 'f6' not in bc else 'Facade_Hotel'
            elif H>11: m='Facade_Hotel' if rng.random()<.5 else 'Facade_HotelWhite'
            else: m='Facade_Retail' if key in('lasvegas','baku','miami') else 'Facade_Industrial' if key=='cota' else 'Facade_HotelWhite'
            bw,fh,nb,nf={'Facade_House':(3.5,3,4,2),'Facade_Retail':(4.5,4.2,4,2),'Facade_Parking':(7,3.4,4,4),'Facade_Industrial':(7,4.5,3,2),'Facade_Casino':(6,4.5,4,3)}.get(m,(3.8,3.5,8,8)); yb=y0-1.2+0; yt=y0+H+(y1-y0)*.3; ob='Buildings_c'+cell(*c,q=400); ff=max(1,round((H-base0)/fh))/nf if m!='Facade_Casino' else 1.; low=y0+base0 if base0 else y0
            for r in rs:
                ar=np.sum(r[:,0]*np.roll(r[:,1],-1)-np.roll(r[:,0],-1)*r[:,1]); outer=r is rs[0]; r=r if (ar>0)==outer else r[::-1]; n=len(r); a=r; b=np.roll(r,-1,0); l=np.hypot(*(b-a).T); u=np.maximum(1,np.round(l/bw))/nb; o_=rng.integers(0,nb)/nb if len(rs)==1 else 0; ok=l>.05
                V=np.zeros((n,4,3)); V[:,0]=np.c_[a[:,0],np.full(n,low),a[:,1]]; V[:,1]=np.c_[b[:,0],np.full(n,low),b[:,1]]; V[:,2]=np.c_[b[:,0],np.full(n,yt),b[:,1]]; V[:,3]=np.c_[a[:,0],np.full(n,yt),a[:,1]]; U=np.zeros((n,4,2)); U[:,1,0]=u;U[:,2]=np.c_[u,np.full(n,ff)];U[:,3,1]=ff; U[...,0]+=o_
                I=np.arange(n)[ok][:,None]*4; F=np.vstack([I+[0,2,1],I+[0,3,2]]); sc.add(ob,m,V,F,U)
                if not base0: W=V.copy(); W[:,2:,1]=low; W[:,:2,1]=yb-1.5; sc.add(ob,'Concrete',W,F,U*0+np.array([[0,0],[1,0],[1,1],[0,1]]))
                if d<450 and H>4 and outer:   # parapet
                    P=V.copy(); P[:,:2,1]=yt; P[:,2:,1]=yt+(.9 if key!='monaco' else .55); sc.add(ob,'Roof',P,np.vstack([F,F[:,::-1]]),U)
            if key=='monaco' and len(rs)==1 and not base0:
                r_=MC.simp(p,.3); 
                if d<330: MC.ledge(sc,ob,'PalaceStone',r_,yt-.5,.4,.45)
                if d<75 and H>9: MC.balconies(sc,ob,r_,low+1.0,yt-1.,3.5,1.0,1 if tk!='side' else 3,'BlueGlassRail' if m=='Facade_MonWhite' else 'IronRail')
                if H<30 and MC.gable(sc,ob,'Roof_Terra',p,yt,m): o['bpoly'].append(p); continue
            if key=='monaco' and tk=='up': MC.balconies(sc,ob,MC.simp(p,.5),low,yt-1.,3.5,1.1,1)
            v,f=poly_tri(rs); ph=o.get('photo') is not None and p.area>60
            sc.add(ob,'TerrainMacro' if ph else 'Roof',np.c_[v[:,0],np.full(len(v),yt),v[:,1]],f,np.c_[(v[:,0]-g.x0)/((g.nx-1)*g.step),1-(v[:,1]-g.z0)/((g.nz-1)*g.step)] if ph else v/6,up=True)
            if H>34 and d<900 and not base0:   # crown: cornice ledge, set-back plant floor, lit edge
                q=p.buffer(1.1,join_style=2); q=q if q.geom_type=='Polygon' else p; r=ring(q.exterior); ar=np.sum(r[:,0]*np.roll(r[:,1],-1)-np.roll(r[:,0],-1)*r[:,1]); r=r if ar>0 else r[::-1]; b=np.roll(r,-1,0); n=len(r); vt,ft=poly_tri([r])
                for (ya,yb,mm) in((yt-.2,yt+1.7,'Concrete'),)+(((yt+1.7,yt+2.15,['NeonAmber','NeonCyan','NeonPink','NeonAmber'][int(p.area)%4]),) if o['c']['night'] and d<700 else ()):
                    V=np.zeros((n,4,3)); V[:,0]=np.c_[r[:,0],np.full(n,ya),r[:,1]];V[:,1]=np.c_[b[:,0],np.full(n,ya),b[:,1]];V[:,2]=np.c_[b[:,0],np.full(n,yb),b[:,1]];V[:,3]=np.c_[r[:,0],np.full(n,yb),r[:,1]]; I=np.arange(n)[:,None]*4; sc.add(ob,mm,V,np.vstack([I+[0,2,1],I+[0,3,2]]),np.tile([[0,0],[2,0],[2,.5],[0,.5]],(n,1)))
                sc.add(ob,'Roof',np.c_[vt[:,0],np.full(len(vt),yt+1.7),vt[:,1]],ft,vt/6,up=True); cc=p.representative_point(); sc.box(ob,'Concrete',(cc.x,yt+1.6,cc.y),(min(14,p.area**.5*.4),4.5,min(9,p.area**.5*.25)),0,uvm=3)
            if d<500 and p.area>420 and True:
                for _ in range(min(9,int(p.area/420))):
                    bx=p.bounds; x,z=rng.uniform(bx[0],bx[2]),rng.uniform(bx[1],bx[3]); 
                    if p.buffer(-3.5).contains(Point(x,z)): sc.box(ob,'Metal_Galv',(x,yt,z),(rng.uniform(2.5,5),rng.uniform(1.2,2.4),rng.uniform(2,3)),rng.uniform(0,3))
            if base0<3: o['bpoly'].append(p); o['bh'].setdefault(nm,[]).append((p,low,yt))
            # night signage on Strip-facing blocks
            if o['c']['night'] and d<130 and H>7 and not part:
                r=rs[0]; ar=np.sum(r[:,0]*np.roll(r[:,1],-1)-np.roll(r[:,0],-1)*r[:,1]); r=r if ar>0 else r[::-1]; b=np.roll(r,-1,0); l=np.hypot(*(b-r).T); mid=(r+b)/2; dm=tr.near(mid[:,0],mid[:,1])[0]; j=np.argmin(dm+np.where(l<12,1e3,0))
                if l[j]>=12 and dm[j]<95:
                    t=(b[j]-r[j])/l[j]; nn=np.array([t[1],-t[0]]); w=min(l[j]*.5,16); hh=min(H*.45,w*.62,9); y=low+max(4.2,min(H*.5,16)); A=mid[j]+nn*.35-t*w/2; B=mid[j]+nn*.35+t*w/2; z=int(rng.integers(8)); u0,v0=(z%4)/4,1-(z//4+1)/2; sc.quad(ob+'_Signs','LEDScreens',(B[0],y,B[1]),(A[0],y,A[1]),(A[0],y+hh,A[1]),(B[0],y+hh,B[1]),((u0,v0+.09),(u0+.25,v0+.09),(u0+.25,v0+.41),(u0,v0+.41)))
                    sc.quad(ob+'_Signs',['NeonPink','NeonCyan','NeonAmber'][z%3],(b[j][0]+nn[0]*.2,low+3.6,b[j][1]+nn[1]*.2),(r[j][0]+nn[0]*.2,low+3.6,r[j][1]+nn[1]*.2),(r[j][0]+nn[0]*.2,low+3.95,r[j][1]+nn[1]*.2),(b[j][0]+nn[0]*.2,low+3.95,b[j][1]+nn[1]*.2))
    o['bcount']=cnt
def tree(sc,ob,x,y,z,h,kind,rng,lod,shape=None):
    a=rng.uniform(0,6.28)
    if kind=='Palm':
        lean=rng.uniform(-.05,.05,2)*h; top=np.array([x+lean[0],y+h,z+lean[1]]); m_=np.array([x+lean[0]*.35,y+h*.5,z+lean[1]*.35]); n_=7 if lod==0 else 3
        sc.tube(ob,'Bark',(x,y-1.6,z),m_,.27,.19,n=n_); sc.tube(ob,'Bark',m_,top,.19,.15,n=n_)
        if lod==0: sc.tube(ob,'Bark',top-[0,.7,0],top+[0,.15,0],.30,.17,n=7)
        k=30 if lod==0 else 8
        for i in range(k):   # three rings: young upright, spreading, old hanging fronds; each arches over in three segments
            t=a+i*2.399; e=(i+.5)/k; rise=math.radians(74-112*e+rng.uniform(-7,7)); L=2.9*(h/11)**.35*rng.uniform(.88,1.12); d=np.array([math.cos(t),0,math.sin(t)]); s=np.array([-d[2],0,d[0]]); tw=rng.uniform(-.25,.25); s=s+[0,tw,0]; P=[top]; an=rise
            for q in range(3 if lod==0 else 2): sg=L/(3 if lod==0 else 2); P.append(P[-1]+(d*math.cos(an)+np.array([0,math.sin(an),0]))*sg); an-=math.radians(24 if lod==0 else 36)
            wd=[.30,.62,.56,.10] if lod==0 else [.35,.75,.2]; n=len(P); V=[];U=[]
            for q in range(n): V+=[P[q]-s*wd[q],P[q]+s*wd[q]]; U+=[(q/(n-1),0),(q/(n-1),1)]
            sc.add(ob,'PalmFrond',V,grid_faces(n,2),U)
        return
    mat={'LeavesDry':'LeavesDry','Leaves':'Leaves','Cypress':'Cypress'}[kind]; V=[];F=[];U=[];Nn=[]
    slim=kind=='Cypress'; shape=shape or ('slim' if slim else ['round','round','oval','broad','twin'][int(rng.integers(5))]); 
    rx,b0={'round':(.36,.30),'oval':(.27,.22),'broad':(.47,.34),'twin':(.40,.28),'slim':(.13,.05),'umbrella':(.52,.64)}[shape]; R_=h*rx*rng.uniform(.88,1.14); base=y+h*b0; top=y+h; ry=(top-base)/2; cc=np.array([x+rng.uniform(-.03,.03)*h,(base+top)/2,z+rng.uniform(-.03,.03)*h])
    fork=np.array([x+(cc[0]-x)*.5,y+h*max(b0+.10,.3) if not slim else y+h*.5,z+(cc[2]-z)*.5])
    if not lod or h>8: sc.tube(ob,'Bark',(x,y-1.6,z),fork,.030*h,.019*h,n=7 if lod==0 else 3)
    if not lod and not slim:
        for i in range(4): t=a+i*1.57+rng.uniform(-.4,.4); q=cc+np.array([math.cos(t)*R_*.55,rng.uniform(-.1,.45)*ry,math.sin(t)*R_*.55]); sc.tube(ob,'Bark',fork-[0,.1,0],q,.013*h,.004*h,n=4)
    def card(c,out,w,hh,roll):
        o_=out/(np.linalg.norm(out)+1e-9); u=np.cross([0,1,0],o_); u=u/np.linalg.norm(u) if np.linalg.norm(u)>.05 else np.array([1.,0,0]); v=np.cross(o_,u); cr,sr=math.cos(roll),math.sin(roll); u,v=(u*cr+v*sr)*w,(v*cr-u*sr)*hh; n=len(V); q=[c-u-v,c+u-v,c+u+v,c-u+v]; V.extend(q); F.extend([[n,n+1,n+2],[n,n+2,n+3]]); U.extend([(1,0),(0,0),(0,1),(1,1)] if rng.random()<.5 else [(0,0),(1,0),(1,1),(0,1)])
        for p in q: m=(p-cc)/np.array([R_,ry,R_])+[0,.42,0]; Nn.append(m/(np.linalg.norm(m)+1e-6))
    if lod: [card(cc,np.array([math.cos(a+i*1.57),0,math.sin(a+i*1.57)]),R_*1.08,ry*1.06,0.) for i in range(2)]; card(cc+[0,ry*.25,0],np.array([.1,1,.1]),R_,R_,a) if not slim else None
    elif slim:
        for i in range(7): e=(i+.5)/7; t=a+i*2.4; card(np.array([x,base+(top-base)*e,z]),np.array([math.cos(t),0,math.sin(t)]),R_*(1.45-1.05*e),(top-base)/7*.95,0.); card(np.array([x,base+(top-base)*e,z]),np.array([-math.sin(t),0,math.cos(t)]),R_*(1.45-1.05*e),(top-base)/7*.95,0.)
    else:
        k=17
        for i in range(k):   # leaf clusters over the crown surface, facing outwards, plus a dark core
            e=1-2*(i+.5)/k; e=e*.86+.10; rr=math.sqrt(max(0,1-e*e)); t=a+i*2.39996; o_=np.array([math.cos(t)*rr,e,math.sin(t)*rr]); f=rng.uniform(.50,.78); 
            if shape=='twin': o_[0]*=1.12; f*=1.08 if o_[0]>0 else .84
            p=cc+o_*np.array([R_,ry,R_])*f; w=R_*rng.uniform(.44,.66); card(p,o_*np.array([1,.8,1])+rng.normal(0,.22,3),w,min(w*rng.uniform(.8,1.),ry*.8),rng.uniform(-.8,.8))
        for i in range(3): t=a+i*1.05; card(cc,np.array([math.cos(t),.05,math.sin(t)]),R_*.74,ry*.78,rng.uniform(-.2,.2))
    sc.add(ob,mat,V,F,U); sc.nrm.setdefault((ob,mat),[]).append(np.array(Nn))
def trees(o,sc):
    tr=o['tr']; g=o['g']; rng=np.random.default_rng(11); pts=[]; kd=o['c']['tree']
    for e in o['osm']:
        if e['c']=='tree': pts.append((*e['p'],0))
        elif e['c']=='treerow':
            for a,r in e['r']:
                L=np.r_[0,np.cumsum(np.hypot(*np.diff(r,axis=0).T))]; s=np.arange(0,L[-1],8.); pts+=[(x,z,0) for x,z in zip(np.interp(s,L,r[:,0]),np.interp(s,L,r[:,1]))]
        elif e['c'] in('wood','scrub','grass','resid','golf'):
            den={'wood':1/75,'scrub':1/420,'grass':1/1500,'resid':1/900,'golf':1/900}[e['c']]
            for p in polys(e):
                b=p.bounds; k=min(4000,int((b[2]-b[0])*(b[3]-b[1])*den)); q=np.c_[rng.uniform(b[0],b[2],k),rng.uniform(b[1],b[3],k)]; pp=shp_prep(p); pts+=[(x,z,1) for x,z in q if pp.contains(Point(x,z))]
    if o['key']=='lasvegas':   # planted palms along the Strip and Harmon (median/kerb planting; positions approximate)
        for a in np.arange(3300,5000,11.): 
            for q,sg in((0,-1),(1,1)): i=tr.idx(a); p=tr.at(i,sg*(o['B'][q][i]+3.2)); pts.append((p[0],p[2],0))
    if o.get('photo') is not None:
        ph=cv2.GaussianBlur(o['photo'],(0,0),2.2).astype(int); kk=o['photok']; m=(ph.sum(2)<285)&(ph[...,1]>=ph[...,2]-2)&(ph[...,1]>=ph[...,0]-10)&(ph[...,1]-ph[...,2]>=9); m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5)))>0; step=5.2; X,Z=np.meshgrid(np.arange(g.x0+4,g.x0+(g.nx-2)*g.step,step),np.arange(g.z0+4,g.z0+(g.nz-2)*g.step,step)); X=(X+rng.uniform(-2.2,2.2,X.shape)).ravel(); Z=(Z+rng.uniform(-2.2,2.2,Z.shape)).ravel(); ii=((Z-g.z0)*kk).astype(int).clip(0,m.shape[0]-1); jj=((X-g.x0)*kk).astype(int).clip(0,m.shape[1]-1); q=m[ii,jj]; pts=[p for p in pts if p[2]==0]+[(x,z,1) for x,z in zip(X[q],Z[q])]
    elif o['key'] in('cota','buddh','miami'):
        k={'cota':5200,'buddh':11000,'miami':1500}[o['key']]; X=rng.uniform(g.x0+10,g.x0+g.nx*g.step-20,k); Z=rng.uniform(g.z0+10,g.z0+g.nz*g.step-20,k); d=tr.near(X,Z)[0]; keep=(d>55)&(np.sin(X/83)+np.cos(Z/97)+rng.uniform(-.8,.8,k)>(.5 if o['key']!='buddh' else .1)); pts+=[(x,z,2) for x,z in zip(X[keep],Z[keep])]
    if not pts: return
    P=np.array(pts); d,i,off=tr.near(P[:,0],P[:,1]); lim=np.array([max(o['lims'][int(a>0)][j]*0+o['B'][int(a>0)][j],0) for a,j in zip(off,i)]); m=(d>lim+{'zandvoort':6.,'hungaroring':9.,'mexico':8.,'madrid':6.,'montreal':9.,'interlagos':8.,'baku':7.,'buddh':8.,'cota':6.5,'miami':4.}.get(o['key'],3.))&(d<900); P=P[m];d=d[m]
    from shapely.strtree import STRtree
    S=STRtree(o['bpoly']+o['used']+([Polygon([o['pitbld'][0]-o['pitbld'][2]*30,o['pitbld'][0]+o['pitbld'][1]*o['pitbld'][3]-o['pitbld'][2]*30,o['pitbld'][0]+o['pitbld'][1]*o['pitbld'][3]+o['pitbld'][2]*24,o['pitbld'][0]+o['pitbld'][2]*24])] if 'pitbld' in o else [])+o.get('lmk',[])+[p for e in o['osm'] if e['c'] in('water','coast') and 'r' in e and o['key']!='monaco' for p in polys(e)]+([o['sea'].buffer(1.5)]+o['pools'] if o.get('sea') is not None else [])); hit=set(S.query([Point(a,b) for a,b in P[:,:2]],predicate='intersects')[0].tolist()); P=np.array([p for j,p in enumerate(P) if j not in hit]); d=tr.near(P[:,0],P[:,1])[0]
    j=np.argsort(d+np.where(P[:,2]==0,-60,0))[:o.get('maxtrees',3200)]; P=P[j]; Y=g.h(P[:,0],P[:,1]); pl=[]
    for (x,z,f),y in zip(P,Y):
        k=kd; h=rng.uniform(5,11) if kd!='Palm' else rng.uniform(8,14)
        if kd=='Palm' and f==1 and rng.random()<.6 : k='Leaves'; h=rng.uniform(5,9)
        if o['key'] in('montreal','hungaroring'): h=rng.uniform(8,16)
        if o['key']=='zandvoort': h=rng.uniform(2.2,4.6)
        if o['key']=='lasvegas' and f==1: k='Cypress' if rng.random()<.4 else 'LeavesDry'; h=rng.uniform(5,9)
        c=cell(x,z,q=260); s=int(rng.integers(1e9)); shp=None
        if o['key'] in('monaco','interlagos') and k=='Leaves' and s%9<2: shp='umbrella'; h*=1.15
        if o['key']=='monaco' and k=='Leaves' and s%9 in(2,3): k,h='Palm',max(6.5,h*.95)
        if o['key']=='monaco' and k=='Leaves' and s%9==4: k='Cypress'
        [tree(sc,f'Trees_c{c}_LOD{l}',x,y,z,h,k,np.random.default_rng(s),l,shp) for l in(0,1)]; pl.append([round(float(v),2) for v in(x,y,z,h)]+[k])
    o['treelist']=pl
def furniture(o,sc):
    tr=o['tr']; n=tr.n; c=o['c']
    ks=maximum_filter1d((np.abs(tr.k)>1/110.).astype(int),7,mode='wrap'); ap=[a for a in range(n) if ks[a] and not ks[a-1]]; last=-1e9
    for a in ap:
        s=a*tr.ds
        if s-last<230: last=s; continue
        last=s; sg=-np.sign(tr.k[(np.arange(a,a+15))%n].mean()) or 1; q=int(sg>0)
        for k,D in enumerate((150,100,50)):
            i=tr.idx(s-D+10); d=o['B'][q][i]-.35; p=tr.at(i,sg*d); T=np.array([tr.T[i][0],0,tr.T[i][1]]); R=np.array([tr.Rt[i][0],0,tr.Rt[i][1]]); w=.42; h0=1.15 if c['kind']!='perm' else .5; b=p+[0,h0,0]-T*.02; sc.quad('Furniture','Signs',b-R*w,b+R*w,b+R*w+[0,1.5,0],b-R*w+[0,1.5,0],((k/4,0),((k+1)/4,0),((k+1)/4,1),(k/4,1))); sc.quad('Furniture','Metal_Dark',b+R*w+T*.04,b-R*w+T*.04,b-R*w+T*.04+[0,1.5,0],b+R*w+T*.04+[0,1.5,0]); sc.tube('Furniture','Metal_Dark',p-[0,.2,0]+T*.05,b+T*.05,.05,n=5)
    for i in range(0,n,int(170/tr.ds)):  # marshal posts with light panels
        q=(i//85)%2; sg=1 if q else -1
        if o['deep'][i] and o['pitside']==sg: continue
        T=np.array([tr.T[i][0],0,tr.T[i][1]]); R=np.array([tr.Rt[i][0],0,tr.Rt[i][1]])*sg; b=tr.at(i,sg*(o['B'][q][i]+1.35)); yaw=math.atan2(T[2],T[0]); sc.tube('Furniture','Metal_Dark',b,b+[0,3.9,0],.07,n=6); sc.box('Furniture','Metal_Dark',b+[0,3.7,0]-R*.4,(.14,.9,1.3),yaw,bottom=True); f=b+[0,3.78,0]-R*.4-T*.09; sc.quad('Furniture','LightGreen',f-np.array([tr.Rt[i][0],0,tr.Rt[i][1]])*.55,f+np.array([tr.Rt[i][0],0,tr.Rt[i][1]])*.55,f+np.array([tr.Rt[i][0],0,tr.Rt[i][1]])*.55+[0,.74,0],f-np.array([tr.Rt[i][0],0,tr.Rt[i][1]])*.55+[0,.74,0])
        if o['lims'][q][i]>o['B'][q][i]+5.5: sc.box('Furniture','Orange',b+R*1.6+[0,-.3,0],(2.4,2.5,2.),yaw); sc.box('Furniture','Metal_White',b+R*1.6+[0,2.2,0],(2.9,.12,2.6),yaw,bottom=True)
    o.setdefault('lights',[])
    if c['night']:
        for i in range(0,n,int(42/tr.ds)):
            q=0 if (i//21)%2 else 1; sg=1 if q else -1
            if o['deep'][i] and o['pitside']==sg: sg,q=-sg,1-q
            b=tr.at(i,sg*(o['B'][q][i]+1.5)); R=-np.array([tr.Rt[i][0],0,tr.Rt[i][1]])*sg; T=np.array([tr.T[i][0],0,tr.T[i][1]]); t=b+[0,13,0]; sc.tube('Floodlights','Metal_Galv',b-[0,.5,0],t,.16,.10,n=8); e=t+R*2.6+[0,.5,0]; sc.tube('Floodlights','Metal_Galv',t,e,.07,n=6); yaw=math.atan2(T[2],T[0]); sc.box('Floodlights','Metal_Dark',e,(2.6,.28,.6),yaw); sc.quad('Floodlights','LightPanel',*[e+T*a*1.2+R*b_*.25-[0,.01,0] for a,b_ in((-1,-1),(-1,1),(1,1),(1,-1))]); sc.quad('Floodlights','LightPanel',*[e+T*a*1.2+R*b_*.25-[0,.01,0] for a,b_ in((1,-1),(1,1),(-1,1),(-1,-1))]); o['lights'].append([round(float(v),2) for v in e])

def parked(o,sc,maxn=900):
    """simple parked cars in real mapped car parks close enough to be seen from the lap"""
    tr=o['tr']; g=o['g']; rng=np.random.default_rng(21); n=0; MT=['CarWhite','CarSilver','CarBlack','CarRed','CarBlue']; from shapely.strtree import STRtree; S=STRtree(o['bpoly']+o['used']+o['lmk'])
    prof=np.array([[-2.2,.35],[-2.25,.85],[-1.75,.98],[-1.1,1.42],[.45,1.44],[1.15,1.0],[2.15,.86],[2.25,.4]]); cells=[]
    for e in o['osm']:
        if e['c']!='parking' or 'r' not in e: continue
        for p in polys(e):
            if p.area<350: continue
            c4=np.array(p.minimum_rotated_rectangle.exterior.coords)[:4]; a,b=c4[1]-c4[0],c4[3]-c4[0]
            if np.hypot(*a)<np.hypot(*b): a,b=b,a
            la,lb=np.hypot(*a),np.hypot(*b); u,v=a/la,b/lb
            for r0 in np.arange(4,lb-4,16.5):
                for off in(0,5.3):
                    for t in np.arange(2,la-2,2.75): cells.append((*(c4[0]+u*t+v*(r0+off+1.2)),math.atan2(v[1],v[0]),p))
    if not cells: return
    X=np.array([c[:2] for c in cells]); d,i,off=tr.near(X[:,0],X[:,1]); lim=np.array([o['B'][int(a>0)][j] for a,j in zip(off,i)]); ok=np.where((d>lim+17)&(d<260)&(rng.random(len(d))<.62))[0]; ok=ok[np.argsort(d[ok])]
    for j in ok:
        x,z,yaw,p=cells[j]; q=Point(x,z)
        if not p.contains(q) or len(S.query(q.buffer(2.4),predicate='intersects')): continue
        yaw+=math.pi*(rng.random()<.5)+rng.normal(0,.03); ca,sa=math.cos(yaw),math.sin(yaw); hh=(g.ht if 'pond' in o else g.hl)([x+1.4*ca,x-1.4*ca,x-.8*sa,x+.8*sa],[z+1.4*sa,z-1.4*sa,z+.8*ca,z-.8*ca]); y=float(hh.mean())+.01; gx,gz=float(hh[0]-hh[1])/2.8,float(hh[2]-hh[3])/1.6; ob=f'Cars_c{cell(x,z)}'; m=MT[int(rng.choice(5,p=[.34,.27,.22,.09,.08]))]; W=.9
        def Q(lx,ly,lz): return (x+lx*ca-lz*sa,y+ly+lx*gx+lz*gz,z+lx*sa+lz*ca)
        k=len(prof); w=np.where(prof[:,1]>1.2,W*.78,W); V=[Q(a,b,s*ww) for (a,b),ww in zip(prof,w) for s in(-1,1)]; F=[]; G=[]
        for f in range(k-1): (G if f in(2,4) else F).extend([[2*f,2*f+1,2*f+3],[2*f,2*f+3,2*f+2]])
        L=[2*f for f in range(k)]; Rr=[2*f+1 for f in range(k)]; F+= [[L[0],L[f+1],L[f]] for f in range(1,k-1)]+[[Rr[0],Rr[f],Rr[f+1]] for f in range(1,k-1)]
        sc.add(ob,m,V,F,np.zeros((len(V),2))); sc.add(ob,'CarGlass',V,G,np.zeros((len(V),2)))
        for s in(-1,1): sc.quad(ob,'CarGlass',*([Q(-1.45,.98,s*(W*.93)),Q(.95,.98,s*(W*.93)),Q(.42,1.38,s*(W*.80)),Q(-1.05,1.38,s*(W*.80))][::1 if s>0 else -1]))
        for lx in(-1.4,1.4):
            for s in(-1,1): sc.tube(ob,'Tyre',Q(lx,.33,s*.72),Q(lx,.33,s*.93),.33,n=8); 
        n+=1
        if n>=maxn: break
    o['ncars']=n

def racing_line(tr,margin=1.45,step=3):
    """minimum-curvature line inside the white lines (offset per lap sample, right +)"""
    J=np.arange(0,tr.n,step); m=len(J); P,R=tr.P[J],tr.Rt[J]; lim=tr.W[J]-margin; o=np.zeros(m)
    for k,it in((24,250),(12,500),(6,900),(3,1400),(1,1200)):
        for _ in range(it):
            Q=P+R*o[:,None]; t=(4*(np.roll(Q,k,0)+np.roll(Q,-k,0))-(np.roll(Q,2*k,0)+np.roll(Q,-2*k,0)))/6; o=np.clip(o+((t-Q)*R).sum(1)*.55,-lim,lim)
    o=gaussian_filter1d(o,2,mode='wrap'); return np.interp(np.arange(tr.n),np.r_[J,tr.n],np.r_[o,o[:1]])
def wear(o,sc):
    """thin transparent skin over the road: rubbered racing line, resurfaced patches, sealed cracks. Separate object, so skid marks and the clean road stay untouched."""
    tr=o['tr']; n=tr.n; rng=np.random.default_rng(31); L=o['line']=racing_line(tr); I=np.arange(n+1); W=tr.W[I%n]; w=2.9; ks=np.abs(gaussian_filter1d(tr.k,6,mode='wrap')); rep=max(1,round(tr.L/60))
    cols=np.linspace(-1,1,5); V=np.stack([tr.at(I,np.clip(L[I%n]+u*w,-W+.35,W-.35),.0045) for u in cols],1); U=np.stack([np.broadcast_to((cols+1)/2,(n+1,5)),np.broadcast_to((I/n*rep)[:,None],(n+1,5))],-1); sc.add('RoadWear','WearLine',V,grid_faces(n+1,5),U,up=True)
    s=rng.uniform(20,90)
    while s<tr.L-60:   # patches: utility cuts on streets, longer relaid lanes elsewhere
        street=o['c']['kind']=='street'; ln=rng.uniform(4,16) if street else rng.uniform(10,46); wd=rng.uniform(1.2,3.2) if street else rng.uniform(2.6,4.6); lim=tr.W[0]-.5-wd/2; d=rng.uniform(-lim,lim); a,b=tr.idx(s),tr.idx(s)+max(2,int(ln/tr.ds)); J=np.arange(a,min(b,n-1)+1)
        if len(J)>1: z=int(rng.integers(4)); u0=z/4+.004; V=np.stack([tr.at(J,d-wd/2,.0035),tr.at(J,d+wd/2,.0035)],1); U=np.zeros((len(J),2,2)); U[:,0,0]=u0; U[:,1,0]=u0+.242; U[...,1]=np.linspace(.004,.996,len(J))[:,None]; sc.add('RoadWear','WearPatch',V,grid_faces(len(J),2),U,up=True)
        s+=rng.uniform(45,170) if street else rng.uniform(120,420)
    s=rng.uniform(10,40)
    while s<tr.L-30:   # sealed cracks
        i=tr.idx(s); ln=rng.uniform(3,9); J=np.arange(i,min(i+max(2,int(ln/tr.ds)),n-1)+1); d=rng.uniform(-tr.W[0]+1.6,tr.W[0]-1.6); V=np.stack([tr.at(J,d-.8,.0055),tr.at(J,d+.8,.0055)],1); U=np.zeros((len(J),2,2)); z=int(rng.integers(4)); U[:,0,0]=z/4; U[:,1,0]=z/4+.25; U[...,1]=np.linspace(0,1,len(J))[:,None]; sc.add('RoadWear','WearCrack',V,grid_faces(len(J),2),U,up=True); s+=rng.uniform(45,190)
