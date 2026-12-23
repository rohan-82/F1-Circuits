import cv2,json,glob,pickle,numpy as np
ID={'cota':'kk3nli 2ywlwe akut7t vp8jt8 1e6l76 xvj2h3 khs1e9 36cidz uqrsy5 8ec1og m481t5 n8ftqa','miami':'yz31nk qlsoir ojxfb0 e05sc9 ezk0uy 1tm20j i51vvl ui1a6f c4wez6'}
PL=json.load(open('/home/claude/gz/aer/plan.json'))
def stitch():
    for k,s in ID.items():
        p=PL[k]; W,H=p['W'],p['H']; im=np.zeros((p['nz']*H,p['nx']*W,3),np.uint8)
        for (i,j,_),n in zip(p['tiles'],s.split()): w_,s_,e_,n_=map(float,_.split(',')); t=cv2.imread(glob.glob(f'/tmp/claude-tool-results/*/*-{n}-*')[0]); f=((n_-s_)/H)/((e_-w_)/W); h0,w0=t.shape[:2]; M=np.float32([[W/w0,0,.5*W/w0-.5],[0,H/(h0*f),H/2-(h0/2)*H/(h0*f)]]); im[j*H:j*H+H,i*W:i*W+W]=cv2.warpAffine(t,M,(W,H),flags=cv2.INTER_CUBIC)
        cv2.imwrite(f'/home/claude/gz/aer/{k}.png',im); print(k,im.shape)
def load(k): p=PL[k]; return cv2.imread(f'/home/claude/gz/aer/{k}.png'),p['x0'],p['z0'],p['r']
if __name__=='__main__':
    stitch()
    for k in ID:
        im,x0,z0,r=load(k); d=pickle.load(open(f'/home/claude/gz/out/{k}_dbg.pkl','rb')); T=lambda q:((q-[x0,z0])/r*8).round().astype(np.int32); v=im.copy()
        for o in(-d['W'],d['W']): cv2.polylines(v,[T(d['P']+d['Rt']*np.asarray(o)[:,None])],True,(0,255,255),1,cv2.LINE_AA,3)
        a=T(d['P'][0])//8
        cv2.imwrite(f'/home/claude/gz/aer/{k}_v.jpg',cv2.resize(v,None,fx=.42,fy=.42,interpolation=cv2.INTER_AREA)); cv2.imwrite(f'/home/claude/gz/aer/{k}_z.jpg',v[max(0,a[1]-200):a[1]+500,max(0,a[0]-300):a[0]+700])
