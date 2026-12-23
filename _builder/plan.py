"""top-down QA drawing: walls, road, stands over the photo"""
import sys,cv2,pickle,numpy as np,aerial
k=sys.argv[1]; d=pickle.load(open(f'out/{k}_dbg.pkl','rb')); P,R,B=d['P'],d['Rt'],d['B']; lo=P.min(0)-70; hi=P.max(0)+70; r=float(sys.argv[2]) if len(sys.argv)>2 else .8; im=np.full((int((hi-lo)[1]/r),int((hi-lo)[0]/r),3),235,np.uint8)
if k in aerial.ID:
    a,x0,z0,q=aerial.load(k); M=np.float32([[q/r,0,(x0-lo[0])/r],[0,q/r,(z0-lo[1])/r]]); im=cv2.warpAffine(a,M,im.shape[1::-1])
T=lambda q:((q-lo)/r*8).astype(np.int32)
for o,c in((-d['W'],(0,255,255)),(d['W'],(0,255,255)),(-B[0],(0,0,255)),(B[1],(255,0,255))): cv2.polylines(im,[T(P+R*o[:,None])],True,c,1,cv2.LINE_AA,3)
cv2.polylines(im,[T(d['p'])],False,(0,255,0),1,cv2.LINE_AA,3)
for s in range(0,int(d['n']*d['ds']),200): q=T(P[int(s/d['ds'])])//8; cv2.putText(im,str(s),tuple(int(v) for v in q),0,.42,(255,255,0) if k in aerial.ID else (160,0,0),1)
cv2.imwrite('out/plan.jpg',im); print(im.shape)
