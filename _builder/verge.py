"""Run-off system: every metre beside the lap gets its surface (grass / tarmac / gravel / paint / paving) from aerial photo, mapped polygons or circuit data,
rendered into lap-unrolled close-up textures with scanned materials. One flush, drivable, collidable ribbon: no stacked decals."""
import cv2,numpy as np,os
from geo import *
import aerial
TX='/home/claude/gz/tex/'; D=60.; NS=14; PW,PH=4096,1024; CL=['grass','tarmac','gravel','red','blue','white','yellow','paving','accent']
def A(n): return cv2.imread(TX+n+'_A.jpg').astype(np.float32)
CENT=dict(grass=[(133,127,111),(111,112,98),(92,100,74),(120,122,92),(70,80,60)],tarmac=[(166,161,149),(150,147,142),(84,84,87),(120,118,116)],gravel=[(183,177,160),(200,193,176)],red=[(200,90,88),(176,120,115)],blue=[(80,85,150),(95,120,185)],white=[(222,220,220)],yellow=[(205,200,95)])
def photo_classes(im):
    b=cv2.GaussianBlur(im,(0,0),1.1).astype(np.float32); lab=lambda a:cv2.cvtColor((np.asarray(a,np.float32)/255).reshape(-1,1,3),cv2.COLOR_BGR2LAB).reshape(-1,3); I=cv2.cvtColor(b/255,cv2.COLOR_BGR2LAB); I[...,0]*=.55; best=np.full(I.shape[:2],1e9,np.float32); cls=np.zeros(I.shape[:2],np.uint8)
    for n,cs in CENT.items():
        for c in cs: 
            q=lab([c[::-1]])[0]; q[0]*=.55; d=((I-q)**2).sum(2); m=d<best; best[m]=d[m]; cls[m]=CL.index(n)
    return cls
def rails(o):
    """measured barrier distance from mapped guard rails / walls"""
    tr=o['tr']; R=[np.full(tr.n,np.nan),np.full(tr.n,np.nan)]
    for e in o['osm']:
        if not e['c'].startswith('bar:') or e['c']=='bar:fence': continue
        for _,r in e['r']:
            s=np.r_[0,np.cumsum(np.hypot(*np.diff(r,axis=0).T))]; 
            if s[-1]<6: continue
            t=np.arange(0,s[-1],1.); x,z=np.interp(t,s,r[:,0]),np.interp(t,s,r[:,1]); d,i,off=tr.near(x,z); h=np.c_[np.gradient(x),np.gradient(z)] if len(x)>1 else np.zeros((len(x),2)); h/=np.linalg.norm(h,axis=1,keepdims=True)+1e-9; par=np.abs((h*tr.T[i]).sum(1))>.78
            for a,b in zip(i[par],off[par]):
                q=int(b>0); v=abs(b)
                if tr.W[0]+1.2<v<58 and not v>R[q][a]: R[q][a]=v
    out=[]
    for r in R:
        k=np.where(~np.isnan(r))[0]
        if len(k)<20: out.append(None); continue
        g=np.arange(tr.n); v=np.interp(g,k,r[k],period=tr.n); gap=np.min(np.abs((g[:,None]-k[None]+tr.n//2)%tr.n-tr.n//2),1); v[gap>45]=np.nan; out.append(v)
    return out
class Verge:
    def __init__(s,o,key):
        s.o,s.key=o,key; tr=o['tr']; s.d=(np.arange(PH)+.5)/PH*2*D-D; s.segn=int(np.ceil(tr.n/NS)); s.ph=None
        if key in aerial.ID: s.im,s.x0,s.z0,s.r=aerial.load(key); s.ph=photo_classes(s.im) if key=='cota' else None; s.imb=cv2.GaussianBlur(s.im,(0,0),3.); q_=s.im.astype(np.float32); g_=q_.mean(2,keepdims=True); q_=(g_-128)*1.55+122+(q_-g_)*2.6; s.imp=cv2.resize(cv2.bilateralFilter(q_.clip(0,255).astype(np.uint8),7,40,3),None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC)
        s.build()
    def world(s,seg):
        tr=s.o['tr']; f=(np.arange(PW)+.5)/PW*s.segn+seg*s.segn; a=np.floor(f).astype(int); w=(f-a)[:,None]; P=tr.P[a%tr.n]*(1-w)+tr.P[(a+1)%tr.n]*w; R=tr.Rt[a%tr.n]*(1-w)+tr.Rt[(a+1)%tr.n]*w; return f%tr.n,(P[None]+R[None]*s.d[:,None,None]).astype(np.float32)
    def build(s):
        """class grid in (lap sample, offset 0.5 m)"""
        o=s.o; key_=o['key']; tr=o['tr']; s.gd=np.arange(-D,D+.01,.5); n=tr.n; c=o['c']; W=tr.W[0]; ad=np.abs(s.gd)
        g=np.full((n,len(s.gd)),7 if c['kind']=='street' else 0,np.uint8)
        if s.ph is not None:
            P=tr.P[:,None]+tr.Rt[:,None]*s.gd[None,:,None]; m=((P-[s.x0,s.z0])/s.r-.5).astype(np.float32); g=cv2.remap(s.ph,m[...,0],m[...,1],cv2.INTER_NEAREST)
        else:
            if c['kind']!='street': g[:,ad<W+(5. if key_=='miami' else 1.7)]=1 if c['kind']=='semi' else 0
            else: g[:,ad<W+1.8]=1
            for s0,s1,sd,d0,d1,ty in sorted(o['run'],key=lambda r:r[5]=='g'):
                I=tr.rng(s0,s1); t=np.clip(np.minimum(np.arange(len(I)),len(I)-1-np.arange(len(I)))/9.,0,1)**.6
                for i,q in zip(I%n,t):
                    a,b=max(d0-.6,W-.5),W+(d1-W)*q; k=(s.gd*sd>a)&(s.gd*sd<b)
                    if ty=='p': 
                        g[i,k]=1; e=(s.gd*sd>W+2.2)&(s.gd*sd<min(b,W+(22 if o['key']=='miami' else 8.5))); g[i,e]=paint(o['key'],i*tr.ds,s.gd[e]*sd-W)
                    else: g[i,k]={'a':1,'m':7,'g':2}[ty]
            for e in o['osm']:
                k={'runoffA':1,'gravel':2,'sand':2}.get(e['c'])
                if k is None or 'r' not in e: continue
                for a,r in e['r']:
                    if a!='o' or len(r)<3: continue
                    d,i,_=tr.near(r[:,0],r[:,1]); 
                    if d.min()>45: continue
                    J=np.arange(i.min()-3,i.max()+4) if np.ptp(i)<n/2 else np.arange(n); P=(tr.P[J%n][:,None]+tr.Rt[J%n][:,None]*s.gd[None,:,None]); from matplotlib.path import Path; ins=Path(r).contains_points(P.reshape(-1,2)).reshape(P.shape[:2]); ins&=ad>W-.3; sub=g[J%n]; sub[ins]=k; g[J%n]=sub
        # majority clean-up, tarmac shoulder next to the white line
        O=np.stack([cv2.GaussianBlur((np.pad(g,((20,20),(0,0)),'wrap')==k).astype(np.float32),(0,0),sigmaX=.9 if s.ph is None else 3.2,sigmaY=.8 if s.ph is None else 3.4)[20:-20]*(1.25 if (3<=k<=6 and s.ph is not None) else 1) for k in range(len(CL))]); s.g=O.argmax(0).astype(np.uint8)
        if s.ph is not None: s.g[(s.g>=3)&(s.g<=6)]=3; s.tidy()
        if s.ph is not None: s.g[:,(ad<W+1.1)&(ad>W-1)]=np.where(np.isin(s.g[:,(ad<W+1.1)&(ad>W-1)],[0]),1,s.g[:,(ad<W+1.1)&(ad>W-1)])
        s.O=np.pad(np.stack([cv2.GaussianBlur((np.pad(s.g,((20,20),(0,0)),'wrap')==k).astype(np.float32),(0,0),sigmaX=.8,sigmaY=.7) for k in range(len(CL))]),((0,0),(0,0),(0,0)))
    def tidy(s):
        """real zones are big and simple: absorb small islands into what surrounds them"""
        for it in range(2):
            for k,amin in((3,190),(4,150),(5,150),(6,200),(2,420),(1,260),(0,320)):   # cells of 2 m x 0.5 m = 1 m2
                m=(s.g==k).astype(np.uint8); n,lb,st,_=cv2.connectedComponentsWithStats(m,connectivity=4)
                for i in range(1,n):
                    if st[i,4]<amin:
                        x,y,w,h=st[i,:4]; y0,y1,x0,x1=max(0,y-2),y+h+2,max(0,x-2),x+w+2; L=lb[y0:y1,x0:x1]==i; ringm=cv2.dilate(L.astype(np.uint8),np.ones((3,3)))>0; v=s.g[y0:y1,x0:x1][ringm&~L]
                        if len(v): s.g[y0:y1,x0:x1][L]=np.bincount(v,minlength=9).argmax()
        W=s.o['tr'].W[0]; s.g[:,np.abs(s.gd)<W]=1
    def runoff_extent(s,q):
        """drivable run-off width per sample on side q (0 left, 1 right)"""
        W=s.o['tr'].W[0]; e=np.zeros(len(s.g)); ds=np.arange(W+1.,56,.5); 
        for i in range(len(s.g)):
            j=np.round(((1 if q else -1)*ds+D)/.5).astype(int); bad=(np.isin(s.g[i,j],(0,7)) if s.o['c']['kind']=='street' else s.g[i,j]==0).astype(float); c=np.convolve(bad,np.ones(7)/7,'same')>.6; k=np.argmax(c) if c.any() else len(c)-1; e[i]=ds[k]
        return gaussian_filter1d(e,4,mode='wrap')
    def surf_codes(s): return s.g
    def write(s,out):
        o=s.o; c=o['c']; pal={'grass':A(c['grass']) if c['grass']!='Dirt' else A('Dirt'),'tarmac':A('Asphalt_Runoff'),'gravel':A('Gravel'),'paving':A('ConcreteFloor')}; tl={'grass':2.6,'tarmac':3.2,'gravel':2.4,'paving':3.5}; pc={'red':'#b5202b','blue':'#26407f','white':'#dcdcd6','yellow':'#d8b92a','accent':c.get('accent','#1f97a8')}
        rng=np.random.default_rng(6); big=cv2.resize(rng.standard_normal((40,160)).astype(np.float32),(PW,PH),interpolation=cv2.INTER_CUBIC)
        for seg in range(NS):
            f,P=s.world(seg); mx=np.broadcast_to((f+20)[None].astype(np.float32),(PH,PW)).copy(); my=np.broadcast_to((((s.d+D)/.5))[:,None].astype(np.float32),(PH,PW)).copy()
            jit=cv2.resize(rng.standard_normal((PH//6,PW//6)).astype(np.float32),(PW,PH),interpolation=cv2.INTER_CUBIC); my+=jit*.32
            pr=np.stack([cv2.remap(s.O[k],my,mx,cv2.INTER_LINEAR) for k in range(len(CL))]); pq=pr*pr; pr=pq*pq*pr; pr/=pr.sum(0)+1e-9; img=np.zeros((PH,PW,3),np.float32); tx={}
            for n,t in tl.items():
                u=(P/t%1*1024).astype(np.float32); tx[n]=cv2.remap(pal[n],u[...,0],u[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
            asl=cv2.cvtColor(tx['tarmac']/255,cv2.COLOR_BGR2GRAY); asl/=asl.mean(); wear=np.clip(1-.16*np.clip(jit*.5+big*.6,0,2),.6,1)
            for k,n in enumerate(CL):
                if pr[k].max()<.02: continue
                if 3<=k<=6 and s.ph is not None:   # repaint the real artwork with crisp edges: snap the photo to the paint colours
                    mm=((P-[s.x0,s.z0])/s.r*2-.5).astype(np.float32); q=cv2.GaussianBlur(cv2.remap(s.imp,mm[...,0]+jit*.25,mm[...,1]+jit*.25,cv2.INTER_CUBIC),(0,0),2.2).astype(np.float32); PC=[((190,60,60),'#ad1f2a'),((255,255,255),'#d6d6d0'),((60,70,190),'#24397c'),((235,225,40),'#d4b52a'),((150,146,140),'#6d6d6b')]; dd=np.stack([((q-np.array(c_[::-1],np.float32))**2).sum(2) for c_,_ in PC]); w_=np.exp(-(dd-dd.min(0))/900.); w_/=w_.sum(0); layer=sum(w_[j][...,None]*np.array([int(h[i:i+2],16) for i in(5,3,1)],np.float32) for j,(_,h) in enumerate(PC))*(asl*wear)[...,None]; img+=layer*pr[k][...,None]; continue
                layer=tx[n] if n in tx else np.array([int(pc[n][i:i+2],16) for i in(5,3,1)],np.float32)[None,None]*(asl*wear)[...,None]; img+=layer*pr[k][...,None]
            if s.key in aerial.ID and s.ph is not None:   # carry the real tonal variation of the ground
                m=((P-[s.x0,s.z0])/s.r-.5).astype(np.float32); ph=cv2.remap(s.imb,m[...,0],m[...,1],cv2.INTER_LINEAR).astype(np.float32); nat=pr[0]+pr[1]*.45+pr[2]*.6; r=np.clip(ph/np.maximum(cv2.resize(cv2.GaussianBlur(cv2.resize(ph,(PW//16,PH//16),interpolation=cv2.INTER_AREA),(0,0),7.5),(PW,PH)),1),.72,1.3); img*=1+(r-1)*nat[...,None]
            else: img*=(1+.05*big)[...,None]
            cv2.imwrite(out+f'Verge{seg:02d}_A.jpg',img.clip(0,255).astype(np.uint8)[::-1],[1,90])
def paint(key,s,d):
    if key=='miami': return np.where(d<3.0,3,np.where(d<3.6,5,8)).astype(np.uint8)
    if key in('buddh','lasvegas','baku','montreal','madrid','zandvoort','hungaroring','mexico'): return np.ones(len(d),np.uint8)
    if key in('interlagos','jeddah'): return np.full(len(d),8,np.uint8)
    return np.full(len(d),[3,5,4][int(s/3.4)%3],np.uint8)
