"""v3 detail pass: resort architecture, old-city wall, spectator banks, paddocks, verge growth"""
from geo import *
import monaco as MC
from monaco import ledge,strip,facade,cap,edges,offs,ccw,simp,B3,balustrade,dome,tower,pol
from shapely.ops import unary_union
def near_edges(o,r,dmax=130,lmin=6): 
    for a,t,n,l in edges(r):
        if l<lmin: continue
        m=a+t*l/2+n*3; d,i,off=o['tr'].near(np.array([m[0]]),np.array([m[1]]))
        if d[0]<dmax and n@(o['tr'].P[i[0]]-m)>0: yield a,t,n,l
def dress(o,sc,ob,p,y,yt,mat='PalaceStone',bay=7.6,crenel=False,dmax=130):
    """order of pilasters, cornices and roof balustrade on the street fronts of a mapped podium"""
    r=simp(p,.7); 
    for a,t,n,l in near_edges(o,r,dmax):
        yaw=math.atan2(t[1],t[0]); m=a+t*l/2; H=yt-y; 
        for h,hh,d in((yt-1.0,.7,1.0),(yt-.3,.45,1.5),(y+H*.45,.4,.6),(y,1.2,.5)): sc.box(ob,mat,B3(m+n*d/2,h),(l+d,hh,d),yaw,bottom=True)
        k=max(1,round(l/bay))
        for i in range(k+1): q=a+t*(i*l/k)+n*.28; sc.box(ob,mat,B3(q,y),(.95,H-.9,.6),yaw); sc.box(ob,mat,B3(q+n*.08,yt-2.0),(1.35,1.0,.85),yaw)
        if crenel:
            for i in range(int(l/1.9)): sc.box(ob,mat,B3(a+t*(i*1.9+.6)+n*.6,yt+.1),(1.0,1.5,.5),yaw)
        else:
            sc.box(ob,mat,B3(m+n*.9,yt+1.05),(l,.2,.36),yaw,bottom=True)
            for i in range(int(l/1.1)): sc.tube(ob,mat,B3(a+t*(i*1.1+.5)+n*.9,yt+.1),B3(a+t*(i*1.1+.5)+n*.9,yt+1.05),.14,.10,n=5)
        sc.box(ob,'NeonAmber',B3(m+n*1.05,yt-1.08),(l,.09,.12),yaw,bottom=True)
def lasvegas(o,sc):
    tr=o['tr']; g=o['g']; H=o['bh']; cp=MC.corr(o,1.2)
    for nm,cr in(('The Venetian Las Vegas',True),('The Palazzo',False),('Bellagio',False),('Caesars Palace Hotel and Casino',False),('Paris Las Vegas',False),('The Forum Shops at Caesars',False),('Treasure Island Hotel and Casino',False),('Flamingo Las Vegas',False)):
        for p,y,yt in H.get(nm,[]): dress(o,sc,'ResortDetail',p,y,yt,'PalaceStone',crenel=cr)
    for p,y,yt in H.get('The Campanile',[])[:1]:
        c=np.array(p.centroid.coords[0]); q=ccw(p.minimum_rotated_rectangle.exterior.coords)[:2]; yaw=math.atan2(*(q[1]-q[0])[::-1]); w=p.area**.5; ledge(sc,'Campanile','PalaceStone',simp(p,.3),yt-1.,1.,1.2); tower(sc,'Campanile',c,yt-15,w*.96,16,'Facade_Venetian','Roof_Copper',yaw,17.)
    def front(nm):
        P=max(H[nm],key=lambda z:z[0].area); return max(near_edges(o,simp(P[0],.7),170,18),key=lambda e:e[3],default=None),P
    if 'Caesars Palace Hotel and Casino' in H:   # colonnade, pediment and round temple
        e,(p,y,yt)=front('Caesars Palace Hotel and Casino'); 
        if e:
            a,t,n,l=e; yaw=math.atan2(t[1],t[0]); m=a+t*l/2; W=min(l*.8,72); ob='CaesarsColonnade'; k=int(W/5.2); out=9.
            while out>3 and cp.intersects(Polygon([m-t*W/2,m+t*W/2,m+t*W/2+n*(out+3),m-t*W/2+n*(out+3)])): out-=1.
            for i in range(k+1): q=m+t*(-W/2+i*W/k)+n*out; sc.tube(ob,'Marble',B3(q,y),B3(q,y+11.6),.85,.70,n=18); sc.box(ob,'Marble',B3(q,y-.3),(2.3,.7,2.3),yaw); sc.box(ob,'Marble',B3(q,y+11.5),(2.2,.9,2.2),yaw); sc.box(ob,'LightPanel',B3(q+n*1.6,y+.1),(.5,.15,.5),yaw)
            sc.box(ob,'Marble',B3(m+n*(out/2),y+12.4),(W+3.4,2.4,out+3),yaw,bottom=True); f=m+n*(out+1.5); V=[B3(f-t*(W/2+1.7),y+14.8),B3(f+t*(W/2+1.7),y+14.8),B3(f,y+21)]; b=[tuple(np.array(v)-[n[0]*4,0,n[1]*4]) for v in V]; sc.add(ob,'Marble',V+V+b+b,[[0,1,2],[5,4,3],[6,7,8],[11,10,9]],[(0,0),(9,0),(4,2)]*4); [sc.quad(ob,'Marble',*Q) or sc.quad(ob,'Marble',*Q[::-1]) for Q in((V[0],V[2],b[2],b[0]),(V[1],V[2],b[2],b[1]))]
    if 'Bellagio' in H:
        e,(p,y,yt)=front('Bellagio')
        if e: a,t,n,l=e; c=a+t*l/2-n*24; dome(sc,'BellagioDome','Roof_Copper',c,yt+4,13,9,n=32); sc.tube('BellagioDome','PalaceStone',B3(c,yt-1),B3(c,yt+4),13.6,n=32); [dome(sc,'BellagioDome','Roof_Copper',c+t*s*34,yt+2.5,7,5,n=24) or sc.tube('BellagioDome','PalaceStone',B3(c+t*s*34,yt-1),B3(c+t*s*34,yt+2.5),7.4,n=24) for s in(-1,1)]
    b=[p for e in o['osm'] if e.get('n')=='Paris Balloon' for p in MC.ringof(e)]
    if b:
        c=np.array(b[0].centroid.coords[0]); y=float(g.h(*c)); ob='ParisBalloon'; R=11.; cy=y+30; V=[];n=36; la=np.linspace(-1.25,math.pi/2,19); th=np.linspace(0,2*np.pi,n+1)
        for j,(l0,l1) in enumerate(zip(la[:-1],la[1:])): Q=np.zeros((n+1,2,3)); [Q.__setitem__((slice(None),k),np.c_[c[0]+np.cos(th)*R*math.cos(x),np.full(n+1,cy+R*1.12*math.sin(x)),c[1]+np.sin(th)*R*math.cos(x)]) for k,x in enumerate((l0,l1))]; F=grid_faces(n+1,2); a_=Q.reshape(-1,3)[F[0]]; F=F if np.cross(a_[1]-a_[0],a_[2]-a_[0])@(a_.mean(0)-[c[0],cy,c[1]])>0 else F[:,::-1]; sc.add(ob,'NeonAmber' if j in(8,9) else 'BalloonBlue',Q,F,np.zeros((2*n+2,2)))
        for k in range(8): x=k*.785; sc.tube(ob,'GoldLeaf',B3(c+np.array([math.cos(x),math.sin(x)])*R*.33,cy-R*1.05),B3(c+np.array([math.cos(x),math.sin(x)])*3.,y+12),.12,n=4)
        sc.tube(ob,'GoldLeaf',B3(c,y-1),B3(c,y+12.4),3.4,3.8,n=20); ledge(sc,ob,'NeonAmber',[c+3.8*np.array([math.cos(x),math.sin(x)]) for x in np.linspace(0,6.283,21)[:-1]],y+12.2,.3,.2)
    # tall roadside LED pylons along the Strip
    used=unary_union(o['bpoly']+o['used']).buffer(1.); rng=np.random.default_rng(6)
    for j,s in enumerate(np.arange(3180,4960,118.)):
        for q,sg in(((0,-1),(1,1)) if j%2 else ((1,1),(0,-1))):
            i=tr.idx(s); c=tr.at(i,sg*(o['B'][q][i]+6.5)); t=tr.T[i]; yaw=math.atan2(tr.Rt[i][1],tr.Rt[i][0]); P=Point(c[0],c[2]).buffer(4.5)
            if P.intersects(used) or P.intersects(cp): continue
            h=float(rng.uniform(16,27)); z=int(rng.integers(8)); u0,v0=(z%4)/4,1-(z//4+1)/2; ob='LEDPylons'; sc.box(ob,'Metal_Dark',c-[0,1,0],(3.,8,1.2),yaw); sc.box(ob,'Metal_Dark',c+[0,6.5,0],(8.,h-6,1.4),yaw,bottom=True); R3=np.array([tr.Rt[i][0],0,tr.Rt[i][1]]); T3=np.array([t[0],0,t[1]])
            for sd in(-1,1): A=c+T3*sd*.75+[0,7.,0]; w=R3*3.8*(-sd); sc.quad(ob,'LEDScreens',A+w,A-w,A-w+[0,h-7,0],A+w+[0,h-7,0],((u0+.25,v0+.09),(u0,v0+.09),(u0,v0+.41),(u0+.25,v0+.41)))
            break
OLD=np.array([-527.,278.])   # centre of Icherisheher from its published coordinates, relative to the mapped Maiden Tower
def baku_pre(o):
    """room for the old-city wall on the side of the lap that faces Icherisheher"""
    tr=o['tr']; v=OLD-tr.P; d=np.hypot(*v.T); q=((v*tr.Rt).sum(1)>0).astype(int); face=np.abs((v*tr.Rt).sum(1))/d>.55; m=(d<345)&face; m=minimum_filter1d(maximum_filter1d(m.astype(int),21,mode='wrap'),21,mode='wrap')>0; m=maximum_filter1d(minimum_filter1d(m.astype(int),25,mode='wrap'),25,mode='wrap')>0; m&=(tr.s>2340)&(tr.s<3540); o['oldwall']=(m,q); o['Bx']=[o['B'][k]+np.where(m&(q==k),7.2,0) for k in(0,1)]; print('old city wall length',m.sum()*tr.ds,'s',(np.where(np.diff(m.astype(int)))[0]*tr.ds).round().tolist())
def baku(o,sc):
    tr=o['tr']; g=o['g']; m,q=o['oldwall']; cp=MC.corr(o,.8); ob='OldCityWall'; n=tr.n; idx=np.where(m)[0]; runs=np.split(idx,np.where(np.diff(idx)>1)[0]+1); P=[]
    keep=[]
    for r_ in runs:   # drop any sample whose wall would reach back over the road (tight corners)
        if len(r_)<20: continue
        qq=int(np.median(q[r_])); sg=1 if qq else -1; bad=np.zeros(len(r_),bool)
        for e in(2.3,4.9,8.2): X=np.array([tr.at(i,sg*(o['B'][qq][i]+e))[[0,2]] for i in r_]); bad|=tr.near(X[:,0],X[:,1])[0]<o['B'][qq][r_]+e-1.2
        bad=maximum_filter1d(bad.astype(int),9)>0; g_=np.where(~bad)[0]; keep+= [r_[k] for k in np.split(g_,np.where(np.diff(g_)>1)[0]+1) if len(k)>=20]
    for r_ in keep:
        qq=int(np.median(q[r_])); sg=1 if qq else -1; off=gaussian_filter1d(o['B'][qq][r_]+2.3,8,mode='nearest'); f=np.array([tr.at(i,sg*d)[[0,2]] for i,d in zip(r_,off)]); b=np.array([tr.at(i,sg*(d+2.6))[[0,2]] for i,d in zip(r_,off)]); y=gaussian_filter1d(np.minimum(tr.y[r_],g.h(f[:,0],f[:,1])),10,mode='nearest'); H=9.0; k=len(r_); fl=sg>0
        for A,ya,yb,mt,fp in((f,y-3,y+H,'FortStone',fl),(b,y-4,y+H-1.6,'FortStone',not fl)):
            s=np.r_[0,np.cumsum(np.hypot(*np.diff(A,axis=0).T))]; V=np.stack([np.c_[A[:,0],ya,A[:,1]],np.c_[A[:,0],yb,A[:,1]]],1); U=np.stack([np.c_[s,ya],np.c_[s,yb]],1)/6.; F=grid_faces(k,2); a_=V.reshape(-1,3)[F[0]]; nn=np.cross(a_[1]-a_[0],a_[2]-a_[0])[[0,2]]; ot=(f-b)[0]*(1 if A is f else -1); sc.add(ob,mt,V,F if nn@ot>0 else F[:,::-1],U)
        W=np.stack([np.c_[f[:,0],y+H-1.6,f[:,1]],np.c_[b[:,0],y+H-1.6,b[:,1]]],1); sc.add(ob,'FortStone',W,grid_faces(k,2),W[...,[0,2]]/6,up=True)
        fb=f+(b-f)/2.6*.55; V=np.stack([np.c_[fb[:,0],y+H-1.6,fb[:,1]],np.c_[fb[:,0],y+H,fb[:,1]]],1); F=grid_faces(k,2); sc.add(ob,'FortStone',V,np.vstack([F,F[:,::-1]]),V[...,[0,1]]/6); W=np.stack([np.c_[f[:,0],y+H,f[:,1]],np.c_[fb[:,0],y+H,fb[:,1]]],1); sc.add(ob,'FortStone',W,grid_faces(k,2),W[...,[0,2]]/6,up=True)
        for j in range(0,k-1):   # merlons
            t=(f[j+1]-f[j]); l=np.hypot(*t); t/=l+1e-9; c=(f[j]+fb[j])/2; sc.box(ob,'FortStone',B3(c,y[j]+H-.02),(1.05,1.15,.55),math.atan2(t[1],t[0]),uvm=6)
        for j in range(12,k-8,23):   # half-round bastions
            c=f[j]+(b[j]-f[j])/2.6*2.4; R=min(4.2,2.4+max(0,off[j]-o['B'][qq][r_[j]]-.7)); hh=H+2.4
            if Point(c).buffer(R*1.12).intersects(cp): continue
            sc.tube(ob,'FortStone',B3(c,y[j]-4),B3(c,y[j]+hh),R*1.05,R,n=22,vs=6); ring_=[c+(R-.05)*np.array([math.cos(x),math.sin(x)]) for x in np.linspace(0,6.283,23)[:-1]]; cap(sc,ob,'FortStone',ring_,y[j]+hh-1.0,6)
            for x in np.linspace(0,6.283,13)[:-1]: sc.box(ob,'FortStone',B3(c+(R-.3)*np.array([math.cos(x),math.sin(x)]),y[j]+hh-.05),(1.,1.2,.55),x+1.57,uvm=6)
        o['lmk'].append(Polygon(np.vstack([f,b[::-1]])).buffer(1.5)); P.append(1)
def banks(o):
    """Buddh: natural spectator banks shown green on the circuit map"""
    g=o['g']; tr=o['tr']; X,Z=g.X,g.Z; d,i,off=tr.near(X.ravel(),Z.ravel()); s=(i*tr.ds).reshape(X.shape); off=off.reshape(X.shape); rise=np.zeros(X.shape)
    for s0,s1,d0,d1,h in((3575,3935,44,112,8.5),(2895,3195,30,78,7.),(322,612,30,116,9.)):
        a=smooth((s-s0)/45)*smooth((s1-s)/45); q=-off; b=smooth((q-d0)/((d1-d0)*.62))*smooth((d1-q)/((d1-d0)*.30)); rise=np.maximum(rise,h*a*b)
    g.H=g.H+rise; g.low=g.low+rise; o['rise']=rise
def buddh(o,sc):
    g=o['g']; tr=o['tr']; z=np.load('/home/claude/gz/out/bt.npz') if __import__('os').path.exists('/home/claude/gz/out/bt.npz') else None
    if z is not None:
        W,P=z['W'],z['P']; n=len(W); G=np.linalg.lstsq(np.c_[P,np.ones(len(P))],np.array([[np.interp(i/len(P)*n,np.arange(n+1),np.r_[W[:,k],W[:1,k]]) for k in(0,1)] for i in range(len(P))]),rcond=None)[0]; f=lambda x,y:np.array([x/3,y/3,1])@G; cp=MC.corr(o,6.); rng=np.random.default_rng(3); ob='Buildings_paddock'
        for x0,y0,x1,y1,H,m in((772,820,890,855,7.5,'Facade_HotelWhite'),(932,826,972,872,6.,'Facade_Industrial'),(985,803,1130,836,8.,'Facade_BlueGlass'),(990,850,1125,890,6.5,'Facade_Industrial'),(755,920,955,955,6.,'Facade_Industrial'),(966,896,1175,952,7.,'Facade_Industrial'),(684,875,745,942,5.,'Facade_House')):
            mx,my=(x1-x0)*.13,(y1-y0)*.2; r=ccw([f(x0+mx,y0+my),f(x1-mx,y0+my),f(x1-mx,y1-my),f(x0+mx,y1-my)]); p=Polygon(r)
            if p.intersects(cp): continue
            if 'pitbld' in o:
                b,d,nr,L,_=o['pitbld']
                if p.intersects(Polygon([b-nr*12,b+d*L-nr*12,b+d*L+nr*24,b+nr*24])): continue
            y=g.h(r[:,0],r[:,1]); yy=float(y.max()); strip(sc,ob,'Concrete',r,float(y.min())-2,yy+.4); facade(sc,ob,m,r,yy+.4,yy+H,3.8,3.6); cap(sc,ob,'Roof',r,yy+H); ledge(sc,ob,'Metal_White',r,yy+H-.2,.5,.6); o['bpoly'].append(p); o['lmk'].append(p); q=offs(r,7.); cap(sc,'Buildings_paddock','Asphalt_Runoff',q,yy+.12,8.); strip(sc,ob,'Concrete',q,float(y.min())-2,yy+.12)
    # people on the grass banks
    rng=np.random.default_rng(12); k=0
    for s0,s1,d0,d1 in((3600,3910,58,86),(2920,3170,40,60),(350,590,48,82)):
        for s in np.arange(s0,s1,4.3):
            for d in np.arange(d0,d1,2.1):
                if rng.random()>.84: continue
                i=tr.idx(s); a=tr.at(i,-d); T=np.array([tr.T[i][0],0,tr.T[i][1]]); y=float(g.hl(a[0],a[2])[0]); w=2.1; u=rng.random(); sc.quad('Stands_bank','CrowdRow',*[(a[0]+T[0]*e*w,y+h,a[2]+T[2]*e*w) for e,h in((1,-.05),(-1,-.05),(-1,1.35),(1,1.35))],uv=((u,0),(u+.5,0),(u+.5,1),(u,1))); k+=1
def interlagos(o,sc):
    """race-control tower at the end of the pit building"""
    if 'pitbld' not in o: return
    b,d,nr,L,yb=o['pitbld']; yaw=math.atan2(d[1],d[0]); c=b+d*(L+9)+nr*8; y=float(yb[-1]); ob='ControlTower'
    if Polygon([c-d*8-nr*8,c+d*8-nr*8,c+d*8+nr*8,c-d*8+nr*8]).intersects(MC.corr(o,1.)): c=b-d*9+nr*8; y=float(yb[0])
    if Polygon([c-d*8-nr*8,c+d*8-nr*8,c+d*8+nr*8,c-d*8+nr*8]).intersects(MC.corr(o,1.)): return
    sc.box(ob,'Metal_White',B3(c,y-8),(9,30,9),yaw,uvm=4)
    for h in(9,13.5,18): sc.box(ob,'WindowDark',B3(c,y+h),(9.2,1.9,9.2),yaw); 
    sc.box(ob,'WindowDark',B3(c,y+22),(13,3.4,13),yaw,bottom=True); sc.box(ob,'Metal_White',B3(c,y+21.4),(13.6,.7,13.6),yaw,bottom=True); sc.box(ob,'Metal_White',B3(c,y+25.4),(14.4,.8,14.4),yaw,bottom=True); sc.tube(ob,'Metal_Galv',B3(c,y+26),B3(c,y+37),.2,.05,n=6); o['lmk'].append(Point(c).buffer(9))
def growth(o,sc):
    """tufts and low scrub just beyond the barriers, so the aerial ground does not look flat at eye level"""
    if o['c']['kind']=='street': return
    tr=o['tr']; g=o['g']; rng=np.random.default_rng(19); bl=unary_union([p for p in o['bpoly']+o['used']+o['lmk'] if p.is_valid]).buffer(.5) if o['bpoly']+o['used']+o['lmk'] else Polygon(); from shapely import contains_xy; cp=MC.corr(o,1.); dens={'miami':.10,'montreal':.45}.get(o['key'],1.); X=[]
    for q,sg in((0,-1),(1,1)):
        for f0,f1,pr in((1.6,4,.75),(4,8,.65),(8,14,.5),(14,24,.35)):
            i=np.where(rng.random(tr.n)<pr*dens)[0]; d=o['B'][q][i]+rng.uniform(f0,f1,len(i)); p=tr.P[i]+tr.Rt[i]*(sg*d)[:,None]; X.append(p)
    X=np.vstack(X); k=~contains_xy(cp,X)&~contains_xy(bl,X); X=X[k]
    if o['key'] in('cota','miami') and o.get('photo') is not None: ph=o['photo']; kk=o['photok']; c=ph[((X[:,1]-g.z0)*kk).astype(int).clip(0,ph.shape[0]-1),((X[:,0]-g.x0)*kk).astype(int).clip(0,ph.shape[1]-1)].astype(int); X=X[(c[:,1]>=c[:,2]+6)]   # only where the photo shows growth
    y=np.maximum(g.h(X[:,0],X[:,1]),g.hl(X[:,0],X[:,1]))-.06; n=len(X); w=rng.uniform(.35,.85,n); h=rng.uniform(.25,.62,n); t=rng.uniform(0,6.28,n)
    from world import cell as _c
    cs=np.array([cell(a,b) for a,b in X]); 
    for c in np.unique(cs):
        m=np.where(cs==c)[0]
        for tt in(0,1.4):
            dx,dz=np.cos(t[m]+tt)*w[m],np.sin(t[m]+tt)*w[m]; V=np.stack([np.c_[X[m,0]-dx,y[m],X[m,1]-dz],np.c_[X[m,0]+dx,y[m],X[m,1]+dz],np.c_[X[m,0]+dx,y[m]+h[m],X[m,1]+dz],np.c_[X[m,0]-dx,y[m]+h[m],X[m,1]-dz]],1); I=np.arange(len(m))[:,None]*4; sc.add('Grass_c'+c,'GrassCard',V,np.vstack([I+[0,1,2],I+[0,2,3]]),np.tile([[0,0],[1,0],[1,1],[0,1]],(len(m),1))); sc.nrm.setdefault(('Grass_c'+c,'GrassCard'),[]).append(np.tile([0.,1.,0.],(4*len(m),1)))
def finish(o,sc):
    f=globals().get(o['key']); 
    if f and o['key'] not in('monaco',): f(o,sc)
def after_ground(o):
    if o['key']=='baku': baku_pre(o)
    if o['key']=='buddh': banks(o)
