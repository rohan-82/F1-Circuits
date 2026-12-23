"""Buddh centre line from the published circuit map + heights from the Tilke 3D drawing -> buddh_line.json"""
import cv2,numpy as np,json
from scipy.ndimage import gaussian_filter1d,map_coordinates
from scipy.optimize import least_squares
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree
import circuit
im=cv2.imread('/mnt/user-data/uploads/7fc41961-image.png'); hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV).astype(int)
w=((hsv[...,0]>90)&(hsv[...,0]<114)&(hsv[...,1]>40)&(hsv[...,2]>140)).astype(np.float32)
C=np.array([(1025,742),(1150,733),(1245,730),(1270,760),(1280,820),(1310,880),(1380,920),(1450,950),(1470,980),(1450,995),(1200,993),(900,993),(600,993),(360,992),(325,965),(340,915),(450,810),(560,700),(650,615),(645,560),(615,515),(560,520),(480,490),(415,465),(400,410),(360,375),(250,340),(160,310),(130,260),(145,200),(200,165),(270,160),(315,195),(380,290),(460,380),(510,405),(590,378),(700,410),(800,445),(828,490),(800,550),(700,650),(610,735),(640,770),(800,760)],float)/3
def res(P,n): Q=np.vstack([P,P[:1]]); a=np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))]; t=np.linspace(0,a[-1],n,endpoint=False); return np.c_[np.interp(t,a,Q[:,0]),np.interp(t,a,Q[:,1])],a[-1]
P,_=res(C,1500); o_=np.arange(-7,7.01,.25)
for it in range(30):
    T=np.roll(P,-1,0)-np.roll(P,1,0); T/=np.linalg.norm(T,axis=1,keepdims=True); N=np.c_[-T[:,1],T[:,0]]; S=P[:,None]+N[:,None]*o_[None,:,None]; v=map_coordinates(w,[S[...,1],S[...,0]],order=1)*np.exp(-(o_/4.)**2); k=v.sum(1)>4; sh=np.where(k,(v*o_).sum(1)/np.maximum(v.sum(1),1e-6),0); sh=gaussian_filter1d(sh,3,mode='wrap'); P=P+N*sh[:,None]*.7; P=gaussian_filter1d(P,2.2,axis=0,mode='wrap'); P,L=res(P,1500)
P=gaussian_filter1d(P,3,axis=0,mode='wrap'); P,L=res(P,1500); mpp=5125/L; print('m per pixel',mpp,'share of samples on the blue line',k.mean(),'residual px',np.abs(sh).mean())
S0=circuit.svg_track(); Q=(P-P.mean(0))*mpp; R=res(S0,1500)[0]; best=min(((np.linalg.svd(Q.T@(np.roll(R,-j,0)-R.mean(0)))[1].sum()*-1,j) for j in range(0,1500,5))); Y=np.roll(R,-best[1],0)-R.mean(0); U,_,Vt=np.linalg.svd(Q.T@Y); Rm=U@np.diag([1,np.linalg.det(U@Vt)])@Vt; W=Q@Rm; W,_=res(W,2563)
d=np.roll(W,-1,0)-np.roll(W,1,0); h=np.unwrap(np.arctan2(d[:,1],d[:,0])); print('turn total',np.degrees(h[-1]-h[0]))
# ---- Tilke drawing
z=np.load('out/be.npz'); M=z['M']; B=M[:,[0,3]]; ds=5125/2563; s0=[]
near=lambda vx,vy:int(np.argmin(np.hypot(*((P-np.array([vx,vy])/3).T)))/1500*2563)
crn={'T3':((1470,980),(93,111)),'T4':((325,975),(946,287)),'T1':((1262,735),(167,235)),'T16':((600,745),(673,329)),'T15':((830,490),(428,411)),'T10':((130,240),(882,606)),'T5':((655,600),(578,394)),'T14':((590,378),(573,485))}
A=[]; idx=[near(*a) for a,_ in crn.values()]; px=np.array([b for _,b in crn.values()],float)
for (X,Z),(u,v) in zip(W[idx]/500,px): A+=[[X,Z,1,0,0,0,-u*X,-u*Z,-u],[0,0,0,X,Z,1,-v*X,-v*Z,-v]]
H=np.linalg.svd(np.array(A))[2][-1]; H/=H[8]; hh=H[:8]
def proj(h,XY): q=np.c_[XY/500.,np.ones(len(XY))]@np.append(h,1).reshape(3,3).T; return q[:,:2]/q[:,2:]
print('corner residual px',np.round(np.hypot(*(proj(hh,W[idx])-px).T),1))
for it in range(50):
    q=proj(hh,W); dd,j=cKDTree(q).query(B); m=dd<max(7,30-it); tq=np.roll(q,-1,0)-np.roll(q,1,0); tq/=np.linalg.norm(tq,axis=1,keepdims=True); nn=np.c_[-tq[j[m],1],tq[j[m],0]]
    hh=least_squares(lambda h_:((proj(h_,W[j[m]])-B[m])*nn).sum(1),hh,x_scale=np.abs(hh)+1e-3,loss='soft_l1').x
q=proj(hh,W); dd,j=cKDTree(q).query(B); m=dd<9; print('Tilke agreement: inliers',m.mean(),'median px',np.median(dd),'p90',np.percentile(dd,90))
v=cv2.imread('/mnt/user-data/uploads/bbeb7556-image.png'); [cv2.circle(v,(int(a),int(b)),1,(0,0,255),-1) for a,b in q]; v2=cv2.resize(im,None,fx=2,fy=2); [cv2.circle(v2,(int(a*2),int(b*2)),1,(0,0,255),-1) for a,b in P]; v2=cv2.resize(v2,(1024,int(v2.shape[0]*1024/v2.shape[1]))); cv2.imwrite('out/s.jpg',np.vstack([v[30:640],v2]))
# heights
Hm=np.append(hh,1).reshape(3,3)
def vs(X,Z):
    f=lambda x,y:(lambda q:q[:2]/q[2])(Hm@np.array([x/500,y/500,1])); J=np.c_[f(X+1,Z)-f(X-1,Z),f(X,Z+1)-f(X,Z-1)]/2; G=J@J.T; c1c2=-G[0,1]; D=G[0,0]-G[1,1]; return 5*np.sqrt((np.hypot(D,2*c1c2)+D)/2)
s=j*ds; hp=M[:,3]-M[:,2]; K=[];V=[]
for c in range(0,5125,40):
    k=m&(np.abs(s-c)<24)
    if k.sum()>=6: K.append(c); V.append(np.median(hp[k])/vs(*W[int(c/ds)%2563]))
K=np.array(K);V=np.array(V); print('raw metres',list(zip(K.tolist(),np.round(V,1).tolist())))
np.savez('out/bt.npz',W=W,K=K,V=V,P=P,mpp=mpp)
