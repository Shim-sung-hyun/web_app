# 스테인리스 식판·곁들임 그릇 그리기(높낮이 → 빛 되비침). python3 tray-render.py → tray.png dish.png plate.png bowl.png (두 배 크기) + tray.json
import numpy as np, json
from PIL import Image
from scipy.ndimage import gaussian_filter as G, gaussian_filter1d as G1
S=2
def ss(a,b,t): t=np.clip((t-a)/(b-a),0,1); return t*t*t*(t*(6*t-15)+10)
def draw(name,W,H,outer,comps,D=30,wall=30,lip=4,seed=3):
    W*=S; H*=S; y,x=np.mgrid[0:H,0:W].astype(np.float32)
    def rr(cx,cy,w,h,r):
        cx,cy,w,h,r=[v*S for v in(cx,cy,w,h,r)]
        qx=np.abs(x-cx)-w/2+r; qy=np.abs(y-cy)-h/2+r
        return np.hypot(np.maximum(qx,0),np.maximum(qy,0))+np.minimum(np.maximum(qx,qy),0)-r
    out=rr(*outer); D*=S; h=np.zeros_like(x)
    for k,*c in comps:
        d=rr(*c); h-=D*{'soup':1.25,'rice':1.1}.get(k,1)*ss(0,wall*S,-d); h+=1.6*S*np.exp(-((d-2.5*S)/(3.2*S))**2)
    h+=lip*S*np.exp(-((out+7*S)/(6*S))**2); h-=9*S*ss(-7*S,2*S,out); h=G(h,1.3*S)
    rng=np.random.default_rng(seed)
    br=G1(rng.normal(size=(H,W)).astype(np.float32),46*S,axis=1); br/=br.std()
    fine=G1(rng.normal(size=(H,W)).astype(np.float32),12*S,axis=1); fine/=fine.std()
    hy,hx=np.gradient(h); nx=-hx*.95; ny=-hy*.95+.010*br+.006*fine; n=np.sqrt(nx*nx+ny*ny+1); nx/=n; ny/=n; nz=1/n
    rx,ry=2*nz*nx,2*nz*ny
    box=lambda a,b,ca,cb,wa,wb,s: ss(wa+s,wa,np.abs(a-ca))*ss(wb+s,wb,np.abs(b-cb))
    e=.68-.10*ry-.06*rx+.34*box(rx,ry,-.45,-.62,.42,.20,.35)+.20*box(rx,ry,.55,.55,.30,.18,.40)
    e-=.30*ss(.55,1.,np.hypot(rx,ry))*ss(-.2,.6,ry)+.12*box(rx,ry,.75,-.35,.22,.30,.3)
    e+=.05*(1-x/W)+.05*(1-y/H)-.05; e*=1-.34*np.clip((G(h,26*S)-h)/D,0,1); e=np.clip(e+.007*br,0,1)[...,None]
    dark,mid,hi=np.array([70,77,82]),np.array([178,184,186]),np.array([250,251,250])
    rgb=np.where(e<.6,dark+(mid-dark)*(e/.6),mid+(hi-mid)*((e-.6)/.4)); a=ss(1.2*S,-1.2*S,out)
    Image.fromarray(np.dstack([np.clip(rgb,0,255),a*255]).astype(np.uint8),'RGBA').save(name)
W,H,P=920,690,20; L=T=P+30; iw=W-2*L; g=20; cw=(iw-2*g)/3; ch=218
C=[['side',L+cw/2+i*(cw+g),T+ch/2,cw,ch,44] for i in range(3)]
by=T+ch+g; bh=H-T-by; rw=iw*.53; sw=iw-rw-g
C+=[['rice',L+rw/2,by+bh/2,rw,bh,56],['soup',L+rw+g+sw/2,by+bh/2,sw,bh,bh*.46]]
draw('tray.png',W,H,(W/2,H/2,W-2*P,H-2*P,58),C)
draw('dish.png',250,250,(125,125,230,230,115),[['side',125,125,196,196,98]],D=34,wall=34,seed=5)       # 특별반찬: 둥근 그릇
draw('plate.png',250,230,(125,115,234,206,52),[['side',125,115,200,172,40]],D=17,wall=26,seed=8)      # 간식: 얕은 네모 접시
draw('bowl.png',360,360,(180,180,340,340,170),[['side',180,180,312,312,156]],D=62,wall=66,lip=6,seed=12)   # 국그릇: 국 자리에 올림, 국물은 지름 250쯤
json.dump({'size':[W,H],'comps':[[k]+[round(v,1) for v in c] for k,*c in C]},open('tray.json','w'))
json.dump([[k]+[round(v,1) for v in c] for k,*c in C],open('comps.json','w'))
