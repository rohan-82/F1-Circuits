"""Jeddah, Madrid, Zandvoort, Hungaroring, Mexico City: shorelines, bridges, stadium bowls and landmarks"""
from geo import *
import monaco as MC, shapely
from monaco import B3,pol,ringof,ccw,strip,cap,facade,simp,ledge
from shapely.ops import unary_union,polygonize
from shapely.geometry import box
KEYS=('jeddah','madrid','zandvoort','hungaroring','mexico')
def lines(e): return [r for a,r in e['r'] if a in('l','o') and len(r)>1]
def before(o):
    """buildings that span the track are bridges, not obstacles (must run before the corridor is made)"""
    tr=o['tr']; ln=LineString(np.vstack([tr.P,tr.P[:1]])); o['span']=[]
    for e in o['osm']:
        if e['c']=='b' and 'r' in e:
            for p in ringof(e):
                if p.intersection(ln).length>3: e['c']='span'; o['span'].append((e,p))
    if o['key']=='madrid':   # M-11 and its slip roads pass over the circuit: one height rule for all of them, so split map pieces still join up
        import heapq; W_=[]; V={}; G={}; src=[]; nx=0
        for e in o['osm']:
            if e['c'].startswith(('hw:motorway','hw:trunk')):
                for r in lines(e):
                    q=np.array(LineString(r).segmentize(9.).coords); q=q[np.r_[True,np.hypot(*np.diff(q,axis=0).T)>.05]]; 
                    if len(q)<2: continue
                    ends=tr.near(q[[0,-1],0],q[[0,-1],1])[0]; W_.append((r,q,ends.min()<17)); k=[tuple(np.round(v,1)) for v in q]
                    for i in range(len(q)-1): c=.05*float(np.hypot(*(q[i+1]-q[i]))); G.setdefault(k[i],[]).append((k[i+1],c)); G.setdefault(k[i+1],[]).append((k[i],c))
                    if ends.min()>=17 and LineString(q).crosses(ln):
                        nx+=1; d,i,_=tr.near(q[:,0],q[:,1]); src+=[(k[j],float(tr.y[i[j]])+7.2) for j in np.where(d<26)[0]]
        hp=[(-h,k) for k,h in src]; heapq.heapify(hp)
        while hp:
            h,k=heapq.heappop(hp); 
            if k in V: continue
            V[k]=-h
            for m,c in G[k]:
                if m not in V: heapq.heappush(hp,(h+c,m))
        o['lift']={}
        for r,q,grade in W_:
            L=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]; v=np.array([V.get(tuple(np.round(z,1)),-99.) for z in q]); d=tr.near(q[:,0],q[:,1])[0]
            if grade: v=np.where(d<60,-99.,v-np.maximum(140-d,0)*.09)   # slip roads that meet the circuit at ground level
            o['lift'][id(r)]=(L,v)
        print('road crossings',nx)
    print('spanning buildings',[(e.get('n'),round(p.area)) for e,p in o['span']])
# ---------------------------------------------------------------- water
def shore(o,poly,y,out=.12,ins=.35,depth=4.,reach=60,bank=.35):
    """terrain crosses the water level exactly on the mapped shoreline"""
    g=o['g']; b=poly.bounds; j0,j1=[int(np.clip((v-g.x0)/g.step,0,g.nx-1)) for v in(b[0]-reach,b[2]+reach)]; i0,i1=[int(np.clip((v-g.z0)/g.step,0,g.nz-1)) for v in(b[1]-reach,b[3]+reach)]
    if j1-j0<1 or i1-i0<1: return
    S=np.s_[i0:i1+1,j0:j1+1]; X,Z=g.X[S],g.Z[S]; pt=shapely.points(X.ravel(),Z.ravel()); d=shapely.distance(poly,pt).reshape(X.shape); inn=d<=0; di=shapely.distance(poly.boundary,pt).reshape(X.shape); free=g.d[S]>g.lim[S]+2
    if 'pc' not in o: o['pc']=cKDTree(o['p'])
    free&=(o['pc'].query(np.c_[X.ravel(),Z.ravel()])[0].reshape(X.shape)>o['pitW']+9)
    H=g.H[S]; t=smooth(d/reach); land=np.maximum(np.minimum(H,y+bank+d*out)*(1-t)+H*t,y+np.minimum(d*.3,.8)); new=np.where(inn,y-np.minimum(di*ins,depth),land)
    g.H[S]=np.where(free,new,H); g.low[S]=np.where(free,np.minimum(new,np.where(inn,99,new)),np.minimum(g.low[S],g.low[S]))
def surface(o,sc,poly,y,mat,uv):
    for p in pol(poly):
        rs=[ccw(p.exterior.coords)]+[ccw(h.coords) for h in p.interiors]; v,f=poly_tri(rs); sc.add('Water',mat,np.c_[v[:,0],np.full(len(v),y),v[:,1]],f,v/uv,up=True)
def ponds(o):
    g=o['g']; o['pond']=[]; cp=MC.corr(o,2.5)
    for e in o['osm']:
        if e['c']!='water' or 'r' not in e: continue
        for p in ringof(e):
            if p.area<90 or o['tr'].near(*p.centroid.coords[0])[0][0]>900 or not (g.x0+30<p.centroid.x<g.x0+(g.nx-5)*g.step and g.z0+30<p.centroid.y<g.z0+(g.nz-5)*g.step): continue
            if o.get('sea') is not None and p.intersects(o['sea']): continue
            for q in pol(p.difference(cp)):
                if q.area<90: continue
                r=np.array(q.exterior.coords); y=float(np.percentile(g.h(r[:,0],r[:,1]),12))-.45
                if q.area<700: y=float(g.h(r[:,0],r[:,1]).min())+.0
                shore(o,q,y,out=.18,ins=.5,depth=2.2,reach=16 if q.area<4000 else 30,bank=.1); o['pond'].append((q,y))
def coast(o,west,box_z,y,out,ins,bank,depth=7.):
    """sea polygon from the mapped coastline; sea lies to the west on both circuits"""
    L=[LineString(r) for e in o['osm'] if e['c']=='coast' for r in lines(e)]; z0,z1=box_z; bx=box(west,z0,1500,z1); U=unary_union([l.intersection(bx) for l in L]+[bx.boundary]); F=[f for f in polygonize(U)]; sp=Point(west+3,(z0+z1)/2); sea=max((f for f in F if f.buffer(1).contains(sp)),key=lambda f:f.area)
    xs=np.array(sea.exterior.coords); top=xs[np.abs(xs[:,1]-z0)<.6][:,0].max(); bot=xs[np.abs(xs[:,1]-z1)<.6][:,0].max(); far=9000
    full=unary_union([sea,box(-far,-far,west+.5,far),Polygon([(west,z0+.5),(west,-far),(top-200,-far),(top,z0+.5)]),Polygon([(west,z1-.5),(west,far),(bot+200,far),(bot,z1-.5)])]).buffer(.6).buffer(-.6); full=max(pol(full),key=lambda p:p.area)
    full=full.difference(MC.corr(o,3.)); full=max(pol(full),key=lambda p:p.area); o['sea']=full; o['pools']=[]; o['seay']=y; o['shoreline']=sea
    near=full.intersection(box(o['g'].x0-400,o['g'].z0-400,o['g'].x0+o['g'].nx*o['g'].step+400,o['g'].z0+o['g'].nz*o['g'].step+400)); shore(o,near,y,out,ins,depth,70,bank); print('sea near track m',round(near.distance(LineString(o['tr'].P)),1),'coast at box ends',round(top),round(bot))
def after_ground(o):
    k=o['key']; g=o['g']; tr=o['tr']; rng=np.random.default_rng(4)
    if k=='jeddah': coast(o,-1500,(-2060,2060),-2.1,.6,.5,1.5)
    if k=='zandvoort':
        off=float(g.far); coast(o,-1500,(-1290,940),off+.2,.06,.09,.0)
        # low dune hummocks: 30 m elevation data smooths them away. Generated relief, only on the mapped dune scrub, never near the track
        S=unary_union([p.buffer(0) for e in o['osm'] if e['c']=='scrub' for p in ringof(e)]); m=shapely.contains_xy(S,g.X.ravel(),g.Z.ravel()).reshape(g.X.shape); r=lambda s:(lambda a:a/a.std())(gaussian_filter(rng.standard_normal(g.X.shape),s/g.step)); n=np.abs(r(26))*-1.5+1.2+r(13)*.55+np.maximum(r(60),0)*1.5; w=gaussian_filter(m.astype(float),1.2)*smooth((g.d-g.lim-9)/26); 
        n=np.maximum(n*2.1+.6,-1.6)*w; g.H=g.H+n; g.low=g.low+n
    ponds(o)
    if k=='madrid':   # infield between Turns 1-3 and the pit exit: bring the ground up level with the verges
        e=len(o['p'])-1; c=int(np.argmax(np.abs(o['pd'])>17+tr.W[0])); a0=[i for i in range(len(o['p'])//2,e) if abs(o['pd'][i])>30]; i0=max(a0[0]-14,0); i1=min(a0[-1]+14,e); P=Polygon(np.vstack([o['p'][i0:i1+1],tr.P[tr.rng(o['pi'][i0]*tr.ds,o['pi'][i1]*tr.ds)%tr.n][::-1]])).buffer(0); m=shapely.contains_xy(P,g.X.ravel(),g.Z.ravel()).reshape(g.X.shape); g.low=np.where(m,np.maximum(g.low,g.H-.16),g.low); print('infield levelled',round(P.area),int(m.sum()))
    if k=='mexico':
        for e in o['osm']:
            if e['c']=='b' and str(e.get('n','')) in('Tridente','Palacio de los Deportes'): e['c']='special'
    if k=='mexico': infill(o)
    if k=='jeddah':
        for e in o['osm']:
            if e['c']=='b' and str(e.get('n','')) in('Sail Tower','Diamond Tower'): e['c']='special'
        for a in np.arange(0,tr.L,15.):   # corniche palms (planting pattern approximate)
            for q,sg in((0,-1),(1,1)):
                i=tr.idx(a); p=tr.at(i,sg*(o['B'][q][i]+rng.uniform(5.,8.5)))
                if o['sea'].distance(Point(p[0],p[2]))>5: o['osm'].append({'c':'tree','p':np.array([p[0],p[2]])})
def infill(o,rmax=760,gap=48):
    """housing where the map has streets but no buildings yet: generated terraces along the real street lines (not surveyed)"""
    tr=o['tr']; rng=np.random.default_rng(31); from shapely.strtree import STRtree
    B=[p for e in o['osm'] if e['c'] in('b','special','gs','span') and 'r' in e for p in ringof(e)]; T=STRtree(B); C=[c for c in B]; no=[p for e in o['osm'] if e['c'] in('grass','wood','parking','water','pitch:','pitch:grass','pitch:acrylic','golf','sand') and 'r' in e for p in ringof(e)]; N=STRtree(no); R=[(LineString(r),{'residential':4.,'service':3.,'tertiary':5.5,'secondary':7.,'primary':8.,'unclassified':4.5,'footway':1.5}.get(e['c'][3:].split(':')[0],3.)) for e in o['osm'] if e['c'].startswith('hw:') and 'r' in e for r in lines(e)]; RT=STRtree([l.buffer(w) for l,w in R]); cp=unary_union([MC.corr(o,14.),Polygon(tr.P).buffer(0)]); new=[]; tree=None; n=0; grid={}
    for e in o['osm'][:]:
        if e['c'].split(':')[:2]!=['hw','residential'] and e['c'].split(':')[:2]!=['hw','unclassified']: continue
        for l in lines(e):
            L=np.r_[0,np.cumsum(np.hypot(*np.diff(l,axis=0).T))]
            for sd in(-1,1):
                s=3.
                while s<L[-1]-6:
                    w=float(rng.uniform(7,13)); dp=float(rng.uniform(10,17)); m=min(s+w/2,L[-1]); c=np.array([np.interp(m,L,l[:,0]),np.interp(m,L,l[:,1])]); q=np.array([np.interp(m+1,L,l[:,0]),np.interp(m+1,L,l[:,1])])-np.array([np.interp(m-1,L,l[:,0]),np.interp(m-1,L,l[:,1])]); q/=max(np.hypot(*q),1e-6); v=np.array([-q[1],q[0]])*sd; s+=w+(.05 if rng.random()<.8 else rng.uniform(2,7)); 
                    if tr.near(*c)[0][0]>rmax or rng.random()<.07: continue
                    a=c+v*6.2; P=Polygon([a-q*w/2,a+q*w/2,a+q*w/2+v*dp,a-q*w/2+v*dp]); 
                    if len(T.query(P.centroid.buffer(gap),predicate='intersects')) or len(N.query(P,predicate='intersects')) or len(RT.query(P,predicate='intersects')) or P.intersects(cp): continue
                    k=(int(a[0]//20),int(a[1]//20)); 
                    if any(P.buffer(-.15).intersects(u) for i in(-1,0,1) for j in(-1,0,1) for u in grid.get((k[0]+i,k[1]+j),())): continue
                    grid.setdefault(k,[]).append(P); new.append({'c':'b','k':'house' if rng.random()<.8 else 'retail','h':float(rng.choice([3.2,5.8,6.2,8.6,9.],p=[.2,.3,.25,.15,.1])),'r':[('o',np.array(P.exterior.coords))]})
    # the big blocks behind the terraces are workshops and warehouses
    A=[math.atan2(*(r[-1]-r[0])[::-1]) for e in o['osm'] if e['c'].startswith('hw:residential') for r in lines(e) if np.hypot(*(r[-1]-r[0]))>60]; h_,b_=np.histogram(np.mod(A,math.pi/2),45,(0,math.pi/2)); th=(b_[h_.argmax()]+b_[h_.argmax()+1])/2; u=np.array([math.cos(th),math.sin(th)]); v=np.array([-u[1],u[0]]); c0=tr.P.mean(0)
    for i in range(-30,31):
        for j in range(-30,31):
            c=c0+u*i*39+v*j*31+rng.uniform(-1.5,1.5,2); w,dp=rng.uniform(27,37),rng.uniform(20,28); P=Polygon([c+u*a*w/2+v*b*dp/2 for a,b in((-1,-1),(1,-1),(1,1),(-1,1))])
            if tr.near(*c)[0][0]>rmax or rng.random()<.12 or len(T.query(P.buffer(16),predicate='intersects')) or len(N.query(P,predicate='intersects')) or len(RT.query(P.buffer(2.5),predicate='intersects')) or P.intersects(cp): continue
            if any(P.buffer(1.).intersects(q) for ii in range(-2,3) for jj in range(-2,3) for q in grid.get((int(c[0]//20)+ii,int(c[1]//20)+jj),())): continue
            new.append({'c':'b','k':'industrial','h':float(rng.choice([6.5,8.,9.5,11.])),'r':[('o',np.array(P.exterior.coords))]})
    o['osm']+=new; o['infill']=len(new); print('generated infill houses',len(new))
# ---------------------------------------------------------------- bridges
def footbridge(o,sc,s,wid=3.2,name='Bridges'):
    """steel truss footbridge at the mapped crossing point, square to the track"""
    tr=o['tr']; i=tr.idx(s); T=np.array([tr.T[i][0],0,tr.T[i][1]]); R=np.array([tr.Rt[i][0],0,tr.Rt[i][1]]); busy=unary_union([p for p in o['bpoly']+o['used']+o['lmk'] if p.is_valid]); pl=LineString(o['p']).buffer(o['pitW']+2.5); cp=MC.corr(o,1.); ends=[]
    if 'pitbld' in o: b,d,nr,L,_=o['pitbld']; busy=busy.union(Polygon([b-nr*3,b+d*L-nr*3,b+d*L+nr*20,b+nr*20]))
    for q,sg in((0,-1),(1,1)):
        for k in np.arange(0,46,1.5):
            d=o['B'][q][i]+3.4+k; c=tr.at(i,sg*d); f=box(-1,-1,1,1); f=Polygon([(c+T*a*(wid/2+1.2)+R*b*2.6)[[0,2]] for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]); st_=Polygon([(c+T*a+R*b*2.2)[[0,2]] for a,b in((-13,-1),(13,-1),(13,1),(-13,1))])
            if not f.intersects(busy) and not f.intersects(pl) and not f.intersects(cp): ends.append((sg*d,c,f)); break
        else: return print('footbridge skipped at',s)
    y=float(tr.y[i])+6.3; A,B=[np.array([e[1][0],y,e[1][2]]) for e in ends]; u=(B-A)/np.linalg.norm(B-A); yaw=math.atan2(u[2],u[0]); L=np.linalg.norm(B-A); M=(A+B)/2; ob=name
    sc.box(ob,'Metal_Dark',M-[0,.45,0],(L+3,.45,wid),yaw,bottom=True); 
    for sd in(-1,1):
        off=T*sd*wid/2; a,b=A+off,B+off; [sc.tube(ob,'Metal_White',a+[0,h,0],b+[0,h,0],.09 if h>.2 else .12,n=6) for h in(.1,2.5)]; n=max(4,int(L/3.)); P=[a+(b-a)*t for t in np.linspace(0,1,n+1)]
        for j in range(n): sc.tube(ob,'Metal_White',P[j]+[0,.1,0],P[j]+[0,2.5,0],.05,n=5); sc.tube(ob,'Metal_White',P[j]+[0,.1 if j%2 else 2.5,0],P[j+1]+[0,2.5 if j%2 else .1,0],.05,n=5)
        z=.55; m0=(a+b)/2; w=min(L-4,26); q0=m0-(b-a)/L*w/2+T*sd*.12; q1=m0+(b-a)/L*w/2+T*sd*.12; q0,q1=(q0,q1) if (q1-q0)@np.cross(-sd*T,[0.,1.,0.])>0 else (q1,q0); sc.quad(ob,'AdBoards',q0+[0,.35,0],q1+[0,.35,0],q1+[0,1.95,0],q0+[0,1.95,0],((0,0),(1,0),(1,.125),(0,.125)))
    g=o['g']
    for d_,c,f in ends:
        yb=float(g.low.min() if 0 else g.hl(c[0],c[2])[0])-1.; 
        for a in(-1,1):
            for b_ in(-1,1): p=c+T*a*wid*.42+R*b_*1.6; sc.tube(ob,'Metal_White',(p[0],min(yb,float(g.hl(p[0],p[2])[0])-.6),p[2]),(p[0],y,p[2]),.13,n=6)
        # stair flight folded beside the tower, along the track
        for sd,sgn in((1,1),):
            for h0,h1,x0,x1 in((y-3.1,y-.1,8.,1.6),(yb+1.,y-3.1,1.6,8.)):
                n=12; out=c+R*np.sign(d_)*(1.1 if h1>y-1 else -1.1); 
                for j in range(n): t=(j+.5)/n; p=out+T*(x0+(x1-x0)*t); sc.box(ob,'Metal_Galv',(p[0],h0+(h1-h0)*(j+1)/n-.08,p[2]),(abs(x1-x0)/n+.06,.08,1.7),math.atan2(T[2],T[0]),bottom=True)
                for r_ in(-.9,.9): a_=out+T*x0+R*r_; b_=out+T*x1+R*r_; sc.tube(ob,'Metal_White',(a_[0],h0,a_[2]),(b_[0],h1,b_[2]),.09,n=5); sc.tube(ob,'Metal_White',(a_[0],h0+1.05,a_[2]),(b_[0],h1+1.05,b_[2]),.035,n=5)
            p=c+T*8.6; sc.box(ob,'Metal_Galv',(p[0],y-3.2,p[2]),(1.7,.1,4.4),math.atan2(T[2],T[0]),bottom=True)
            for b_ in(-2,2): e=p+R*b_; sc.tube(ob,'Metal_White',(e[0],min(yb,float(g.hl(e[0],e[2])[0])-.5),e[2]),(e[0],y-3.1,e[2]),.08,n=6)
        o['lmk'].append(f.buffer(1)); o['lmk'].append(Polygon([(c+T*a+R*b*2.4)[[0,2]] for a,b in((0,-1),(10.,-1),(10.,1),(0,1))]))
def bridges(o,sc,ss,skip=()):
    for s in ss: footbridge(o,sc,s)
def spans(o,sc,clear=6.6,H=8.,mat='Facade_Glass',near=None):
    """mapped buildings that bridge the road: lifted deck with full height ends"""
    tr=o['tr']; g=o['g']; cp=unary_union([MC.corr(o,2.4),LineString(o['p']).buffer(o['pitW']+2.6)])
    for e,p in o['span']:
        p=p.simplify(.4); r=ccw(p.exterior.coords); d,i,_=tr.near(r[:,0],r[:,1]); y=float(tr.y[tr.near(*p.centroid.coords[0])[1][0]]); q=np.array(p.intersection(LineString(tr.P)).centroid.coords[0]) if not p.intersection(LineString(tr.P)).is_empty else np.array(p.centroid.coords[0]); y=float(tr.y[tr.near(*q)[1][0]])
        lo=y+clear; hi=lo+H; ob='SpanBuilding'; facade(sc,ob,mat,r,lo,hi,3.8,4.); cap(sc,ob,'Roof',r,hi,6.); v,f=poly_tri([r]); V=np.c_[v[:,0],np.full(len(v),lo),v[:,1]]; F=f if np.cross(V[f[0,1]]-V[f[0,0]],V[f[0,2]]-V[f[0,0]])[1]<0 else f[:,::-1]; sc.add(ob,'Metal_White',V,F,v/4); ledge(sc,ob,'Metal_White',r,lo-.05,.7,.35); ledge(sc,ob,'Metal_White',r,hi-.1,.8,.5)
        for q in pol(p.buffer(-.8,join_style=2).difference(cp)):
            if q.area<14: continue
            rr=ccw(q.exterior.coords); yb=float(g.hl(rr[:,0],rr[:,1]).min())-1.; facade(sc,ob,mat,rr,yb+1.,lo+.02,3.8,4.); strip(sc,ob,'Concrete',rr,yb,yb+1.02); o['lmk'].append(q.buffer(1.))
        o['lmk'].append(p)
# ---------------------------------------------------------------- stadium seating that follows a mapped outline
def bowl(o,sc,p,cen,rows=30,roof=False,tag='bowl',step=22.,thr=.8):
    from circuit import stand
    r=ccw(p.exterior.coords); r=np.array(Polygon(r).exterior.segmentize(3.).coords)[:-1]; b=np.roll(r,-1,0); t=b-r; l=np.hypot(*t.T); n=np.c_[t[:,1],-t[:,0]]/np.maximum(l,1e-6)[:,None]; m=(r+b)/2; inner=((cen(m)-m)*n).sum(1)>thr*np.hypot(*(cen(m)-m).T); N=len(r); 
    if inner.all() or not inner.any(): return
    s=next(i for i in range(N) if inner[i] and not inner[i-1]); idx=[(s+k)%N for k in range(N)]; runs=[[]]
    for k in idx:
        if inner[k]: runs[-1].append(k)
        elif runs[-1]: runs.append([])
    cp=MC.corr(o,1.2)
    for R in runs:
        if len(R)<3: continue
        Q=np.array(LineString(np.vstack([r[R[0]],b[R]])).simplify(2.2).coords); pcs=[]; prev=None
        for A_,C_ in zip(Q[:-1],Q[1:]):
            w=np.hypot(*(C_-A_)); 
            if w<7: continue
            v=(C_-A_)/w; bk=-np.array([v[1],-v[0]]); k=max(1,int(round(w/step))); u=np.linspace(0,1,k+1); 
            if prev is not None and prev[1]@bk<.8:   # corner of the bowl: one diagonal block fills the gap
                x=(prev[1]+bk)/np.hypot(*(prev[1]+bk)); t_=np.array([-x[1],x[0]]); t_=t_ if t_@v>0 else -t_; cc=(prev[0]+A_)/2+x*10.; pcs.append((cc-t_*9.3,cc+t_*9.3,x))
            pcs+=[(A_+(C_-A_)*p0,A_+(C_-A_)*p1,bk) for p0,p1 in zip(u[:-1],u[1:])]; prev=(C_,bk)
        for a,c,bk in pcs:
            mid=(a+c)/2; ray=LineString([mid+bk*.5,mid+bk*70]).intersection(p); dp=ray.length if ray.geom_type=='LineString' else max((g_.length for g_ in getattr(ray,'geoms',[])),default=0); nr=int(np.clip(dp/.82,6,rows))
            while nr>5:   # as deep as the space behind the barrier allows
                f=Polygon([a,c,c+bk*nr*.82,a+bk*nr*.82])
                if f.intersection(cp).area<.5: break
                nr-=3
            if nr<=5 or any(f.intersection(u_).area>.22*f.area for u_ in o['used']): continue
            y=float(o['g'].h(*mid)); stand(sc,cell(*a),(a[0],y,a[1]),(c[0],y,c[1]),bk,nr,roof,o['sm']); o['used'].append(f)
def bowls(o,sc):
    """mapped grandstands, drawn along their mapped outline and facing the road (Foro Sol: facing the stadium floor)"""
    tr=o['tr']; o['used']=[]; G=[]
    for e in o['osm']:
        if e['c']=='b' and e.get('k') in('grandstand','stands') and 'r' in e:
            for p in ringof(e):
                if p.area>1000 and tr.near(*np.array(p.exterior.coords).T)[0].min()<45: G.append((e,p))
    foro=[p for e,p in G if o['key']=='mexico' and p.area>5500 and p.centroid.x<-600]; 
    if foro: c=np.array(unary_union(foro).convex_hull.centroid.coords[0]); east=np.array([1.,.06]); ax=lambda m:np.array([c+east*np.clip((q-c)@east,-8,95) for q in m])
    for e,p in G:
        e['c']='gs'; n=len(o['used'])
        if any(p is q for q in foro): bowl(o,sc,p,ax,rows=34,thr=.42,step=18.)
        else:
            j=tr.near(*p.centroid.coords[0])[1][0]; bowl(o,sc,p,lambda m:tr.P[tr.near(m[:,0],m[:,1])[1]],rows=36,roof=p.area>2000,step=36.)
        if len(o['used'])==n: e['c']='b'; e['k']='yes' if e.get('n') else e['k']
        print('stand',e.get('n'),round(p.area),'sections',len(o['used'])-n)
# ---------------------------------------------------------------- circuits
def loft(sc,ob,mat,rings,ys,uv=(30.,28.),capm='Roof'):
    R=np.array(rings); n=R.shape[1]; V=np.zeros((len(ys),n+1,3)); U=np.zeros((len(ys),n+1,2)); 
    for j,(q,y) in enumerate(zip(R,ys)): q=np.vstack([q,q[:1]]); V[j]=np.c_[q[:,0],np.full(n+1,y),q[:,1]]; U[j]=np.c_[np.r_[0,np.cumsum(np.hypot(*np.diff(np.vstack([R[0],R[0][:1]]),axis=0).T))]/uv[0],np.full(n+1,(y-ys[0])/uv[1])]
    F=grid_faces(len(ys),n+1); f=V.reshape(-1,3)[F[len(F)//2]]; nn=np.cross(f[1]-f[0],f[2]-f[0]); c=R[len(ys)//2].mean(0); 
    if nn[0]*(f[0,0]-c[0])+nn[2]*(f[0,2]-c[1])<0: F=F[:,::-1]
    sc.add(ob,mat,V,F,U)
    if np.ptp(R[-1],0).max()>1.: cap(sc,ob,capm,ccw(R[-1]),ys[-1])
def jeddah(o,sc):
    g=o['g']; tr=o['tr']; y=o['seay']; rng=np.random.default_rng(12); sea=o['sea']; spans(o,sc,mat='Facade_BlueGlass'); surface(o,sc,sea.buffer(5.).intersection(box(-9000,-6000,3000,6000)),y,'SeaWater',18.)
    for e in o['osm']:
        if e['c']=='pier' and 'r' in e:
            for p in ringof(e):
                if p.intersection(sea).area<.25*p.area: continue
                r=ccw(p.exterior.coords); strip(sc,'Marina','Concrete',r,y-1.5,y+.95); cap(sc,'Marina','TeakDeck',r,y+.95,4.); o['lmk'].append(p)
    # yachts moored along the mapped pontoons of the Jeddah Yacht Club; the individual boats are generated
    used=[]; pr=[p for e in o['osm'] if e['c']=='pier' and 'r' in e for p in ringof(e) if p.intersection(sea).area>.25*p.area]; U=unary_union(pr); k=0
    for p in pr:
        if p.centroid.y>-1450: continue
        r=np.array(p.exterior.segmentize(9.).coords); 
        for a,b in zip(r[:-1],r[1:]):
            l=np.hypot(*(b-a)); 
            if l<5: continue
            t=(b-a)/l; m=(a+b)/2; n=np.array([t[1],-t[0]]); n=n if not p.contains(Point(m+n*1.)) else -n; L=float(rng.choice([9,11,13,16,20,24])); c=m+n*(.8+L*.03); f=LineString([c+n*(L*.13+.2),c+n*L]).buffer(L*.13)
            if not sea.contains(f) or f.intersects(U) or any(f.intersects(q) for q in used): continue
            MC.yacht(sc,f'Yachts_c{cell(*c)}_LOD0',f'Yachts_c{cell(*c)}_LOD1',c,n,L,rng,y=y); used.append(f); k+=1
    for e in o['osm']:
        if e['c']!='special': continue
        p=ringof(e)[0]; c=np.array(p.centroid.coords[0]); y0=float(g.h(*c)); 
        if e['n']=='Sail Tower':   # completed 2021, 264.7 m (CVU); sail curve simplified over the mapped plan position
            q=np.array(p.minimum_rotated_rectangle.exterior.coords)[:4]; a,b=q[1]-q[0],q[2]-q[1]; a,b=(a,b) if np.hypot(*a)>np.hypot(*b) else (b,a); u=a/np.hypot(*a); v=np.array([-u[1],u[0]]); H=264.7; ys=np.r_[np.linspace(0,.97,26),1.]; R=[]
            for t in ys: w=46*(1-.10*t)*math.sqrt(max(1-(max(t-.12,0)/.9)**2.3,.0008)); d_=19*(1-.45*t); th=np.linspace(0,2*np.pi,28,endpoint=False); R.append(c+u*((np.cos(th)*w/2+w/2-22)[:,None])+v*((np.sin(th)*d_/2)[:,None]))
            loft(sc,'SailTower','Facade_BlueGlass',R,y0-1+ys*H); r=ccw(simp(p,1.)); facade(sc,'SailTower','Facade_HotelWhite',r,y0-1.5,y0+13,3.8,3.5); cap(sc,'SailTower','Roof',r,y0+13); sc.box('SailTower','LightRed',(c[0]-22+0,y0+H-1,c[1]),(.6,.6,.6)); o['lmk'].append(p)
        else:   # unfinished concrete frame: construction is on hold, built height is not published, so this is a plain low frame
            r=ccw(simp(p,1.)); b=p.bounds; ob='UnfinishedTower'
            for h in np.arange(0,29,4.1): cap(sc,ob,'Concrete',r,y0+h+.35); strip(sc,ob,'Concrete',r,y0+h-(1.5 if h==0 else 0),y0+h+.35); v,f=poly_tri([r]); V=np.c_[v[:,0],np.full(len(v),y0+h),v[:,1]]; F=f if np.cross(V[f[0,1]]-V[f[0,0]],V[f[0,2]]-V[f[0,0]])[1]<0 else f[:,::-1]; sc.add(ob,'Concrete',V,F,v/4)
            q=p.buffer(-1.2)
            for x in np.arange(b[0],b[2],7.):
                for z in np.arange(b[1],b[3],7.):
                    if q.contains(Point(x,z)): sc.box(ob,'Concrete',(x,y0-1,z),(.8,30.2,.8),0,uvm=3)
            sc.box(ob,'Concrete',(c[0],y0-1,c[1]),(12,36,12),0,uvm=3); o['lmk'].append(p.buffer(2))
    bridges(o,sc,(1959,3571,5865)); print('yachts',k)
def flag(o,sc,c,H,bands,w=18.,name='FlagPole'):
    y=float(o['g'].h(*c)); sc.tube(name,'Metal_White',(c[0],y-1,c[1]),(c[0],y+H,c[1]),.42,.18,n=12); sc.box(name,'Concrete',(c[0],y-1,c[1]),(3,1.4,3),0); t=np.linspace(0,1,17); h=w*2/3; q=0.
    for m,f in bands:
        a,b=y+H-1-h*q,y+H-1-h*(q+f); q+=f; X=np.c_[c[0]+.3+t*w*.62+np.sin(t*9)*.8*t,c[1]+t*w*.72-np.sin(t*9)*.8*t]; V=np.stack([np.c_[X[:,0],b-t*1.2,X[:,1]],np.c_[X[:,0],a-t*1.2,X[:,1]]],1); F=grid_faces(17,2); U=np.zeros((17,2,2)); sc.add(name,m,V,F,U); sc.add(name,m,V,F[:,::-1],U)
    o['lmk'].append(Point(c).buffer(3))
def madrid(o,sc):
    tr=o['tr']; spans(o,sc)
    for s in(470,490,450,520,430):   # 54 m Spanish flag at Turn 3 (opened June 2026); exact spot approximate
        for sg in(-1,1):
            i=tr.idx(s); q=int(sg>0); p=tr.at(i,sg*(o['B'][q][i]+16))[[0,2]]
            if not Point(p).buffer(4).intersects(unary_union(o['bpoly']+o['used']+[MC.corr(o,2.),LineString(o['p']).buffer(9)])): flag(o,sc,p,54.,(('FlagRed',.25),('FlagYellow',.5),('FlagRed',.25)),21.); break
        else: continue
        break
    bridges(o,sc,(3966,))
def zandvoort(o,sc):
    spans(o,sc); surface(o,sc,o['sea'].buffer(6.).intersection(box(-9000,-6000,3000,6000)),o['seay'],'SeaWater',18.)
def hungaroring(o,sc): spans(o,sc); bridges(o,sc,(60,699))
def mexico(o,sc):
    import landmarks as LM
    tr=o['tr']; g=o['g']
    spans(o,sc,clear=6.6,H=4.)
    for e in o['osm']:
        if e['c']!='special': continue
        p=max(ringof(e),key=lambda a:a.area); c=np.array(p.centroid.coords[0]); y=float(g.h(*c))
        if e['n']=='Palacio de los Deportes':   # copper-clad dome on the mapped outline; rise estimated
            R=math.sqrt(p.area/math.pi)*.93; ob='PalacioDeportes'; h=30.; Rs=(R*R+h*h)/(2*h); pr=[(R,7.)]+[(R*math.cos(t)**1.,7+math.sqrt(max(Rs*Rs-(R*math.cos(t))**2,0))-(Rs-h)) for t in np.linspace(0,math.pi/2,15)]; pr[-1]=(.01,pr[-1][1]); LM.revolve(sc,ob,'Copper',(c[0],y,c[1]),pr,n=72,ul=9.,flip=True); LM.revolve(sc,ob,'Concrete',(c[0],y,c[1]),[(R*.95,-1.5),(R*.95,7.)],n=72,flip=True); LM.revolve(sc,ob,'Concrete',(c[0],y,c[1]),[(R*.95,6.6),(R*1.03,6.6),(R*1.03,8.),(R*.99,8.3)],n=72,flip=True)
            for a in np.linspace(0,2*np.pi,24,endpoint=False): d=np.array([math.cos(a),math.sin(a)]); sc.tube(ob,'Concrete',B3(c+d*R*1.13,y-1.5),B3(c+d*R*1.0,y+7.4),.9,.6,n=8)
            for a in np.linspace(0,2*np.pi,36,endpoint=False):
                L=[(c[0]+math.cos(a)*r_*1.003,y+h_+.25,c[1]+math.sin(a)*r_*1.003) for r_,h_ in pr[1:-1]]; [sc.tube(ob,'Copper',a_,b_,.35,n=4) for a_,b_ in zip(L[:-1],L[1:])]
            o['lmk'].append(p.buffer(6))
        else:   # Estadio Alfredo Harp Helu: white trident roof on the mapped roof outline, height estimated
            ob='BaseballRoof'; q=p.simplify(1.2); r=ccw(q.exterior.coords); field=np.array([470.,-95.]); hh=lambda v:y+17+np.clip(np.hypot(*(v-field).T)/150,0,1)*11; v,f=poly_tri([r]); V=np.c_[v[:,0],hh(v),v[:,1]]; F=f if np.cross(V[f[0,1]]-V[f[0,0]],V[f[0,2]]-V[f[0,0]])[1]>0 else f[:,::-1]; sc.add(ob,'Metal_White',V+[0,1.,0],F,v/9); sc.add(ob,'Metal_White',V,F[:,::-1],v/9); strip(sc,ob,'Metal_White',r,hh(r),hh(r)+1.)
            inn=q.buffer(-4); rr=np.array(max(pol(inn),key=lambda a:a.area).exterior.segmentize(16.).coords)[::2]; [sc.tube(ob,'Metal_Dark',(a[0],float(g.hl(*a)[0])-1.,a[1]),(a[0],float(hh(a[None])[0]),a[1]),.42,n=10) for a in rr if tr.near(*a)[0][0]>o['B'][0].max()*0+14]
    bridges(o,sc,(445,833,1510,1816,3998))

def pit_outer(o,sc,col):
    tr=o['tr']; p=o['p']; n=len(p); t=np.gradient(p,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True); nr=np.c_[-t[:,1],t[:,0]]; nr*=np.sign((nr*tr.Rt[o['pi']]).sum(1))[:,None]*o['pitside']; w=o['pitW']; sg=[]
    for v,f in col:
        q=v[:,[0,2]]; e=np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]); e=np.unique(np.sort(e,1),axis=0); m=np.hypot(*(q[e[:,0]]-q[e[:,1]]).T)>.15; sg.append(np.stack([q[e[m,0]],q[e[m,1]]],1))
    T=shapely.STRtree(shapely.linestrings(np.vstack(sg))); need=np.zeros(n,bool); lo,hi=o.get('box',(0,0))
    for i in range(n):
        if lo-2<=i<=hi+2 or abs(o['pd'][i])<tr.W[0]+w-1.: continue
        need[i]=not len(T.query(LineString([p[i]+nr[i]*(w-.2),p[i]+nr[i]*(w+15.)]),predicate='intersects'))
    need=maximum_filter1d(need.astype(int),5)>0; d,_,_=tr.near(*(p+nr*(w+1.5)).T); need&=(d>tr.W[0]+2.5)&(np.abs(o['pd'])>tr.W[0]+w-1.); i=0; tot=0
    while i<n:
        if not need[i]: i+=1; continue
        j=i
        while j+1<n and need[j+1]: j+=1
        if j-i>=2:
            q=np.arange(i,j+1); A=np.zeros((len(q),4,3)); s=q*2.
            for k,(dd,hh) in enumerate([(w+1.3,-.25),(w+1.3,1.0),(w+1.65,1.0),(w+1.65,-1.2)]): x=p[q]+nr[q]*dd; A[:,k]=np.c_[x[:,0],o['py'][q]+hh,x[:,1]]
            U=np.zeros((len(q),4,2)); U[...,0]=np.array([0,1.25,1.6,3.])/3; U[...,1]=s[:,None]/3; F=grid_faces(len(q),4); sc.add('Walls_pit','Concrete',A,F,U); sc.add('Walls_pit','Concrete',A,F[:,::-1],U); col.append((A[:,:2].reshape(-1,3),grid_faces(len(q),2))); tot+=j-i
        i=j+1
    print('pit outer wall added m',tot*2)
def tidy_walls(o):
    if o['key']=='madrid':   # tight left at 4.5 km: hold the inner wall at the apex instead of letting it fold back
        tr=o['tr']; b=o['B'][0]; k=tr.rng(4500,4556)%tr.n; b[k]=np.minimum(b[k],7.4); 
        for j in range(1,40): b=np.minimum(b,np.minimum(np.roll(b,j),np.roll(b,-j))+np.maximum(j*tr.ds-4,0)*.3)
        o['B'][0]=b
