#!/usr/bin/env python3
"""급식 음식 그림을 오려 식판 칸에 꼭 맞게 담기 (016 오늘 급식, 2026-12-22)

  python3 tools/meal-food.py 원본.png --cells 2x2 --kind side --names kkakdugi=깍두기:3,salad=샐러드,-,musaengchae=무생채:3
     (이름 뒤 ':3'은 그 음식만의 국물 번짐. '-'로 시작하면 --names=-,… 처럼 붙여 씀)
     원본(여러 조각 한 장)을 자리 차례(왼쪽 위부터)로 오려 media/meal/food/(오린 것)와 media/meal/on/(식판에 담은 것)에 넣고
     index.json에 적고 원본을 media/meal/sheets/에 보관. '-'는 건너뜀.
     --kind side 반찬 · rice 밥 · soup 국물(국그릇에 담음)
     --pale 44   둘레의 흰 테로 볼 색기(나물처럼 진한 것은 24, 흰 음식이 깎이면 낮춤)
     --film 0    국물이 바닥에 얇게 번지는 너비(김치 4 · 불고기 3 · 나물 1.5)
  python3 tools/meal-food.py --refit          식판이 바뀌었을 때 food/에서 on/을 모두 다시 만듦
  python3 tools/meal-food.py --look a,b,c,밥,국   식판에 올린 모습 한 장(/tmp/charum-meal.jpg)

바탕이 투명하게 온 원본은 그 투명도를 그대로 쓰고(--pale 안 씀), 흰 바탕이면 바탕을 지움. 저절로 알아봄.
칸 자리는 016/sketch/tray.json. on/ 그림은 칸 크기의 두 배라 앱에서는 칸 자리에 그대로 겹치면 됨(닿은 그늘까지 들어 있음).
떠 보이지 않게 하는 법(선생님 2026-12-22): 음식 모양을 칸에 맞춰 벽에 닿게 채우고, 비스듬한 그림자 없이 닿은 자리에만 그늘을 넣고,
가장자리의 흰 테는 안쪽 색으로 바꿈.
"""
import argparse, json, os, datetime
import numpy as np
from PIL import Image
from scipy import ndimage as N
from scipy.optimize import least_squares
G = N.gaussian_filter
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); M = os.path.join(ROOT, 'media/meal'); S = 2
SLOT = {}
for k, x, y, w, h, r in json.load(open(os.path.join(ROOT, '016/sketch/tray.json')))['comps']: SLOT.setdefault(k, []).append((x, y, w, h, r))

def crop(c, al):
    y, x = np.nonzero(al > .02); b = slice(max(0, y.min() - 3), y.max() + 4), slice(max(0, x.min() - 3), x.max() + 4)
    return Image.fromarray(np.dstack([c, al * 255])[b].clip(0, 255).astype(np.uint8), 'RGBA')

def cut_alpha(s, al):
    """바탕이 투명하게 온 조각 → 투명도를 그대로 씀. 반투명하게 딸려 온 그림자(옅은 곳)는 뺌"""
    m = N.binary_opening(al > .75, iterations=1); l, n = N.label(N.binary_dilation(m, iterations=3))
    if not n: raise SystemExit('조각을 못 찾음')
    m &= l == 1 + np.argmax(N.sum(m, l, range(1, n + 1))); return crop(s, al * N.binary_dilation(m, iterations=1))

def cut_food(s, kind, pale):
    """조각 하나(흰·옅은 회색 바탕) → 바탕 투명"""
    chroma = s.max(2) - s.min(2); lum = s.mean(2)
    bg = np.median(np.concatenate([s[:6].reshape(-1, 3), s[-6:].reshape(-1, 3), s[:, :6].reshape(-1, 3), s[:, -6:].reshape(-1, 3)]), 0)
    if kind == 'rice':
        m = np.maximum((G(chroma, 1.) - 4) / 6, (170 - G(lum, 1)) / 20) > .5; m = N.binary_closing(np.pad(m, 20), iterations=3)[20:-20, 20:-20]
        light = (G(chroma, .8) < 4.5) & (G(lum, .8) > 205)
    else:
        m = np.maximum((chroma - 26) / 16, (bg.mean() - 75 - lum) / 30) > .5
        light = (G(chroma, .8) < pale) & (G(lum, .8) > (120 if pale < 30 else 168))
    m = N.binary_fill_holes(m)
    for _ in range(16 if kind == 'rice' else 30):          # 바깥에서 안으로 옅은 곳만 벗겨 냄
        e = m & ~N.binary_erosion(m) & light
        if not e.any(): break
        m = m & ~e
    m = N.binary_opening(m, iterations=2); l, n = N.label(m)
    if not n: raise SystemExit('조각을 못 찾음')
    m = N.binary_erosion(l == 1 + np.argmax(N.sum(m, l, range(1, n + 1)))); al = np.clip((G(m.astype(np.float32), 1.1) - .25) / .6, 0, 1)
    inn = N.binary_erosion(m, iterations=3); _, (iy, ix) = N.distance_transform_edt(~inn, return_indices=True); c = s.copy(); c[~inn] = (s[iy, ix] * .75 + s * .25)[~inn]
    return crop(c, al)

def cut_soup(s):
    """동그란 국물 → 딱 동그랗게(둘레에 붙은 흰 그릇 테·그림자는 빼고)"""
    m = N.binary_fill_holes(N.binary_opening(((s.max(2) - s.min(2)) > 30) | (s.mean(2) < 150), iterations=3)); l, n = N.label(m); m = l == 1 + np.argmax(N.sum(m, l, range(1, n + 1)))
    y, x = np.nonzero(m & ~N.binary_erosion(m)); p = least_squares(lambda p: np.hypot(x - p[0], y - p[1]) - p[2], [x.mean(), y.mean(), (x.max() - x.min()) / 2], loss='soft_l1', f_scale=1).x
    R = p[2] * .97; k = int(R) + 2; v, u = np.mgrid[-k:k + 1, -k:k + 1].astype(np.float32)
    c = np.dstack([N.map_coordinates(s[..., j], [v + p[1], u + p[0]], order=1, mode='nearest') for j in range(3)])
    return Image.fromarray(np.dstack([c, np.clip(R - np.hypot(u, v) + .5, 0, 1) * 255]).clip(0, 255).astype(np.uint8), 'RGBA')

def rrad(th,w,h,r):   # 둥근 네모의 각도별 반지름
    t=np.linspace(0,max(w,h),4000); out=[]
    for a in th:
        x,y=np.abs(np.cos(a))*t,np.abs(np.sin(a))*t; d=np.hypot(np.maximum(x-w/2+r,0),np.maximum(y-h/2+r,0))+np.minimum(np.maximum(x-w/2+r,y-h/2+r),0)-r; out.append(t[np.argmax(d>0)])
    return np.array(out)
def fit(im,w,h,r,inset,rough=.55,film=0.,wall=1.,touch=1.,trim=.965):
    """w,h,r = 칸 크기(1배). inset = 칸 테두리에서 음식이 닿는 선까지. 돌려줌: 칸 크기 그림(두 배, 닿은 그늘 포함)"""
    a=np.asarray(im.convert('RGBA')).astype(np.float32); al=a[...,3]/255; H0,W0=al.shape; cy,cx=(H0-1)/2,(W0-1)/2
    n=720; th=np.arange(n)*2*np.pi/n; R=np.arange(0,int(np.hypot(H0,W0)/2)+2,.5)
    P=N.map_coordinates(al,[cy+np.sin(th)[:,None]*R,cx+np.cos(th)[:,None]*R],order=1); rf=np.array([R[np.nonzero(p>.5)[0][-1]] for p in P])
    rf=N.gaussian_filter1d(rf,2,mode='wrap')*trim; base=N.gaussian_filter1d(rf,28,mode='wrap')
    tw,thh,tr=(w-2*inset)*S,(h-2*inset)*S,max(8,(r-inset*.55))*S; rt=rrad(th,tw,thh,tr)
    rn=rt*np.clip(1+rough*(rf/base-1),.90,1.035)                     # 큰 모양은 칸을 따르고, 들쭉날쭉한 결은 남김
    W,H=int(w*S),int(h*S); y,x=np.mgrid[0:H,0:W].astype(np.float32); X,Y=x-W/2+.5,y-H/2+.5; q=np.hypot(X,Y); t=np.mod(np.arctan2(Y,X),2*np.pi)*n/(2*np.pi)
    I=lambda v:N.map_coordinates(np.r_[v,v[:1]],[t],order=1)
    f,g=I(rf),I(rn); k=np.median(rf/rn); u=np.clip(q/g,0,1.2); sc=k*(1-u**2)+(f/g)*u**2; sc=np.where(u>1,f/g,sc)       # 가운데는 그대로, 가장자리로 갈수록 칸에 맞춰 늘임
    sx,sy=cx+X*sc,cy+Y*sc; ins=al>.9; _,(iy,ix)=N.distance_transform_edt(~N.binary_erosion(ins,iterations=2),return_indices=True)
    solid=a[iy,ix,:3]; far=~N.binary_erosion(ins,iterations=2); solid[far]=G(solid,(2.5,2.5,0))[far]                 # 가장자리에 섞인 흰빛 대신 안쪽 색(깨진 점 없이 부드럽게)
    c=np.dstack([N.map_coordinates(solid[...,j],[sy,sx],order=1,mode='nearest') for j in range(3)])
    m=np.clip((g-q)/2.4+.5,0,1)*(N.map_coordinates(N.binary_closing(np.pad(ins,30),iterations=12)[30:-30,30:-30].astype(np.float32),[sy,sx],order=1)>.0)
    m=G(m.astype(np.float32),1.0); hard=m>.5
    di=N.distance_transform_edt(hard)/S; do=N.distance_transform_edt(~hard)/S
    ny,nx=np.gradient(G(m,5*S)); nn=np.hypot(nx,ny)+1e-6; ul=np.clip((nx*.6+ny*.8)/nn,0,1); lr=np.clip(-(nx*.6+ny*.8)/nn,0,1)      # 안쪽으로 향한 방향
    lum=c.mean(2); 
    c=c*(1-touch*(.16*np.exp(-di/2.5)+.15*np.exp(-di/9)))[...,None]                            # 가장자리가 바닥으로 말려 내려감
    c=c*(1-wall*.40*ul*np.exp(-di/11))[...,None]                                       # 왼쪽 위 칸 벽의 그늘이 음식에 떨어짐
    c=c+(255-c)*(.05*lr*np.exp(-((di-5)/4)**2))[...,None]
    tint=np.array([N.mean(c[...,j],hard) for j in range(3)])
    sh=touch*(.30*np.exp(-do/2.2)+.24*np.exp(-do/6)+.10*np.exp(-do/15))                         # 닿은 자리의 그늘(비스듬히 떨어지는 그림자는 없음)
    sh=np.clip(sh,0,.85); scol=tint*.34+np.array([16,19,21])*.6
    if film:                                                                      # 국물이 바닥에 얇게 번짐
        rng=np.random.default_rng(4); nz=G(rng.normal(size=(H,W)),7*S); nz/=nz.std(); e=np.clip((film*(1+.45*nz)-do)/1.2+.5,0,1); fa=.72*e*np.clip(1.15-do/(film*2.2),0,1); fc=np.percentile(c[hard&(di<12)],62,axis=0)*.9
        A=fa+sh*(1-fa)*1; col=(fc*fa[...,None]*(1-.18*np.exp(-do/2.0))[...,None]+scol*(sh*(1-fa))[...,None])/np.maximum(A,1e-4)[...,None]
    else: A,col=sh,np.broadcast_to(scol,c.shape)
    oa=m+A*(1-m); oc=(c*m[...,None]+col*(A*(1-m))[...,None])/np.maximum(oa,1e-4)[...,None]
    return Image.fromarray(np.dstack([oc,oa*255]).clip(0,255).astype(np.uint8),'RGBA')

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

def in_bowl(soup):
    """국물을 국그릇에 담아 국 자리에 올림(닿은 그늘 포함)"""
    x, y, w, h, r = SLOT['soup'][0]; b = join(Image.open(os.path.join(M, 'tray/bowl.webp')), soup, .825).resize((round(w * S * .955),) * 2, Image.LANCZOS)
    W = round(w * S); R = b.width / 2; v, u = np.mgrid[0:W, 0:W] - W / 2 + .5; d = (np.hypot(u, v) - R) / S; d2 = (np.hypot(u - 7, v - 10) - R) / S
    sh = (.50 * np.exp(-np.maximum(d, 0) / 3) + .42 * np.exp(-np.maximum(d2, 0) / 9)).clip(0, .8)
    o = Image.fromarray(np.dstack([np.full((W, W), 20), np.full((W, W), 25), np.full((W, W), 28), sh * np.clip(W / 2 - np.hypot(u, v), 0, 1) * 255]).astype(np.uint8), 'RGBA')
    o.alpha_composite(b, ((W - b.width) // 2,) * 2); return o

def on_tray(key, e):
    im = Image.open(os.path.join(M, e['file'])).convert('RGBA'); k = e['slot']
    if k == 'soup': o = in_bowl(im)
    else:
        x, y, w, h, r = SLOT[k][0]; o = fit(im, w, h, r, 15, rough=.32, touch=.72) if k == 'rice' else fit(im, w, h, r, 14, film=e.get('film', 0))
    os.makedirs(os.path.join(M, 'on'), exist_ok=True); o.save(os.path.join(M, 'on', key + '.webp'), quality=92, method=6); e['on'] = f'on/{key}.webp'

def look(keys, idx, out='/tmp/charum-meal.jpg'):
    t = Image.open(os.path.join(M, 'tray/tray.webp')).convert('RGBA'); n = {}
    for k in keys:
        e = idx[k]; s = e['slot']; x, y, *_ = SLOT[s][min(n.get(s, 0), len(SLOT[s]) - 1)]; n[s] = n.get(s, 0) + 1
        i = Image.open(os.path.join(M, e['on'])).convert('RGBA'); t.alpha_composite(i, (round(x * S - i.width / 2), round(y * S - i.height / 2)))
    b = Image.new('RGBA', t.size, (207, 218, 211, 255)); b.alpha_composite(t); b.convert('RGB').save(out, quality=92); print(out)

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); a = ap.add_argument
    a('src', nargs='?'); a('--cells', default='2x2'); a('--kind', default='side', choices=['side', 'rice', 'soup']); a('--names', default=''); a('--pale', type=float, default=44); a('--film', type=float, default=0)
    a('--refit', action='store_true'); a('--look', default=''); q = ap.parse_args(); ip = os.path.join(M, 'index.json'); idx = json.load(open(ip, encoding='utf-8'))
    if q.src:
        im = np.asarray(Image.open(q.src).convert('RGBA')).astype(np.float32); A = im[..., 3] / 255; im = im[..., :3]; clear = A.min() < .1; print('투명 바탕' if clear else '흰 바탕')
        if clear and q.kind == 'soup': im = im * A[..., None] + 255 * (1 - A[..., None])
        cols, rows = map(int, q.cells.split('x')); H, W = im.shape[:2]; names = q.names.split(','); used = []
        for n, nm in enumerate(names):
            if nm in ('', '-'): continue
            key, ko = nm.split('='); ko, _, fl = ko.partition(':'); fl = float(fl) if fl else q.film; c, r = n % cols, n // cols; b = slice(r * H // rows, (r + 1) * H // rows), slice(c * W // cols, (c + 1) * W // cols); s = im[b]
            o = cut_soup(s) if q.kind == 'soup' else cut_alpha(s, A[b]) if clear else cut_food(s, q.kind, q.pale); o.save(os.path.join(M, 'food', key + '.webp'), quality=92, method=6)
            e = idx.get(key, {}); e.update(file=f'food/{key}.webp', name=ko, slot=q.kind, size=list(o.size)); e.setdefault('names', [])
            if fl: e['film'] = fl
            else: e.pop('film', None)
            idx[key] = e; on_tray(key, e); used.append(ko); print(key, ko, o.size)
        d = datetime.date.today(); f = f"{next(x for x in names if '=' in x).split('=')[0]}-{d:%Y%m%d}.webp"; lp = os.path.join(M, 'sheets/list.json'); L = json.load(open(lp, encoding='utf-8'))
        Image.open(q.src).convert('RGBA' if clear else 'RGB').save(os.path.join(M, 'sheets', f), quality=96, method=6); L = [x for x in L if x['file'] != f] + [{'file': f, 'why': '받은 원본: ' + ' · '.join(used), 'date': str(d), 'until': str(d + datetime.timedelta(days=183)), 'size': [W, H]}]
        json.dump(L, open(lp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    if q.refit:
        for k, e in idx.items():
            if e.get('slot'): on_tray(k, e); print(k)
    json.dump(idx, open(ip, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    if q.look: look(q.look.split(','), idx)
