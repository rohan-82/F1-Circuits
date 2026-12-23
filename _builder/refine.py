"""Recover F1 car positions (blue dots of the review plot, OpenF1 2026) and pull the centre line back wherever the cars run outside the modelled road."""
import cv2,numpy as np
from geo import *
SL={'cota':'united-states','miami':'miami','lasvegas':'las-vegas','interlagos':'brazil','montreal':'canada','baku':'azerbaijan'}
def cars(key,tr):
    i=cv2.imread(f'/home/claude/ext/nm/review/{SL[key]}/topdown.png'); b,g,r=[i[...,k].astype(int) for k in range(3)]; m=(abs(r-52)<40)&(abs(g-152)<30)&(abs(b-219)<35); 
    n,lb,st,ce=cv2.connectedComponentsWithStats(m.astype(np.uint8)); ce=ce[1:][(st[1:,4]>=3)]; ys,xs=np.nonzero(m); q=np.c_[xs,ys].astype(float)
    # frame + ticks give the exact scale; ICP only solves the translation/scale remainder
    c=q[(q[:,1]>60)]; 
    lo,hi=np.percentile(c,1,0),np.percentile(c,99,0); P=tr.P; pl,ph=np.percentile(P,1,0),np.percentile(P,99,0); s=np.mean((ph-pl)/(hi-lo)); t=(pl+ph)/2-s*(lo+hi)/2
    for k in range(80):
        z=c*s+t; d,j=tr.tree.query(z); w=d<max(12,60-k*1.5); A=c[w];B=P[j[w]]; ca,cb=A.mean(0),B.mean(0); s2=((A-ca)*(B-cb)).sum()/((A-ca)**2).sum(); s,t=s2,cb-s2*ca
    z=c*s+t; d,j=tr.tree.query(z); return z[d<45],s
def rebuild_lv_t5(tr,z):
    """Koval -> Sands right-hander: mapped line is on the wrong carriageway (29.6 m off). Rebuild it from the 2026 car positions."""
    a,b=tr.idx(1335),tr.idx(1690); A,B=tr.P[a],tr.P[b]; m=(z[:,0]>A[0]-25)&(z[:,0]<B[0]+2)&(z[:,1]<A[1]+2)&(z[:,1]>A[1]-140); q=z[m]; k=q[:,0]-q[:,1]; o=np.argsort(k); q,k=q[o],k[o]
    kk=np.arange(k[0],k[-1],6.); pts=np.array([np.median(q[np.abs(k-c)<7],0) for c in kk if (np.abs(k-c)<7).any()]); pts=np.vstack([A,pts[3:-1],B]); 
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(pts,axis=0).T))]; t=np.linspace(0,d[-1],int(d[-1]/2)); p=np.c_[np.interp(t,d,pts[:,0]),np.interp(t,d,pts[:,1])]; p=gaussian_filter1d(p,5,axis=0,mode='nearest'); g=np.gradient(p,axis=0); g/=np.linalg.norm(g,axis=1,keepdims=True); L=np.c_[g[:,1],-g[:,0]]   # left = outside
    h=np.unwrap(np.arctan2(g[:,1],g[:,0])); cv=np.clip(gaussian_filter1d(np.gradient(h),6)/.03,0,1); f=smooth(np.minimum(np.arange(len(p)),len(p)-1-np.arange(len(p)))/14.); p=p+L*((1.2+3.6*cv)*f)[:,None]
    old=tr.P; new=np.vstack([old[:a],p,old[b+1:]]); y=np.r_[tr.y[:a],np.interp(np.linspace(a,b,len(p)),np.arange(tr.n),tr.y),tr.y[b+1:]]; D=np.r_[0,np.cumsum(np.hypot(*(np.roll(new,-1,0)-new).T))]; n=int(round(D[-1]/2)); t=np.arange(n)*D[-1]/n; W=tr.W[0]; Q=np.vstack([new,new[:1]]); tr.n=n; tr.P=gaussian_filter1d(np.c_[np.interp(t,D,Q[:,0]),np.interp(t,D,Q[:,1])],1.5,axis=0,mode='wrap'); tr.y=np.interp(t,D,np.r_[y,y[:1]]); tr.finish(W)
def refine(key,tr,verbose=True):
    z,s=cars(key,tr)
    if key=='lasvegas': rebuild_lv_t5(tr,z)
    for it in range(4):
        d,i,off=tr.near(z[:,0],z[:,1]); o=np.full(tr.n,np.nan)
        for a in range(tr.n):
            pass
        idx=np.argsort(i); ii=i[idx]; oo=off[idx]; ok=np.abs(oo)<40; ii,oo=ii[ok],oo[ok]; g=np.arange(tr.n); med=np.zeros(tr.n); 
        lo=np.searchsorted(ii,g-4); hi=np.searchsorted(ii,g+5); has=hi-lo>=2; med[has]=[np.median(oo[a:b]) for a,b in zip(lo[has],hi[has])]; med=np.interp(g,g[has],med[has]) if has.any() else med
        lim=tr.W-1.6; ex=np.sign(med)*np.maximum(np.abs(med)-lim,0)
        if it==0: r0=(np.mean(np.abs(oo)),np.percentile(np.abs(oo),95),np.abs(med).max(),int((np.abs(ex)>.5).sum()*tr.ds))
        ex=gaussian_filter1d(ex,7,mode='wrap'); tr.P=tr.P+tr.Rt*ex[:,None]; mk=np.clip(maximum_filter1d(np.abs(ex),25,mode='wrap')*4,0,1)[:,None]; tr.P=tr.P*(1-mk)+gaussian_filter1d(tr.P,1.5,axis=0,mode='wrap')*mk; 
        # uniform resample, heights follow by position
        old=tr.P.copy(); yy=tr.y.copy(); W=tr.W[0]; L=np.hypot(*(np.roll(old,-1,0)-old).T); D=np.r_[0,np.cumsum(L)]; n=tr.n; t=np.arange(n)*D[-1]/n; Q=np.vstack([old,old[:1]]); tr.P=np.c_[np.interp(t,D,Q[:,0]),np.interp(t,D,Q[:,1])]; tr.y=np.interp(t,D,np.r_[yy,yy[:1]]); tr.finish(W)
    d,i,off=tr.near(z[:,0],z[:,1]); w=np.abs(off)<40; r1=(np.mean(np.abs(off[w])),np.percentile(np.abs(off[w]),95),np.abs(off[w]).max())
    if verbose: print(key,'minR',round(1/np.abs(tr.k).max(),1),'m/px %.3f'%s,'before mean/p95/max/len_outside',np.round(r0,2),'after',np.round(r1,2),'L',round(tr.L,1),'official',tr.official)
    return dict(before=[float(x) for x in r0],after=[float(x) for x in r1])
def separate(tr,gap=1.25):
    """parallel carriageways: keep room for both roads plus a wall between them"""
    moved=0.
    for _ in range(60):
        d,j=tr.tree.query(tr.P,k=60); da=np.abs(tr.s[j]-tr.s[:,None]); da=np.minimum(da,tr.L-da); dd=np.where(da>90,d,1e9); k=dd.argmin(1); m=dd[np.arange(tr.n),k]; sh=np.clip(2*(tr.W+gap)-m,0,3)
        if sh.max()<.05: break
        v=tr.P-tr.P[j[np.arange(tr.n),k]]; v/=np.maximum(np.linalg.norm(v,axis=1,keepdims=True),1e-6); off=gaussian_filter1d((v*tr.Rt).sum(1)*sh*.55,6,mode='wrap'); moved+=np.abs(off).max(); tr.P=tr.P+tr.Rt*off[:,None]; tr.finish(tr.W[0])
    ds=np.hypot(*(np.roll(tr.P,-1,0)-tr.P).T); D=np.r_[0,np.cumsum(ds)]; n=int(round(D[-1]/2)); t=np.arange(n)*D[-1]/n; Q=np.vstack([tr.P,tr.P[:1]]); y=np.r_[tr.y,tr.y[:1]]; W=tr.W[0]; tr.n=n; tr.P=np.c_[np.interp(t,D,Q[:,0]),np.interp(t,D,Q[:,1])]; tr.y=np.interp(t,D,y); tr.finish(W); return float(moved)
if __name__=='__main__':
    import circuit as c
    for k in SL: o=c.prep(k); refine(k,o['tr'])
