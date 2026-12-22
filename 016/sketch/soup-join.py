# 국물 그림을 국그릇에 담기: python3 join.py 그릇.png 국물.png 나올것.png [국물 지름(그릇 너비에 대한 비율)]
import sys, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as G
def join(bowl,soup,ratio=.70,plain=False):
    b=np.asarray(bowl.convert('RGBA')).astype(np.float32); H,W=b.shape[:2]; R=W*ratio/2; D=int(round(2*R))
    s=np.asarray(soup.convert('RGBA').resize((D,D),Image.LANCZOS)).astype(np.float32)
    S=np.zeros_like(b); y0,x0=(H-D)//2,(W-D)//2; S[y0:y0+D,x0:x0+D]=s
    y,x=np.mgrid[0:H,0:W].astype(np.float32); r=np.hypot(x-W/2+.5,y-H/2+.5); a=np.clip(R-1-r,0,1)*np.clip(S[...,3]/255,0,1)
    c=S[...,:3].copy(); o=b[...,:3].copy(); u=W/720
    if not plain:
        in_=np.maximum(R-r,0)
        c*=(1-.30*np.exp(-in_/(20*u)))[...,None]                                   # 가장자리는 깊이가 얕아지며 그늘짐
        lit=(np.hypot(x-W/2-24*u,y-H/2-30*u)<R+6*u).astype(np.float32)              # 왼쪽 위 그릇 벽이 국물에 드리운 그늘
        c*=(1-.42*(1-G(lit,15*u)))[...,None]
        m=(s[...,3]>250); mean=s[...,:3][m].mean(0)
        k=np.exp(-np.maximum(r-R,0)/(20*u))*(r>=R-2)*.50; o=o*(1-k[...,None])+(o/205*mean)*k[...,None]   # 국물 빛깔이 그릇 벽에 비침
        o*=(1-.34*np.exp(-np.abs(r-R)/(2.2*u)))[...,None]                             # 닿은 줄
        ang=((x-W/2)*.6+(y-H/2)*.8)/np.maximum(r,1); hl=np.exp(-((in_-3.2*u)/(1.6*u))**2)*np.clip(ang,0,1)**2*(r<R)
        c+=(255-c)*(.42*hl)[...,None]                                              # 국물이 벽을 타고 오른 밝은 테
    b[...,:3]=c*a[...,None]+o*(1-a[...,None]); return Image.fromarray(np.clip(b,0,255).astype(np.uint8),'RGBA')
if __name__=='__main__': join(Image.open(sys.argv[1]),Image.open(sys.argv[2]),float(sys.argv[4]) if len(sys.argv)>4 else .70).save(sys.argv[3])
