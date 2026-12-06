# 014 칸 그림 만들기: media/actions/<이름>.webp → <이름>-c.webp (2026-12-03)
# 윗몸 낱말은 얼굴·손·물건만 남겨 키우고 옷(남색 후드·회색 바지)은 옅은 회색, 온몸 낱말은 빈 곳만 잘라냄.
# 윗몸 낱말은 <이름>-k.webp(같은 자리, 원래 색 512)도 만듦 — 앱은 네모 묶음(.fixbox)에서만 -c(회색 옷), 다른 칸은 -k.
# 새 그림을 넣으면 UP에 (x0,y0,변)을 더하고 돌림: python3 014/tools/mkcell.py
import numpy as np
from PIL import Image,ImageFilter
def mk(b): return Image.fromarray((b*255).astype('uint8'))
def arr(m): return np.asarray(m)>127
def pop(im,minc=300):
    a=np.asarray(im).astype(float); r,g,b=a[...,0],a[...,1],a[...,2]
    mx,mn=a.max(2),a.min(2); sat=(mx-mn)/(mx+1e-6)
    navy=(b>r+15)&(b>g+5)&(mx>=78)&(mx<210)
    grey=(sat<0.10)&(mx>90)&(mx<205)
    m=mk(navy|grey).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3))
    cloth=arr(m)
    # 큰 덩어리만(옷). 머리카락의 푸른 빛 같은 작은 조각은 뺌
    from collections import deque
    sm=np.asarray(mk(cloth).resize((128,128),Image.NEAREST))>127; lab=np.zeros(sm.shape,int); big=np.zeros(sm.shape,bool); k=0
    for y0 in range(128):
        for x0 in range(128):
            if sm[y0,x0] and not lab[y0,x0]:
                k+=1; q=deque([(y0,x0)]); lab[y0,x0]=k; pts=[]
                while q:
                    y,x=q.popleft(); pts.append((y,x))
                    for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)):
                        yy,xx=y+dy,x+dx
                        if 0<=yy<128 and 0<=xx<128 and sm[yy,xx] and not lab[yy,xx]: lab[yy,xx]=k; q.append((yy,xx))
                if len(pts)>minc:
                    for y,x in pts: big[y,x]=True
    gate=np.asarray(mk(big).resize(cloth.shape[::-1],Image.NEAREST).filter(ImageFilter.MaxFilter(9)))>127
    cloth&=gate
    # 옷 둘레·안의 검은 선도 회색 선으로: 옷을 넓힌 띠 안의 어두운 점, 단 피부·물건 가까이는 지킴
    band=arr(mk(cloth).filter(ImageFilter.MaxFilter(9)))
    skin=(r>190)&(g>140)&(r>b+15)
    keep=(sat>0.35)&(mx>120)                      # 사과처럼 진한 색 물건
    prot=arr(mk(skin|keep).filter(ImageFilter.MaxFilter(7)))
    hair=arr(mk((mx<70)).filter(ImageFilter.MinFilter(7)).filter(ImageFilter.MaxFilter(7)))  # 넓게 뭉친 검정 = 머리
    line=band&(mx<110)&~prot&~hair
    skin3=arr(mk(skin).filter(ImageFilter.MaxFilter(5)))
    cloth&=~skin3
    mm=cloth|line
    w=np.asarray(mk(mm).filter(ImageFilter.GaussianBlur(1.0))).astype(float)/255
    gray=0.3*r+0.59*g+0.11*b; light=0.40*gray+0.60*240
    out=a*(1-w[...,None])+light[...,None]*w[...,None]
    return Image.fromarray(out.clip(0,255).astype('uint8'))
import sys,glob,os
from PIL import Image
import numpy as np
# 윗몸 낱말: (x0,y0,변) — 얼굴·손·물건만 남겨 키우고 옷은 회색
UP={'apeuda':(60,10,390),'baegopeuda':(35,5,450),'boda':(67,0,346),'deutda':(100,10,340),
'gippeuda':(54,5,403),'hwanada':(75,5,360),'jollida':(120,10,300),'jota':(75,20,333),
'masida':(95,10,320),'masitda':(140,10,300),'meokda':(50,5,415),'museopda':(85,5,360),'seulpeuda':(115,5,280),
'silta':(133,0,294),'ssitda':(70,5,420),'tteugeopda':(75,5,410),'chagapda':(20,0,470),'dakda':(20,10,480),'geurida':(19,20,474)}
for f in sorted(glob.glob('media/actions/*.webp')):
    b=os.path.basename(f)[:-5]
    if b[-2]=='-' : continue
    im=Image.open(f).convert('RGB')
    if b in UP:
        x,y,s=UP[b]; k=im.crop((x,y,x+s,y+s)); k.resize((512,512),Image.LANCZOS).save(f'media/actions/{b}-k.webp',quality=86)   # 같은 자리 원래 색(2026-12-05 선생님: 회색 옷은 네모 묶음에만, 다른 칸은 원래 색)
        c=pop(k,40 if b=='baegopeuda' else 300)
    else:   # 온몸 낱말: 빈 곳만 잘라냄(색은 그대로)
        a=np.asarray(im).min(2)<235; ys,xs=np.where(a)
        s=min(512,max(xs.max()-xs.min(),ys.max()-ys.min())+20); cx=(xs.min()+xs.max())//2; cy=(ys.min()+ys.max())//2
        x=max(0,min(512-s,cx-s//2)); y=max(0,min(512-s,cy-s//2)); c=im.crop((x,y,x+s,y+s))
    c.resize((384,384),Image.LANCZOS).save(f'media/actions/{b}-c.webp',quality=82)
    print(b,end=' ')
