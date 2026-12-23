"""Scanned CC0 materials (Poly Haven) -> game texture set"""
import cv2,glob,numpy as np
T='/home/claude/gz/tex/'; G=lambda n:cv2.imread(glob.glob(f'/tmp/claude-tool-results/*/*-{n}-*')[0])
S={'track':('yjv7ob','lidhrr'),'clean':('73uxer','bvlufk'),'leafy':('7eyoa7','t9egex'),'wither':('g1h3r1','j1duv3'),'gravel':('vjvlpm','9roebi'),'conc':('q3idtc','mu6jcg')}
def lum(i): return cv2.cvtColor(i,cv2.COLOR_BGR2GRAY).astype(np.float32)
def flat(l,s=140): b=cv2.GaussianBlur(np.tile(l,(3,3)),(0,0),s)[l.shape[0]:2*l.shape[0],l.shape[1]:2*l.shape[1]]; return l/b
def rgb(h): return np.array([int(h[i:i+2],16) for i in(5,3,1)],np.float32)
def out(name,img,nor,smooth,gain=1.):
    img=cv2.resize(np.clip(img,0,255).astype(np.uint8),(1024,1024),interpolation=cv2.INTER_CUBIC); cv2.imwrite(T+name+'_A.jpg',img,[1,94]); n=cv2.resize(nor,(1024,1024),interpolation=cv2.INTER_CUBIC).astype(np.float32); n[...,1:]=(n[...,1:]-128)*gain+128; cv2.imwrite(T+name+'_N.png',n.clip(0,255).astype(np.uint8))
    sm=np.full((512,512),smooth*255) if np.isscalar(smooth) else cv2.resize(smooth,(512,512))*255; ms=np.dstack([np.zeros((512,512))]*3+[sm]).clip(0,255).astype(np.uint8); cv2.imwrite(T+name+'_MS.png',ms)
def tone(l,c,contrast=1.): return (1+(l-1)*contrast)[...,None]*rgb(c)
def main():
    t,tn=map(G,S['track']); l=flat(lum(t)); out('Asphalt_Track',tone(l,'#4a4a4c',.62),tn,.2,2.2)
    c,cn=map(G,S['clean']); l=flat(lum(c)); lt=flat(lum(t)); out('Asphalt_Runoff',tone(l*(1+(lt-1)*.35),'#6a6a69',1.),cn,.14,1.6); out('Asphalt_Pit',tone(l*(1+(lt-1)*.3),'#5b5c5e',1.),cn,.18,1.4)
    g,gn=map(G,S['leafy']); l=flat(lum(g)); hsv=cv2.cvtColor(g,cv2.COLOR_BGR2HSV).astype(np.float32); green=np.clip((hsv[...,0]-22)/16,0,1); green=cv2.GaussianBlur(green,(0,0),1.2)[...,None]; out('Grass_Green',tone(l,'#66793c',1.15)*(.45+.55*green)+tone(l,'#87814f',1.15)*(.55-.55*green),gn,.07)
    w,wn=map(G,S['wither']); l=flat(lum(w)); out('Grass_Dry',w.astype(np.float32)*.26*np.array([.75,1.,.92])+tone(l,'#737842',1.3)*.56,wn,.06)
    v,vn=map(G,S['gravel']); l=flat(lum(v)); out('Gravel',tone(l,'#aa9c7e',1.2),vn,.08)
    q,qn=map(G,S['conc']); l=flat(lum(q)); out('Concrete',tone(l,'#b4b0a6',.55),qn,.2,1.3); out('ConcreteFloor',tone(l,'#9f9c94',.6),qn,.18,1.3)
    # neutral grain for URP detail maps over the aerial ground
    d=cv2.resize(flat(lum(w)),(1024,1024)); cv2.imwrite(T+'GroundDetail_A.jpg',np.clip(cv2.cvtColor((d*128).clip(0,255).astype(np.uint8),cv2.COLOR_GRAY2BGR),0,255),[1,92]); cv2.imwrite(T+'GroundDetail_N.png',cv2.resize(wn,(1024,1024)))
    # Mediterranean hillside: limestone, maquis and pine at landscape scale (260 m tile)
    n=2048; r=np.random.default_rng(77); nz=lambda c:cv2.resize(np.pad(z:=r.standard_normal((c,c)).astype(np.float32),((0,1),(0,1)),'wrap'),(n,n),interpolation=cv2.INTER_CUBIC); big=nz(9)*.6+nz(23)*.5+nz(61)*.35; bush=np.clip((cv2.GaussianBlur(r.standard_normal((n,n)).astype(np.float32),(0,0),3.2)*7+big*.9)*1.6+.7,0,1)[...,None]; rock=np.clip(1+.16*nz(180)+.10*nz(500)+.12*nz(40),.5,1.5)[...,None]; tone_=np.clip(1+.22*nz(320)+.12*nz(30),.4,1.7)[...,None]; im=np.array([128,148,156.])*rock*(1-bush)+np.array([42,66,58.])*tone_*bush; cv2.imwrite(T+'Hillside_A.jpg',im.clip(0,255).astype(np.uint8),[1,92])
    # road wear skins (black/grey colour + alpha)
    r=np.random.default_rng(5); H,Wd=2048,512; x=np.linspace(-1,1,Wd)[None]; nzy=lambda a,b:cv2.resize(np.vstack([q:=r.standard_normal((a,b)).astype(np.float32),q[:1]]),(Wd,H),interpolation=cv2.INTER_CUBIC); al=np.exp(-(np.abs(x)/.52)**3.2)*np.clip(.36+.07*nzy(5,3)+.05*nzy(2,60)+.05*nzy(6,28)+.06*r.standard_normal((H,Wd)),0,.62)*(1+.22*np.exp(-((np.abs(x)-.27)/.12)**2)); al*=np.clip((1-np.abs(x))/.12,0,1); im=np.zeros((H,Wd,4),np.float32); im[...,:3]=(24,23,23); im[...,3]=al*255; cv2.imwrite(T+'WearLine_A.png',im.clip(0,255).astype(np.uint8))
    n=1024; im=np.zeros((n,n,4),np.float32)
    for z,(g,a) in enumerate(((38,.34),(140,.22),(50,.28),(32,.40))):
        c=np.s_[:,z*256:(z+1)*256]; q=np.zeros((n,256,4),np.float32); q[...,:3]=g; q[...,3]=np.clip(a+.05*r.standard_normal((n,256))+.05*cv2.resize(r.standard_normal((24,6)).astype(np.float32),(256,n)),0,1)*255; yy,xx=np.mgrid[0:n,0:256]; e=np.minimum(np.minimum(xx,255-xx)*1.0,np.minimum(yy,n-1-yy)*.35)+1.2*cv2.resize(r.standard_normal((60,16)).astype(np.float32),(256,n)); q[e<5,:3]=24; q[e<5,3]=135; q[e<2,3]=0; im[c]=q
    cv2.imwrite(T+'WearPatch_A.png',im.clip(0,255).astype(np.uint8)); im=np.zeros((n,n,4),np.uint8); im[...,:3]=16
    for z in range(4):
        for k in range(1+z%2): 
            x0=z*256+128+r.uniform(-50,50); y=0; p=[(x0,0)]
            while y<n: y+=r.uniform(14,40); x0=np.clip(x0+r.normal(0,16),z*256+24,z*256+232); p.append((x0,y))
            cv2.polylines(im,[np.array(p,np.int32)],False,(24,23,22,165),4,cv2.LINE_AA)
            for b in range(2): j=int(r.integers(len(p)-6)); q=[p[j]]; [q.append((float(np.clip(q[-1][0]+r.normal(9*(1 if b else -1),8),z*256+12,z*256+244)),q[-1][1]+r.uniform(5,24))) for _ in range(6)]; cv2.polylines(im,[np.array(q,np.int32)],False,(24,23,22,150),3,cv2.LINE_AA)
    cv2.imwrite(T+'WearCrack_A.png',im)
    # wrought-iron balcony railing (cut-out, 3 m x 3 m tile, rail height about 1 m)
    im=np.zeros((1024,1024,4),np.uint8); im[...,:3]=(30,28,26)
    for x in range(0,1024,32): cv2.rectangle(im,(x+12,0),(x+18,1023),(34,31,29,255),-1)
    for y in range(0,1024,170): cv2.rectangle(im,(0,y),(1023,y+9),(38,35,33,255),-1)
    for y in range(85,1024,170):
        for x in range(0,1024,64): cv2.circle(im,(x+31,y),20,(34,31,29,255),5,cv2.LINE_AA)
    cv2.imwrite(T+'IronRail_A.png',im)
    # grass blade card
    r=np.random.default_rng(2); im=np.zeros((512,1024,4),np.uint8); im[...,:3]=(52,92,84)
    for i in range(210):
        u=r.normal(0,.17); x=512+u*1024; h=r.uniform(150,480)*max(.25,1-abs(u)*1.7); b=r.normal(u*420,70); c_=(rgb('#7b8a45')*(1-(k:=r.random()))+rgb('#a59d63')*k)*r.uniform(.95,1.5); p=[(int(x+b*(s/6)**2),int(512-h*s/6)) for s in range(7)]
        for a,q_ in zip(p[:-1],p[1:]): 
            j=p.index(a); cv2.line(im,a,q_,c_.clip(0,255).tolist()+[255],max(1,6-j),cv2.LINE_AA)
    cv2.imwrite(T+'GrassCard_A.png',im)
main()
