import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as G, gaussian_filter1d as G1
S=2; W,H=980*S,700*S; P=30*S
y,x=np.mgrid[0:H,0:W].astype(np.float32)
def rr(cx,cy,w,h,r):
    qx=np.abs(x-cx)-w/2+r; qy=np.abs(y-cy)-h/2+r
    return np.hypot(np.maximum(qx,0),np.maximum(qy,0))+np.minimum(np.maximum(qx,qy),0)-r
def ss(a,b,t): t=np.clip((t-a)/(b-a),0,1); return t*t*t*(t*(6*t-15)+10)
out=rr(W/2,H/2,W-2*P,H-2*P,58*S)
# 칸: 위 네 칸(반찬), 아래 왼쪽 밥, 오른쪽 국(둥근 칸)
L,T=P+30*S,P+30*S; iw=W-2*L; g=20*S
cw=(iw-3*g)/4; ch=226*S; comps=[]
for i in range(4): comps.append(('side',L+cw/2+i*(cw+g),T+ch/2,cw,ch,40*S))
by=T+ch+g; bh=H-T-by; rw=iw*0.53; sw=iw-rw-g
comps.append(('rice',L+rw/2,by+bh/2,rw,bh,56*S)); comps.append(('soup',L+rw+g+sw/2,by+bh/2,sw,bh,bh*0.46))
D=30*S; h=np.zeros_like(x); ins=np.zeros_like(x)
for k,cx,cy,w,hh,r in comps:
    d=rr(cx,cy,w,hh,r); dep=D*(1.25 if k=='soup' else 1.1 if k=='rice' else 1)
    c=ss(0,30*S,-d); h-=dep*c; ins=np.maximum(ins,ss(0,2*S,-d))
    h+=1.6*S*np.exp(-((d-2.5*S)/(3.2*S))**2)      # 칸 둘레 살짝 솟은 테
h+=4*S*np.exp(-((out+7*S)/(6*S))**2)              # 바깥 말린 테
h-=9*S*ss(-7*S,2*S,out)
h=G(h,1.3*S)
rng=np.random.default_rng(3)
br=G1(rng.normal(size=(H,W)).astype(np.float32),46*S,axis=1); br/=br.std()
fine=G1(rng.normal(size=(H,W)).astype(np.float32),12*S,axis=1); fine/=fine.std()
hy,hx=np.gradient(h); nx=-hx*0.95; ny=-hy*0.95+0.010*br+0.006*fine
n=np.sqrt(nx*nx+ny*ny+1); nx/=n; ny/=n; nz=1/n
rx,ry,rz=2*nz*nx,2*nz*ny,2*nz*nz-1
# 급식실 천장의 넓은 등 + 창빛: 되비친 방향으로 밝기를 정함
def box(a,b,ca,cb,wa,wb,s): return ss(wa+s,wa,np.abs(a-ca))*ss(wb+s,wb,np.abs(b-cb))
e=0.68+0.10*(-ry)+0.06*(-rx)
e+=0.34*box(rx,ry,-0.45,-0.62,0.42,0.20,0.35)+0.20*box(rx,ry,0.55,0.55,0.30,0.18,0.40)
e-=0.30*ss(0.55,1.0,np.hypot(rx,ry))*ss(-0.2,0.6,ry)
e-=0.12*box(rx,ry,0.75,-0.35,0.22,0.30,0.3)
e+=0.05*(1-x/W)+0.05*(1-y/H)-0.05
ao=np.clip((G(h,26*S)-h)/D,0,1); e*=1-0.34*ao
e+=0.012*br*0.6
e=np.clip(e,0,1.05)
t=np.clip(e,0,1)[...,None]
dark=np.array([70,77,82]); mid=np.array([178,184,186]); hi=np.array([250,251,250])
rgb=np.where(t<.6,dark+(mid-dark)*(t/.6),mid+(hi-mid)*((t-.6)/.4))
a=ss(1.2*S,-1.2*S,out)
im=Image.fromarray(np.dstack([np.clip(rgb,0,255),a*255]).astype(np.uint8),'RGBA'); im.save('tray@2.png'); im.resize((W//S,H//S),Image.LANCZOS).save('tray.png')
import json; json.dump([[k]+[round(v/S,1) for v in (cx,cy,w,hh,r)] for k,cx,cy,w,hh,r in comps],open('comps.json','w'))
bg=Image.new('RGB',(W//S,H//S),(214,222,216)); t=Image.open('tray.png'); bg.paste(t,(0,0),t); bg.save('check.jpg',quality=90)
