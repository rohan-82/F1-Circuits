"""Original procedural PBR texture set (no third-party images). Periodic FFT noise -> tileable."""
import numpy as np, cv2, os, math
from PIL import Image, ImageDraw, ImageFont
O='/home/claude/gz/tex/'; os.makedirs(O,exist_ok=True)
R=np.random.default_rng(7)
F='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
def hexc(h): h=h.lstrip('#'); return np.array([int(h[i:i+2],16) for i in(0,2,4)],float)
def noise(n,beta,seed,lo=1,hi=1e9,m=None):
    r=np.random.default_rng(seed); m=m or n
    f=np.fft.rfft2(r.standard_normal((n,m))); fy=np.fft.fftfreq(n)[:,None]*n; fx=np.fft.rfftfreq(m)[None]*m
    k=np.hypot(fy,fx); k[0,0]=1; a=k**(-beta/2)*((k>=lo)&(k<=hi)); a[0,0]=0
    x=np.fft.irfft2(f*a,(n,m)); return x/x.std()
def normal(h,s):
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*s; dy=(np.roll(h,-1,0)-np.roll(h,1,0))*s
    v=np.dstack([-dx,dy,np.ones_like(h)]); v/=np.linalg.norm(v,axis=2,keepdims=True); return (v*127.5+127.5).clip(0,255).astype(np.uint8)
def save(name,a,q=93):
    a=np.clip(a,0,255).astype(np.uint8)
    if a.ndim==3 and a.shape[2]==4: Image.fromarray(a,'RGBA').save(O+name+'.png',compress_level=6)
    elif name.endswith(('_N','_E')) : Image.fromarray(a).save(O+name+'.png',compress_level=6)
    else: Image.fromarray(a).save(O+name+'.jpg',quality=q)
def pbr(name,alb,h=None,ns=1.,smooth=.2,metal=0.):
    save(name+'_A',alb)
    if h is not None: save(name+'_N',normal(h,ns))
    n=alb.shape[0]; m=alb.shape[1]
    sm=np.broadcast_to(np.asarray(smooth,float),(n,m)); me=np.broadcast_to(np.asarray(metal,float),(n,m))
    save(name+'_MS',cv2.resize(np.dstack([me,me,me,sm])*255,(m//2,n//2),interpolation=cv2.INTER_AREA))
def tint(col,v): return hexc(col)[None,None]*np.clip(v,0,3)[...,None]
def asphalt(name,col,n=2048,seed=1,sm=.22,contrast=.13):
    ag=noise(n,0.2,seed,lo=n/16,hi=n/3); fine=noise(n,0,seed+1,lo=n/6); big=noise(n,2.4,seed+2,hi=24)
    stones=np.clip(ag-.9,0,2); h=ag*.6+fine*.3
    v=1+contrast*(.55*ag+.35*fine)+.05*big+stones*.22
    if name=='Asphalt_Track':   # paver joints, sealed cracks, patches (8 m tile). No skid marks: those are the game's job
        v=v*(1+.05*np.clip(noise(n,3.,seed+5,lo=2,hi=14),-2,2)); r=np.random.default_rng(3)
        for x,w,dk in((n//4,5,.80),(3*n//4,5,.82)): v[:,x-w:x+w]*=dk; h[:,x-w:x+w]-=1.2
        m=np.zeros((n,n),np.float32)
        for _ in range(7):
            x,y=r.integers(200,n-200,2).astype(float); a_=r.uniform(0,6.28)
            for k in range(int(r.integers(14,40))):
                a_+=r.normal(0,.35); x2,y2=x+math.cos(a_)*14,y+math.sin(a_)*14
                if not(20<x2<n-20 and 20<y2<n-20): break
                cv2.line(m,(int(x),int(y)),(int(x2),int(y2)),1.,4,cv2.LINE_AA); x,y=x2,y2
        v=v*(1-.32*m); h=h-m*.8
    a=tint(col,v)
    pbr(name,a,h,.3,np.clip(sm+.03*big-.05*stones,0,1))
def ground(name,cols,seed,n=1024,ns=1.2,sm=.06):
    b=noise(n,1.6,seed); f=noise(n,.3,seed+1,lo=20); g=noise(n,1.,seed+2,lo=6)
    t=1/(1+np.exp(-1.6*(b*.7+f*.6))); a=hexc(cols[0])*(1-t[...,None])+hexc(cols[1])*t[...,None]
    pbr(name,a*(1+.16*f+.07*g)[...,None],f+g*.6,ns,sm)
def grass(name,cols,seed):
    n=1024; img=np.zeros((n,n,3),np.uint8); base=(hexc(cols[0])*.55); img[:]=base.astype(np.uint8); h=np.zeros((n,n),np.float32); r=np.random.default_rng(seed)
    for i in range(42000):
        x,y=r.integers(0,n,2); a=r.normal(-np.pi/2,.7); L=r.uniform(8,24); t=r.random(); c=(hexc(cols[0])*(1-t)+hexc(cols[1])*t)*r.uniform(.7,1.2)
        dx,dy=np.cos(a)*L,np.sin(a)*L; hv=float(i)/42000
        for ox in((0,-n) if x+dx>n else (0,n) if x+dx<0 else (0,)):
            for oy in((0,-n) if y+dy>n else (0,n) if y+dy<0 else (0,)):
                p=(int(x+ox),int(y+oy)),(int(x+dx+ox),int(y+dy+oy)); cv2.line(img,*p,c.clip(0,255).tolist(),1,cv2.LINE_AA); cv2.line(h,*p,hv+r.random()*.5,1)
    pbr(name,img.astype(float)*(1+.06*noise(n,2.4,seed+3,hi=8))[...,None],cv2.GaussianBlur(h,(0,0),.8,borderType=cv2.BORDER_REPLICATE),3,.08)
def concrete(name,col,seed,joints=False):
    n=1024; b=noise(n,2.,seed); f=noise(n,.4,seed+1,lo=30); st=cv2.resize(noise(n,1.6,seed+2)[:16],(n,n)); h=f*.5+b*.2
    v=1+.045*b+.04*f+.03*st
    if joints: v[:, :5]*=.55; v[:3]*=.75; h[:, :5]-=4
    pbr(name,tint(col,v),h,.5,.18)
def stripes(name,cols,n=512,seed=3):
    k=len(cols); a=np.zeros((n,n,3)); w=n/k
    for i,c in enumerate(cols): a[int(i*w):int((i+1)*w)]=hexc(c)
    f=noise(n,1.3,seed); g=noise(n,.2,seed+1,lo=30); wear=np.clip(f*.6+g*.5-1.1,0,1)[...,None]
    a=a*(1+.05*f+.05*g)[...,None]*(1-.45*wear)+wear*30
    h=g*.4+(np.arange(n)[None,:]%64<6)*-2.; pbr(name,a,h,.5,.32)
def facade(name,wall,glass,bays,floors,ww,wh,seed,lit=.45,curtain=False,sm=.2,n=1024,sill=.28):
    a=tint(wall,1+.035*noise(n,1.6,seed)+.02*noise(n,.3,seed+1,lo=40)); h=np.zeros((n,n)); s=np.full((n,n),.15); m=np.zeros((n,n)); e=np.zeros((n,n,3)); r=np.random.default_rng(seed)
    bw=n/bays; fh=n/floors
    for j in range(floors):
        a[int(j*fh):int(j*fh)+max(2,int(fh*.05))]*=.78
        for i in range(bays):
            x0=int((i+.5-ww/2)*bw);x1=int((i+.5+ww/2)*bw);y1=int((j+1-sill)*fh);y0=int(max(j*fh+2,y1-wh*fh))
            g=hexc(glass)*r.uniform(.75,1.25); grad=np.linspace(1.35,.75,y1-y0)[:,None,None]; a[y0:y1,x0:x1]=g*grad; s[y0:y1,x0:x1]=.88; m[y0:y1,x0:x1]=.0; h[y0:y1,x0:x1]=-3
            xm=(x0+x1)//2; a[y0:y1,xm-2:xm+2]=hexc(wall)*.55; a[y0-2:y0+2,x0:x1]*=.6; a[y1:y1+4,x0-3:x1+3]=hexc(wall)*1.08
            if r.random()<lit:
                c=np.array([[255,206,140],[255,226,180],[210,225,255],[255,190,110]][r.choice(4,p=[.45,.3,.1,.15])],float)*r.uniform(.35,1.); e[y0:y1,x0:x1]=c*np.linspace(1,.55,y1-y0)[:,None,None]; 
                if r.random()<.5: e[y0:y1,x0:x0+int((x1-x0)*r.uniform(.15,.45))]*=.35
                e[y0:y1,xm-2:xm+2]*=.1
    pbr(name,a,cv2.GaussianBlur(h,(0,0),1),1.2,s,m); save(name+'_E',e)
def casino():
    n=1024; a=tint('#cdb993',1+.05*noise(n,1.8,201)+.03*noise(n,.3,202,lo=40)); h=np.zeros((n,n)); s=np.full((n,n),.2); e=np.zeros((n,n,3)); yy=np.linspace(0,1,n)
    for i in range(4):
        x=i*256; a[:,x:x+30]*=1.10; a[:,x+30:x+36]*=.6; h[:,x:x+30]+=4; g=np.clip(1-np.abs(yy-.98)*1.5,0,1)**2; e[:,x+36:x+90]+=(np.array([255,170,80])*g[:,None])[:,None]*np.linspace(1,.15,54)[None,:,None]*.75; e[:,max(0,x-50):x]+=(np.array([255,170,80])*g[:,None])[:,None]*np.linspace(.15,1,x-max(0,x-50))[None,:,None]*.75
        a[700:985,x+70:x+226]=hexc('#1d262c')*np.linspace(1.5,.8,285)[:,None,None]; s[700:985,x+70:x+226]=.88; e[700:985,x+70:x+226]=np.array([255,205,135])*np.linspace(.35,.95,285)[:,None,None]*(.6+.4*(i%2)); a[700:985,x+146:x+150]=70
    for y in(0,330,660): a[y:y+12]*=.75; a[y+12:y+22]*=1.12
    pbr('Facade_Casino',a,cv2.GaussianBlur(h,(0,0),1),1.2,s); save('Facade_Casino_E',e)
def text(sz,t,fs,fill,bg=None,font=F,xy=None):
    im=Image.new('RGBA',sz,bg or (0,0,0,0)); d=ImageDraw.Draw(im); f=ImageFont.truetype(font,fs); d.text(xy or (sz[0]/2,sz[1]/2),t,font=f,fill=fill,anchor='mm'); return np.array(im)
def fit(t,w,h,font=F):
    fs=h
    while ImageFont.truetype(font,fs).getlength(t)>w: fs-=2
    return fs
BR=[('VOLTRIX','#0a2a66','#ffffff'),('KESTREL OIL','#c8102e','#ffffff'),('NOVA TYRES','#111215','#ffd400'),('AERONE','#f2f2f0','#0a4ea3'),('HALCYON','#00857d','#ffffff'),('PIXELBANK','#5b2a91','#ffffff'),('ORBIT CLOUD','#f2f2f0','#d0202a'),('TORQUE+','#ff6a13','#111215')]
def boards():
    a=np.zeros((1024,2048,3),np.uint8)
    for i,(t,b,f) in enumerate(BR):
        im=Image.new('RGB',(2048,128),b); d=ImageDraw.Draw(im); fo=ImageFont.truetype(F,84); 
        for k in range(3): d.text((341+683*k,62),t,font=fo,fill=f,anchor='mm')
        a[i*128:i*128+128]=np.array(im)
    pbr('AdBoards',a.astype(float),smooth=.4); save('AdBoards_E',a*.9)
def leds():
    W=['JACKPOT','SHOWTIME','LUCKY 7','NEON NIGHTS','THE BIG ONE','ENCORE!','DOUBLE DOWN','MIDNIGHT']; C=[('#ff0f7b','#f89b29'),('#00c9ff','#6a11cb'),('#f7971e','#c31432'),('#12c2e9','#f64f59'),('#ffd200','#e1006a'),('#8e2de2','#00e5ff'),('#ff512f','#dd2476'),('#1a2a6c','#fdbb2d')]
    a=np.zeros((1024,2048,3))
    for i in range(8):
        y,x=divmod(i,4); yy,xx=np.mgrid[0:512,0:512]/512; t=(xx*.5+yy*.5+.12*np.sin(xx*12+yy*7+i)).clip(0,1)[...,None]; t2=np.clip(1-np.hypot(xx-.5,yy-.5)*1.3,0.15,1)[...,None]
        c=(hexc(C[i][0])*(1-t)+hexc(C[i][1])*t)*(.45+.75*t2); rays=((np.arctan2(yy-.5,xx-.5)*8/np.pi+i)%1>.5)[...,None]; c=c*(1-.18*rays)
        T=text((512,512),W[i],fit(W[i],440,150),'#ffffff'); al=T[...,3:]/255.; sh=np.roll(al,(6,6),(0,1)); c=c*(1-.6*sh); c=c*(1-al)+T[...,:3]*al
        a[y*512:y*512+512,x*512:x*512+512]=c
    a[::4]*=.72; a[:,::4]*=.72; save('LEDScreens_E',a); save('LEDScreens_A',a*.35)
def alphas():
    n=512 # catch-fence: diamond mesh tile 1 m
    im=np.zeros((n,n),np.uint8); k=n//10+1; st=n/10
    for i in range(-10,22): cv2.line(im,(int(i*st),0),(int(i*st+n),n),255,2,cv2.LINE_AA); cv2.line(im,(int(i*st),0),(int(i*st-n),n),255,2,cv2.LINE_AA)
    save('CatchFence_A',np.dstack([np.full((n,n),v) for v in(84,88,94)]+[im]))
    # leaf cluster
    for nm,cols,sd in(('Leaves',['#4c7030','#8fb052'],5),('LeavesDry',['#5f7139','#a3aa5c'],6),('Cypress',['#2f4a24','#527438'],8)):
        n=1024; c=np.zeros((n,n,4),np.uint8); c[...,:3]=hexc(cols[0]); r=np.random.default_rng(sd); K=[(n/2+math.cos(t:=q*2.4)*n*.30*math.sqrt(e:=(q+.3)/13),n/2+math.sin(t)*n*.30*math.sqrt(e),r.uniform(.12,.2)*n) for q in range(13)]
        for q in range(26): t=r.uniform(0,6.283); cv2.line(c,(n//2,int(n*.62)),(int(n/2+math.cos(t)*n*.4),int(n*.5+math.sin(t)*n*.4)),(62,50,36,255),int(r.integers(3,8)),cv2.LINE_AA)
        for q in range(9500):
            kx,ky,kr=K[r.integers(13)]; rr=kr*r.random()**.6*1.25; th=r.uniform(0,6.283); x,y=int(kx+rr*np.cos(th)),int(ky+rr*np.sin(th)); 
            if not(8<x<n-8 and 8<y<n-8): continue
            dp=q/9500; lig=(.42+.72*dp)*(1.12-.35*(y-ky+kr)/(2*kr))*r.uniform(.82,1.15); t=r.random(); col=((hexc(cols[0])*(1-t)+hexc(cols[1])*t)*lig).clip(0,255).tolist()+[255]
            cv2.ellipse(c,(x,y),(int(r.uniform(6,12)),int(r.uniform(3,5.5))),r.uniform(0,360),0,360,col,-1,cv2.LINE_AA)
        save(nm+'_A',c)
    n=512; c=np.zeros((n,n,4),np.uint8); c[...,:3]=(70,98,44); r=np.random.default_rng(9)
    for i in range(16,n-8,11):
        L=(n*.47)*np.sin(np.pi*min(1,(i/n)*.9+.12))**.6; col=(hexc('#5f7f35')*r.uniform(.7,1.2)).clip(0,255).tolist()+[255]
        for sg in(-1,1): cv2.line(c,(i,n//2),(min(n-1,int(i+L*.55)),int(n/2+sg*L)),col,5,cv2.LINE_AA)
    cv2.line(c,(0,n//2),(n-10,n//2),(120,120,60,255),7); save('PalmFrond_A',c)
    # crowd strip: seats + people, 8 m x 1 m, alpha
    w,h=2048,256; c=np.zeros((h,w,4),np.uint8); c[...,:3]=90; r=np.random.default_rng(10); P=['#e8e8e6','#c8102e','#ff7a00','#123a8c','#101216','#00a19c','#f0c419','#6c7178','#2f7d4a','#d9b38c']
    for i in range(16):
        x=int((i+.5)*w/16); cv2.rectangle(c,(x-50,130),(x+50,255),(58,62,70,255),-1)
        if r.random()<.86:
            col=(hexc(P[r.integers(10)])*r.uniform(.75,1.05)).clip(0,255).tolist()+[255]; sk=(np.array([224,176,140])*r.uniform(.35,1.05)).clip(0,255).tolist()+[255]; y=int(r.integers(78,104)); 
            cv2.ellipse(c,(x,y+92),(42,68),0,0,360,col,-1,cv2.LINE_AA); cv2.circle(c,(x+int(r.integers(-6,6)),y),24,sk,-1,cv2.LINE_AA); cv2.ellipse(c,(x,y-8),(25,18),0,180,360,((hexc(P[r.integers(10)])*.7).tolist()+[255]) if r.random()<.5 else (40,30,24,255),-1,cv2.LINE_AA)
            if r.random()<.18: cv2.line(c,(x-34,y+60),(x-46,y-34),col,13,cv2.LINE_AA)
    save('CrowdRow_A',c)
def road_lane():
    n=1024; a=tint('#4a4b4e',1+.09*noise(n,.3,31,lo=60)+.05*noise(n,2,32)); 
    a[:,28:40]=205; a[:,-40:-28]=205; a[:, n//2-18:n//2-8]=(205,170,50); a[:, n//2+8:n//2+18]=(205,170,50)
    for q in(.25,.75): a[:n//3,int(n*q)-5:int(n*q)+5]=200
    pbr('Street',a,noise(n,.2,33,lo=60),.4,.2)
def sphere():
    """Sphere LED easter egg: equirect 4096x2048, orange, original lettering; LED puck dots in the emissive."""
    W,H=4096,2048; yy,xx=np.mgrid[0:H,0:W].astype(np.float32); u=xx/W; v=yy/H
    glow=.78+.22*np.cos((v-.42)*np.pi); base=np.array([255,98,0],np.float32)*glow[...,None]; base+=(noise(2048,2.6,77,hi=30,m=4096)*4)[...,None]
    seam=np.abs(v-.5-.0*np.sin(u*6.283)); 
    im=Image.fromarray(base.clip(0,255).astype(np.uint8)); d=ImageDraw.Draw(im); blk=(36,12,2)
    for c in range(3):   # repeated three times round so it faces the track from every approach
        x=W*(c+.5)/3; d.text((x,H*.375),'MARTY',font=ImageFont.truetype(F,250),fill=blk,anchor='mm'); d.text((x,H*.375+245),'SUPREME',font=ImageFont.truetype(F,196),fill=blk,anchor='mm')
    a=np.array(im).astype(np.float32); save('SphereLED_A',a*.25,95); cv2.imwrite(O+'SphereLED_E.jpg',a[...,::-1].clip(0,255),[1,94])
    n=256; g=np.mgrid[0:n,0:n]/n*8%1-.5; dot=np.clip((.40-np.hypot(*g))*14,0,1); save('SphereDots_A',np.dstack([dot*255]*3))
def signs():
    a=np.zeros((512,1024,3)); 
    for i,(t,b,f) in enumerate([('150','#f4f4f2','#111111'),('100','#f4f4f2','#111111'),('50','#f4f4f2','#111111'),('DRS','#0d8f3c','#ffffff')]): a[:, i*256:i*256+256]=text((256,512),t,fit(t,210,150),f,b)[...,:3]
    pbr('Signs',a,smooth=.35)
def all():
    asphalt('Asphalt_Track','#37383b',seed=1,contrast=.2); asphalt('Asphalt_Pit','#4c4d50',seed=11,sm=.18); asphalt('Asphalt_Runoff','#55565a',n=1024,seed=21,sm=.14)
    concrete('Concrete','#b9b5ab',41,True); concrete('ConcreteFloor','#a5a29a',45)
    grass('Grass_Green',['#3f5c22','#7a9a45'],51); grass('Grass_Dry',['#6b6a35','#a89f5e'],55); ground('Gravel',['#a8926c','#d2bf9a'],61,ns=2.2); ground('Dirt',['#a58a63','#c4aa80'],65)
    stripes('Kerb_RedWhite',['#c8161d','#efefec']); stripes('Kerb_BlueWhite',['#1f4fa8','#efefec'],seed=5); stripes('Kerb_YellowGreen',['#f2c916','#2e8b3a'],seed=6); stripes('Kerb_Saffron',['#e8731a','#efefec','#1c8a3c'],seed=9)
    stripes('Paint_COTA',['#c8102e','#e9e9e6','#1f4fa8'],seed=7); stripes('Paint_Miami',['#1fa3bf','#e8457a','#1fa3bf','#f2f2ee'],seed=8); stripes('Paint_Green',['#2f7d4a','#2f7d4a'],seed=12)
    facade('Facade_Hotel','#d8c7a6','#2c3640',8,8,.62,.62,71,.5); facade('Facade_HotelWhite','#e4e0d6','#31404a',8,8,.5,.6,72,.42); facade('Facade_Glass','#4a4036','#3d3226',8,8,.93,.86,73,.4,sill=.07); facade('Facade_BlueGlass','#5b6770','#2f4d63',8,8,.93,.84,74,.35,sill=.08)
    facade('Facade_House','#d9cdb8','#38424a',4,2,.34,.42,75,.3); facade('Facade_Retail','#cbbfae','#2a3238',4,2,.78,.6,76,.75,sill=.12); facade('Facade_Parking','#b5b1a7','#17181a',4,4,.94,.5,77,.95,sill=.32); facade('Facade_Industrial','#b9bcbd','#3a4046',3,2,.18,.2,78,.25); facade('Facade_Pit','#ecebe7','#20303c',6,2,.95,.62,79,.8,sill=.14)
    for nm,col,sm,me in(('Metal_Galv','#a9aeb2',.45,.8),('Metal_White','#e8e8e5',.4,0),('Metal_Red','#b5121b',.45,0),('Metal_Dark','#26282b',.4,.3),('Roof','#8e8c86',.1,0),('Seats_Grey','#6d7278',.3,0),('Teal','#008e97',.3,0),('Orange','#ea6312',.3,0),('Copper','#9a6b45',.5,.4)):
        n=256; pbr(nm,tint(col,1+.03*noise(n,1.4,len(nm)*7)),noise(n,.6,len(nm)),.025,sm,me)
    b=noise(1024,1.5,81,lo=4,hi=90); pbr('Water',tint('#2d6478',1+.03*b),b,1.1,.95); boards(); leds(); alphas(); road_lane(); sphere(); signs()
    a=np.zeros((256,256,3)); q=((np.mgrid[0:256,0:256]//32).sum(0)%2)*225.; a[:]=q[...,None]+15; pbr('Checker',a,smooth=.3)
    pbr('PaintWhite',tint('#ecece8',1+.05*noise(256,.6,91)),smooth=.35)
def arch(name,wall,trim,glass,bays,floors,seed,lit,warm='#ffce8a',arched=True,balc=False):
    n=1024; a=tint(wall,1+.04*noise(n,1.8,seed)+.02*noise(n,.3,seed+1,lo=40)); h=np.zeros((n,n),np.float32); s=np.full((n,n),.15); e=np.zeros((n,n,3)); r=np.random.default_rng(seed); bw,fh=n/bays,n/floors
    for i in range(bays): x=int(i*bw); a[:,x:x+int(bw*.09)]=hexc(trim); h[:,x:x+int(bw*.09)]+=4; a[:,x+int(bw*.09):x+int(bw*.12)]*=.7
    for j in range(floors):
        y=int(j*fh); a[y:y+int(fh*.10)]=hexc(trim)*1.02; h[y:y+int(fh*.10)]+=5; a[y+int(fh*.10):y+int(fh*.15)]*=.66
        for i in range(bays):
            x0,x1=int((i+.27)*bw),int((i+.85)*bw); y0,y1=int((j+.24)*fh),int((j+.88)*fh); m=np.zeros((n,n),np.uint8); cv2.rectangle(m,(x0,y0+((x1-x0)//2 if arched else 0)),(x1,y1),255,-1); 
            if arched: cv2.circle(m,((x0+x1)//2,y0+(x1-x0)//2),(x1-x0)//2,255,-1)
            f=cv2.dilate(m,np.ones((9,9)))>0; k=m>0; a[f&~k]=hexc(trim)*.92; g=np.linspace(1.4,.7,n)[:,None]; a[k]=hexc(glass)*r.uniform(.8,1.2); s[k]=.86; h[k]=-4; a[:, (x0+x1)//2-2:(x0+x1)//2+2][k[:,(x0+x1)//2-2:(x0+x1)//2+2]]=hexc(trim)*.6
            if r.random()<lit: e[k]=hexc(warm)*r.uniform(.35,1)
            if balc: a[y1-int(fh*.16):y1,x0-6:x1+6]=hexc(trim)*.8; a[y1-int(fh*.16):y1,x0-6:x1+6:9]=30
    e+=(np.clip(1-np.abs(np.linspace(0,floors,n)%1-.06)*22,0,1)[:,None]*np.array([90,60,26.]))[:,None,:].reshape(n,1,3)*.5
    pbr(name,a,cv2.GaussianBlur(h,(0,0),1.1),1.2,s); save(name+'_E',e)
arch('Facade_Venetian','#d9bf95','#efe2c4','#2d3a40',8,8,401,.5); arch('Facade_Bellagio','#d8c49b','#f0e6cc','#2f3c36',8,8,402,.55,arched=False,balc=True); arch('Facade_Caesars','#dcd8cc','#f4f1e8','#2b3842',8,8,403,.5,'#ffe2b4',arched=False); arch('Facade_Paris','#cfc2a6','#e9dfc8','#33404a',8,8,404,.5,balc=True); arch('Facade_Old','#cbb48a','#ddcaa3','#2a2f33',4,4,405,.35,balc=True)
facade('Facade_Bronze','#6d4a2c','#5a3a20',8,8,.96,.84,406,.45,sill=.08,sm=.3); facade('Facade_Flamingo','#c9a79c','#3a3438',8,8,.7,.55,407,.5)
arch('Facade_Belle','#e4d3ac','#f6ecd3','#2b3436',8,8,411,.0); arch('Facade_White','#e9e4d8','#f7f4ec','#2b3436',8,8,412,.0); arch('Facade_MonCream','#e6d2a4','#f3e8cd','#333b3c',8,8,413,.0,arched=False); arch('Facade_MonOchre','#d9a866','#f0dcb4','#30383a',8,8,414,.0,arched=False); arch('Facade_MonPink','#d99a83','#f0d8c8','#30383a',8,8,415,.0,arched=False)
facade('Facade_MonWhite','#eceae4','#cfccc4',8,8,.80,.74,416,0.,sill=.05,sm=.2)
def tiles(name,col,n=1024,rows=16,cols=20,seed=1,curved=True,jit=.16,sm=.2):
    r=np.random.default_rng(seed); y,x=np.mgrid[0:n,0:n].astype(np.float32); ry=y/n*rows; k=np.floor(ry).astype(int); cx=x/n*cols+(0 if curved else .5*(k%2)); kx=np.floor(cx).astype(int)%cols; fx=cx%1; fy=ry%1; v=1+jit*r.standard_normal((rows,cols))[k%rows,kx]+.05*noise(n,1.8,seed); h=(np.sin(fx*np.pi)*7 if curved else np.where((fx<.04)|(fx>.96),-2.,0))+fy*3.; v=v*(np.clip(.55+np.sin(fx*np.pi)*.55,0,1) if curved else 1)*np.where(fy<.10,.62,1); pbr(name,tint(col,v),cv2.GaussianBlur(h.astype(np.float32),(0,0),1.2),1.2,sm)
tiles('Roof_Terra','#b9694a',seed=421); tiles('Roof_Slate','#5d656c',seed=422,curved=False,jit=.09); 
def seam(name,col,seed):
    n=1024; x=np.arange(n)/n*6; f=x%1; h=np.tile(((f<.06)*6.).astype(np.float32),(n,1)); v=1+.10*noise(n,2.4,seed)+.07*noise(n,1.2,seed+1); v=v*(1-.25*np.clip(cv2.GaussianBlur(noise(n,.6,seed+2),(1,151),0)*3,0,1)); pbr(name,tint(col,v),h,1.1,.35,.15)
seam('Roof_Copper','#79a08c',423); 
def blocks(name,col,seed,rows=8,jit=.10,joint=.55,dirt=.0):
    n=1024; r=np.random.default_rng(seed); y,x=np.mgrid[0:n,0:n].astype(np.float32); ry=y/n*rows; k=ry.astype(int); cx=x/n*rows*.55+.5*(k%2)*1.0; kx=np.floor(cx).astype(int); fx,fy=cx%1,ry%1; e=(fx<.012)|(fy<.03); v=1+jit*r.standard_normal((rows,64))[k,kx%64]+.05*noise(n,1.6,seed)+.03*noise(n,.2,seed+1); v=np.where(e,v*joint,v); v=v*(1-dirt*np.clip(np.linspace(-.3,1.2,n)[:,None],0,1)); h=np.where(e,-5.,0)+1.2*noise(n,1.,seed+3); pbr(name,tint(col,v),h.astype(np.float32),1.2,.15)
blocks('PalaceStone','#e6d9ba',431,rows=4,jit=.03,joint=.86); blocks('QuayStone','#a39a86',432,rows=8,jit=.13,joint=.5,dirt=.35); blocks('FortStone','#cdb385',435,rows=20,jit=.065,joint=.68,dirt=.06); blocks('TunnelWall','#b9b7b0',433,rows=3,jit=.05,joint=.8); 
def tt():
    n=1024; y,x=np.mgrid[0:n,0:n]; e=((x%64)<3)|((y%64)<3); r=np.random.default_rng(9); v=1+.04*r.standard_normal((16,16))[y//64,x//64]+.05*noise(n,2.,434); pbr('TunnelTile',np.where(e[...,None],tint('#8f9088',v),tint('#e2e1d8',v)),np.where(e,-4.,0).astype(np.float32),1.,np.where(e,.2,.72)); z=(x//42)%2; e2=(x%42)<2; pbr('TeakDeck',tint('#a5794f',np.where(e2,.35,1+.08*r.standard_normal((1,64))[0][x//42%64]+.07*cv2.resize(r.standard_normal((n,24)).astype(np.float32),(n,n)).T.T)),np.where(e2,-3.,0).astype(np.float32),.8,.25)
tt()
def seaw():
    n=1024; b=noise(n,1.5,441,lo=4,hi=90); c=noise(n,2.2,442,lo=2,hi=12); pbr('SeaWater',tint('#0f4a63',1+.10*c+.04*b),b+.8*c,1.5,.96)
seaw()
casino()
for nm,c in(('Red','#b3141d'),('White','#deded9'),('Navy','#10304f')):
    n=512; a=tint(c,1+.04*noise(n,1.4,301)+.03*noise(n,.3,302,lo=30)); h=np.zeros((n,n))
    for y in(0,128,256,384): a[y:y+7]*=.35; h[y:y+7]-=6; a[y+7:y+11]*=1.15; a[y+58:y+72,150:360]=30
    pbr('Tecpro_'+nm,a,cv2.GaussianBlur(h,(0,0),1.2),1.,.38)
all(); print(len(os.listdir(O)))
