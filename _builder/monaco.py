"""Circuit de Monaco: sea, quays, piers, yachts, tunnel, Belle Epoque landmarks. Footprints, coastline and piers are mapped (OSM); ornament is modelled by eye."""
from geo import *
from shapely.ops import unary_union,polygonize,linemerge
from shapely.prepared import prep as shp_prep
from shapely.strtree import STRtree
def ring(r): r=np.asarray(r.coords if hasattr(r,"coords") else r,float); return r[:-1] if np.allclose(r[0],r[-1]) else r
SEA=-1.7
LMK={'casino':(261,-234),'paris':(159,-197),'cafe':(218,-310),'fairmont':(367,-261)}
def pol(g): return [p for p in (g.geoms if hasattr(g,'geoms') else [g]) if p.geom_type=='Polygon' and p.area>.5]
def ringof(e): return [Polygon(r).buffer(0) for a,r in e['r'] if a=='o' and len(r)>3]
def ccw(r): r=np.asarray(r,float); r=r[:-1] if np.allclose(r[0],r[-1]) else r; a=np.sum(r[:,0]*np.roll(r[:,1],-1)-np.roll(r[:,0],-1)*r[:,1]); return r if a>0 else r[::-1]
def pre(o):
    """sea polygon and terrain cut, right after the ground is made"""
    g=o['g']; L=[r for e in o['osm'] if e['c']=='coast' for a,r in e['r'] if a=='l' and np.hypot(*(r[0]-r[-1]))>1]
    ch=[np.asarray(r) for r in L]; cur=ch.pop(next(i for i,r in enumerate(ch) if np.hypot(*(r[0]-ch[0][0]))<1e9 and r[0][1]>1300 and r[0][0]>-500 and r[0][0]<-450) if any(r[0][1]>1300 and -500<r[0][0]<-450 for r in ch) else 0); go=True
    while go:
        go=False
        for i,r in enumerate(ch):
            if np.hypot(*(r[0]-cur[-1]))<3: cur=np.vstack([cur,r[1:]]); ch.pop(i); go=True; break
    far=9000; sea=Polygon(np.vstack([cur,[[far,cur[-1][1]-3000],[far,far],[cur[0][0]-4500,far],[cur[0][0]-4500,cur[0][1]+350]]])).buffer(0); o['coast']=cur
    piers=[p for e in o['osm'] if e['c']=='pier' for p in ringof(e)]; 
    wat=[p for e in o['osm'] if e['c']=='water' for p in ringof(e) if p.area>3000 and p.centroid.distance(sea)<60]
    sea=unary_union([sea]+wat).buffer(0); sea=max(pol(sea),key=lambda p:p.area)
    cp=corr(o,2.2); sea=sea.difference(cp.buffer(1.0)); sea=max(pol(sea),key=lambda p:p.area); o['sea']=sea; o['piers']=[p for p in piers if p.intersection(sea).area>.3*p.area]
    import shapely
    xy=np.c_[g.X.ravel(),g.Z.ravel()]; ins=shapely.contains_xy(sea.buffer(2.0),xy).reshape(g.X.shape); near=shapely.contains_xy(sea.buffer(14),xy).reshape(g.X.shape)
    lo=np.maximum(g.H,SEA+1.3); g.H=np.where(near&(g.d>g.lim+2),np.clip(g.H,SEA+1.3,None),np.maximum(g.H,np.where(g.d>g.lim+2,SEA+.9,-9))); g.low=np.where(ins,-9.,np.where(near,g.low-.5,np.maximum(g.low,np.where(g.d>g.lim+10,SEA+.4,-9))))
    pool=[p for e in o['osm'] if e['c']=='water' for p in ringof(e) if 300<p.area<3000 and p.distance(Point(-263,284))<12]; o['pools']=pool
    for p in pool: m=shapely.contains_xy(p.buffer(3.5),xy).reshape(g.X.shape); g.low=np.where(m,np.minimum(g.low,-3.),g.low)
def corr(o,pad): 
    from world import corrpoly; return corrpoly(o,pad)
def strip(sc,ob,mat,r,ya,yb,uv=3.,close=True,flip=False,out=0.):
    """vertical band along ring r (ccw = outside facing)"""
    r=np.asarray(r); b=np.roll(r,-1,0) if close else r[1:]; a=r if close else r[:-1]; ya=np.broadcast_to(ya,(len(r),)); yb=np.broadcast_to(yb,(len(r),)); n=len(a); j=np.arange(n); k=(j+1)%len(r); l=np.hypot(*(b-a).T); s=np.r_[0,np.cumsum(l)]
    V=np.zeros((n,4,3)); V[:,0]=np.c_[a[:,0],ya[j],a[:,1]];V[:,1]=np.c_[b[:,0],ya[k],b[:,1]];V[:,2]=np.c_[b[:,0],yb[k],b[:,1]];V[:,3]=np.c_[a[:,0],yb[j],a[:,1]]; U=np.zeros((n,4,2)); U[:,0]=np.c_[s[:-1],ya[j]];U[:,1]=np.c_[s[1:],ya[k]];U[:,2]=np.c_[s[1:],yb[k]];U[:,3]=np.c_[s[:-1],yb[j]]
    I=np.arange(n)[:,None]*4; F=np.vstack([I+[0,2,1],I+[0,3,2]]); sc.add(ob,mat,V,F[:,::-1] if flip else F,U/uv)
def ledge(sc,ob,mat,r,y,h,d):
    """projecting cornice / slab around ring r"""
    q=offs(r,d); strip(sc,ob,mat,q,y,y+h); a,b=np.asarray(r),q; n=len(a); k=(np.arange(n)+1)%n
    for yy in(y+h,y): V=np.zeros((n,4,3)); V[:,0]=np.c_[a[:,0],np.full(n,yy),a[:,1]];V[:,1]=np.c_[b[:,0],np.full(n,yy),b[:,1]];V[:,2]=np.c_[b[k,0],np.full(n,yy),b[k,1]];V[:,3]=np.c_[a[k,0],np.full(n,yy),a[k,1]]; I=np.arange(n)[:,None]*4; F=np.vstack([I+[0,1,2],I+[0,2,3]]); up=np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0])[:,1]; f=np.tile((up<0)==(yy>y),2); F[f]=F[f][:,::-1]; sc.add(ob,mat,V,F,V[...,[0,2]]/3.)
def offs(r,d):
    """mitred offset of a ccw ring (d>0 outwards), same vertex count"""
    r=np.asarray(r,float); e=np.roll(r,-1,0)-r; e/=np.linalg.norm(e,axis=1,keepdims=True)+1e-9; n=np.c_[e[:,1],-e[:,0]]; m=np.roll(n,1,0); b=m+n; k=2/np.maximum((b*b).sum(1),.8); return r+b*k[:,None]*d*1.0
def simp(p,t=.8):
    q=p.simplify(t); q=q if q.geom_type=='Polygon' and q.area>10 else p; r=ccw(q.exterior.coords); l=np.hypot(*(np.roll(r,-1,0)-r).T); r=r[l>.6]; return r
def facade(sc,ob,mat,r,ya,yb,bw,fh,nb=8,nf=8,o_=0.):
    r=np.asarray(r); b=np.roll(r,-1,0); l=np.hypot(*(b-r).T); n=len(r); u=np.maximum(1,np.round(l/bw))/nb; ff=max(1,round((yb-ya)/fh))/nf; V=np.zeros((n,4,3)); V[:,0]=np.c_[r[:,0],np.full(n,ya),r[:,1]];V[:,1]=np.c_[b[:,0],np.full(n,ya),b[:,1]];V[:,2]=np.c_[b[:,0],np.full(n,yb),b[:,1]];V[:,3]=np.c_[r[:,0],np.full(n,yb),r[:,1]]
    U=np.zeros((n,4,2)); U[:,1,0]=u;U[:,2]=np.c_[u,np.full(n,ff)];U[:,3,1]=ff; U[...,0]+=o_; I=np.arange(n)[:,None]*4; sc.add(ob,mat,V,np.vstack([I+[0,2,1],I+[0,3,2]]),U)
def cap(sc,ob,mat,r,y,t=5.):
    v,f=poly_tri([np.asarray(r)]); sc.add(ob,mat,np.c_[v[:,0],np.full(len(v),y),v[:,1]],f,v/t,up=True)
def edges(r): 
    r=np.asarray(r); b=np.roll(r,-1,0); l=np.hypot(*(b-r).T)
    for i in range(len(r)):
        if l[i]>.8: t=(b[i]-r[i])/l[i]; yield r[i],t,np.array([t[1],-t[0]]),l[i]
def B3(p,y): return (p[0],y,p[1])
def balustrade(sc,ob,mat,r,y,h=.95,step=.55):
    ledge(sc,ob,mat,r,y+h-.14,.14,.12); ledge(sc,ob,mat,r,y,.12,.12)
    for a,t,n,l in edges(r):
        k=int(l/step); 
        for i in range(k): p=a+t*(i+.5)*l/k; sc.tube(ob,mat,B3(p,y+.1),B3(p,y+h-.12),.075,.055,n=4)
        sc.box(ob,mat,B3(a,y),(.42,h+.15,.42),math.atan2(t[1],t[0]))
def mansard(sc,ob,mat,r,y,h,ins,dorm=4.2,wall='PalaceStone'):
    q=offs(r,-ins); a=np.asarray(r); n=len(a); k=(np.arange(n)+1)%n; l=np.hypot(*(a[k]-a).T); s=np.r_[0,np.cumsum(l)]; sl=math.hypot(h,ins)
    V=np.zeros((n,4,3)); V[:,0]=np.c_[a[:,0],np.full(n,y),a[:,1]];V[:,1]=np.c_[a[k,0],np.full(n,y),a[k,1]];V[:,2]=np.c_[q[k,0],np.full(n,y+h),q[k,1]];V[:,3]=np.c_[q[:,0],np.full(n,y+h),q[:,1]]; U=np.zeros((n,4,2)); U[:,0,0]=s[:-1];U[:,1,0]=s[1:];U[:,2]=np.c_[s[1:]-ins,np.full(n,sl)];U[:,3]=np.c_[s[:-1]+ins,np.full(n,sl)]; I=np.arange(n)[:,None]*4; sc.add(ob,mat,V,np.vstack([I+[0,2,1],I+[0,3,2]]),U/3.)
    cap(sc,ob,mat,q,y+h,3.); ledge(sc,ob,wall,q,y+h,.35,.18)
    for a_,t,nn,L in edges(r):
        m=int((L-2.5)/dorm); yaw=math.atan2(t[1],t[0])
        for i in range(m):
            p=a_+t*(L/2+(i-(m-1)/2)*dorm)-nn*(ins*.42+.35); sc.box(ob,wall,B3(p,y+.35),(1.55,min(2.2,h*.6),ins*.8),yaw,uvm=3); f=p+nn*(ins*.4+.02); w=t*.5; hh=min(1.7,h*.45); sc.quad(ob,'WindowDark',B3(f-w,y+.6),B3(f-w,y+.6+hh),B3(f+w,y+.6+hh),B3(f+w,y+.6)); sc.box(ob,wall,B3(p+nn*.12,y+.35+min(2.2,h*.6)),(1.85,.22,ins*.8+.3),yaw,bottom=True)
def dome(sc,ob,mat,c,y,R,h,n=20,fin=3.):
    a=np.linspace(0,math.pi/2,9); prof=[(R*math.cos(t)**.85,y+h*math.sin(t)) for t in a]; th=np.linspace(0,2*np.pi,n+1); V=np.zeros((n+1,9,3)); U=np.zeros((n+1,9,2))
    for j,(r,yy) in enumerate(prof): V[:,j]=np.c_[c[0]+np.cos(th)*r,np.full(n+1,yy),c[1]+np.sin(th)*r]; U[:,j]=np.c_[th*R/3,np.full(n+1,j*h/24)]
    sc.add(ob,mat,V,grid_faces(n+1,9),U,up=True); sc.tube(ob,'GoldLeaf',(c[0],y+h-.1,c[1]),(c[0],y+h+fin,c[1]),.16,.03,n=6); sc.tube(ob,mat,(c[0],y-.35,c[1]),(c[0],y,c[1]),R+.3,n=n)
def tower(sc,ob,c,y,w,h,wall,roofm,yaw,rh=6.):
    ca,sa=math.cos(yaw),math.sin(yaw); r=np.array([[c[0]+(x*ca-z*sa)*w/2,c[1]+(x*sa+z*ca)*w/2] for x,z in((-1,-1),(1,-1),(1,1),(-1,1))]); r=ccw(r); facade(sc,ob,wall,r,y,y+h,w/2,4.6,8,8); sc.box(ob,'PalaceStone',(c[0],y-16,c[1]),(w+.3,16.1,w+.3),yaw,uvm=3); ledge(sc,ob,'PalaceStone',r,y+h-.5,.55,.6); ledge(sc,ob,'PalaceStone',r,y+h*.45,.3,.3)
    for p in r: sc.box(ob,'PalaceStone',B3(p,y),(.7,h,.7),yaw)
    # open belfry then a steep pavilion roof
    y2=y+h; ri=offs(r,-.35); 
    for p in ri: sc.box(ob,'PalaceStone',B3(p,y2),(.75,3.,.75),yaw)
    for a,t,n,l in edges(ri):
        for f in(.33,.67): sc.tube(ob,'PalaceStone',B3(a+t*l*f,y2),B3(a+t*l*f,y2+3),.2,.17,n=8)
    balustrade(sc,ob,'PalaceStone',ri,y2,.8,.6); cap(sc,ob,'PalaceStone',ri,y2+3.0); ledge(sc,ob,'PalaceStone',ri,y2+3.,.5,.55); q0=offs(ri,.25); y3=y2+3.5; k=[(0,q0),(.45,offs(q0,-w*.16)),(.8,offs(q0,-w*.29)),(1.,offs(q0,-w*.40))]
    for (u0,a),(u1,b) in zip(k[:-1],k[1:]):
        for i in range(4): j=(i+1)%4; sc.quad(ob,roofm,B3(a[i],y3+u0*rh),B3(b[i],y3+u1*rh),B3(b[j],y3+u1*rh),B3(a[j],y3+u0*rh),((0,0),(0,1),(1.3,1),(1.3,0)))
    cap(sc,ob,roofm,k[-1][1],y3+rh); sc.tube(ob,'GoldLeaf',(c[0],y3+rh,c[1]),(c[0],y3+rh+2.6,c[1]),.14,.02,n=6)
def palace(o,sc,ob,p,y,H,wall,roofm,mh=4.2,ins=2.6,pil=True,bw=3.8,fh=4.6):
    r=simp(p); yb=min(y-3.,float(o['g'].hl(r[:,0],r[:,1]).min())-1.5); strip(sc,ob,'PalaceStone',r,yb,y+1.1); ledge(sc,ob,'PalaceStone',r,y+.95,.22,.18); facade(sc,ob,wall,r,y+1.1,y+H,bw,fh); ledge(sc,ob,'PalaceStone',r,y+H-.75,.35,.35); ledge(sc,ob,'PalaceStone',r,y+H-.4,.42,.85); ledge(sc,ob,'PalaceStone',r,y+1.1+fh-.2,.3,.32)
    cap(sc,ob,'Roof',r,y+H+.02); balustrade(sc,ob,'PalaceStone',offs(r,.45),y+H+.02,.95,.7); mansard(sc,ob,roofm,offs(r,-1.2),y+H+.02,mh,ins)
    if pil:
        for a,t,n,l in edges(r):
            k=max(1,round(l/bw)); yaw=math.atan2(t[1],t[0])
            for i in range(0,k+1): q=a+t*(i*l/k)+n*.12; sc.box(ob,'PalaceStone',B3(q,y+1.1),(.5,H-1.6,.34),yaw); sc.box(ob,'PalaceStone',B3(q,y+H-1.35),(.72,.6,.5),yaw)
    return r
def balconies(sc,ob,r,y0,yt,fh,d=1.25,skip=1,rail='BlueGlassRail',slab='BalconySlab'):
    n=int((yt-y0)/fh); q=offs(r,d-.05)
    for i in range(skip,n):
        y=y0+i*fh; ledge(sc,ob,slab,r,y-.12,.2,d)
        if rail=='IronRail': ledge(sc,ob,'Metal_Dark',offs(r,d-.1),y+1.02,.05,.07)
        strip(sc,ob,rail,q,y+.08,y+1.05); strip(sc,ob,rail,q,y+.08,y+1.05,flip=True); 
def gable(sc,ob,mat,p,yt,wall):
    """hipped terracotta roof on near-rectangular footprints"""
    m=p.minimum_rotated_rectangle
    if m.geom_type!='Polygon' or p.area/m.area<.86: return False
    c=ccw(m.buffer(.55,join_style=2).exterior.coords)[:4]; l0,l1=np.hypot(*(c[1]-c[0])),np.hypot(*(c[2]-c[1])); 
    if l0<l1: c=np.roll(c,-1,0); l0,l1=l1,l0
    if l1>19: return False
    h=l1*.26; u=(c[1]-c[0])/l0; A=(c[0]+c[3])/2+u*l1*.45; Bq=(c[1]+c[2])/2-u*l1*.45; a,b=B3(A,yt+h),B3(Bq,yt+h); P=[B3(x,yt+.02) for x in c]; s=math.hypot(h,l1/2)/3
    sc.add(ob,mat,[P[0],P[1],b,a],[[0,1,2],[0,2,3]],[(0,0),(l0/3,0),((l0-l1*.45)/3,s),(l1*.15,s)],up=True); sc.add(ob,mat,[P[2],P[3],a,b],[[0,1,2],[0,2,3]],[(0,0),(l0/3,0),((l0-l1*.45)/3,s),(l1*.15,s)],up=True)
    sc.add(ob,mat,[P[3],P[0],a],[[0,1,2]],[(0,0),(l1/3,0),(l1/6,s)],up=True); sc.add(ob,mat,[P[1],P[2],b],[[0,1,2]],[(0,0),(l1/3,0),(l1/6,s)],up=True); 
    for i in range(4): j=(i+1)%4; sc.quad(ob,'PalaceStone',B3(c[i],yt-.22),B3(c[i],yt+.04),B3(c[j],yt+.04),B3(c[j],yt-.22))
    sc.add(ob,'PalaceStone',[(x[0],yt-.2,x[1]) for x in c],[[0,1,2],[0,2,3]],[(0,0),(1,0),(1,1),(0,1)]); sc.add(ob,'PalaceStone',[(x[0],yt-.2,x[1]) for x in c],[[2,1,0],[3,2,0]],[(0,0),(1,0),(1,1),(0,1)]); return True
# ------------------------------------------------------------------ tunnel
def tunnel(o,sc):
    tr=o['tr']; a,b=o['tun']; I=np.arange(tr.idx(a),tr.idx(b)+1); n=tr.n; wl,wr=[np.maximum(o['B'][q][I%n]+1.05,tr.W[0]+1.2) for q in(0,1)]; ch=5.7; T=8.4; ob='Tunnel'; K=len(I)
    for sg,w in((-1,wl),(1,wr)):
        sweep(sc,tr,ob,'TunnelTile',I,[(sg*w,-.3),(sg*w,3.0)],3.,vs=3.,flip=sg<0); sweep(sc,tr,ob,'TunnelWall',I,[(sg*w,3.0),(sg*w,ch-.5),(sg*(w-.55),ch)],3.,vs=3.,flip=sg<0)
        sweep(sc,tr,ob,'TunnelStripe',I,[(sg*(w-.02),1.55),(sg*(w-.02),1.95)],1.,vs=6.,flip=sg<0); sweep(sc,tr,ob,'Metal_Galv',I,[(sg*(w-1.1),ch-.45),(sg*(w-1.1),ch-.62),(sg*(w-1.45),ch-.62),(sg*(w-1.45),ch-.45)],1.,vs=2.,flip=sg<0)
        q=np.maximum(w+8.,w+1); lm=o['lims'][int(sg>0)][I%n]; q=np.minimum(q,np.maximum(lm+3,w+1.2)); sweep(sc,tr,ob,'Concrete',I,[(sg*w,T),(sg*q,T)],3.,up=True); sweep(sc,tr,ob,'Concrete',I,[(sg*q,T),(sg*q,-3.5)],3.,vs=3.,flip=sg>0)
        # emergency niches, signs, extractor fans
        for j in range(6,K-4,18):
            i=I[j]; t=tr.T[i%n]; yaw=math.atan2(t[1],t[0]); p=tr.at(i,sg*(w[j]-.06),1.98); sc.box(ob,'LightGreen',p,(.9,.34,.08),yaw,bottom=True)
        # LED line either side of the crown
        sweep(sc,tr,ob,'LightPanel',I,[(sg*2.7,ch-.05),(sg*2.25,ch-.05)],1.,flip=sg<0); sweep(sc,tr,ob,'Metal_Dark',I,[(sg*2.85,ch-.01),(sg*2.85,ch-.09),(sg*2.7,ch-.09),(sg*2.7,ch-.05)],1.,flip=sg<0)
        for j in range(3,K-2,6): i=I[j]; t=tr.T[i%n]; sc.box(ob,'LightPanel',tr.at(i,sg*(w[j]-.75),ch-.62),(1.5,.1,.3),math.atan2(t[1],t[0]),bottom=True)
    cols=np.linspace(0,1,7); V=np.stack([tr.at(I,-(wl-.55)+(wl+wr-1.1)*f,ch) for f in cols],1); F=grid_faces(K,7); U=np.stack([np.broadcast_to(cols*4,(K,7)),np.broadcast_to((I*tr.ds/3)[:,None],(K,7))],-1); a_=V.reshape(-1,3)[F]; ny=np.cross(a_[:,1]-a_[:,0],a_[:,2]-a_[:,0])[:,1]; F=F[:,::-1] if np.median(ny)>0 else F; sc.add(ob,'TunnelWall',V,F,U); V2=V.copy(); V2[...,1]=tr.y[I%n][:,None]+T; V2[:,0]=tr.at(I,-wl,T); V2[:,-1]=tr.at(I,wr,T); sc.add(ob,'Concrete',V2,grid_faces(K,7),U,up=True)
    for j in range(8,K-8,14):   # ceiling fans
        i=I[j]; t3=np.array([tr.T[i%n][0],0,tr.T[i%n][1]]); p=tr.at(i,0,ch-.62); sc.tube(ob,'Metal_Galv',p-t3*1.7,p+t3*1.7,.42,n=12); sc.tube(ob,'Metal_Dark',p-t3*1.72,p-t3*1.71,.05,.36,n=12)
    for j,sd in((0,-1),(K-1,1)):   # portals
        i=I[j]; Lq=min(wl[j]+8,max(o['lims'][0][i%n]+3,wl[j]+1.2)); Rq=min(wr[j]+8,max(o['lims'][1][i%n]+3,wr[j]+1.2)); P=lambda d,h:tuple(tr.at(i,d,h))
        for q in(((-Lq,-3.5),(-wl[j],-3.5),(-wl[j],T),(-Lq,T)),((wr[j],-3.5),(Rq,-3.5),(Rq,T),(wr[j],T)),((-wl[j],ch-.02),(wr[j],ch-.02),(wr[j],T),(-wl[j],T))):
            v=[P(*x) for x in q]; uv=[(x[0]/3,x[1]/3) for x in q]; sc.quad(ob,'PalaceStone',*v,uv=uv); sc.quad(ob,'PalaceStone',*v[::-1],uv=uv[::-1])
        t=tr.T[i%n]; yaw=math.atan2(tr.Rt[i%n][1],tr.Rt[i%n][0]); c=tr.at(i,(wr[j]-wl[j])/2,T-.02)+np.array([t[0],0,t[1]])*sd*.25; sc.box(ob,'PalaceStone',c,(wl[j]+wr[j]+2,1.1,.9),yaw,bottom=True); c=tr.at(i,(wr[j]-wl[j])/2,ch+.35)+np.array([t[0],0,t[1]])*sd*.12; sc.box(ob,'Metal_Dark',c,(9.,1.5,.25),yaw,bottom=True); sc.box(ob,'LightRed',c+np.array([t[0],0,t[1]])*sd*.13+[0,.2,0],(.3,.3,.05),yaw,bottom=True)
    o['lights']+= [[round(float(v),2) for v in tr.at(i,0,ch-.9)] for i in I[4::12]]
def tunbox(o,pad=1.6):
    tr=o['tr']; a,b=o['tun']; I=np.arange(tr.idx(a),tr.idx(b)+1,2); L=[tr.at(i,-(o['B'][0][i%tr.n]+pad))[[0,2]] for i in I]; R=[tr.at(i,o['B'][1][i%tr.n]+pad)[[0,2]] for i in I]; return Polygon(np.vstack([L,R[::-1]])).buffer(0)
def split(o,p):
    """building pieces: (polygon, base offset kind). Parts above the tunnel start on its roof."""
    if 'tbx' not in o: o['tbx']=tunbox(o)
    t=o['tbx']
    if not p.intersects(t) or p.intersection(t).area<4: return [(p,None)]
    up=[(q,'up') for q in pol(p.intersection(t.buffer(.4)))]; return up+[(q,'side') for q in pol(p.difference(t.buffer(.4))) if q.area>18]
def garages(o,sc,col,p,y,t,r,w,ad,W):
    """curved row of temporary pit garages between the start straight and the lane, open towards the harbour"""
    tr=o['tr']; osg=-o['pitside']*np.sign(np.median((r*tr.Rt[o['pi']]).sum(1))); J=np.where(ad-w-W>13.5)[0]; J=J[(J>=J.min()+3)&(J<=J.max()-3)]; ob='PitBuilding'; team=['Metal_Red','Teal','Orange','Metal_White','Metal_Dark','YachtNavy']; st=3; D=7.2; av=3.0; n=0; PL=[]
    for a in range(J[0],J[-1]-st,st):
        P=lambda k,v,h:(p[k,0]+r[k,0]*osg*(w+av+v),y[k]+h,p[k,1]+r[k,1]*osg*(w+av+v)); b=a+st; m=team[(n//4)%6]; n+=1
        def q(mt,A,uv=((0,0),(1,0),(1,1),(0,1))): sc.quad(ob,mt,*A,uv=uv); sc.quad(ob,mt,*A[::-1],uv=uv[::-1])
        q('ConcreteFloor',[P(a,-av,.02),P(b,-av,.02),P(b,D,.02),P(a,D,.02)],((0,0),(2,0),(2,3),(0,3)))
        q('PaintWhite',[P(a,D-.2,0),P(b,D-.2,0),P(b,D-.2,3.5),P(a,D-.2,3.5)]); q(m,[P(a,D-.25,.9),P(b,D-.25,.9),P(b,D-.25,2.4),P(a,D-.25,2.4)]); q('Metal_White',[P(a,0,-.4),P(a,D,-.4),P(a,D,3.6),P(a,0,3.6)]); q('PaintWhite',[P(a,0,3.5),P(b,0,3.5),P(b,D,3.5),P(a,D,3.5)]); q('LightPanel',[P(a,1.6,3.45),P(b,1.6,3.45),P(b,2.0,3.45),P(a,2.0,3.45)])
        z=(n//4)%8; f=(n%4)/4; uv=((f/3,1-(z+1)/8),((f+.25)/3,1-(z+1)/8),((f+.25)/3,1-z/8),(f/3,1-z/8)); q('AdBoards',[P(a,-.05,3.5),P(b,-.05,3.5),P(b,-.05,4.3),P(a,-.05,4.3)],uv)
        for v,o_ in((0.,1),(D,1)): 
            for h0 in(4.3,7.3): q('Facade_Pit',[P(a,v,h0),P(b,v,h0),P(b,v,h0+3),P(a,v,h0+3)],((n%2*.25,0),(n%2*.25+.25,0),(n%2*.25+.25,.5),(n%2*.25,.5)))
        q('Concrete',[P(a,D,-3),P(b,D,-3),P(b,D,4.3),P(a,D,4.3)],((0,0),(2,0),(2,2),(0,2))); q('ConcreteFloor',[P(a,-1.6,4.3),P(b,-1.6,4.3),P(b,0,4.3),P(a,0,4.3)]); q('BlueGlassRail',[P(a,-1.6,4.3),P(b,-1.6,4.3),P(b,-1.6,5.35),P(a,-1.6,5.35)])
        q('Metal_White',[P(a,-2.2,10.3),P(b,-2.2,10.3),P(b,D+.8,10.3),P(a,D+.8,10.3)]); q('Metal_White',[P(a,-2.2,10.3),P(b,-2.2,10.3),P(b,-2.2,10.75),P(a,-2.2,10.75)]); q('Metal_White',[P(a,D+.8,10.3),P(b,D+.8,10.3),P(b,D+.8,10.75),P(a,D+.8,10.75)]); q('Roof',[P(a,-2.2,10.75),P(b,-2.2,10.75),P(b,D+.8,10.75),P(a,D+.8,10.75)])
        sc.add('Markings','PaintWhite',[P(a,-av-3.3,.022),P(a,-.8,.022),tuple(np.array(P(a,-.8,.022))+[t[a,0]*.12,0,t[a,1]*.12]),tuple(np.array(P(a,-av-3.3,.022))+[t[a,0]*.12,0,t[a,1]*.12])],[[0,1,2],[0,2,3]],((0,0),(1,0),(1,1),(0,1)),up=True); PL.append((P(a,0,0),P(a,D,0)))
    a_=np.where(ad+w>W+1.2)[0]; a_=np.arange(a_.min(),a_.max()+1)   # kerb and skirt along both lane edges so it never overhangs the ground
    for sg in(-1,1):
        E0=p[a_]+r[a_]*(sg*w); E1=p[a_]+r[a_]*(sg*(w+.5)); dd=tr.near(E1[:,0],E1[:,1])[0]>W[a_]+.6; V=np.stack([np.c_[E0[:,0],y[a_]+.004,E0[:,1]],np.c_[E1[:,0],y[a_]+.004,E1[:,1]],np.c_[E1[:,0],y[a_]-3.5,E1[:,1]]],1); F=grid_faces(len(a_),3).reshape(2,len(a_)-1,2,3)[:,dd[:-1]&dd[1:]].reshape(-1,3); U=V.reshape(-1,3)[:,[0,2]]/3; sc.add('PitKerbs','ConcreteFloor',V,F,U); sc.add('PitKerbs','ConcreteFloor',V,F[:,::-1],U)
    for k in(J[0],J[0]+((J[-1]-st-J[0]-1)//st+1)*st):   # end walls
        P=lambda v,h:(p[k,0]+r[k,0]*osg*(w+av+v),y[k]+h,p[k,1]+r[k,1]*osg*(w+av+v)); A=[P(0,-1),P(D,-1),P(D,10.4),P(0,10.4)]; sc.quad(ob,'Metal_White',*A); sc.quad(ob,'Metal_White',*A[::-1])
    A=np.array([[a[0],b[0]] for a,b in PL]); F=np.array([a for a,b in PL]); V=np.stack([F-[0,.5,0],F+[0,4,0]],1); col.append((V.reshape(-1,3),grid_faces(len(V),2)))
    o['used_pit']=Polygon(np.vstack([[(a[0],a[2]) for a,b in PL],[(b[0],b[2]) for a,b in PL][::-1]])).buffer(1.)
# ------------------------------------------------------------------ harbour
def yacht(sc,ob0,ob1,c,d,L,rng,y=SEA):
    """c stern centre, d bow direction (unit)"""
    B=L*rng.uniform(.19,.225) if L>18 else L*.27; fb=max(.9,L*.062); s=np.array([-d[1],d[0]]); hull=['YachtWhite','YachtWhite','YachtWhite','YachtNavy','YachtGrey'][int(rng.integers(5))] if L>15 else 'YachtWhite'
    P=lambda t,b,h:(c[0]+d[0]*L*t+s[0]*b,y+h,c[1]+d[1]*L*t+s[1]*b)
    hb=lambda t:B/2*(1-max(0,(t-.5)/.5)**2.3)*(1 if t>.08 else .94); sh=lambda t:fb*(1+.55*max(0,t-.3)**1.6)
    for ob,ts in((ob0,np.linspace(0,1,13)),(ob1,np.linspace(0,1,5))):
        V=[];n=len(ts)
        for t in ts: b=max(hb(t),.02); V+= [P(t,-b,sh(t)),P(t,-b*.97,sh(t)*.55),P(t-.02*(t>.6),-b*.80,-.3),P(t,0,-1.2),P(t-.02*(t>.6),b*.80,-.3),P(t,b*.97,sh(t)*.55),P(t,b,sh(t))]
        V=np.array(V); F=grid_faces(n,7); m=V[F].mean(1); nn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); ctr=np.c_[c[0]+d[0]*((m[:,[0,2]]-c)@d),c[1]+d[1]*((m[:,[0,2]]-c)@d)]; ot=np.c_[m[:,0]-ctr[:,0],np.where(m[:,1]<y,-.5,0),m[:,2]-ctr[:,1]]; f=(nn*ot).sum(1)<0; F[f]=F[f][:,::-1]; sc.add(ob,hull,V,F,V[:,[0,1]]/3)
        D=[];
        for t in ts: b=max(hb(t),.02); D+=[P(t,-b,sh(t)-.03),P(t,b,sh(t)-.03)]
        sc.add(ob,'TeakDeck',D,grid_faces(n,2),[(k%2,(k//2)*.8) for k in range(2*n)],up=True); q=[P(0,-hb(0),sh(0)),P(0,hb(0),sh(0)),P(0,hb(0)*.8,-.3),P(0,-hb(0)*.8,-.3)]; sc.quad(ob,hull,*q); sc.quad(ob,hull,*q[::-1])
    nt=1 if L<14 else 2 if L<26 else 3 if L<45 else 4; h0=sh(.3)-.05; th=2.35 if L>18 else 1.35; a,b_=(.16,.74) if L>18 else (.3,.72); w=B*.80
    if L>18:   # stern platform and boarding passerelle
        sc.quad(ob0,'TeakDeck',P(-.035,-B*.42,.5),P(0,-B*.42,.5),P(0,B*.42,.5),P(-.035,B*.42,.5)); sc.quad(ob0,'TeakDeck',P(-.035,B*.42,.5),P(0,B*.42,.5),P(0,-B*.42,.5),P(-.035,-B*.42,.5)); sc.tube(ob0,'Metal_Galv',P(0,B*.2,sh(0)),P(-.075,B*.2,1.7),.12,n=4)
    for k in range(nt):
        y0=h0+k*th; f0,f1=a+k*.035,b_-k*.105; ww=w*(1-.10*k); 
        prof=[(f0,-ww/2),(f0,ww/2),(f1-.07,ww/2),(f1-.02,ww*.36),(f1,0),(f1-.02,-ww*.36),(f1-.07,-ww/2)]; R=[np.array(P(t,b,0))[[0,2]] for t,b in prof]; r=ccw(np.array(R)); yy=y+y0
        for ob in(ob0,ob1):
            if ob==ob1 and k>=2 and L<30: continue
            strip(sc,ob,'YachtWhite',r,yy-.1,yy+th*.30); strip(sc,ob,'YachtGlass',offs(r,-.06),yy+th*.30,yy+th*.80); strip(sc,ob,'YachtWhite',offs(r,.05),yy+th*.80,yy+th); q=offs(r,.35 if L>18 else .12); cap(sc,ob,'YachtWhite',q,yy+th); strip(sc,ob,'YachtWhite',q,yy+th-.16,yy+th)
        if k<nt-1 and L>18:
            for sg in(-1,1): sc.tube(ob0,'Metal_Galv',P(f0-.02,sg*ww*.46,y0+th+.95),P(f1-.12,sg*ww*.46,y0+th+.95),.03,n=4)
    yt=h0+nt*th; m=(a+b_)/2-.03
    if L>18:
        for sg in(-1,1): sc.tube(ob0,'YachtWhite',P(m-.03,sg*w*.3,yt),P(m-.05,sg*w*.12,yt+L*.045),.16,.12,n=5)
        sc.quad(ob0,'YachtWhite',P(m-.08,-w*.16,yt+L*.045),P(m-.02,-w*.16,yt+L*.045),P(m-.02,w*.16,yt+L*.045),P(m-.08,w*.16,yt+L*.045)); sc.tube(ob0,'Metal_Galv',P(m-.05,0,yt+L*.045),P(m-.05,0,yt+L*.10),.06,.02,n=4)
        for sg in(-1,1): dome(sc,ob0,'YachtWhite',np.array(P(m-.05,sg*w*.24,0))[[0,2]],y+yt+.25,.55,.95,n=8,fin=.01)
        if L>28:   # tender and sun loungers
            q=P(b_+.05,0,sh(.8)); yaw=math.atan2(d[1],d[0]); sc.box(ob0,'YachtGrey',q,(L*.11,.7,1.8),yaw)
            for j in range(4): sc.box(ob0,'SunPad',P(.06+.03*(j%2),(-.25+.5*(j//2))*B*.8,sh(.05)+.02),(L*.022+.4,.35,1.1),yaw)
    elif rng.random()<.45: sc.tube(ob0,'Metal_Galv',P(.5,0,h0),P(.5,0,h0+L*1.15),.07,.04,n=5); sc.tube(ob0,'YachtNavy',P(.48,0,h0+1.7),P(.1,0,h0+1.6),.14,n=5)
def harbour(o,sc):
    g=o['g']; sea=o['sea']; tr=o['tr']; piers=o['piers']; rng=np.random.default_rng(8)
    X=np.linspace(-1100,1500,14); Z=np.linspace(-1400,1700,16)   # water sheet, finer near the port, then the horizon
    gx,gz=np.meshgrid(X,Z); sc.add('Water','SeaWater',np.stack([gx,np.full(gx.shape,SEA),gz],-1),grid_faces(16,14),np.stack([gx,gz],-1)/18.,up=True); R=9000
    for x0,x1,z0,z1 in((-1100-2500,-1100,-200,R),(-1100,1500,1700,R),(1500,R,-3200,R)): sc.quad('Water','SeaWater',(x0,SEA-.02,z1),(x1,SEA-.02,z1),(x1,SEA-.02,z0),(x0,SEA-.02,z0),((x0/18,z1/18),(x1/18,z1/18),(x1/18,z0/18),(x0/18,z0/18)))
    box=Polygon([(-1000,-1300),(1300,-1300),(1300,1600),(-1000,1600)]); land=box.difference(sea); band=land.intersection(sea.buffer(8.5)).difference(corr(o,1.1)); bd=shp_prep(sea.boundary.buffer(.25)); hh=lambda q:np.clip(g.h(q[:,0],q[:,1]),SEA+1.3,None)
    for p in pol(band):
        if p.area<6: continue
        p=p.simplify(.25).segmentize(7.); 
        if p.geom_type!='Polygon': continue
        rs=[ring(p.exterior)]+[ring(h) for h in p.interiors if Polygon(h).area>2]; v,f=poly_tri(rs); y=hh(v); rock=y.max()>5.5
        tri=y[f]; k=(tri.max(1)<9.)&(np.ptp(tri,axis=1)<2.5); sc.add('Quay','ConcreteFloor',np.c_[v[:,0],y+.06,v[:,1]],f[k],v/3.5,up=True)
        for r in rs:
            r=np.vstack([r,r[:1]]); m=(r[1:]+r[:-1])/2; s=np.array([bd.contains(Point(q)) for q in m]); ya=hh(r)+.06
            for a in np.where(s)[0]:
                A,Bb=r[a],r[a+1]; l=np.hypot(*(Bb-A)); 
                if l<.05: continue
                q=[(A[0],SEA-4,A[1]),(Bb[0],SEA-4,Bb[1]),(Bb[0],ya[a+1],Bb[1]),(A[0],ya[a],A[1])]; uv=[(0,0),(l/3,0),(l/3,2),(0,2)]; sc.quad('Quay','QuayStone',*q,uv=uv); sc.quad('Quay','QuayStone',*q[::-1],uv=uv[::-1])
                t=(Bb-A)/l; yaw=math.atan2(t[1],t[0]); 
                if abs(ya[a]-ya[a+1])<.3 and ya[a]<4: sc.box('Quay','PalaceStone',((A[0]+Bb[0])/2,min(ya[a],ya[a+1])-.05,(A[1]+Bb[1])/2),(l,.27,.55),yaw)
    pu=unary_union(piers) if piers else Polygon(); 
    for p in pol(pu):
        r=ccw(p.simplify(.3).exterior.coords); y=SEA+1.25; cap(sc,'Quay','ConcreteFloor',r,y,3.5); strip(sc,'Quay','QuayStone',r,SEA-3,y)
        for a,t,n,l in edges(r):
            for i in range(int(l/9)): q=a+t*(4.5+i*9)-n*.6; sc.tube('Quay','Metal_Dark',B3(q,y),B3(q,y+.42),.16,.2,n=8)
            for i in range(int(l/22)): q=a+t*(11+i*22)-n*1.0; sc.tube('Quay','Metal_Dark',B3(q,y),B3(q,y+3.4),.06,n=5); sc.box('Quay','LightPanel',B3(q,y+3.4),(.35,.25,.35),0)
    for p in o['pools']:
        r=ccw(p.simplify(.2).exterior.coords); y=float(np.median(g.h(r[:,0],r[:,1])))+.12; o['pooly']=y; cap(sc,'Pool','PoolWater',r,y-.18,4.); strip(sc,'Pool','PoolTile',r,y-2.,y+.12,1.,flip=True); ledge(sc,'Pool','PalaceStone',r,y-.05,.17,.9); q=offs(r,3.2); 
        for poly in pol(Polygon(q).buffer(0).difference(Polygon(r)).difference(corr(o,1.1))): v,f=poly_tri([ring(poly.exterior)]+[ring(h) for h in poly.interiors]); sc.add('Pool','ConcreteFloor',np.c_[v[:,0],np.full(len(v),y-.02),v[:,1]],f,v/3.,up=True)
        for poly in [Polygon(q).buffer(0)]: strip(sc,'Pool','ConcreteFloor',ccw(poly.exterior.coords),y-2.5,y-.02)
    # yachts, stern to the quay
    port=Polygon([(-300,30),(250,30),(330,120),(260,520),(-60,560),(-250,520)]); water=sea.difference(pu.buffer(.4)); wp=shp_prep(water); taken=[]; cnt=0; cand=[]
    def line(r,kind):
        r=np.asarray(r)
        for A,Bb in zip(r[:-1],r[1:]):
            l=np.hypot(*(Bb-A)); 
            if l<2: continue
            t=(Bb-A)/l
            for u in np.arange(1.5,l-1,3.): 
                q=A+t*u
                for n in(np.array([t[1],-t[0]]),np.array([-t[1],t[0]])):
                    if port.contains(Point(q)) and water.contains(Point(q+n*4)) and not water.contains(Point(q-n*1.5)): cand.append((q,n,kind))
    for p in pol(water.intersection(port.buffer(60))):
        for rr in [p.exterior]+list(p.interiors): line(rr.coords,0)
    rng.shuffle(cand); T_=[]
    from shapely.geometry import box as _b
    for sizes,cap_ in(((62,48,40),26),((34,28,24),60),((17,13,10,8),190)):
        k=0
        for q,n,_ in cand:
            if k>=cap_: break
            L=float(sizes[int(rng.integers(len(sizes)))])*rng.uniform(.92,1.08); w=L*(.24 if L>18 else .31)/2+.6; s=np.array([-n[1],n[0]]); c=q+n*(2.2+L*.03); poly=Polygon([c-s*w,c+s*w,c+n*(L+1.)+s*w,c+n*(L+1.)-s*w])
            if not wp.contains(poly) or any(poly.intersects(x) for x in T_): continue
            T_.append(poly.buffer(.3)); cc=cell(*c,q=260); yacht(sc,f'Yachts_c{cc}_LOD0',f'Yachts_c{cc}_LOD1',c,n,L,rng); k+=1; cnt+=1
    for x,z,L,a in((330,330,92,2.4),(520,560,110,2.7),(700,250,74,2.2),(880,760,130,2.9)):   # at anchor in the bay
        d=np.array([math.cos(a),math.sin(a)]); yacht(sc,'Yachts_bay_LOD0','Yachts_bay_LOD1',np.array([x,z],float),d,L,rng); cnt+=1
    o['nyachts']=cnt
# ------------------------------------------------------------------ landmarks
def find(o,k):
    x=Point(LMK[k]); L=[p for e in o['osm'] if e['c']=='b' for p in ringof(e) if p.area>1000 and np.hypot(p.exterior.coords.xy[0].tolist()[0]-x.x,0)<400]; return min(L,key=lambda p:p.distance(x)*50+p.centroid.distance(x))
def is_lm(o,p):
    if 'lmp' not in o: o['lmp']={k:find(o,k) for k in('casino','paris','cafe')}
    return any(p.centroid.distance(q.centroid)<3 for q in o['lmp'].values())
def landmarks(o,sc):
    g=o['g']; tr=o['tr']; L=o['lmp']; sq=np.array([203.,-262.])
    cp=corr(o,1.4)
    lv=lambda r:(lambda q:max(float(np.percentile(g.h(r[:,0],r[:,1]),60)),float(np.median(g.h(q[:,0],q[:,1])))+.15))(r[np.argsort(np.hypot(*(r-sq).T))[:5]])   # ground floor at the level of the square
    def clip(p): q=p.difference(cp); return max(pol(q),key=lambda a:a.area)
    # Casino de Monte-Carlo
    p=clip(L['casino']); r=simp(p); y=lv(r); ob='CasinoMonteCarlo'; o['lmk'].append(p); H=15.5; r=palace(o,sc,ob,p,y,H,'Facade_Belle','Roof_Copper',5.2,3.2)
    E=[(a,t,n,l) for a,t,n,l in edges(r)]; mid=lambda e:e[0]+e[1]*e[3]/2; cf=L['cafe'].union(L['paris']); fr=max((e for e in E if e[3]>9 and not LineString([mid(e)+e[2],sq]).intersects(cf)),key=lambda e:min(e[3],34)*max(0,e[2]@((sq-mid(e))/np.hypot(*(sq-mid(e)))))/(12+np.hypot(*(sq-mid(e))))); a,t,n,l=fr; yaw=math.atan2(t[1],t[0]); m=mid(fr); o.setdefault('extra_l',{})['casino_front']=[m.round(1).tolist(),n.round(2).tolist(),round(l,1)]; w=max(min(l/2-3.5,13.),7.); print('CASINO',m.tolist(),n.tolist(),l,y)
    for s in(-1,1): tower(sc,ob,m+t*s*w-n*2.2,y+1,6.4,H+5.5,'Facade_Belle','Roof_Copper',yaw,7.)
    c=m-n*1.2; sc.box(ob,'PalaceStone',B3(c,y+H-.5),(w*1.25,5.6,2.6),yaw); cl=c+n*1.36; q=[cl-t*1.5,cl+t*1.5]; 
    th=np.linspace(0,2*np.pi,25)[:-1]; ctr=np.array(B3(cl,y+H+2.4)); T3=np.array([t[0],0,t[1]]); U3=np.array([0,1,0]); 
    for rad,mt,dz in((1.75,'GoldLeaf',.02),(1.5,'YachtWhite',.05)): V=[ctr+np.array([n[0],0,n[1]])*dz]+[ctr+np.array([n[0],0,n[1]])*dz+T3*math.cos(x)*rad+U3*math.sin(x)*rad for x in th]; F=[[0,1+(i+1)%24,1+i] for i in range(24)]; nn=np.cross(V[2]-V[0],V[1]-V[0]); F=F if nn@np.array([n[0],0,n[1]])>0 else [f[::-1] for f in F]; sc.add(ob,mt,V,F,[(0,0)]*25)
    for ang,le in((2.2,1.),(.6,1.3)): p0=ctr+np.array([n[0],0,n[1]])*.09; sc.tube(ob,'Metal_Dark',p0,p0+T3*math.cos(ang)*le+U3*math.sin(ang)*le,.05,n=4)
    for s in(-1,1): sc.tube(ob,'PalaceStone',B3(c+t*s*w*.5+n*.6,y+H+5.1),B3(c+t*s*w*.5+n*.6,y+H+7.4),.5,.18,n=8); dome(sc,ob,'PalaceStone',c+t*s*w*.5+n*.6,y+H+7.3,.32,.5,n=8,fin=.01)
    k=c+n*.4; V=[B3(k-t*w*.42,y+H+5.1),B3(k+t*w*.42,y+H+5.1),B3(k,y+H+7.6)]; sc.add(ob,'PalaceStone',V+V,[[0,1,2],[5,4,3]],[(0,0),(3,0),(1.5,1)]*2)
    # glass and iron marquise over the steps
    for i in range(9): x=m+t*(i-4)*w*.2; sc.tube(ob,'Metal_Dark',B3(x+n*.1,y+6.4),B3(x+n*5.4,y+5.2),.07,n=5)
    A,Bb=m-t*w*.84,m+t*w*.84; q=[B3(A+n*.1,y+6.5),B3(Bb+n*.1,y+6.5),B3(Bb+n*5.5,y+5.3),B3(A+n*5.5,y+5.3)]; sc.quad(ob,'BlueGlassRail',*q); sc.quad(ob,'BlueGlassRail',*q[::-1]); sc.box(ob,'GoldLeaf',B3(m+n*5.5,y+5.05),(w*1.7,.38,.12),yaw,bottom=True)
    for s in(-.8,-.4,.4,.8): sc.tube(ob,'Metal_Dark',B3(m+t*s*w+n*5.2,y-.2),B3(m+t*s*w+n*5.2,y+5.1),.13,.09,n=8); sc.box(ob,'LightPanel',B3(m+t*s*w+n*5.2,y+4.3),(.4,.5,.4),yaw)
    for i in range(5): sc.box(ob,'PalaceStone',B3(m+n*(1.2+i*.45),y-.6),(w*1.5,1.05-.18*i+.0,.9),yaw)
    dome(sc,ob,'Roof_Copper',np.array(p.representative_point().coords[0]),y+H+4.8,7.5,6.,n=28)
    # Hotel de Paris and Cafe de Paris
    p=clip(L['paris']); r=simp(p); y=lv(r); ob='HotelDeParis'; o['lmk'].append(p); H=24.; r=palace(o,sc,ob,p,y,H,'Facade_Belle','Roof_Slate',5.5,3.); balconies(sc,ob,r,y+1.1,y+H-1,4.6,1.0,1,'IronRail','PalaceStone')
    j=int(np.argmin(np.hypot(*(r-sq).T))); c=r[j]+(np.array(p.representative_point().coords[0])-r[j])/np.hypot(*(np.array(p.representative_point().coords[0])-r[j]))*5.2; sc.tube(ob,'PalaceStone',B3(c,y-10),B3(c,y+.1),5.1,n=24); sc.tube(ob,'Facade_Belle',B3(c,y),B3(c,y+H+3),5.,n=24,vs=36.8); sc.tube(ob,'PalaceStone',B3(c,y+H+2.6),B3(c,y+H+3.4),5.8,n=24); dome(sc,ob,'Roof_Slate',c,y+H+3.4,5.1,6.5,n=24)
    p=clip(L['cafe']); r=simp(p); y=lv(r); ob='CafeDeParis'; o['lmk'].append(p); H=10.5; r=palace(o,sc,ob,p,y,H,'Facade_Belle','Roof_Copper',4.,2.8)
    fr=max(edges(r),key=lambda e:e[3]*max(0,e[2]@((sq-mid(e))/np.hypot(*(sq-mid(e))))));a,t,n,l=fr; yaw=math.atan2(t[1],t[0])
    for i in range(int(l/3.6)):   # terrace awnings
        c=a+t*(1.8+i*3.6); 
        if cp.contains(Point(c+n*3.4)): continue
        q=[B3(c-t*1.65+n*.1,y+3.7),B3(c+t*1.65+n*.1,y+3.7),B3(c+t*1.65+n*3.,y+2.8),B3(c-t*1.65+n*3.,y+2.8)]; sc.quad(ob,'AwningRed',*q); sc.quad(ob,'AwningRed',*q[::-1])
    # Place du Casino garden: round lawn, fountain, palms
    ga=[Point(sq).buffer(16)]; gp=max(pol(ga[0].difference(cp.buffer(1.)).difference(unary_union([L[k] for k in L]).buffer(5))),key=lambda q:q.area)
    if gp.area>60:
        r=ccw(gp.simplify(.4).segmentize(4).exterior.coords); y=g.h(r[:,0],r[:,1]); v,f=poly_tri([r]); sc.add('CasinoSquare','Grass_Green',np.c_[v[:,0],g.h(v[:,0],v[:,1])+.35,v[:,1]],f,v/3,up=True); strip(sc,'CasinoSquare','PalaceStone',r,y-.6,y+.45); o['lmk'].append(gp); c=np.array(gp.representative_point().coords[0]); yy=float(g.h(*c))+.35; 
        for rad,hh in((5.,.6),(2.2,1.7),(.9,2.7)): sc.tube('CasinoSquare','PalaceStone',B3(c,yy),B3(c,yy+hh),rad,n=28); cap(sc,'CasinoSquare','PoolWater',[c+rad*.9*np.array([math.cos(x),math.sin(x)]) for x in np.linspace(0,6.283,25)[:-1]],yy+hh+.02,2.)
        for i in range(24): x=i/24*6.283; p0=np.array(B3(c,yy+2.7)); sc.tube('CasinoSquare','FountainMist',p0,p0+[math.cos(x)*2.6,-.9,math.sin(x)*2.6],.05,.16,n=4)
    # Sainte-Devote chapel, cathedral, Prince's palace, oceanographic museum
    for e in o['osm']:
        nm=e.get('n') or ''
        if e['c']!='b' or nm not in o['named']: continue
        p=max(ringof(e),key=lambda q:q.area); r=simp(p,.6); y=float(np.percentile(g.h(r[:,0],r[:,1]),40)); o['lmk'].append(p); c=np.array(p.representative_point().coords[0]); m=p.minimum_rotated_rectangle; q=ccw(m.exterior.coords)[:4]; l0,l1=np.hypot(*(q[1]-q[0])),np.hypot(*(q[2]-q[1])); q=np.roll(q,-1,0) if l0<l1 else q; u=(q[1]-q[0])/np.hypot(*(q[1]-q[0])); yaw=math.atan2(u[1],u[0])
        if 'Chapelle' in nm: ob='SainteDevote'; strip(sc,ob,'ChapelCream',r,y-9,y+9); gable(sc,ob,'Roof_Terra',p,y+9,'PalaceStone') or cap(sc,ob,'Roof_Terra',r,y+9); f=(q[0]+q[3])/2; tower(sc,ob,f+u*2.6,y,4.2,12,'Facade_Belle','Roof_Slate',yaw,5.)
        elif 'Cath' in nm: ob='Cathedral'; palace(o,sc,ob,p,y,17,'Facade_White','Roof_Slate',3.5,3.); f=(q[0]+q[3])/2; [tower(sc,ob,f+u*4+np.array([-u[1],u[0]])*s*7,y,6,21,'Facade_White','Roof_Slate',yaw,4) for s in(-1,1)]; dome(sc,ob,'Roof_Slate',(q[1]+q[2])/2-u*14,y+20,7,7.5)
        elif 'princier' in nm:
            ob='PrincesPalace'; palace(o,sc,ob,p,y,14,'Facade_MonCream','Roof_Terra',2.6,3.,pil=False); 
            for k in range(0,len(r),max(1,len(r)//5)):
                c=r[k]; hh=[21,18,24,19,22][k%5]; R=4.2; sc.tube(ob,'OldStone',B3(c,y-16),B3(c,y+hh),R,n=20); sc.tube(ob,'OldStone',B3(c,y+hh-1.2),B3(c,y+hh),R+.5,n=20); [sc.box(ob,'OldStone',B3(c+(R+.1)*np.array([math.cos(x),math.sin(x)]),y+hh),(1.,1.2,.7),x+1.57) for x in np.linspace(0,6.283,11)[:-1]]; cap(sc,ob,'OldStone',[c+(R+.4)*np.array([math.cos(x),math.sin(x)]) for x in np.linspace(0,6.283,21)[:-1]],y+hh)
        elif 'Oc' in nm: ob='OceanographicMuseum'; r2=palace(o,sc,ob,p,y,24,'Facade_White','Roof_Slate',2.,3.); strip(sc,ob,'QuayStone',offs(r2,.6),SEA-2,y+.2,4.)
def dressing(o,sc): tunnel(o,sc); harbour(o,sc); landmarks(o,sc)
