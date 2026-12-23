"""Buddh height profile measured from the Tilke 3D layout drawing (22.02.2010, 5x vertical exaggeration)"""
import cv2,numpy as np,json
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
from circuit import prep
im=cv2.imread('/mnt/user-data/uploads/bbeb7556-image.png').astype(float); g=im.mean(2); o=prep('buddh'); tr=o['tr']; P=tr.P
# column runs: white top band, then wall (170..215), then background shadow
M=[]
for x in range(88,952):
    c=g[:,x]; y=50
    while y<640:
        if c[y]>228:
            a=y
            while c[y]>222: y+=1
            if 3<=y-a<=40:
                q=y
                while q<y+4 and c[q]>205: q+=1     # antialias
                e=q
                while e<q+70 and 172<c[e]<213: e+=1
                if e-q>=1 and c[min(e+2,749)]<166 : M.append((x,(a+y)/2,y,e+ (c[e]-150)/45 if c[e]<172 else e,y-a))
        y+=1
M=np.array(M); 
def keep(m): x,y=m[0],m[1]; return not((x>470 and x<520 and 255<y<300) or (x<340 and y>420) or (x>960))
M=np.array([m for m in M if keep(m)]); print('samples',len(M))
B=np.c_[M[:,0],M[:,3]]
s0=[920,2130,420,4830,4420,3480,2720,4030]; px=[(93,111),(946,287),(167,235),(673,329),(428,411),(882,606),(578,394),(573,485)]
idx=lambda s:int(s/tr.ds)%tr.n
W=np.array([P[idx(s)] for s in s0])/500.; px=np.array(px,float)
A=[]
for (X,Z),(u,v) in zip(W,px): A+=[[X,Z,1,0,0,0,-u*X,-u*Z,-u],[0,0,0,X,Z,1,-v*X,-v*Z,-v]]
H=np.linalg.svd(np.array(A)*1.)[2][-1]; H/=H[8]
def proj(h,XY): q=np.c_[XY/500.,np.ones(len(XY))]@np.append(h[:8],1).reshape(3,3).T; return q[:,:2]/q[:,2:]
h=H[:8]; print('init err',np.abs(proj(h,W*500)-px).max())
for it in range(40):
    q=proj(h,P); d,j=cKDTree(q).query(B); lim=max(5,30-it*1.5); m=d<lim
    f=lambda h_:((proj(h_,P[j[m]])-B[m])*nn).sum(1)
    tq=np.roll(q,-1,0)-np.roll(q,1,0); tq/=np.linalg.norm(tq,axis=1,keepdims=True); nn=np.c_[-tq[j[m],1],tq[j[m],0]]
    h=least_squares(f,h,x_scale=np.abs(h)+1e-3,loss='soft_l1').x
q=proj(h,P); d,j=cKDTree(q).query(B); m=d<6; print('inliers',m.mean(),'median px',np.median(d[m]))
# camera from homography: square pixels, principal point = image centre (assumption) -> vertical pixels per metre
K0=np.append(h,1).reshape(3,3)@np.diag([1/500,1/500,1]); T=np.array([[1,0,-512],[0,1,-375],[0,0,1.]]); G=T@K0; a,b=G[:,0],G[:,1]
f2=-(a[0]*b[0]+a[1]*b[1])/(a[2]*b[2]); f2b=-((a[0]**2+a[1]**2)-(b[0]**2+b[1]**2))/(a[2]**2-b[2]**2); print('focal^2 estimates',f2,f2b)
img=im.astype(np.uint8).copy(); [cv2.circle(img,(int(u),int(v)),1,(0,0,255),-1) for u,v in q]; [cv2.circle(img,(int(x),int(y)),1,(0,160,0),-1) for x,y in B]; cv2.imwrite('out/s.jpg',cv2.resize(img[40:640],None,fx=1.7,fy=1.7))
np.savez('out/be.npz',M=M,j=j,m=m,h=h,s=j*tr.ds,hp=M[:,3]-M[:,2])
s=j*tr.ds; hp=M[:,3]-M[:,2]
for c in range(0,5120,80):
    k=m&(np.abs(s-c)<40)
    if k.sum()>2: print(c,k.sum(),round(np.median(hp[k]),1),'iqr',np.round(np.percentile(hp[k],[15,85]),1))
