import sys, pickle, os, xml.etree.ElementTree as ET
from geo import *
CF={
 'cota':dict(src='us-2012',name='Circuit of the Americas',short='Austin',country='USA',gp='United States Grand Prix',W=7.5,kind='perm',night=False,grass='Grass_Dry',kerb='Kerb_RedWhite',alt='Kerb_BlueWhite',paint='Paint_COTA',tree='LeavesDry',base='#8f8a58',scen='park',tmax=1500,
   stands=[(5226,5384,1,40,1),(5386,5488,1,18,0),(5180,5224,1,18,0),(760,860,-1,14,0),(2260,2330,1,16,0),(3560,3640,1,14,0),(4040,4110,1,18,0)]),
 'miami':dict(src='us-2022',name='Miami International Autodrome',short='Miami',country='USA',gp='Miami Grand Prix',W=7.,kind='semi',night=False,grass='Grass_Green',kerb='Kerb_RedWhite',alt='Kerb_BlueWhite',paint='Paint_Miami',tree='Palm',base='#7d8f56',scen='city',tmax=1300,
   stands=[(5150,5400,1,18,1),(330,400,-1,14,0),(1120,1200,1,14,0),(2030,2110,1,14,0),(2640,2800,1,16,0),(3380,3450,1,14,0),(4700,4790,-1,14,0)]),
 'lasvegas':dict(src='us-2023',name='Las Vegas Strip Circuit',short='Las Vegas',country='USA',gp='Las Vegas Grand Prix',W=7.,kind='street',night=True,grass='Dirt',kerb='Kerb_RedWhite',alt='Kerb_RedWhite',paint='Asphalt_Runoff',tree='Palm',base='#6f6a60',scen='city',tmax=1900,
   stands=[(6060,6200,1,24,0),(20,60,1,20,0),(330,430,1,18,0),(1150,1290,1,16,0),(1960,2050,-1,16,0),(2200,2380,1,18,0),(5120,5190,1,16,0)]),
 'buddh':dict(src=None,name='Buddh International Circuit',short='Greater Noida',country='India',gp='Indian Grand Prix',W=7.5,kind='perm',night=False,grass='Grass_Dry',kerb='Kerb_RedWhite',alt='Kerb_Saffron',paint='Asphalt_Runoff',tree='Leaves',base='#878a55',scen='park',tmax=900,
   stands=[(18,300,-1,34,1,32),(4805,5115,-1,40,1,24),(690,808,-1,12,0,37),(1756,1914,-1,12,0,29),(1956,2016,-1,16,0,43),(2235,2390,-1,18,1,24),(2700,2800,-1,14,0,28),(3222,3447,-1,18,0,57),(3450,3560,-1,14,0,57),(4120,4245,-1,16,0,53),(4411,4509,-1,18,1,31)]),
 'interlagos':dict(src='br-1940',name='Autodromo Jose Carlos Pace',short='Interlagos',country='Brazil',gp='Sao Paulo Grand Prix',W=7.,kind='perm',night=False,grass='Grass_Green',kerb='Kerb_YellowGreen',alt='Kerb_RedWhite',paint='Paint_Green',tree='Leaves',base='#6f8a48',scen='park',tmax=1500,stands=[(4150,4290,-1,20,1),(20,300,1,16,1)]),
 'montreal':dict(src='ca-1978',name='Circuit Gilles-Villeneuve',short='Montreal',country='Canada',gp='Canadian Grand Prix',W=6.5,kind='semi',night=False,grass='Grass_Green',kerb='Kerb_RedWhite',alt='Kerb_YellowGreen',paint='Asphalt_Runoff',tree='Leaves',base='#6d8748',scen='park',tmax=1700,stands=[(20,180,-1,16,0),(2240,2330,1,18,0)]),
 'baku':dict(src='az-2016',name='Baku City Circuit',short='Baku',country='Azerbaijan',gp='Azerbaijan Grand Prix',W=6.0,kind='street',night=False,grass='Grass_Green',kerb='Kerb_RedWhite',alt='Kerb_BlueWhite',paint='Asphalt_Runoff',tree='Leaves',base='#a39a86',scen='city',tmax=1500,stands=[(20,220,1,18,0),(5700,5950,1,18,0)]),
 'monaco':dict(src='mc-1929',name='Circuit de Monaco',short='Monte Carlo',country='Monaco',gp='Monaco Grand Prix',W=5.,kind='street',night=False,grass='Grass_Green',kerb='Kerb_RedWhite',alt='Kerb_RedWhite',paint='Asphalt_Runoff',tree='Leaves',base='#a9a294',scen='city',tmax=1150,armco=True,
   stands=[(2430,2470,1,14,0),(2470,2510,1,14,0),(2510,2545,1,14,0),(2580,2620,-1,9,0),(2620,2660,-1,9,0),(2660,2700,-1,9,0),(3010,3050,-1,9,0),(195,235,-1,10,0),(2120,2160,1,8,0),(2250,2290,-1,8,0),(2300,2340,-1,8,0)]),
}
CF.update(
 jeddah=dict(src='sa-2021',name='Jeddah Corniche Circuit',short='Jeddah',country='Saudi Arabia',gp='Saudi Arabian Grand Prix',W=6.,kind='street',night=True,grass='Dirt',kerb='Kerb_GreenWhite',alt='Kerb_RedWhite',paint='Asphalt_Runoff',tree='Palm',base='#b09c78',scen='city',tmax=1500,
   stands=[(150,300,1,22,0),(5930,6080,1,20,0),(5430,5530,1,16,0),(2380,2520,1,14,0),(4330,4400,1,14,0)]),
 madrid=dict(src='es-2026',name='Madring',short='Madrid',country='Spain',gp='Spanish Grand Prix',W=6.,kind='semi',night=False,grass='Grass_Dry',kerb='Kerb_RedWhite',alt='Kerb_RedWhite',paint='Asphalt_Runoff',tree='Leaves',base='#a89a6c',scen='city',tmax=1300,
   stands=[(q,q+23,-1,34,0,1) for q in range(2140,2790,24)]+[(5240,5440,-1,26,1),(20,150,-1,26,1),(1960,2080,-1,16,0),(3010,3090,1,16,0),(3380,3560,1,16,0),(620,760,-1,14,0)]),
 zandvoort=dict(src='nl-1948',name='Circuit Zandvoort',short='Zandvoort',country='Netherlands',gp='Dutch Grand Prix',W=5.5,kind='perm',night=False,grass='Grass_Dry',kerb='Kerb_RedWhite',alt='Kerb_BlueWhite',paint='Asphalt_Runoff',tree='Leaves',base='#a39f68',scen='park',tmax=1400,
   stands=[(120,330,-1,20,0),(4110,4230,-1,20,0),(430,560,-1,24,0),(860,960,1,16,0),(3230,3330,-1,18,0),(3420,3560,-1,18,0),(3610,3900,-1,24,0),(1700,1800,-1,14,0)]),
 hungaroring=dict(src='hu-1986',name='Hungaroring',short='Budapest',country='Hungary',gp='Hungarian Grand Prix',W=6.,kind='perm',night=False,grass='Grass_Green',kerb='Kerb_RedWhite',alt='Kerb_GreenWhite',paint='Asphalt_Runoff',tree='Leaves',base='#76863e',scen='park',tmax=1400,stands=[]),
 mexico=dict(src='mx-1962',name='Autodromo Hermanos Rodriguez',short='Mexico City',country='Mexico',gp='Mexico City Grand Prix',W=6.5,kind='perm',night=False,grass='Grass_Green',kerb='Kerb_RedWhite',alt='Kerb_GreenWhite',paint='Asphalt_Runoff',tree='Leaves',base='#948d79',scen='city',tmax=1300,
   stands=[(300,560,-1,18,0),(1180,1240,-1,14,0)]))
HW={'motorway':13,'motorway_link':6,'trunk':12,'trunk_link':6,'primary':11,'secondary':10,'tertiary':8,'primary_link':6,'secondary_link':6,'tertiary_link':6,'residential':7,'unclassified':7,'service':5,'living_street':6}

def svg_track():
    t=ET.parse('/home/claude/ext/f1-circuits-svg/circuits/minimal/black/buddh-1.svg').getroot()[0].attrib['d']; n=[float(x) for x in re.findall(r'-?\d+\.?\d*',t)]
    p=[n[:2]]; i=2
    while i+5<len(n): 
        a,b,c,d=[np.array(q) for q in(p[-1],n[i:i+2],n[i+2:i+4],n[i+4:i+6])]; u=np.linspace(0,1,13)[1:,None]; p+= [q for q in ((1-u)**3*a+3*u*(1-u)**2*b+3*u*u*(1-u)*c+u**3*d)]; i+=6
    P=np.array(p); P=P[np.r_[True,np.hypot(*np.diff(P,axis=0).T)>1e-6]]; L=np.hypot(*(np.roll(P,-1,0)-P).T).sum(); P=(P-P.mean(0))*5125/L
    # start line on the pit straight (path segment running left->right, upper of the two long parallels)
    A=np.array([176.25,291.77]); B=np.array([412.,340.5]); s=(A+(B-A)*.42-np.array(p).mean(0))*5125/L; j=np.argmin(np.hypot(*(P-s).T)); return np.roll(P,-j,0)

def prep(key):
    c=CF[key]; o={'c':c,'key':key}
    if c['src']:
        T=json.load(open('/home/claude/TRACKS.json'))[c['src']]; P=np.array(T['p'],float).reshape(-1,2); lid=json.load(open(NM+f"lid/{c['src']}.json")); ys=np.array(lid['s'],float)/100.; 
        T['monaco_sh']=0.
        if key=='monaco':   # source lap starts at Casino; move it to the real start line on Boulevard Albert 1er
            k0=int(np.argmin(np.hypot(*(P-[-324.,230.]).T))); fr=k0/len(P); T['monaco_sh']=fr*T['len']; P=np.roll(P,-k0,0); ys=np.roll(ys,-int(round(fr*len(ys)))); mv=lambda r:[(r[0]-T['monaco_sh'])%T['len'],(r[0]-T['monaco_sh'])%T['len']+r[1]-r[0],*r[2:]]; T['kerbs']=[mv(r) for r in T['kerbs']]; T['runoffs']=[mv(r) for r in T['runoffs']]
        L=np.hypot(*(np.roll(P,-1,0)-P).T).sum(); y=np.interp(np.r_[0,np.cumsum(np.hypot(*(P[1:]-P[:-1]).T))]/L*len(ys),np.arange(len(ys)+1),np.r_[ys,ys[0]])
        o['raw_y']=(ys.min(),ys.max()); o['T']=T; o['dem']=json.load(open(NM+f"dem/{c['src']}.json"))
        osm=[]
        for f in('osm','osm2'):
            for e in json.load(open(NM+f"{f}/{c['src']}.json")):
                if 'p' in e: e['p']=[v/2 for v in e['p']]
                if 'r' in e: e['r']=[(r[0],np.array(r[1],float).reshape(-1,2)/2) for r in e['r'] if len(r[1])>=4]
                osm.append(e)
        # align mapped raceway to the telemetry line (median offset)
        tr=cKDTree(P); R=np.vstack([r for e in osm if e['c']=='hw:raceway' for _,r in e['r']]) if c['kind']!='street' else np.zeros((0,2)); 
        off=np.zeros(2)
        if len(R):
            for _ in range(4): d,i=tr.query(R+off); m=d<18; off+=np.median(P[i[m]]-(R[m]+off),axis=0)
        for e in osm:
            if 'p' in e: e['p']=np.array(e['p'])+off
            if 'r' in e: e['r']=[(a,r+off) for a,r in e['r']]
        o['osm']=osm; o['off']=off.tolist(); length=T['len']
        o['kerbs']=[(k[0],k[1],-k[2],len(k)>3) for k in T['kerbs']]; o['run']=[(r[0],r[1],-r[2],r[3],r[4],r[5]) for r in T['runoffs']]; o['pit']=np.array(T['pit'],float).reshape(-1,2); o['pitW']=T['pitW']
    else:
        J_=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'buddh_line.json'))); P=np.array(J_['p']); y=np.array(J_['y']); length=5125; o.update(osm=[],dem=None,T={},off=[0,0],kerbs=[],run=[],pit=None,pitW=5.25,raw_y=(2,14))
    o['tr']=Track(P,y,length,c['W']); return o

def auto_corners(o):
    tr=o['tr']; k=np.abs(tr.k)>1/160.; k=maximum_filter1d(k.astype(int),9,mode='wrap'); i=0; runs=[]
    st=[a for a in range(tr.n) if k[a] and not k[a-1]]
    for a in st:
        b=a
        while k[(b+1)%tr.n] and b-a<tr.n: b+=1
        sg=np.sign(tr.k[np.arange(a,b+1)%tr.n].mean()); s0,s1=a*tr.ds,b*tr.ds
        o['kerbs'].append((s0,s1,sg,len(runs)%3==2)); o['kerbs'].append((s1-20,s1+45,-sg,False)); o['run']+=[(s0-60,s1+70,-sg,tr.W[0]+.5,30,'p'),(s0-30,s1+50,-sg,21,30,'g')]; runs.append((s0,s1,sg))
    o['corners']=runs

def pit_line(o):
    tr=o['tr']
    if o['pit'] is None:
        side=1; I=np.arange(-190,205); W=tr.W[0]; t=np.concatenate([smooth(np.linspace(0,1,60)),np.ones(len(I)-120),1-smooth(np.linspace(0,1,60))]); d=(W-2)+(22-(W-2))*t; p=tr.at(I,d*side); o['pit']=p[:,[0,2]]
    p=o['pit']; a=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; n=int(a[-1]/2); t=np.linspace(0,a[-1],n+1); p=np.c_[np.interp(t,a,p[:,0]),np.interp(t,a,p[:,1])]; p=gaussian_filter1d(p,3,axis=0,mode='nearest')
    d,i,off=tr.near(p[:,0],p[:,1]); o['pitside']=int(np.sign(np.median(off))); o['p']=p; ry=np.interp(((i*tr.ds+((p-tr.P[i])*tr.T[i]).sum(1))%tr.L),np.arange(tr.n+1)*tr.ds,np.r_[tr.y,tr.y[:1]]); y=gaussian_filter1d(ry,4,mode='nearest'); 
    # exactly on the racing surface where the lane still overlaps the track
    on=smooth((d-tr.W[i]-1)/5); o['py']=ry*(1-on)+y*on; o['pi'],o['pd']=i,off

def corridor(o):
    """drivable corridor: B[0]=left, B[1]=right wall distance (m from centre line). Mapped guard rails first, then real run-off extent, then type default"""
    import verge as VG
    tr=o['tr']; c=o['c']; n=tr.n; base={'perm':tr.W+9,'semi':tr.W+(3.2 if o['key']!='miami' else 5.),'street':tr.W+(1.6 if not c.get('armco') else 1.0)}[c['kind']]; o['lims']=[None,None]; vg=o['vg']; rl=VG.rails(o); B=[]; o['railshare']=[]
    for q in(0,1):
        ex=vg.runoff_extent(q); b=np.maximum(base,np.where(ex>tr.W+2.2,ex+1.6,0)); 
        if rl[q] is not None: k=~np.isnan(rl[q]); b[k]=rl[q][k]; o['railshare'].append(round(float(k.mean()),2))
        else: o['railshare'].append(0.)
        B.append(np.clip(b,tr.W+.8,57.))
    if True:   # real building fronts and mapped grandstands limit the corridor
        cap=[np.full(n,99.),np.full(n,99.)]
        for e in o['osm']:
            if (e['c']!='b' and e['c']!='misc:bleachers') or 'r' not in e or (e.get('mh') or 0)>5 or (e.get('ml') or 0)>1 or e.get('k') in('roof','bridge'): continue
            for a,r in e['r']:
                if a!='o' or tr.tree.query(r)[0].min()>75: continue
                r=np.vstack([r,r[:1]]); t=np.r_[0,np.cumsum(np.hypot(*np.diff(r,axis=0).T))]; u=np.arange(0,t[-1],2.); d,i,off=tr.near(np.interp(u,t,r[:,0]),np.interp(u,t,r[:,1]))
                for j,v in zip(i,off):
                    q=int(v>0); 
                    if abs(v)>tr.W[0]+2.2: cap[q][j]=min(cap[q][j],abs(v))
        for q in(0,1): B[q]=np.minimum(B[q],np.maximum(minimum_filter1d(cap[q],7,mode='wrap')-1.4,tr.W+.8))
    if o['key']=='cota': J=tr.rng(3392,3492)%n; B[1][J]=np.maximum(B[1][J],50.)   # Turn 12 star apron: full painted area, as on the aerial photo
    s=tr.s
    for q,sg in((0,-1),(1,1)):
        lim=np.full(n,60.)
        for d in np.arange(4,60,2.):
            p=tr.P+tr.Rt*(sg*d); dist,ii=tr.tree.query(p,k=40); da=np.abs(s[ii]-s[:,None]); da=np.minimum(da,tr.L-da); f=da>((70+d) if o['key']!='monaco' else 26+1.35*d); dd=np.where(f,dist,1e9).min(1); bad=dd<np.maximum(d*.92,0)+2.; lim=np.where(bad&(lim>59),np.maximum(tr.W+.9,d-3),lim)
        R=1/np.maximum(tr.k*sg,1e-5); lim=np.minimum(lim,np.maximum(R*.66,tr.W+.9))
        o['lims'][q]=lim.copy(); b=np.minimum(B[q],lim); b=maximum_filter1d(b,9,mode='wrap'); b=np.minimum(gaussian_filter1d(b,7,mode='wrap'),np.maximum(gaussian_filter1d(minimum_filter1d(lim,7,mode='wrap'),2,mode='wrap'),tr.W+.8)); B[q]=np.maximum(b,tr.W+.8)
    q=int(o['pitside']>0); ad=np.abs(o['pd']); pz=np.zeros(n,bool); need=np.zeros(n)
    mon=o['key']=='monaco'
    for i,d in zip(o['pi'],ad):
        if mon and d>tr.W[0]+o['pitW']+3.4: continue   # Monaco: the lane runs behind its own garages, away from the straight
        need[i]=max(need[i],d+o['pitW']+1.2); pz[i]=True
    pz=maximum_filter1d(pz.astype(int),5,mode='wrap')>0; need=maximum_filter1d(need,5,mode='wrap'); g=np.arange(n)
    deep=o['deep']=np.zeros(n,bool); m=ad>.8*np.percentile(ad,75); sel=np.where(m&(np.abs(np.gradient(gaussian_filter1d(ad,6)))<.12))[0]
    if len(sel): lo,hi=sel.min(),sel.max(); L=hi-lo; lo,hi=lo+int(.08*L),hi-int(.08*L); lo,hi=max(lo,(lo+hi)//2-85),min(hi,(lo+hi)//2+85); o['box']=(lo,hi); deep[o['pi'][lo:hi+1]]=not mon
    need=np.where(deep,need+6.5,need); B[q]=np.where(pz,np.maximum(gaussian_filter1d(np.maximum(need,tr.W+.8),2,mode='wrap'),need),B[q]); o['pz']=pz
    for q in(0,1):   # walls may only angle in or out gently: never a stub across an escape road
        b=B[q].copy()
        for j in range(1,60): b=np.minimum(b,np.minimum(np.roll(B[q],j),np.roll(B[q],-j))+j*tr.ds*(.38 if o['key']!='cota' else .62))
        B[q]=np.where(pz&(q==int(o['pitside']>0)),B[q],np.maximum(b,tr.W+.8))
    if mon:   # no run-off may reach across the pit lane
        tp_=cKDTree(o['p'])
        for q,sg in((0,-1),(1,1)):
            for d in np.arange(tr.W[0]+1.,40,.5):
                hit=(tp_.query(tr.P+tr.Rt*(sg*d))[0]<o['pitW']+1.3)&(B[q]>d)&~(pz&(q==int(o['pitside']>0))); B[q]=np.where(hit,np.maximum(d,tr.W+.9),B[q])
    o['B']=B; tp=cKDTree(o['p']); _g=lambda q,sg:(lambda X:maximum_filter1d((np.min([tp.query(X*(1-f)+np.roll(X,-1,0)*f)[0] for f in(0,.2,.4,.6,.8,1.)],0)<o['pitW']+.9).astype(int),3,mode='wrap')>0)(tr.P+tr.Rt*(sg*(B[q]+.2))[:,None]); o['gate']=[_g(q,sg) for q,sg in((0,-1),(1,1))]   # never a barrier across the pit lane
    Rl=[1/np.maximum(-tr.k,1e-5),1/np.maximum(tr.k,1e-5)]; o['nowall']=[maximum_filter1d((B[q]>Rl[q]*.88).astype(int),5,mode='wrap')>0 for q in(0,1)]
    for k in(0,1): o['lims'][k]=np.maximum(gaussian_filter1d(minimum_filter1d(o['lims'][k],5,mode='wrap'),2,mode='wrap'),B[k]+1.05)

def conform(o,V,drop=.035):
    """pull verge / shoulder down (or up) onto the pit lane where the lane leaves the track, so nothing can cover it"""
    tr=o['tr']; S=V.shape; Q=V.reshape(-1,3); k=np.abs(o['pd'])+o['pitW']>tr.W[o['pi']]+.6; t=cKDTree(o['p'][k]); d,j=t.query(Q[:,[0,2]]); near=tr.near(Q[:,0],Q[:,2])[0]; w=1-smooth((d-o['pitW']-2.8)/7); w=np.where(near<tr.W[0]+.05,0,w)*smooth((near-tr.W[0])/1.5); Q=Q.copy(); Q[:,1]=Q[:,1]*(1-w)+(o['py'][k][j]-drop-(.13*smooth((o['pitW']+1.2-d)/1.2) if o['key']=='interlagos' else 0))*w; return Q.reshape(S)
def ribbons(o,sc):
    tr=o['tr']; c=o['c']; n=tr.n; I=np.arange(n+1); W=tr.W[I%n]; cols=np.linspace(-1,1,9); tile=round(tr.L/8)
    V=np.zeros((n+1,9,3)); U=np.zeros((n+1,9,2))
    for j,u in enumerate(cols): V[:,j]=tr.at(I,u*W); U[:,j,0]=u*W/8+.5; U[:,j,1]=I/n*tile
    V[-1]=V[0]; sc.add('Road','Asphalt_Track',V,grid_faces(n+1,9),U,up=True); o['roadgrid']=V
    # paint: edge lines
    for sg in(-1,1): sweep(sc,tr,'Markings','PaintWhite',I,[(sg*(W-.32),.012),(sg*(W-.20),.012)],1,up=True)
    # verge ribbon, road edge -> wall, coloured by zone
    for q,sg in((0,-1),(1,1)):
        B=o['B'][q]; b=B[I%n]; pit=(o['pz']&(o['pitside']==sg)); grassy=c['kind']=='perm'
        import verge as VG
        fr=np.linspace(0,1,10); V=np.stack([tr.at(I,sg*(W+(b-W)*f),-.004-(.03*min(f*3,1))) for f in fr],1); V=conform(o,V); dd=sg*(W[:,None]+(b-W)[:,None]*fr); sn=o['vg'].segn
        for seg in range(VG.NS):
            J=np.arange(seg*sn,min((seg+1)*sn,n)+1)
            if len(J)<2: continue
            U=np.stack([np.broadcast_to(((J-seg*sn)/sn)[:,None],(len(J),10)),(dd[J]+VG.D)/(2*VG.D)],-1); sc.add('Verge',f'Verge{seg:02d}',V[J],grid_faces(len(J),10),U,up=True)
        # outer shoulder from wall foot to terrain
        lm=o['lims'][q][I%n]; e=np.minimum(b+14,np.maximum(b+1.0,lm-.2)); P0=tr.at(I,sg*b,-.05); P1=tr.at(I,sg*(b+(e-b)*.5)); P2=tr.at(I,sg*e); g=o['g']; P1[:,1]=.5*P0[:,1]+.5*g.h(P1[:,0],P1[:,2])+.02; P2[:,1]=g.h(P2[:,0],P2[:,2])-.02
        P3=P2-[0,4.5,0]; P3+=(P2-P0)*[.06,0,.06]; V=conform(o,np.stack([P0,P1,P2,P3],1),.06); g=o['g']; U=np.stack([(V[...,0]-g.x0)/((g.nx-1)*g.step),1-(V[...,2]-g.z0)/((g.nz-1)*g.step)],-1); F_=grid_faces(n+1,4); F_=F_ if sg<0 else F_[:,::-1]; a_=V.reshape(-1,3)[F_]; ny=np.cross(a_[:,1]-a_[:,0],a_[:,2]-a_[:,0])[:,1]; F_=F_ if np.median(ny)>0 else F_[:,::-1]; sc.add('Shoulder','TerrainMacro',V,F_,U)
    for s0,s1,sd,alt in o['kerbs']:
        I=tr.rng(s0,s1); I=I[~(o['pz'][I%n]&(o['pitside']==sd)&(o['B'][int(sd>0)][I%n]>99))]
        if len(I)<4: continue
        t=np.clip(np.minimum(np.arange(len(I)),len(I)-1-np.arange(len(I)))/3.,0.02,1); W=tr.W[I%n]; w=np.minimum(1.5,o['B'][int(sd>0)][I%n]-W-.12); pr=[(sd*(W-.05),.0),(sd*(W+.18*w/1.5),.022*t),(sd*(W+.75*w/1.5),.045*t),(sd*(W+1.25*w/1.5),.05*t),(sd*(W+w),-.03)]
        sweep(sc,tr,'Kerbs',c['alt'] if alt else c['kerb'],I,pr,1.5,vs=3.,up=True)

def walls(o,sc,col):
    tr=o['tr']; c=o['c']; n=tr.n; perm=c['kind']=='perm' or c.get('armco',False)
    for q,sg in((0,-1),(1,1)):
        B=o['B'][q]; skip=(o['deep']&(o['pitside']==sg))|o['nowall'][q]|o['gate'][q]; run=np.zeros(n,bool); ft=tr.at(np.arange(n),sg*(B+.2)); dy=conform(o,ft.copy(),0.)[:,1]-ft[:,1]   # barriers follow the ground where the pit lane drops away
        for s0,s1,sd,d0,d1,ty in o['run']:
            if int(sd>0)==q: run[tr.rng(s0+10,s1-10)%n]=True
        PC=[]   # contiguous pieces only: a gap for the pit lane must stay a gap
        for a in range(0,n,30):
            I=np.arange(a,min(a+30,n)+1); m=~skip[I%n]
            for r_ in np.split(np.arange(len(I)),np.where(np.diff(m.astype(int))!=0)[0]+1):
                if m[r_[0]] and len(r_)>1: PC.append((a,I[r_]))
        for a,I in PC:
            b=B[I%n]; p=tr.P[I[0]%n]; ce=cell(*p); wh=1.05
            if not perm:
                sweep(sc,tr,'Walls_c'+ce,'Concrete',I,[(sg*(b-.02),-.06),(sg*(b+.08),.25),(sg*(b+.14),wh),(sg*(b+.36),wh),(sg*(b+.42),.25),(sg*(b+.52),-.3)],3.,flip=sg<0,dy=dy)
                r=(a//30)%8
                if (a//30)%5 in(0,1,2): V=np.stack([tr.at(I,sg*(b+.03),.18),tr.at(I,sg*(b+.10),.98)],1); V[...,1]+=dy[I%n][:,None]; U=np.zeros((len(I),2,2)); U[...,0]=(I-I[0])[:,None]/15.*-sg; U[:,0,1]=1-(r+1)/8; U[:,1,1]=1-r/8; F=grid_faces(len(I),2); sc.add('Walls_c'+ce,'AdBoards',V,F if sg>0 else F[:,::-1],U)
            else:
                for h0 in(.28,.60,.92): sweep(sc,tr,'Walls_c'+ce,'Metal_Galv',I,[(sg*(b+.10),h0-.15),(sg*(b+.02),h0-.08),(sg*(b+.10),h0),(sg*(b+.02),h0+.08),(sg*(b+.10),h0+.15)],1.,flip=sg<0,dy=dy)
                for i in I[::2]: sc.box('Walls_c'+ce,'Metal_Galv',tr.at(i,sg*(B[i%n]+.2),-.3+dy[i%n]),(.12,1.4,.12))
            if c.get('armco') and (a//30)%4 in(0,1): V=np.stack([tr.at(I,sg*(b-.01),.14),tr.at(I,sg*(b-.01),1.02)],1); V[...,1]+=dy[I%n][:,None]; r=(a//30)%8; U=np.zeros((len(I),2,2)); U[...,0]=(I-I[0])[:,None]/15.*-sg; U[:,0,1]=1-(r+1)/8; U[:,1,1]=1-r/8; F=grid_faces(len(I),2); sc.add('Walls_c'+ce,'AdBoards',V,F if sg>0 else F[:,::-1],U)
            rm=run[I%n]&(b>tr.W[I%n]+1.2)
            if rm.sum()>10 and o['c']['kind']!='street':  # stacked tyre / foam barrier in front of run-off walls
                J=I[rm]; bb=B[J%n]; sweep(sc,tr,'Walls_c'+ce,('Tecpro_Red' if (a//30)%3 else 'Tecpro_White') if o['key']!='miami' else ('Tecpro_Navy' if (a//30)%3 else 'Tecpro_White'),J,[(sg*(bb-.05),-.05),(sg*(bb-.05),1.15),(sg*(bb+1.05),1.15),(sg*(bb+1.05),-.05)],1.2,vs=4.8,flip=sg<0,dy=dy)
            fo=.9 if perm else .28; fb=.0 if perm else 1.
            for lod,st in((0,2),(1,10)):
                J=np.unique(np.r_[I[::(1 if lod==0 else 3)],I[-1]]); bb=B[J%n]; sweep(sc,tr,f'Fence_c{ce}_LOD{lod}','CatchFence',J,[(sg*(bb+fo),fb),(sg*(bb+fo),3.4),(sg*(bb+fo-.55),4.0)],1.,vs=1.,dy=dy)
                for i in I[::st]:
                    a0=tr.at(i,sg*(B[i%n]+fo+.06),fb-.4+dy[i%n]); a1=tr.at(i,sg*(B[i%n]+fo+.06),3.4+dy[i%n]); a2=tr.at(i,sg*(B[i%n]+fo-.5),4.05+dy[i%n]); sc.tube(f'Fence_c{ce}_LOD{lod}','Metal_Galv',a0,a1,.045,n=5 if lod==0 else 3); sc.tube(f'Fence_c{ce}_LOD{lod}','Metal_Galv',a1,a2,.04,n=5 if lod==0 else 3)
        vg=o['vg'].g; rg=np.random.default_rng(q); GV=[]
        for i in range(0,n,1):
            if skip[i] or o['pz'][i]&(o['pitside']==sg): continue
            for f_ in(.35,1.1,2.4,4.2):
                d=B[i]-f_
                if d<tr.W[i]+2.2 or vg[i,int(round((sg*d+60)/.5))]!=0 or rg.random()>(.95 if f_<1.2 else .55): continue
                p=tr.at(i,sg*d,-.05); t=math.atan2(tr.T[i][1],tr.T[i][0])+rg.uniform(-.9,.9); w=rg.uniform(.3,.6); h=rg.uniform(.2,.42); dx,dz=math.cos(t)*w,math.sin(t)*w; o_=rg.random(); sc.add('Grass_c'+cell(p[0],p[2]),'GrassCard',[p-[dx,0,dz],p+[dx,0,dz],p+[dx,h,dz],p-[dx,-h,dz]],[[0,1,2],[0,2,3]],[(0,0),(1,0),(1,1),(0,1)] if o_<.5 else [(1,0),(0,0),(0,1),(1,1)]); sc.nrm.setdefault(('Grass_c'+cell(p[0],p[2]),'GrassCard'),[]).append(np.tile([0.,1.,0.],(4,1)))
        I=np.arange(n+1); keep=~(skip[I[:-1]%n]|skip[(I[:-1]+1)%n]); b=B[I%n]; V=np.stack([tr.at(I,sg*b,-.5),tr.at(I,sg*b,4.)],1); V[:,0,1]+=np.minimum(dy[I%n],0); F=grid_faces(n+1,2).reshape(2,n,1,3)[:,keep].reshape(-1,3); col.append((V.reshape(-1,3),F if sg>0 else F[:,::-1]))

def pits(o,sc,col):
    tr=o['tr']; c=o['c']; p,y=o['p'],o['py']; n=len(p); t=np.gradient(p,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True); r=np.c_[-t[:,1],t[:,0]]; w=o['pitW']; sd=o['pitside']; s=np.arange(n)*2.
    ad=np.abs(o['pd']); W=tr.W[o['pi']]
    def strip(name,mat,d0,d1,h,I=None,k=2,ul=4.,ob='PitLane'):
        I=np.arange(n) if I is None else I; f=np.linspace(0,1,k); V=np.zeros((len(I),k,3)); U=np.zeros((len(I),k,2))
        for j,u in enumerate(f): d=d0+(d1-d0)*u; V[:,j,0]=p[I,0]+r[I,0]*d; V[:,j,2]=p[I,1]+r[I,1]*d; V[:,j,1]=y[I]+h; U[:,j,0]=d/ul; U[:,j,1]=s[I]/ul
        sc.add(ob,mat,V,grid_faces(len(I),k),U,up=True); return V
    # lane surface: starts where the lane leaves the track so it never z-fights with the road
    out=np.where(ad-w>W-.4)[0]; inner=np.where(sd>0,-1,1)
    f=np.linspace(-1,1,5); V=np.zeros((n,5,3)); U=np.zeros((n,5,2))
    for j,u in enumerate(f): 
        d=u*w; lat=(o['pd']+d*np.sign((r*tr.Rt[o['pi']]).sum(1))); clampd=np.where(np.abs(lat)<W+.0,(W-np.abs(lat)),0); d2=d+clampd*sd*np.sign((r*tr.Rt[o['pi']]).sum(1)); V[:,j,0]=p[:,0]+r[:,0]*d2; V[:,j,2]=p[:,1]+r[:,1]*d2; V[:,j,1]=y+.006; U[:,j,0]=d2/4; U[:,j,1]=s/4
    ok=ad+w>W+.6; F=grid_faces(n,5).reshape(2,n-1,4,3)[:,ok[:-1]&ok[1:]].reshape(-1,3); sc.add('PitLane','Asphalt_Pit',V,F,U,up=True); o['pitV'],o['pitok']=V,ok
    I=out if len(out)>3 else np.arange(n); I=np.arange(I.min(),I.max()+1)
    for d in(-w+.15,w-.27): strip('l','PaintWhite',np.full(len(I),d) if 0 else d,d+.12,.016,I,ob='Markings')
    if 'box' not in o: return
    if o['key']=='monaco': import monaco as MC; return MC.garages(o,sc,col,p,y,t,r,w,ad,W)
    lo,hi=o['box']; J=np.arange(lo,hi+1); osg=sd*np.sign(np.median((r*tr.Rt[o['pi']]).sum(1)[J]))  # outward sign in lane frame
    strip('apron','ConcreteFloor',osg*w,osg*(w+6.6),.004,J,3)
    # pit wall
    gap=ad[J]-w-W[J]
    K=J[gap>2.6]
    if len(K)>5:
        for a in range(0,len(K)-1,20):
            q=K[a:a+21]; d=-osg*(w+1.0); 
            if len(q)<2: continue
            A=np.zeros((len(q),4,3)); 
            for j,(dd,hh) in enumerate([(d-.15,-.1),(d-.15,1.1),(d+.15,1.1),(d+.15,-.1)]): A[:,j,0]=p[q,0]+r[q,0]*dd; A[:,j,2]=p[q,1]+r[q,1]*dd; A[:,j,1]=y[q]+hh
            U=np.zeros((len(q),4,2)); U[...,0]=np.array([0,1.2,1.5,2.7])/3; U[...,1]=s[q][:,None]/3; F=grid_faces(len(q),4); sc.add('PitWall','Concrete',A,F,U); sc.add('PitWall','Concrete',A,F[:,::-1],U); col.append((A[:,1:3].reshape(-1,3)*[1,1,1],grid_faces(len(q),2))); col.append((A[:,:2].reshape(-1,3),grid_faces(len(q),2))); col.append((A[:,2:].reshape(-1,3),grid_faces(len(q),2)))
        # pit-wall stands (timing gantries)
        for q in K[6::13]: 
            yaw=math.atan2(t[q,1],t[q,0]); cc=(p[q,0]-osg*r[q,0]*(w+1.9),y[q],p[q,1]-osg*r[q,1]*(w+1.9))
            if ad[q]-w-W[q]>4.2: sc.box('PitWall','Metal_Dark',cc,(5.2,1.1,1.0),yaw); sc.box('PitWall','Metal_White',(cc[0],cc[1]+2.5,cc[2]),(5.8,.14,1.9),yaw,bottom=True); [sc.tube('PitWall','Metal_Dark',(cc[0]+t[q,0]*e,cc[1]+1,cc[2]+t[q,1]*e),(cc[0]+t[q,0]*e,cc[1]+2.5,cc[2]+t[q,1]*e),.05,n=5) for e in(-2.5,2.5)]
    class _S:   # pit building may sit on either side of the track: keep every face pointing outwards
        def quad(_,ob_,m_,a_,b_,c_,d_,uv=((0,0),(1,0),(1,1),(0,1)),both=False):
            if sd>0: a_,b_,c_,d_=b_,a_,d_,c_; uv=(uv[1],uv[0],uv[3],uv[2])
            sc.quad(ob_,m_,a_,b_,c_,d_,uv)
            if both or ob_=='PitBuilding': sc.quad(ob_,m_,b_,a_,d_,c_,(uv[1],uv[0],uv[3],uv[2]))
        box=sc.box
    q_=_S()
    # building: straight fit along the boxes
    if o['key'] in('jeddah','madrid','zandvoort','hungaroring','mexico'):   # keep the building clear of the other parts of the lap
        from shapely.ops import unary_union as uu_; n_=tr.n; mid_=o['pi'][len(o['pi'])//2]; far_=[k for k in range(0,n_,3) if min((k-mid_)%n_,(mid_-k)%n_)*tr.ds>max(260,(hi-lo)*1.15)]; Lf=tr.P-tr.Rt*(o['B'][0]+2.2)[:,None]; Rg=tr.P+tr.Rt*(o['B'][1]+2.2)[:,None]; oth=uu_([Polygon([Lf[k],Lf[(k+3)%n_],Rg[(k+3)%n_],Rg[k]]).convex_hull for k in far_]); l0,h0=lo,hi
        def fp_(l,h): a=p[l];b=p[h];d=(b-a)/np.hypot(*(b-a)); nr=np.array([-d[1],d[0]])*osg; ex=((p[l:h+1]-a)@nr).max(); q=a+nr*(ex+w+6.8); return Polygon([q-d*2,q+(b-a)+d*2,q+(b-a)+d*2+nr*20.5,q-d*2+nr*20.5])
        while hi-lo>25 and fp_(lo,hi).intersects(oth):
            lo,hi=(lo+3,hi) if fp_(lo+3,hi).intersection(oth).area<fp_(lo,hi-3).intersection(oth).area else (lo,hi-3)
        if (lo,hi)!=(l0,h0): print('pit building shortened',l0,h0,'->',lo,hi)
        J=np.arange(lo,hi+1)
    a,b=p[lo],p[hi]; L=np.hypot(*(b-a)); d=(b-a)/L; nr=np.array([-d[1],d[0]])*osg; yaw=math.atan2(d[1],d[0]); ex=((p[J]-a)@nr).max(); base=a+nr*(ex+w+(6.8 if o['key']!='monaco' else 2.6)); bay=6.2; nb=int(L//bay); yb=np.interp(np.arange(nb+1)*bay,np.linspace(0,L,len(J)),y[J]); o['pitbld']=(base,d,nr,L,yb); X=lambda u,v,h:np.array([base[0]+d[0]*u+nr[0]*v,h,base[1]+d[1]*u+nr[1]*v]); y0=yb.min(); D=17. if o['key']!='monaco' else 6.5; H1=4.2; top={'cota':12.5,'lasvegas':19.5,'miami':13}.get(o['key'],12.); y1=yb.max()+H1; ob='PitBuilding'
    for i in range(nb):   # plinth so the garages never hang over a slope
        cc=X((i+.5)*bay,D/2-1.,yb[i]-10.); sc.box(ob,'Concrete',cc,(bay+.02,9.97,D+2.),yaw,uvm=4)
    team=['Metal_Red','Teal','Orange','Metal_White','Metal_Dark','Metal_Galv']
    for i in range(nb):
        u0,u1=i*bay,(i+1)*bay; f0=yb[i]; g=lambda *A:q_.quad(ob,*A)
        m=team[(i//4)%6]; e=.5
        for ua,ub in((u0,u0+e),(u1-e,u1)): g('Metal_White',X(ua,0,f0-.5),X(ub,0,f0-.5),X(ub,0,f0+3.5),X(ua,0,f0+3.5))
        A0,A1=(.333,0) if osg*0+sd>0 else (0,.333); r_=(i//4)%8; g('AdBoards',X(u0,-.02,f0+3.5),X(u1,-.02,f0+3.5),X(u1,-.02,y1),X(u0,-.02,y1),((A0,1-(r_+1)/8),(A1,1-(r_+1)/8),(A1,1-r_/8),(A0,1-r_/8)))
        g('PaintWhite',X(u0,8.5,f0),X(u1,8.5,f0),X(u1,8.5,f0+3.5),X(u0,8.5,f0+3.5)); g(m,X(u0,8.45,f0+.9),X(u1,8.45,f0+.9),X(u1,8.45,f0+2.4),X(u0,8.45,f0+2.4)); g('ConcreteFloor',X(u0,0,f0+.01),X(u1,0,f0+.01),X(u1,8.5,f0+.01),X(u0,8.5,f0+.01),((0,0),(1.5,0),(1.5,2),(0,2)))
        if i%2==0: g('Metal_White',X(u0+.02,0,f0),X(u0+.02,8.5,f0),X(u0+.02,8.5,f0+3.5),X(u0+.02,0,f0+3.5)); g('Metal_White',X(u0-.02,8.5,f0),X(u0-.02,0,f0),X(u0-.02,0,f0+3.5),X(u0-.02,8.5,f0+3.5))
        g('LightPanel',X(u0+1.2,2,f0+3.45),X(u1-1.2,2,f0+3.45),X(u1-1.2,2.5,f0+3.45),X(u0+1.2,2.5,f0+3.45)); g('PaintWhite',X(u0,0,f0+3.5),X(u0,8.5,f0+3.5),X(u1,8.5,f0+3.5),X(u1,0,f0+3.5))
        # boxes painted on the lane
        for uu in(u0+.6,u1-.6): sc.add('Markings','PaintWhite',[np.array([a[0]+d[0]*(uu+k)+nr[0]*v,f0+.022,a[1]+d[1]*(uu+k)+nr[1]*v]) for k,v in((-.06,ex+w-3.4),(.06,ex+w-3.4),(.06,ex+w+1.4),(-.06,ex+w+1.4))],[[0,1,2],[0,2,3]],((0,0),(1,0),(1,1),(0,1)),up=True)
    LL=nb*bay; yt=y0+top; fl=max(1,round((yt-y1)/3.6)); 
    for (A,B_),l in(((X(0,1.6,0),X(LL,1.6,0)),LL),((X(LL,D,0),X(0,D,0)),LL),((X(LL,1.6,0),X(LL,D,0)),D-1.6),((X(0,D,0),X(0,1.6,0)),D-1.6)):
        u=round(l/12)+1; q_.quad(ob,'Facade_Pit',A+[0,y1,0],B_+[0,y1,0],B_+[0,yt,0],A+[0,yt,0],((0,0),(u,0),(u,fl/2),(0,fl/2)))
    for (A,B_),l in(((X(LL,D,0),X(0,D,0)),LL),((X(LL,0,0),X(LL,D,0)),D),((X(0,D,0),X(0,0,0)),D)): q_.quad(ob,'Concrete',A+[0,y0-2,0],B_+[0,y0-2,0],B_+[0,y1,0],A+[0,y1,0],((0,0),(l/3,0),(l/3,2),(0,2)))
    q_.quad(ob,'ConcreteFloor',X(0,0,y1),X(LL,0,y1),X(LL,D,y1),X(0,D,y1),((0,0),(LL/3,0),(LL/3,6),(0,6)))
    mid=X(LL/2,D/2-.5,yt); sc.box(ob,'Metal_Red' if o['key']=='lasvegas' else 'Metal_White',mid,(LL+3,.7,D+5),yaw,bottom=True); sc.box(ob,'Roof',mid+[0,.7,0],(LL-6,.9,D-5),yaw)
    for u in np.arange(6,LL,24.8): sc.box(ob,'Metal_Galv',X(u,D/2,yt+1.5),(3.4,1.5,2.4),yaw)
    if o['c']['night']: q_.quad(ob,'LEDScreens',X(8,-2.2,yt+.7),X(LL-8,-2.2,yt+.7),X(LL-8,-2.2,yt+3.4),X(8,-2.2,yt+3.4),((0,.55),(2,.55),(2,.95),(0,.95)))
    for u in np.arange(0,LL,bay*2): q_.quad(ob,'BlueGlassRail',X(u+.1,.1,y1),X(u+bay*2-.1,.1,y1),X(u+bay*2-.1,.1,y1+1.1),X(u+.1,.1,y1+1.1))
    fr=[X(0,0,y0-.5),X(LL,0,y0-.5)]; col.append((np.array([fr[0],fr[1],fr[1]+[0,4,0],fr[0]+[0,4,0]]),np.array([[0,1,2],[0,2,3]])))

def grid_gantry(o,sc):
    tr=o['tr']; W=tr.W[0]; ob='Markings'
    I=np.array([0,1]); 
    def patch(mat,s0,s1,d0,d1,h=.014,uv=((0,0),(1,0),(1,1),(0,1))):
        f=[]; 
        for s,d in((s0,d0),(s0,d1),(s1,d1),(s1,d0)):
            i=(s/tr.ds)%tr.n; a=int(i); q=i-a; f.append(tr.at(a,d,h)*(1-q)+tr.at(a+1,d,h)*q)
        sc.add(ob,mat,f,[[0,1,2],[0,2,3]],uv,up=True)
    patch('Checker',0,1.1,-W+.35,W-.35,uv=((0,0),(6,0),(6,.5),(0,.5)))
    for g in range(22):
        s=-(8+8*g); d=(3.4 if g%2==0 else -3.4)*(1 if o['pitside']>0 else -1); patch('PaintWhite',s,s+.14,d-1.35,d+1.35); patch('PaintWhite',s-.8,s,d-1.35,d-1.23); patch('PaintWhite',s-.8,s,d+1.23,d+1.35)
    i=tr.idx(6); B=[o['B'][0][i],o['B'][1][i]]; dl=-min(B[0]+1.4,16); 
    hw=W+4; 
    a=tr.at(i,-min(hw,B[0]+1.6)); b=tr.at(i,min(hw,B[1]+1.6)); 
    if o['pitside']>0: b=tr.at(i,min(W+3.2,B[1]))
    else: a=tr.at(i,-min(W+3.2,B[0]))
    T3=np.array([tr.T[i][0],0,tr.T[i][1]]); H=7.6; yaw=math.atan2(*(b-a)[[2,0]])
    for q in(a,b):
        for e in(-.5,.5): sc.tube('Gantry','Metal_Dark',q+T3*e-[0,.4,0],q+T3*e+[0,H+1.6-(q[1]-a[1]),0],.16,n=8)
    m=(a+b)/2; L=np.linalg.norm(b-a); m[1]=a[1]+H; sc.box('Gantry','Metal_Dark',m,(L+1,1.7,1.),yaw,bottom=True)
    for sg in(-1,1): 
        p=m+T3*sg*.53; dd=(b-a)/L*sg*-1; h=L*.46; sc.quad('Gantry','AdBoards',p-dd*h+[0,.2,0],p+dd*h+[0,.2,0],p+dd*h+[0,1.5,0],p-dd*h+[0,1.5,0],((0,.625),(1,.625),(1,.75),(0,.75)))
    for k in range(5): 
        p=m+(b-a)/L*(k-2)*1.1-T3*.3; sc.box('Gantry','Metal_Dark',p-[0,1.1,0],(.5,1.1,.3),yaw,bottom=True)
        for e in(.3,.75): sc.box('Gantry','LightRed',p-[0,1.1-e,0]-T3*.17,(.26,.26,.05),yaw)

def stand(sc,cel,a,b,back,rows,roof,mats=('Seats_Grey','Metal_White')):
    """a->b front line, back = horizontal unit vector away from track. Real tiered seating (LOD0), sloped card (LOD1)."""
    a,b=np.array(a,float),np.array(b,float); L=np.linalg.norm(b-a); 
    if L<5: return
    t=.82; r=.42; y=min(a[1],b[1]); a[1]=b[1]=y; back=np.array([back[0],0,back[1]]); u=L/8; f=1.6; n0=f'Stands_c{cel}_LOD0'; n1=f'Stands_c{cel}_LOD1'
    P=lambda e,d,h:(a if e==0 else b)+back*d+[0,h,0]
    _c=(a+b)/2+back*(rows*t/2+.1); sc.box(n0,'Concrete',(_c[0],y-6.,_c[2]),(L-.1,5.98,rows*t),math.atan2((b-a)[2],(b-a)[0]),uvm=4)
    flip=np.cross(b-a,[0,1,0])@back>0   # front must face -back
    def q(o_,m,p0,p1,p2,p3,uv): 
        if flip: sc.quad(o_,m,p1,p0,p3,p2,[uv[0],uv[1],uv[2],uv[3]])
        else: sc.quad(o_,m,p0,p1,p2,p3,uv)
    for o_ in(n0,n1): q(o_,'Concrete',P(0,0,-1.5),P(1,0,-1.5),P(1,0,f),P(0,0,f),((0,0),(L/3,0),(L/3,1),(0,1)))
    for k in range(rows):
        d=k*t; h=f+k*r; q(n0,'ConcreteFloor',P(0,d,h),P(1,d,h),P(1,d+t,h),P(0,d+t,h),((0,0),(L/3,0),(L/3,.3),(0,.3))); q(n0,mats[0],P(0,d+t,h),P(1,d+t,h),P(1,d+t,h+r),P(0,d+t,h+r),((0,0),(L,0),(L,1),(0,1)))
        o0=(k*.37)%1; q(n0,'CrowdRow',P(0,d+t*.55,h+.02),P(1,d+t*.55,h+.02),P(1,d+t*.62,h+1.12),P(0,d+t*.62,h+1.12),((o0,0),(o0+u,0),(o0+u,1),(o0,1)))
    D=rows*t; H=f+rows*r; q(n1,'CrowdRow',P(0,0,f+.3),P(1,0,f+.3),P(1,D,H+.8),P(0,D,H+.8),((0,0),(u,0),(u,rows*.8),(0,rows*.8))); q(n1,mats[0],P(0,0,f),P(1,0,f),P(1,D,H),P(0,D,H),((0,0),(u,0),(u,3),(0,3)))
    for o_ in(n0,n1):
        for e in(0,1): V=[P(e,0,-1.5),P(e,D,-1.5),P(e,D,H+1.1),P(e,0,f)]; sc.quad(o_,mats[1],*V); sc.quad(o_,mats[1],*V[::-1])
        q(o_,mats[1],P(1,D,-1.5),P(0,D,-1.5),P(0,D,H+1.1),P(1,D,H+1.1),((0,0),(L/4,0),(L/4,3),(0,3)))
        if roof:
            z=[P(0,-1.5,H+6.5),P(1,-1.5,H+6.5),P(1,D+2,H+4.2),P(0,D+2,H+4.2)]; sc.quad(o_,'Metal_White',*z); sc.quad(o_,'Metal_White',*z[::-1]); 
            nn=max(2,int(L//12)+1); ax=(b-a)/L
            for k in range(nn): 
                g=a+ax*L*k/(nn-1); sc.tube(o_,'Metal_White',g+back*(D+.3)+[0,-1,0],g+back*(D+.3)+[0,H+4.6,0],.22,n=6)
                if o_==n0: sc.tube(o_,'Metal_White',g+back*(D+.3)+[0,H+1.5,0],g+back*(D*.35)+[0,H+5.6,0],.12,n=5)

def stands(o,sc):
    tr=o['tr']; used=o.get('used',[])
    from world import corrpoly
    cp=corrpoly(o,1.2)
    def ok(poly): 
        return poly.intersection(cp).area<.5 and not any(poly.intersection(u).area>.12*poly.area for u in used)
    def place(a,b,rows,roof):
        pass
    for s0,s1,sd,rows,roof,*mo in o['c']['stands']:
        q=int(sd>0); 
        for a in np.arange(s0,s1,40.):
            b=min(a+38,s1); 
            if b-a<12: continue
            I=tr.rng(a,b)%tr.n; 
            if (o['pz'][I]&(o['pitside']==sd)).any(): continue
            d=max(o['B'][q][I].max()+3.2,mo[0] if mo else 0); p0=tr.at(I[0],sd*d); p1=tr.at(I[-1],sd*d); v=(p1-p0)[[0,2]]; v/=np.linalg.norm(v); bk=np.array([-v[1],v[0]])*sd
            lm_=o['lims'][q][I].min(); lm_=99. if (lm_>57 and mo) else lm_   # 60 m is the search limit, not an obstacle
            if lm_<d+rows*.82+1: continue
            pl=Polygon([p0[[0,2]],p1[[0,2]],p1[[0,2]]+bk*rows*.82,p0[[0,2]]+bk*rows*.82])
            if ok(pl): stand(sc,cell(*p0[[0,2]]),p0,p1,bk,rows,roof,o.get('sm',('Seats_Grey','Metal_White'))); used.append(pl)
    for e in sorted((e for e in o['osm'] if (e['c']=='misc:bleachers' or e.get('k') in('grandstand','stands')) and 'r' in e),key=lambda e:tr.tree.query(e['r'][0][1])[0].min()):
        if True:
            r=[x for a,x in e['r'] if a=='o']; 
            if not r or len(r[0])<4: continue
            pg=Polygon(r[0]).buffer(0)
            if pg.is_empty: continue
            c=np.array(pg.minimum_rotated_rectangle.exterior.coords)[:4]; e1,e2=np.hypot(*(c[1]-c[0])),np.hypot(*(c[2]-c[1])); 
            if e1<e2: c=np.roll(c,-1,0); e1,e2=e2,e1
            if e2<2.2 or e1<6: continue
            m=[(c[0]+c[1])/2,(c[2]+c[3])/2]; d=[tr.near(*x)[0][0] for x in m]
            if d[0]<=d[1]: f0,f1,bk=c[0],c[1],m[1]-m[0]
            else: f0,f1,bk=c[2],c[3],m[0]-m[1]
            dd,i,off=tr.near(c[:,0],c[:,1]); q=(off>0).astype(int); 
            if (dd<np.array([o['B'][a][j] for a,j in zip(q,i)])+1.).any() or min(d)>900 or not ok(pg): continue
            bk=bk/np.hypot(*bk); y=float(o['g'].h(*pg.centroid.coords[0])); rows=int(min(34,max(4,e2/.82))); stand(sc,cell(*f0),(f0[0],y,f0[1]),(f1[0],y,f1[1]),bk,rows,(e2>14 and e1>40),o.get('sm',('Seats_Grey','Metal_White'))); used.append(pg)
    o['used']=used
