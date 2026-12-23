import numpy as np, json, base64, math, cv2, re
from collections import defaultdict
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d, minimum_filter1d, maximum_filter1d, gaussian_filter, map_coordinates
import mapbox_earcut as earcut
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely import affinity
NM='/home/claude/ext/nm/web/'
def smooth(x): x=np.clip(x,0,1); return x*x*(3-2*x)

class Scene:
    """meshes keyed (object, material). Frame here: x east, y up, z south (same as the game's sim frame)."""
    def __init__(s): s.p=defaultdict(list); s.nrm={}
    def add(s,obj,mat,V,F,UV,up=False):
        V=np.asarray(V,float).reshape(-1,3); F=np.asarray(F,int).reshape(-1,3); UV=np.asarray(UV,float).reshape(-1,2)
        if not len(F): return
        if up:
            a,b,c=V[F[:,0]],V[F[:,1]],V[F[:,2]]; ny=np.cross(b-a,c-a)[:,1]; F=F.copy(); f=ny<0; F[f]=F[f][:,::-1]
        s.p[(obj,mat)].append((V,F,UV))
    def quad(s,obj,mat,a,b,c,d,uv=((0,0),(1,0),(1,1),(0,1))): s.add(obj,mat,[a,b,c,d],[[0,1,2],[0,2,3]],uv)
    def box(s,obj,mat,c,size,yaw=0,uvm=None,bottom=False):
        """c = centre of base; size (length along yaw, height, width)"""
        l,h,w=size; ca,sa=math.cos(yaw),math.sin(yaw); P=[]
        for y in(0,h):
            for x,z in((-l/2,-w/2),(l/2,-w/2),(l/2,w/2),(-l/2,w/2)): P.append((c[0]+x*ca-z*sa,c[1]+y,c[2]+x*sa+z*ca))
        P=np.array(P); V=[];F=[];U=[]
        def q(i,j,k,m,du,dv):
            n=len(V); V.extend([P[i],P[j],P[k],P[m]]); F.extend([[n,n+1,n+2],[n,n+2,n+3]]); t=uvm or 1.; U.extend([(0,0),(du/t,0),(du/t,dv/t),(0,dv/t)])
        q(1,0,4,5,l,h); q(3,2,6,7,l,h); q(2,1,5,6,w,h); q(0,3,7,4,w,h); q(5,4,7,6,l,w)
        if bottom: q(0,1,2,3,l,w)
        s.add(obj,mat,V,F,U)
    def tube(s,obj,mat,a,b,r0,r1=None,n=8,vs=2.):
        a,b=np.array(a,float),np.array(b,float); r1=r0 if r1 is None else r1; d=b-a; L=np.linalg.norm(d); 
        if L<1e-6: return
        d/=L; t=np.array([0,1,0]) if abs(d[1])<.9 else np.array([1,0,0]); u=np.cross(d,t);u/=np.linalg.norm(u); v=np.cross(d,u); th=np.linspace(0,2*np.pi,n+1); c=np.cos(th)[:,None]*u+np.sin(th)[:,None]*v
        V=np.vstack([a+c*r0,b+c*r1]); F=[]
        for i in range(n): F+=[[i,i+1,n+1+i+1],[i,n+2+i,n+1+i]]
        U=[(i/n,0) for i in range(n+1)]+[(i/n,L/vs) for i in range(n+1)]; s.add(obj,mat,V,np.array(F),U)
    def merged(s):
        out={}
        for k,l in s.p.items():
            o=0;V=[];F=[];U=[]
            for v,f,u in l: V.append(v);F.append(f+o);U.append(u);o+=len(v)
            out[k]=(np.vstack(V),np.vstack(F),np.vstack(U))
        return out
def grid_faces(nr,nc):
    i=np.arange((nr-1)*nc).reshape(nr-1,nc)[:,:-1].ravel(); return np.vstack([np.c_[i,i+1,i+nc+1],np.c_[i,i+nc+1,i+nc]])
def poly_tri(rings):
    v=np.vstack(rings).astype(np.float32); e=np.cumsum([len(r) for r in rings]).astype(np.uint32); return v.astype(float),earcut.triangulate_float32(v,e).reshape(-1,3).astype(int)
def dgrid(g): a=np.frombuffer(base64.b64decode(g['d']),'<i2').astype(float).reshape(g['N'],g['N'])/10; return a,g['cx']-g['half'],g['cz']-g['half'],g['step']

class Track:
    def __init__(s,P,Y,length,W,step=2.):
        P=np.asarray(P,float); d=np.r_[0,np.cumsum(np.hypot(*(np.roll(P,-1,0)-P).T))]; L=d[-1]; n=int(round(L/step)); t=np.arange(n)*L/n
        Q=np.vstack([P,P[:1]]); xy=np.c_[np.interp(t,d,Q[:,0]),np.interp(t,d,Q[:,1])]; xy=gaussian_filter1d(xy,1.6,axis=0,mode='wrap')
        s.P=xy; s.n=n; y=np.interp(t,d,np.r_[Y,Y[:1]]); s.y=gaussian_filter1d(y,5,mode='wrap')
        s.finish(W); s.official=length
    def finish(s,W):
        xy=s.P; g=np.roll(xy,-1,0)-np.roll(xy,1,0); s.T=g/np.linalg.norm(g,axis=1,keepdims=True); s.Rt=np.c_[-s.T[:,1],s.T[:,0]]  # right of travel (x east,z south)
        ds=np.hypot(*(np.roll(xy,-1,0)-xy).T); s.s=np.r_[0,np.cumsum(ds)[:-1]]; s.L=ds.sum(); s.ds=s.L/s.n
        h=np.unwrap(np.arctan2(s.T[:,1],s.T[:,0])); k=np.gradient(np.r_[h[-6:]-(h[-1]-h[0]+(h[1]-h[0])),h,h[:6]+(h[-1]-h[0]+(h[1]-h[0]))])[6:-6]/s.ds; s.k=gaussian_filter1d(k,3,mode='wrap')  # >0 = right turn
        s.W=np.broadcast_to(np.asarray(W,float),(s.n,)).copy(); s.bank=np.zeros(s.n); s.tree=cKDTree(xy)  # game stores ONE height per lap position -> road must be level across, or cars float/sink
    def idx(s,a): return int(round((a%s.L)/s.ds))%s.n
    def rng(s,a,b): 
        i=int(round(a/s.ds)); j=int(round(b/s.ds)); j=j if j>i else j+s.n; return np.arange(i,j+1)
    def at(s,i,d,h=0.):
        """point at offset d (right +) with height above the road surface plane"""
        i=np.asarray(i)%s.n; d=np.asarray(d,float); p=s.P[i]+s.Rt[i]*d[...,None]; y=s.y[i]-s.bank[i]*np.clip(d,-s.W[i]-3,s.W[i]+3)+h; return np.stack([p[...,0],np.broadcast_to(y,p[...,0].shape),p[...,1]],-1)
    def near(s,x,z): 
        d,i=s.tree.query(np.c_[np.ravel(x),np.ravel(z)]); v=np.c_[np.ravel(x),np.ravel(z)]-s.P[i]; return d,i,(v*s.Rt[i]).sum(1)

def sweep(sc,tr,obj,mat,I,prof,ulen=4.,side=None,vs=4.,up=False,flip=False,dy=None):
    """prof: list of (d,h) arrays/scalars; u along profile, v along lap"""
    I=np.asarray(I); r=len(I); c=len(prof); V=np.zeros((r,c,3)); 
    for j,(d,h) in enumerate(prof): V[:,j]=tr.at(I,np.broadcast_to(d,(r,)),np.broadcast_to(h,(r,)))
    if dy is not None: V[...,1]+=dy[I%tr.n][:,None]
    seg=np.r_[0,np.cumsum(np.linalg.norm(np.diff(V[r//2],axis=0),axis=1))]
    U=np.zeros((r,c,2)); U[...,0]=seg[None]/ulen; U[...,1]=(I*tr.ds)[:,None]/vs
    F=grid_faces(r,c); F=F[:,::-1] if flip else F; sc.add(obj,mat,V,F,U,up=up)

def cell(x,z,q=300): return f'{int(math.floor(x/q))+20:02d}{int(math.floor(z/q))+20:02d}'

class Ground:
    """terrain: DEM shape re-levelled onto the measured track heights"""
    def __init__(g,tr,dem,B,margin=420,step=8.,pit=None,synth=None):
        lo=tr.P.min(0)-margin; hi=tr.P.max(0)+margin; g.step=step; g.x0,g.z0=lo; g.nx=int((hi[0]-lo[0])/step)+2; g.nz=int((hi[1]-lo[1])/step)+2
        X,Z=np.meshgrid(g.x0+np.arange(g.nx)*step,g.z0+np.arange(g.nz)*step); g.X,g.Z=X,Z
        if dem: 
            a,x0,z0,st=dgrid(dem['near']); a=gaussian_filter(a,5); base=lambda x,z:map_coordinates(a,[(z-z0)/st,(x-x0)/st],order=1,mode='nearest')
        else: base=synth
        g.base=base; b=base(X,Z); d,i,off=tr.near(X,Z); d=d.reshape(X.shape); i=i.reshape(X.shape); off=off.reshape(X.shape)
        J=np.arange(0,tr.n,15); res=tr.y[J]-base(tr.P[J,0],tr.P[J,1]); t2=cKDTree(tr.P[J]); dd,ii=t2.query(np.c_[X.ravel(),Z.ravel()],k=14); w=1/(dd+25)**2; corr=((w*res[ii]).sum(1)/w.sum(1)).reshape(X.shape)
        far=np.median(res); f=smooth((d-250)/500); b=b+corr*(1-f)+far*f
        lim=np.where(off>0,B[1][i],B[0][i])
        # screened membrane: corridor cells are pinned to the road level, everything between relaxes smoothly (no creases between nearby parts of the lap)
        from scipy.sparse import coo_matrix,diags; from scipy.sparse.linalg import cg
        J=np.arange(0,tr.n,2); C=[]   # terrain never pokes through a run-off, even when another part of the lap is closer
        for q,sg in((0,-1),(1,1)):
            for dd_ in np.arange(0,60,4.): k=J[B[q][J]+1>=dd_]; C.append(np.c_[tr.P[k]+tr.Rt[k]*(sg*dd_),tr.y[k]])
        C=np.vstack(C); e,j=cKDTree(C[:,:2]).query(np.c_[X.ravel(),Z.ravel()],k=10,distance_upper_bound=1.45*step); yy=np.where(np.isfinite(e),np.r_[C[:,2],1e9][np.minimum(j,len(C))],1e9).min(1).reshape(X.shape)
        ys=gaussian_filter1d(tr.y,3,mode='wrap')[i]; fix=(d<=lim+1.5)|(yy<1e8); c0=np.where(fix,np.minimum(ys,np.where(yy<1e8,yy,1e9))-b,0.); N_=fix.size; id_=np.arange(N_).reshape(fix.shape); L2=(60./step)**-2
        free=~fix; I_=[];J_=[];
        for dy_,dx_ in((0,1),(0,-1),(1,0),(-1,0)):
            nb=np.roll(np.roll(id_,-dy_,0),-dx_,1); I_.append(id_[free]); J_.append(nb[free])
        I_=np.concatenate(I_);J_=np.concatenate(J_); rhs=np.zeros(N_); fx=fix.ravel(); cc=c0.ravel(); m_=fx[J_]; np.add.at(rhs,I_[m_],cc[J_[m_]]); A_=coo_matrix((-np.ones((~m_).sum()),(I_[~m_],J_[~m_])),(N_,N_)).tocsr()+diags(np.where(fx,1.,4.+L2)); rhs=np.where(fx,cc,rhs); sol,_=cg(A_,rhs,x0=cc,rtol=1e-6,maxiter=2500); H=b+sol.reshape(fix.shape)
        Hs=gaussian_filter(H,1.2); w2=smooth((d-lim-3)/10); H=H*(1-w2)+Hs*w2; g.lim=lim; g.d=d; g.idx=i; g.far=far
        g.H=H; g.low=H-np.where(d<lim+9,.7,0.)
        g.low=np.minimum(g.low,yy-.6)
        if pit is not None: t,py,w=pit; e,j=cKDTree(t).query(np.c_[X.ravel(),Z.ravel()]); e=e.reshape(X.shape); g.low=np.where(e<w+11,np.minimum(g.low,py[j].reshape(X.shape)-.7),g.low)
    def hl(g,x,z):
        """height of the terrain mesh as rendered"""
        x=np.atleast_1d(np.asarray(x,float)); z=np.atleast_1d(np.asarray(z,float)); return map_coordinates(g.low,[(z-g.z0)/g.step,(x-g.x0)/g.step],order=1,mode='nearest')
    def ht(g,x,z):
        """exact height of the terrain triangles"""
        x=np.atleast_1d(np.asarray(x,float)); z=np.atleast_1d(np.asarray(z,float)); u=np.clip((x-g.x0)/g.step,0,g.nx-1.001); v=np.clip((z-g.z0)/g.step,0,g.nz-1.001); j,i=u.astype(int),v.astype(int); a,b=u-j,v-i; L=g.low; h0,hx,hz,h1=L[i,j],L[i,j+1],L[i+1,j],L[i+1,j+1]; return np.where(a>=b,h0+(hx-h0)*a+(h1-hx)*b,h0+(hz-h0)*b+(h1-hz)*a)
    def h(g,x,z):
        x=np.asarray(x,float); r=map_coordinates(g.H,[(np.atleast_1d(np.asarray(z,float))-g.z0)/g.step,(np.atleast_1d(x)-g.x0)/g.step],order=1,mode='nearest')
        if getattr(g,'farg',None):
            X=np.atleast_1d(x); Z=np.atleast_1d(np.asarray(z,float)); out=(X<g.x0)|(X>g.x0+(g.nx-1)*g.step)|(Z<g.z0)|(Z>g.z0+(g.nz-1)*g.step)
            if out.any(): a,b,s,Y=g.farg; r=np.where(out,map_coordinates(Y,[(Z-b)/s,(X-a)/s],order=1,mode='nearest')-.8,r)
        return r if x.ndim else r[0]
