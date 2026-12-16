"""010 물질 묶음 그림의 잘린 위·아래 끝을 보관한 뭉치그림 원본(sheets/)에서 이어 붙임(2026-12-16)
  python3 tools/parts-extend.py 키 원본1.png[,원본2.png] [do]     — do 없이 돌리면 얼마나 붙일지만 보여 줌
  SIDES=bottom 이면 아래만(위에 칸 이름표가 붙어 있을 때). 붙인 뒤 parts-panels.py --alpha --key 키, --hit.
  그림마다 원본에서 같은 자리를 찾아(맞춤 점수 0.95 넘어야 믿음) 비어 있는 줄까지 + 8줄을 붙이고, pb·hitadd·holes·shadow·erase y를 새 높이에 맞춤.
  카드 테두리 줄이 딸려 오면 그 줄만 흰색으로 지울 것(학교 버스). 옛 그림은 보관함(-20261216l 꼴 이름은 날짜로 바꿔 쓸 것)."""
import cv2,numpy as np,json,shutil,hashlib,sys
R='media/materials/parts/'; K=sys.argv[1]; SH=sys.argv[2].split(','); DO=len(sys.argv)>3
idx=json.load(open(R+'index.json')); e=idx[K]; sufs=['']+['-'+m for m in e['m']]
sheets=[cv2.imread(R+'sheets/'+s) for s in SH]
def blank(g,y,x,w): return (g[y,x:x+w]<235).sum()<=1
info={}
for s in sufs:
    im=cv2.imread(R+'src/'+K+s+'.jpg'); h,w=im.shape[:2]; t=im[h//3:2*h//3]
    best=None
    for i,S in enumerate(sheets):
        r=cv2.matchTemplate(S,t,cv2.TM_CCOEFF_NORMED); _,mx,_,loc=cv2.minMaxLoc(r)
        if not best or mx>best[0]: best=(mx,i,loc[0],loc[1]-h//3)
    mx,i,x,top=best; g=cv2.cvtColor(sheets[i],cv2.COLOR_BGR2GRAY)
    up=0
    while top-up-1>=0 and not blank(g,top-up-1,x,w): up+=1
    dn=0
    while top+h+dn<g.shape[0] and not blank(g,top+h+dn,x,w): dn+=1
    info[s]=(round(mx,3),i,x,top,up,dn); print(s or 'base',info[s])
U=max(v[4] for v in info.values()); D=max(v[5] for v in info.values())
U=U+8 if U else 0; D=D+8 if D else 0
import os
if os.environ.get('SIDES')=='bottom': U=0
print('add top',U,'bottom',D)
if not DO or not (U or D): sys.exit()
L=json.load(open('media/archive/list.json'))
for s in sufs:
    mx,i,x,top,_,_=info[s]; S=sheets[i]; im=cv2.imread(R+'src/'+K+s+'.jpg'); h,w=im.shape[:2]
    src=R+K+s+'.webp'; dst='replaced/materials/parts/'+K+s+'-'+__import__('datetime').date.today().strftime('%Y%m%d')+'x.webp'; shutil.copyfile(src,'media/archive/'+dst)
    L.append({'file':dst,'from':src,'kind':'replaced','date':__import__('datetime').date.today().isoformat(),'why':'위아래 끝이 잘려 원본에서 이어 붙이기 전','source':'010 묶음 그림','sha':hashlib.sha1(open(src,'rb').read()).hexdigest()[:12]})
    parts=[S[top-U:top,x:x+w]] if U else []
    parts+= [im] + ([S[top+h:top+h+D,x:x+w]] if D else [])
    cv2.imwrite(R+'src/'+K+s+'.jpg',np.vstack(parts),[cv2.IMWRITE_JPEG_QUALITY,92])
json.dump(L,open('media/archive/list.json','w'),ensure_ascii=False,indent=1)
H=e['h']; H2=H+U+D; fy=lambda y: round((y*H+U)/H2,4)
def tp(o):
    if isinstance(o,list) and len(o) in (2,4) and all(isinstance(v,(int,float)) for v in o): return [o[0],fy(o[1])] if len(o)==2 else [o[0],fy(o[1]),o[2],fy(o[3])]
    if isinstance(o,list): return [tp(v) for v in o]
    if isinstance(o,dict): return {k:(tp(v) if k!='soft' else v) for k,v in o.items()}
    return o
for f in ('pb','hitadd','holes','shadow','erase'):
    if f in e: e[f]=tp(e[f])
e['h']=H2; json.dump(idx,open(R+'index.json','w'),ensure_ascii=False,separators=(',',':')); print('new h',H2)
