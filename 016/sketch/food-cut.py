import numpy as np
from PIL import Image
from scipy import ndimage as N
from scipy.optimize import least_squares
G=N.gaussian_filter
def load(i): return np.asarray(Image.open(f'n{i}.png').convert('RGB')).astype(np.float32)
def circle(a,box,thr=14):
    x0,y0,x1,y1=box; s=a[y0:y1,x0:x1]; m=(255-s.min(2))>thr; m=N.binary_fill_holes(N.binary_opening(m,iterations=2)); l,n=N.label(m); m=l==1+np.argmax(N.sum(m,l,range(1,n+1)))
    e=m&~N.binary_erosion(m); y,x=np.nonzero(e)
    r=least_squares(lambda p:np.hypot(x-p[0],y-p[1])-p[2],[x.mean(),y.mean(),(x.max()-x.min())/2],loss='soft_l1',f_scale=1).x
    res=np.abs(np.hypot(x-r[0],y-r[1])-r[2]); print('원',np.round([r[0]+x0,r[1]+y0,r[2]],1),'어긋남 95%',round(float(np.percentile(res,95)),1),'가로세로',x.max()-x.min(),y.max()-y.min()); return r[0]+x0,r[1]+y0,r[2]
def disc(a,c,R,out,feather=1.0):
    cx,cy,_=c; k=int(np.ceil(R))+2; y,x=np.mgrid[-k:k+1,-k:k+1].astype(np.float32)
    p=np.dstack([N.map_coordinates(a[...,j],[y+cy,x+cx],order=1,mode='nearest') for j in range(3)]); m=np.clip((R-np.hypot(x,y))/feather+.5,0,1)
    Image.fromarray(np.dstack([p,m*255]).clip(0,255).astype(np.uint8),'RGBA').save(out)
a=load(1); H=a.shape[0]
b1=circle(a,(0,0,832,H//2-6)); b2=circle(a,(0,H//2,832,H))
disc(a,b1,b1[2]-1.5,'bowl.png'); disc(a,b2,b2[2]-1.5,'bowl-soup.png')
s=load(3); c=circle(s,(0,0,1024,1024)); disc(s,c,c[2]-12,'liquid.png')
# 반찬: 바탕(옅은 회색 번짐)에서 벗어난 정도 = 색기 + 어두움
def food(a,box,out,kind):
    x0,y0,x1,y1=box; s=a[y0:y1,x0:x1]; mx,mn=s.max(2),s.min(2); chroma=mx-mn
    bg=np.median(np.concatenate([s[:6].reshape(-1,3),s[-6:].reshape(-1,3),s[:,:6].reshape(-1,3),s[:,-6:].reshape(-1,3)]),0); print(out,'바탕',bg)
    lum=s.mean(2); tex=np.sqrt(np.maximum(G(lum**2,2)-G(lum,2)**2,0))
    if kind=='rice': sc=np.maximum((G(chroma,1.0)-4)/6,(170-G(lum,1))/20); m=sc>.5; m=N.binary_closing(np.pad(m,20),iterations=3)[20:-20,20:-20]
    else: sc=np.maximum((chroma-26)/16,(bg.mean()-75-lum)/30); m=sc>.5
    m=N.binary_fill_holes(m)
    pale=(G(chroma,.8)<(4.5 if kind=='rice' else 24 if kind=='green' else 44))&(G(lum,.8)>(205 if kind=='rice' else 120 if kind=='green' else 168))   # 바탕·그림자·묽은 국물 빛
    for _ in range(16 if kind=='rice' else 30):                                             # 바깥에서 안으로 옅은 곳만 벗겨 냄
        e=m&~N.binary_erosion(m)&pale
        if not e.any(): break
        m=m&~e
    m=N.binary_opening(m,iterations=2)
    l,n=N.label(m); m=l==1+np.argmax(N.sum(m,l,range(1,n+1))); m=N.binary_erosion(m,iterations=1)
    al=np.clip((G(m.astype(np.float32),1.1)-.25)/.6,0,1)
    # 가장자리에 섞인 흰빛을 안쪽 색으로 바꿈
    inn=N.binary_erosion(m,iterations=3); _,(iy,ix)=N.distance_transform_edt(~inn,return_indices=True); w=np.clip(al*1.0,0,1)[...,None]; ed=~inn
    c=s.copy(); c[ed]=(s[iy,ix]*(.75)+s*.25)[ed]
    y,x=np.nonzero(al>.02); b=slice(max(0,y.min()-3),y.max()+4),slice(max(0,x.min()-3),x.max()+4)
    im=Image.fromarray(np.dstack([c,al*255])[b].clip(0,255).astype(np.uint8),'RGBA'); im.save(out); print('  크기',im.size)
r=load(2); food(r,(0,0,832,636),'rice-mix.png','rice'); food(r,(0,636,832,1248),'rice-white.png','rice')
f=load(4); food(f,(516,60,1000,520),'kimchi.png','f'); food(f,(40,520,512,980),'spinach.png','green'); food(f,(512,520,1010,980),'bulgogi.png','f')
o=Image.new('RGB',(1420,1000),(120,140,150)); x=0
for n in('rice-mix','rice-white'): im=Image.open(n+'.png'); o.paste(im,(x,0),im); x+=710
x=0
for n in('kimchi','spinach','bulgogi'): im=Image.open(n+'.png'); o.paste(im,(x,580),im); x+=440
o.save('cut.jpg',quality=90)
