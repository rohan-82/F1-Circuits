from world import *
def ll(o,lat,lon): T=o['T']; return np.array([(lon-T['lon'])*111320*math.cos(math.radians(T['lat'])),-(lat-T['lat'])*110950])+o['off']
def pfind(o,name): return [p for e in o['osm'] if e.get('n')==name and 'r' in e for p in polys(e)]
def disc(c,r,n=24): a=np.linspace(0,2*np.pi,n,endpoint=False); return Polygon(np.c_[c[0]+np.cos(a)*r,c[1]+np.sin(a)*r])
def revolve(sc,ob,mat,c,prof,n=64,ul=6.,flip=False,a0=0,a1=2*math.pi,sq=None):
    """prof [(r,y)], c=(x,y,z). sq=(ax,az,p) superellipse scaling"""
    a=np.linspace(a0,a1,n+1); V=np.zeros((n+1,len(prof),3)); cs,sn=np.cos(a),np.sin(a)
    if sq: k=(np.abs(cs)**sq[2]+np.abs(sn)**sq[2])**(-1/sq[2]); cs,sn=cs*k*sq[0],sn*k*sq[1]
    U=np.zeros((n+1,len(prof),2)); acc=0
    for j,(r,y) in enumerate(prof):
        if j: acc+=math.hypot(r-prof[j-1][0],y-prof[j-1][1])
        V[:,j]=np.c_[c[0]+cs*r,np.full(n+1,c[1]+y),c[2]+sn*r]; U[:,j,0]=a*max(p[0] for p in prof)/ul; U[:,j,1]=acc/ul
    F=grid_faces(n+1,len(prof)); sc.add(ob,mat,V,F[:,::-1] if flip else F,U)
def lasvegas(o,sc):
    tr=o['tr']; g=o['g']; S=pfind(o,'Sphere')[0]; c=np.array(S.centroid.coords[0]); y=float(g.h(*c)); R=78.5; H=112.; cy=H-R; d,i,_=tr.near(*c); o['sphere']=dict(centre=[float(c[0]),y,float(c[1])],track_distance=float(d[0]),footprint_w=float(math.sqrt(S.area*4/math.pi)))
    v=tr.P[tr.idx(1150)]-c; ph=math.atan2(v[1],v[0])   # one copy of the lettering looks straight down Koval Lane at the cars
    for lod,(nu,nv) in((0,(144,72)),(1,(48,24))):
        lat=np.linspace(math.asin(-(cy-4)/R),math.pi/2,nv+1); a=np.linspace(0,2*np.pi,nu+1); V=np.zeros((nu+1,nv+1,3)); U=np.zeros((nu+1,nv+1,2))
        for j,l in enumerate(lat): V[:,j]=np.c_[c[0]+np.cos(a)*R*math.cos(l),np.full(nu+1,y+cy+R*math.sin(l)),c[1]+np.sin(a)*R*math.cos(l)]; U[:,j,0]=.5-(a-ph)/(2*np.pi); U[:,j,1]=.5+l/np.pi
        F=grid_faces(nu+1,nv+1); sc.add(f'Sphere_LOD{lod}','SphereLED',V,F,U)
    revolve(sc,'SphereBase','Concrete',(c[0],y,c[1]),[(80,-3),(80,3.4),(74,3.8)],72); revolve(sc,'SphereBase','NeonAmber',(c[0],y,c[1]),[(80.05,2.6),(80.05,2.95)],72)
    for k in range(48): t=k*2*np.pi/48; r=72.; sc.tube('SphereBase','Metal_Dark',(c[0]+math.cos(t)*78,y+3.4,c[1]+math.sin(t)*78),(c[0]+math.cos(t)*70.6,y+6,c[1]+math.sin(t)*70.6),.35,n=6)
    # half-scale Eiffel Tower, 165 m, on its mapped footprint
    e=pfind(o,'Eiffel Tower'); 
    if e:
        c=np.array(max(e,key=lambda p:p.area).centroid.coords[0]); y=float(g.h(*c)); lv=np.array([0,10,20,29,40,58,75,95,120,146,156]); hw=np.array([31,25.5,21,17.8,13.8,9.6,7,4.9,3.1,1.9,1.5])*1.; leg=np.array([7,6,5.2,4.8,4.2,3.2,2.6,0,0,0,0]); rot=math.radians(2); cr,sr=math.cos(rot),math.sin(rot); X=lambda a,b,h:np.array([c[0]+a*cr-b*sr,y+h,c[1]+a*sr+b*cr])
        for j in range(len(lv)-1):
            for sx in(-1,1):
                for sz in(-1,1):
                    P0=[(sx*(hw[j]-u*leg[j]),sz*(hw[j]-w*leg[j])) for u,w in((0,0),(1,0),(1,1),(0,1))]; P1=[(sx*(hw[j+1]-u*leg[j+1]),sz*(hw[j+1]-w*leg[j+1])) for u,w in((0,0),(1,0),(1,1),(0,1))]
                    q=range(4) if leg[j]>0 else [0]
                    for k in q: sc.tube('EiffelTower','Copper',X(*P0[k],lv[j]),X(*P1[k],lv[j+1]),.42 if j<6 else .3,n=5); 
                    if leg[j]>0:
                        for k in range(4): m=(k+1)%4; sc.tube('EiffelTower','Copper',X(*P0[k],lv[j]),X(*P1[m],lv[j+1]),.2,n=4); sc.tube('EiffelTower','Copper',X(*P0[m],lv[j]),X(*P1[k],lv[j+1]),.2,n=4)
                    sc.tube('EiffelTower','NeonAmber',X(sx*(hw[j]+.35),sz*(hw[j]+.35),lv[j]),X(sx*(hw[j+1]+.35),sz*(hw[j+1]+.35),lv[j+1]),.16,n=4)
            if leg[j]==0:
                for a,b in(((-1,-1),(1,-1)),((1,-1),(1,1)),((1,1),(-1,1)),((-1,1),(-1,-1))): sc.tube('EiffelTower','Copper',X(a[0]*hw[j],a[1]*hw[j],lv[j]),X(b[0]*hw[j+1],b[1]*hw[j+1],lv[j+1]),.18,n=4); sc.tube('EiffelTower','Copper',X(b[0]*hw[j],b[1]*hw[j],lv[j]),X(a[0]*hw[j+1],a[1]*hw[j+1],lv[j+1]),.18,n=4)
        for h,w in((29,20),(58,11.5),(146,3.6)): sc.box('EiffelTower','Copper',X(0,0,h),(2*w,2.4,2*w),rot,bottom=True); sc.box('EiffelTower','NeonAmber',X(0,0,h+2.4),(2*w+.4,.3,2*w+.4),rot)
        for s_ in range(4):   # base arches
            for k in range(14):
                f=lambda k:(-17+34*k/14,6+20*math.sin(math.pi*k/14)); a,b=f(k),f(k+1); pr=[(lambda u:(u,24)),(lambda u:(u,-24)),(lambda u:(24,u)),(lambda u:(-24,u))][s_]; sc.tube('EiffelTower','Copper',X(*pr(a[0]),a[1]),X(*pr(b[0]),b[1]),.45,n=5)
        sc.tube('EiffelTower','Copper',X(0,0,148),X(0,0,165),.5,.1,n=6); o['lmk'].append(disc(c,30))
    c=ll(o,36.1176,-115.1683); y=float(g.h(*c)); R=79.2; hy=88.4; wy=math.radians(88); u=np.array([math.cos(wy),0,math.sin(wy)]); w=np.array([-u[2],0,u[0]]); C=np.array([c[0],y+hy,c[1]]); n=56; ob='HighRoller'
    pt=lambda t,r,e=0:C+u*math.cos(t)*r+np.array([0,math.sin(t)*r,0])+w*e
    for k in range(n):
        a,b=k*2*np.pi/n,(k+1)*2*np.pi/n; 
        for e in(-1.6,1.6): sc.tube(ob,'Metal_White',pt(a,R-2,e),pt(b,R-2,e),.55,n=6)
        sc.tube(ob,'NeonPink' if (k//7)%2 else 'NeonCyan',pt(a,R-2.8,0),pt(b,R-2.8,0),.42,n=6); sc.tube(ob,'Metal_White',pt(a,R-2,-1.6),pt(a,R-2,1.6),.2,n=4)
        sc.tube(ob,'Metal_Galv',pt(a,2,(-1)**k*4),pt(a,R-2,0),.07,n=4)
        if k%2==0:   # 28 cabins
            q=pt(a,R+3.4,0); sc.tube(ob,'Metal_Dark',pt(a,R-2,0),q,.3,n=5)
            for j in range(4): h0,h1=[-math.pi/2+math.pi*z/4 for z in(j,j+1)]; sc.tube(ob,'CabinGlass',q+[0,3.3*math.sin(h0),0],q+[0,3.3*math.sin(h1),0],3.3*max(.05,math.cos(h0)),3.3*max(.05,math.cos(h1)),n=12)
    sc.tube(ob,'Metal_White',C-w*9,C+w*9,2.1,n=16)
    for sg in(-1,1):
        for f in(-1,1): sc.tube(ob,'Metal_White',C+w*sg*8,np.array([c[0],y-1,c[1]])+u*f*31+w*sg*14,1.6,1.9,n=10)
    o['lmk'].append(disc(c,34)); W=[(e,p) for e in o['osm'] if e['c']=='water' for p in polys(e)]; b=ll(o,36.1126,-115.1743); L=max((p for e,p in W if p.distance(Point(b))<140),key=lambda p:p.area,default=None)
    if L is not None:   # Bellagio fountains
        c=np.array(L.centroid.coords[0]); y=float(g.h(*np.array(L.exterior.coords).T).min())+.15
        for k in range(46):
            t=k/46*2*np.pi; r=1 if k%2 else .62; p=c+np.array([math.cos(t)*62*r,math.sin(t)*26*r]); 
            if L.contains(Point(p)): h=18+16*abs(math.sin(t*3)); sc.tube('Fountains','FountainMist',(p[0],y,p[1]),(p[0],y+h,p[1]),.35,.9,n=7); sc.tube('Fountains','FountainMist',(p[0],y+h*.7,p[1]),(p[0],y+h*1.12,p[1]),1.0,.15,n=7)
def cota(o,sc):
    g=o['g']; c=o.get('towerpos',ll(o,30.1342,-97.6379)); d=o['tr'].near(*c)[0][0]; y=float(g.h(*c)); o['tower']=dict(centre=c.tolist(),track_distance=float(d)); ob='ObservationTower'; H=70.
    am=pfind(o,'Germania Insurance Amphitheater'); tgt=np.array(am[0].centroid.coords[0]) if am else c+[-40,0]; f=(tgt-c)/np.hypot(*(tgt-c)); s=np.array([-f[1],f[0]]); X=lambda a,b,h:np.array([c[0]+f[0]*a+s[0]*b,y+h,c[1]+f[1]*a+s[1]*b])
    for a,b in((-1.6,-1.6),(1.6,-1.6),(1.6,1.6),(-1.6,1.6)): sc.tube(ob,'Metal_White',X(a,b,-1),X(a,b,H+3),.22,n=8)
    sc.box(ob,'Facade_BlueGlass',X(0,0,0),(2.9,H+3,2.9),math.atan2(f[1],f[0]),uvm=14)
    prev=None
    for k in range(0,360):   # double-helix stair
        t=k*2*np.pi/28; h=k*H/360; q=[X(math.cos(t+m)*4.4,math.sin(t+m)*4.4,h) for m in(0,math.pi)]; 
        if prev: [sc.tube(ob,'Metal_White',a_,b_,.16,n=4) for a_,b_ in zip(prev,q)]; [sc.tube(ob,'Metal_Galv',a_+[0,1.1,0],b_+[0,1.1,0],.04,n=3) for a_,b_ in zip(prev,q)]
        if k%2==0: [sc.box(ob,'Metal_Galv',(X(0,0,h)+z)/2-[0,(z-X(0,0,h))[1]/2,0]+(z-X(0,0,h))*.12,(3.0,.08,1.),math.atan2((z-X(0,0,h))[2],(z-X(0,0,h))[0]),bottom=True) for z in q]
        prev=q
    N=18  # red steel veil: vertical tubes that sweep out into the stage canopy
    for i in range(N):
        b=(i-(N-1)/2)*.72; P=[X(-5.2+0*abs(b),b,0),X(-5.4,b,H*.55),X(-5.2,b,H+2),X(-3.6,b,H+6.4),X(.5,b*.95,H+7.6),X(4.4,b*.95,H+5.8),X(5.8,b,H-1),X(6.0,b,40),X(6.8,b*1.1,24),X(10,b*1.5,15.5),X(18,b*2.4,12.6),X(30,b*3.4,12.4),X(44,b*4.1,14.0)]
        for a_,b_ in zip(P[:-1],P[1:]): sc.tube(ob,'Metal_Red',a_,b_,.16,n=6)
    sc.box(ob,'Metal_White',X(0,0,H),(10.5,.4,9),math.atan2(f[1],f[0]),bottom=True); sc.box(ob,'BlueGlassRail',X(0,0,H+.4),(10.4,1.2,8.9),math.atan2(f[1],f[0]))
    o['lmk']+= [disc(c,16),LineString([c,c+f*46]).buffer(24)]
def miami(o,sc):
    g=o['g']; tr=o['tr']; S=[p for e in o['osm'] if e.get('k')=='stadium' for p in polys(e)]; P=max(S,key=lambda p:p.area); c=np.array(P.centroid.coords[0]); y=float(g.h(*c)); mr=np.array(P.minimum_rotated_rectangle.exterior.coords)[:4]; e1,e2=mr[1]-mr[0],mr[2]-mr[1]; a,b=np.hypot(*e1)/2,np.hypot(*e2)/2; yaw=math.atan2(e1[1],e1[0]); o['stadium']=dict(centre=c.tolist(),half=[float(a),float(b)],track_distance=float(tr.near(*c)[0][0])); ob='HardRockStadium'
    ca,sa=math.cos(yaw),math.sin(yaw); n0=len(sc.p); keys=set(sc.p); sq=(a*.86,b*.86,4.); C=(0,0,0); T=Scene()
    revolve(T,ob,'Concrete',C,[(1.0,-1.5),(1.0,4.5)],96,ul=.05,sq=sq); revolve(T,ob,'Facade_Pit',C,[(1.0,4.5),(1.0,18)],96,ul=.12,sq=sq); revolve(T,ob,'Metal_White',C,[(1.0,18),(1.03,20),(1.03,24),(1.0,25.5)],96,ul=.05,sq=sq)
    k=16
    for (r0,r1,h0,h1,rows) in((.47,.70,2,11,12),(.70,.80,14,18.5,6),(.80,.985,21,36,14)):
        for j in range(rows):
            f0,f1=j/rows,(j+1)/rows; ra,rb=r0+(r1-r0)*f0,r0+(r1-r0)*f1; ha,hb=h0+(h1-h0)*f0,h0+(h1-h0)*f1; revolve(T,ob,'Teal',C,[(ra,ha),(rb,ha),(rb,hb)],96,ul=.1,flip=True,sq=sq)
        revolve(T,ob,'Concrete',C,[(r0,h0-1.6),(r0,h0)],96,ul=.1,flip=True,sq=sq)
    revolve(T,ob,'Metal_White',C,[(.985,36),(1.0,36.2),(1.0,25.5)],96,ul=.1,sq=sq)
    v=[]; 
    A_,B_=a*.99,b*.99; hx,hz=A_*.40,B_*.27   # square white canopy with a rectangular opening
    for (x0,x1,z0,z1) in((-A_,A_,-B_,-hz),(-A_,A_,hz,B_),(-A_,-hx,-hz,hz),(hx,A_,-hz,hz)):
        for y_,rv in((44.6,0),(42.9,1)): V=[(x0,y_,z1),(x1,y_,z1),(x1,y_,z0),(x0,y_,z0)]; T.quad(ob,'Metal_White',*(V[::-1] if rv else V))
    for (p,q) in(((-A_,-B_),(A_,-B_)),((A_,-B_),(A_,B_)),((A_,B_),(-A_,B_)),((-A_,B_),(-A_,-B_)),((-hx,-hz),(-hx,hz)),((-hx,hz),(hx,hz)),((hx,hz),(hx,-hz)),((hx,-hz),(-hx,-hz))):
        V=[(p[0],42.9,p[1]),(q[0],42.9,q[1]),(q[0],44.9,q[1]),(p[0],44.9,p[1])]; T.quad(ob,'Metal_White',*V); T.quad(ob,'Metal_White',*V[::-1])
    T.quad(ob,'Grass_Green',(-60,.3,-33),(-60,.3,33),(60,.3,33),(60,.3,-33),((0,0),(0,20),(36,20),(36,0)))
    for sx in(-1,1):
        for sz in(-1,1):   # four corner masts + stays
            m=np.array([sx*a*.60,0,sz*b*.62]); T.tube(ob,'Metal_White',m+[0,20,0],m+[0,104,0],2.1,.4,n=10); 
            for q in((.42,.95),(.95,.35),(.42,.30),(.97,.97),(.97,.65)): T.tube(ob,'Metal_Galv',m+[0,96,0],np.array([sx*a*q[0],44.6,sz*b*q[1]]),.2,n=5)
    for (ob_,mat),l in T.p.items():
        for V,F,U in l: Q=V.copy(); Q[:,0]=c[0]+V[:,0]*ca-V[:,2]*sa; Q[:,2]=c[1]+V[:,0]*sa+V[:,2]*ca; Q[:,1]+=y; sc.add(ob_,mat,Q,F,U)
    o['lmk'].append(P.buffer(6))
    # decorative marina at T6-T8: nearest clear plot to the published position (approximate)
    c0=ll(o,25.9580,-80.2335); best=None
    for r in range(0,170,8):
        for t in np.arange(0,6.28,.5):
            q=c0+np.array([math.cos(t),math.sin(t)])*r; R=Polygon([q+[-34,-17],q+[34,-17],q+[34,17],q+[-34,17]]); z=np.array(R.exterior.coords); z=np.vstack([z,(z[:-1]+z[1:])/2]); d,i,off=tr.near(z[:,0],z[:,1])
            if (d>np.array([o['B'][int(k>0)][j] for k,j in zip(off,i)])+3).all() and not R.intersects(P) and not any(R.intersects(u) for u in o['used']): best=q; break
        if best is not None: break
    if best is not None:
        q=best; X,Z=np.meshgrid(np.linspace(q[0]-34,q[0]+34,9),np.linspace(q[1]-17,q[1]+17,5)); y=float(g.h(X.ravel(),Z.ravel()).max())+.35; o['marina']=q.tolist(); sc.box('Marina','ConcreteFloor',(q[0],y-1.6,q[1]),(74,1.5,40),0); sc.quad('Marina','MarinaWater',(q[0]-34,y+.0,q[1]+17),(q[0]+34,y,q[1]+17),(q[0]+34,y,q[1]-17),(q[0]-34,y,q[1]-17),((0,0),(6,0),(6,3),(0,3)))
        sc.box('Marina','Bark',(q[0],y-.2,q[1]),(66,.6,2.6),0)
        for k in range(10):
            sd=1 if k%2 else -1; x=q[0]-27+(k//2)*13.5; yacht(sc,'Marina',(x,y,q[1]+sd*9.2),13.+(k%3)*1.,-sd*math.pi/2)
        o['lmk'].append(Polygon([q+[-38,-22],q+[38,-22],q+[38,22],q+[-38,22]]))
def yacht(sc,ob,p,L,yaw):
    c,s=math.cos(yaw),math.sin(yaw); X=lambda a,b,h:np.array([p[0]+a*c-b*s,p[1]+h,p[2]+a*s+b*c]); st=np.array([-.5,-.2,.1,.35,.5])*L; w=np.array([.13,.15,.145,.09,.004])*L; V=[];U=[]
    for a,b in zip(st,w): V+=[X(a,-b,1.7),X(a*.97,-b*.7,-.1),X(a*.97,b*.7,-.1),X(a,b,1.7)]; U+=[(a,0),(a,1),(a,2),(a,3)]
    F=grid_faces(5,4); sc.add(ob,'Metal_White',V,F,U); sc.add(ob,'Metal_White',V,F[:,::-1],U); sc.add(ob,'Bark',[v for i in range(5) for v in(V[i*4]-[0,.12,0],V[i*4+3]-[0,.12,0])],grid_faces(5,2),[(a/3,b) for a in st for b in(0,1)],up=True); sc.quad(ob,'Metal_White',V[3],V[0],V[1],V[2])
    sc.box(ob,'Metal_White',X(-.06*L,0,1.6),(.46*L,1.7,.2*L),yaw); sc.box(ob,'Facade_BlueGlass',X(-.04*L,0,2.1),(.47*L,.8,.206*L),yaw,uvm=9); sc.box(ob,'Metal_White',X(-.12*L,0,3.3),(.3*L,1.2,.15*L),yaw); sc.tube(ob,'Metal_White',X(-.2*L,0,4.4),X(-.24*L,0,6.4),.06,n=5)
def buddh(o,sc):
    g=o['g']; tr=o['tr']; rng=np.random.default_rng(4); n=0   # half-built residential towers of the Yamuna Expressway belt: placed generically, not surveyed
    for k in range(400):
        t=rng.uniform(0,6.28); r=rng.uniform(1150,2100); x,z=math.cos(t)*r,math.sin(t)*r
        if tr.near(x,z)[0][0]<520 or math.sin(t*3+1)<.35: continue
        y=float(g.base(np.array(x),np.array(z)))+g.far; h=rng.uniform(38,78); sc.box('Skyline','Facade_HotelWhite' if k%3 else 'Concrete',(x,y-12,z),(rng.uniform(22,34),h+10,rng.uniform(16,22)),rng.uniform(0,.3),uvm=30); n+=1
        if n>60: break
    i=tr.idx(70); sg=-o['pitside']; q=int(sg>0); 
    p=tr.at(tr.idx(150),sg*(o['B'][q][tr.idx(150)]+30)); y=float(g.h(p[0],p[2])); sc.tube('FlagIndia','Metal_White',(p[0],y-1,p[2]),(p[0],y+44,p[2]),.35,.16,n=10); T=np.array([tr.T[i][0],0,tr.T[i][1]]); 
    for j,m in enumerate(('Orange','PaintWhite','FlagGreen')):
        for a in range(8): f=lambda a:np.array([p[0],y+43.4-j*2.6,p[2]])+T*a*1.5+np.array([-T[2],0,T[0]])*.5*math.sin(a*1.1)-[0,a*.12,0]; A,B=f(a),f(a+1); V=[A,B,B-[0,2.6,0],A-[0,2.6,0]]; sc.quad('FlagIndia',m,*V); sc.quad('FlagIndia',m,*V[::-1])
def montreal(o,sc):
    e=pfind(o,'Biosphère')
    if e:
        c=np.array(e[0].centroid.coords[0]); y=float(o['g'].h(*c)); R=38.; import itertools; ph=(1+5**.5)/2; v=[np.array(q,float) for q in [(0,a,b*ph) for a in(1,-1) for b in(1,-1)]+[(a,b*ph,0) for a in(1,-1) for b in(1,-1)]+[(b*ph,0,a) for a in(1,-1) for b in(1,-1)]]; v=[q/np.linalg.norm(q) for q in v]; f=[t for t in itertools.combinations(range(12),3) if all(abs(np.linalg.norm(v[a]-v[b])-1.0515)<.01 for a,b in itertools.combinations(t,2))]; E=set(); N=8
        for t in f:
            A,B,C=[v[i] for i in t]; P={}
            for i in range(N+1):
                for j in range(N+1-i): q=A*(N-i-j)/N+B*i/N+C*j/N; P[i,j]=q/np.linalg.norm(q)
            for (i,j),q in P.items():
                for d in((1,0),(0,1),(1,-1)):
                    k=(i+d[0],j+d[1])
                    if k in P: E.add(tuple(sorted((tuple(np.round(q,4)),tuple(np.round(P[k],4))))))
        for a,b in E:
            a,b=np.array(a),np.array(b)
            if min(a[1],b[1])>-.62: sc.tube('Biosphere','Metal_White',(c[0]+a[0]*R,y+24+a[1]*R,c[1]+a[2]*R),(c[0]+b[0]*R,y+24+b[1]*R,c[1]+b[2]*R),.17,n=4)
def baku(o,sc):
    g=o['g']; tr=o['tr']
    # Maiden Tower: mapped position, published height 29.5 m, 16.5 m diameter, with the solid buttress; surface courses simplified
    e=pfind(o,'Qız Qalası')
    if e:
        c=np.array(e[0].centroid.coords[0]); y=float(g.h(*c)); ob='MaidenTower'; H=29.5; o['lmk'].append(Polygon([(c[0]+11*math.cos(t),c[1]+11*math.sin(t)) for t in np.linspace(0,6.28,20)[:-1]]))
        sc.tube(ob,'OldStone',(c[0],y-1.5,c[1]),(c[0],y+H,c[1]),8.4,8.0,n=40)
        for k in range(1,14): yy=y+k*2.1; sc.tube(ob,'OldStoneDark',(c[0],yy,c[1]),(c[0],yy+.32,c[1]),8.47-.03*k,n=40)
        a=math.atan2(*(tr.P[tr.near(np.array([c[0]]),np.array([c[1]]))[1][0]]-c)[::-1])+2.2; d=np.array([math.cos(a),math.sin(a)]); m=c+d*9.; sc.box(ob,'OldStone',(m[0],y-1,m[1]),(13,H-.4,5.2),a)
    # Flame Towers: mapped footprints and mapped heights; flame profile simplified
    if e:
        for (nm_,H,tw) in(('Tower 1',182,.3),('Tower 2',165,2.4),('Tower 3',161,4.5)):
            f_=pfind(o,nm_)
            if not f_: continue
            x,z=f_[0].centroid.coords[0]; y=float(g.h(x,z)); ob='FlameTowers'; lv=np.linspace(0,1,34); n=36; V=np.zeros((len(lv),n+1,3)); U=np.zeros((len(lv),n+1,2)); t=np.linspace(0,2*math.pi,n+1); dv=np.array([math.cos(tw),math.sin(tw)]); pv=np.array([-dv[1],dv[0]])
            for i,u in enumerate(lv):
                w=(1+.42*math.sin(min(u*1.9,1.)*math.pi*.5)*1.)*(1-max(0,(u-.42)/.58)**1.75)*.78+.004; sh=11*max(0,u-.35)**1.6; xy=np.c_[np.cos(t)*24*w,np.sin(t)*17*w]; V[i]=np.c_[x+xy[:,0]*dv[0]+xy[:,1]*pv[0]+dv[0]*sh,np.full(n+1,y-3+u*(H+3)),z+xy[:,0]*dv[1]+xy[:,1]*pv[1]+dv[1]*sh]; U[i]=np.c_[t/6.283*4,np.full(n+1,u*H/32)]
            F=grid_faces(len(lv),n+1); a_=V.reshape(-1,3)[F[0]] ; nn=np.cross(a_[1]-a_[0],a_[2]-a_[0]); out=(a_.mean(0)-[x,0,z])*[1,0,1]; F=F if nn@out>0 else F[:,::-1]; sc.add(ob,'Facade_BlueGlass',V,F,U)
            o.setdefault('extra_l',{})['flame_%d'%H]=[round(x),round(y),round(z)]
from five import jeddah,madrid,zandvoort,hungaroring,mexico
def interlagos(o,sc): pass

def monaco(o,sc):
    import monaco as MC; MC.dressing(o,sc)
