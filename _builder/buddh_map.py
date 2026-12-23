import cv2,numpy as np
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
from circuit import prep
im=cv2.imread('/mnt/user-data/uploads/7fc41961-image.png'); print(im.shape); hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV); sx=im.shape[1]/530
m=((hsv[...,0]>92)&(hsv[...,0]<112)&(hsv[...,1]>45)&(hsv[...,2]>150)).astype(np.uint8); m[:, :int(12*sx)]=0; m[int(150*sx):int(275*sx),:int(75*sx)]=0
n,lb,st,_=cv2.connectedComponentsWithStats(cv2.dilate(m,np.ones((5,5)))); m=m*(lb==1+st[1:,4].argmax()); B=np.argwhere(m>0)[:,::-1].astype(float); print(len(B))
tr=prep('buddh')['tr']; P=tr.P.copy(); P=P   # x east, z south
def app(p,Q): return Q@np.array([[p[0],p[1]],[p[2],p[3]]]).T/100+p[4:6]
s0=[430,900,2130,4830,4400,3480]; px=np.array([(432,247),(492,327),(110,331),(205,243),(283,150),(48,85)],float)*sx
W=np.array([P[int(s/tr.ds)] for s in s0]); A=np.c_[W/100,np.ones(6)]; C=np.linalg.lstsq(A,px,rcond=None)[0]; p=np.r_[C[0,0],C[1,0],C[0,1],C[1,1],C[2]]
for sim in(0,1):
    for it in range(40):
        q=app(p,P); d,j=cKDTree(q).query(B); k=d<max(6,25-it); d2,j2=cKDTree(B).query(q); tq=np.roll(q,-1,0)-np.roll(q,1,0); tq/=np.linalg.norm(tq,axis=1,keepdims=True); nn=np.c_[-tq[:,1],tq[:,0]]
        p=least_squares(lambda p_:((app(p_,P[j[k]])-B[k])*nn[j[k]]).sum(1),p,loss='soft_l1').x
    break
M=np.array([[p[0],p[1]],[p[2],p[3]]]); sv=np.linalg.svd(M)[1]; print('px/100m',sv,'rot',np.degrees(np.arctan2(M[1,0],M[0,0])))
q=app(p,P); d2,_=cKDTree(B).query(q); mpp=100/sv.mean()
for s in range(0,5120,160): i=int(s/tr.ds); print(s,round(d2[i]*mpp),end=' | ')
v=cv2.resize(im,None,fx=3/sx,fy=3/sx,interpolation=cv2.INTER_CUBIC); [cv2.circle(v,(int(a*3/sx),int(b*3/sx)),1,(0,0,255),-1) for a,b in q]; cv2.imwrite('out/s.jpg',v); np.savez('out/bm.npz',p=p,B=B,sx=sx)
