#!/usr/bin/env python3
"""물질별로 떼어 그린 그림판(sheets/<키>-YYYYMMDD-*.png, why에 '떼어')에서 물질 조각을 오려 split/<키>-<물질>.webp로.
칸 자리는 split/boxes.json: {키: [[물질, x0, y0, x1, y1(, 그림판 파일)], ...]} (그림판 점 좌표, 칸 제목·이름표는 빼고).
흰 바탕(바깥과 이어진 흰색)·카드 테두리 선·바닥 그림자(rembg)를 지우고, 막힌 큰 흰 구멍(테 안쪽)도 비움.
쓰는 법: python3 tools/parts-split.py [키 ...]   (키를 안 주면 모두) → 그다음 index.json의 split은 앱이 쓰도록 이 도구가 고침.
2026-12-17 정리하기 물질별 나눠 옮기기에서 만듦."""
import sys,glob,json,os,numpy as np
from PIL import Image,ImageFilter
from scipy import ndimage as nd
from rembg import remove,new_session
RB=new_session('isnet-general-use')
GRAYCARD={'shoe-rack-1','water-purifier-1','parking-sign-0'}
NORB=set();RBONLY={'water-purifier-0-plastic'}   # 흰 물체가 흰 바탕에 붙은 것은 사진 바탕 지우개만
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','media','materials','parts')+'/'
S=R+'sheets/'
O=R+'split/'
C=json.load(open(O+'boxes.json'))
only=sys.argv[1:] 
out={}
for k,cols in C.items():
  if only and k not in only: continue
  L=json.load(open(S+'list.json')); fs=[S+x['file'] for x in L if k in x['keys'] and '떼어' in x.get('why','')]
  if not fs: print('그림판 없음',k); continue
  f=fs[-1]; im=np.asarray(Image.open(f).convert('RGB')).astype(int)
  im0=im
  for e in cols:
    m,x0,y0,x1,y1=e[:5]; im=np.asarray(Image.open(S+e[5]).convert('RGB')).astype(int) if len(e)>5 else im0   # 6번째 = 다른 그림판 파일(묶음 그림의 칸에서)
    a=im[y0:y1,x0:x1]; mn=a.min(2); pt=a.max(2)-mn; H,W=mn.shape
    wt=226 if k in GRAYCARD else 240   # 회색빛 흰 카드(2026-12-17 새 그림판)
    white=(mn>wt)&(pt<14)
    lab,n=nd.label(white)
    edge=set(np.unique(np.r_[lab[0],lab[-1],lab[:,0],lab[:,-1]]))-{0}
    bg=np.isin(lab,list(edge))
    for _ in range(3): bg=bg|(nd.binary_dilation(bg)&(mn>min(215,wt-12))&(pt<18))
    fg=~bg
    # thin lines (card borders, dividers) touching the box edge
    l2,n2=nd.label(fg,structure=np.ones((3,3)))
    for i,sl in enumerate(nd.find_objects(l2)):
      comp=(l2[sl]==i+1); ar=comp.sum(); h=sl[0].stop-sl[0].start; w=sl[1].stop-sl[1].start
      touch=sl[0].start==0 or sl[1].start==0 or sl[0].stop==H or sl[1].stop==W
      if touch and (min(h,w)<=7 or (ar<0.12*h*w and max(h,w)>60)): fg[sl][comp]=False
    bg=~fg
    ra=np.full(mn.shape,255) if k+'-'+m in NORB else np.asarray(remove(Image.fromarray(a.astype(np.uint8)),session=RB))[...,3]
    light=(mn>185)&(pt<22)
    rm=(ra<100)&light&fg
    l3,n3=nd.label(rm,structure=np.ones((3,3)))
    near=nd.binary_dilation(bg,iterations=2)
    for i,sl in enumerate(nd.find_objects(l3)):
      comp=(l3[sl]==i+1); ar=comp.sum()
      if (near[sl]&comp).any() and ar>=60: fg[sl][comp]=False   # shadow attached to background
      elif ar>1500 and (mn[sl][comp]>=246).mean()>0.9: fg[sl][comp]=False   # enclosed hole
    l4,n4=nd.label(white&fg)
    for i,sl in enumerate(nd.find_objects(l4)):
      comp=(l4[sl]==i+1); ar=comp.sum()
      if ar>2500 and (mn[sl][comp]>=248).mean()>0.95: fg[sl][comp]=False
    if k+'-'+m in RBONLY:
      r2=np.asarray(remove(Image.fromarray(a.astype(np.uint8)),session=RB))[...,3]; fg=r2>110
    l2,n2=nd.label(fg); s2=nd.sum(fg,l2,range(1,n2+1)); fg=np.isin(l2,[i+1 for i,s in enumerate(s2) if s>=25])
    al=Image.fromarray((fg*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
    ys,xs=np.where(fg); 
    if len(ys)==0: print('EMPTY',k,m); continue
    bx=(max(0,xs.min()-4),max(0,ys.min()-4),min(a.shape[1],xs.max()+5),min(a.shape[0],ys.max()+5))
    rgba=Image.fromarray(a.astype(np.uint8)).convert('RGBA'); rgba.putalpha(al); rgba=rgba.crop(bx)
    # warn if touching box edge
    t=[bx[0]==0,bx[1]==0,bx[2]==a.shape[1],bx[3]==a.shape[0]]
    rgba.save(O+k+'-'+m+'.webp',quality=90,method=6); out[k+'-'+m]=rgba.size
    print(k,m,rgba.size,'EDGE' if any(t) else '',t if any(t) else '')

P=json.load(open(R+'index.json'))
for k in P:
  sp=[m for m in dict.fromkeys(P[k]['m']+['cloth','ceramic','stone','leather','glass','rubber','wood','paper']) if os.path.exists(O+k+'-'+m+'.webp')]
  if sp: P[k]['split']=sp
json.dump(P,open(R+'index.json','w'),ensure_ascii=False,separators=(',',':'))
print('index.json split 고침')
