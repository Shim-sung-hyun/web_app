#!/usr/bin/env python3
"""급식 음식 그림을 오려 식판 칸에 꼭 맞게 담기 (016 오늘 급식, 2026-12-22)

  python3 tools/meal-food.py 원본.png --cells 2x2 --kind side --names kkakdugi=깍두기:3,salad=샐러드,-,musaengchae=무생채:3
     (이름 뒤 ':3'은 그 음식만의 국물 번짐. '-'로 시작하면 --names=-,… 처럼 붙여 씀)
     원본(여러 조각 한 장)을 자리 차례(왼쪽 위부터)로 오려 media/meal/food/(오린 것)와 media/meal/on/(식판에 담은 것)에 넣고
     index.json에 적고 원본을 media/meal/sheets/에 보관. '-'는 건너뜀.
     --kind side 반찬(칸에 맞춰 on/, 둥근 그릇에 맞춰 dish/ 두 가지) · rice 밥·한 그릇 · soup 국물(국그릇에 담음)
            snack 과일·빵(네모 접시에 올림, 늘이지 않음) · drink 우유·주스(그릇 없이 닿은 그늘만)
     한 장에 종류가 섞이면 이름 뒤에 milk=우유::drink 처럼(이름:번짐:종류:모양)
     모양: 1 = 둥근 그릇 대신 네모 접시에(김·전·돈가스처럼 모양이 뚜렷한 것), 2 = 식판 칸에도 늘이지 않고 그대로(만두·김밥, 칸에 맞추려 12%까지만 늘임), 3 = 2에서 조금도 늘이지 않음(주먹밥처럼 둥근 것)
     막대: 꼬치 손잡이가 잘려 나가면 맨 뒤에 1(이름:번짐:종류:모양:막대 → 회오리감자:::2:1)
     투명 바탕이면 오른쪽 아래 제미나이 반짝이 로고를 거꾸로 셈해 저절로 지움
     index.json의 "fill": 2 = 줄기·채 모양이라 사이로 식판이 비쳐야 하는 음식(고사리·진미채·감자튀김). 적고 --refit 이름
     index.json의 "small": .66 = 음료를 우유보다 작게(100ml 종이팩). 적고 --refit 이름
     --pale 44   둘레의 흰 테로 볼 색기(나물처럼 진한 것은 24, 흰 음식이 깎이면 낮춤)
     --film 0    국물이 바닥에 얇게 번지는 너비(김치 4 · 불고기 3 · 나물 1.5)
     --box 428,62,860,372   그 네모(원본의 왼쪽·위·오른쪽·아래)만 한 조각으로 오림 — 음식이 칸 경계를 넘어 끝이 잘렸을 때. 원본은 다시 보관하지 않음
  python3 tools/meal-food.py --refit          식판이 바뀌었을 때 food/에서 on/을 모두 다시 만듦 (--refit new 아직 안 담은 것만, --refit a,b 그것만)
     여러 장을 이어 넣을 때는 장마다 --later(오리기만) 뒤에 --refit new 한 번
  python3 tools/meal-food.py --look a,b,c,밥,국   식판에 올린 모습 한 장(/tmp/charum-meal.jpg)

바탕이 투명하게 온 원본은 그 투명도를 그대로 쓰고, 아니면(흰 바탕, 빙처럼 그려진 바둑판, 접시에 담겨 온 것) 사진 바탕 지우개로 음식만 떼어 냄.
바탕 지우개는 pip install onnxruntime 한 번이면 모델을 저절로 받음. 없으면 예전 방법(--pale, 바둑판 벗기기)으로 오림.
칸 자리는 016/sketch/tray.json. on/ 그림은 칸 크기의 두 배라 앱에서는 칸 자리에 그대로 겹치면 됨(닿은 그늘까지 들어 있음).
2026-12-25부터 반찬·밥은 칸에 맞춰 늘이지 않고 tools/meal_part.py로 담음(index.json "dam": as 그대로 · pile 가운데 덩이만 · pick 조각 몇 개) — 선생님: 너무 꽉 차고 네모나고 가지런해서 이상함. "dam"이 없는 옛 그림만 아래 옛 방법.
떠 보이지 않게 하는 법(선생님 2026-12-22): 음식 모양을 칸에 맞춰 벽에 닿게 채우고, 비스듬한 그림자 없이 닿은 자리에만 그늘을 넣고,
가장자리의 흰 테는 안쪽 색으로 바꿈.
"""
import argparse, json, os, re, datetime
import numpy as np
from PIL import Image
from scipy import ndimage as N
from scipy.optimize import least_squares
from multiprocessing import Pool
G = N.gaussian_filter
import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import meal_part as MP
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); M = os.path.join(ROOT, 'media/meal'); S = 2
SLOT = {}
for k, x, y, w, h, r in json.load(open(os.path.join(ROOT, '016/sketch/tray.json')))['comps']: SLOT.setdefault(k, []).append((x, y, w, h, r))

def crop(c, al):
    y, x = np.nonzero(al > .02); b = slice(max(0, y.min() - 3), y.max() + 4), slice(max(0, x.min() - 3), x.max() + 4)
    return Image.fromarray(np.dstack([c, al * 255])[b].clip(0, 255).astype(np.uint8), 'RGBA')

def unlogo(c, A):
    """투명 바탕 그림의 로고(흰색을 .3쯤으로 덮음)를 거꾸로 셈해 지움. 자리: 오른쪽·아래에서 96, 크기 48"""
    g = np.asarray(Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gemini-logo-alpha48.png')).convert('L')).astype(np.float32) / 255; H, W = A.shape; b = slice(H - 144, H - 96), slice(W - 144, W - 96)
    p, a = c[b], A[b]
    if np.mean(a[g > .2] > .2) < .95: return c, A
    a0 = np.clip((a - g) / (1 - g), 0, 1); q = (p * a[..., None] - 255 * g[..., None]) / np.maximum(a0 * (1 - g), 1e-3)[..., None]; c, A = c.copy(), A.copy()
    c[b] = np.where((a0 > .05)[..., None], q.clip(0, 255), p); A[b] = np.where(a0 > .05, a0, 0); return c, A

LOGO = ((48, 880, .82), (68, 819, .9))   # 크기·자리·진하기: 제미나이 앱, Flow(2026-12-27 482번 — 더 크고 안쪽이라 음식에 자주 걸침)
def unlogo_flat(c):
    """바탕이 하얗게 온 1024 그림의 로고(2026-12-26, 꿀떡·햄구이 귀퉁이에 걸침): 로고가 있으면 거꾸로 셈해 지움"""
    if c.shape[:2] != (1024, 1024): return c
    im = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gemini-logo-alpha48.png')).convert('L')
    for s, o, k in LOGO:
        g = np.asarray(im if s == 48 else im.resize((s, s), Image.BICUBIC)).astype(np.float32)[..., None] / 255 * k; b = slice(o, o + s); p = c[b, b]; q = ((p - 255 * g) / (1 - g)).clip(0, 255)
        w = 255 - G((p + q) / 2, (2, 2, 0)); n = d = 0   # 로고 테두리에서 밝기가 로고만큼 뛰는지(1쯤이면 로고, 0.3 아래면 없음 — 받은 원본 132장으로 확인)
        for x in (0, 1): a = np.diff(g, axis=x); r = a * np.take(w, range(s - 1), axis=x); m = np.abs(a[..., 0]) > .03 * 48 / s; n += (np.diff(p, axis=x) * r)[m].sum(); d += (r * r)[m].sum()
        if d < 3000 or n / d < .5: continue
        print('반짝이 로고 지움', s); c = c.copy(); c[b, b] = q
    return c

def cut_alpha(s, al):
    """바탕이 투명하게 온 조각 → 투명도를 그대로 씀. 옅게 딸려 온 그림자·반짝이 로고는 뺌. 여러 개로 떨어진 것(귤 두 개)은 모두 남김"""
    m = N.binary_opening(al > .75, iterations=1); l, n = N.label(N.binary_dilation(m, iterations=3))
    if not n: raise SystemExit('조각을 못 찾음')
    z = N.sum(m, l, range(1, n + 1)); m &= np.isin(l, 1 + np.nonzero(z > z.max() * .06)[0]); return crop(s, al * N.binary_dilation(m, iterations=1))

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

def is_checker(im):
    """투명 대신 흰색·회색 바둑판이 그림으로 그려져 왔는지(빙에서 자주) — 둘레가 색기 없이 두 밝기로 나뉨"""
    e = np.concatenate([im[:24].reshape(-1, 3), im[-24:].reshape(-1, 3), im[:, :24].reshape(-1, 3), im[:, -24:].reshape(-1, 3)]); l = e.mean(1)
    return np.median(e.max(1) - e.min(1)) < 5 and np.mean(l > 249) > .2 and np.mean((l > 190) & (l < 243)) > .2

def cut_checker(s):
    """그려진 바둑판과 그 위 그림자(색기 없음)를 바깥에서부터 벗겨 냄. 색기 옅은 음식(숙주나물)은 조금만"""
    q = N.median_filter(s, size=(5, 5, 1)); ch = q.max(2) - q.min(2); lu = q.mean(2)
    def shape(t):
        l, n = N.label(np.pad(N.binary_opening((ch < t) & (lu > 95), iterations=1), 1, constant_values=True)); z = np.bincount(l.ravel()); bg = ((l == l[0, 0]) | ((l > 0) & (z[l] > 120) & (t > 14)))[1:-1, 1:-1]
        m = N.binary_opening(~bg, iterations=2); l, n = N.label(m)
        if not n: raise SystemExit('조각을 못 찾음')
        z = N.sum(m, l, range(1, n + 1)); return N.binary_erosion(np.isin(l, 1 + np.nonzero(z > z.max() * .02)[0]), iterations=2)
    m = shape(13); m = shape(21) if np.median(ch[m]) > 80 else m; al = np.clip((G(m.astype(np.float32), 1.) - .2) / .6, 0, 1)
    inn = N.binary_erosion(m, iterations=2); _, (iy, ix) = N.distance_transform_edt(~inn, return_indices=True); c = s.copy(); c[~inn] = (s[iy, ix] * .75 + s * .25)[~inn]; print('  색기', round(float(np.median(ch[m]))))
    return crop(c, al)

AI = os.path.expanduser('~/.cache/charum/birefnet-lite.onnx'), 'https://huggingface.co/onnx-community/BiRefNet_lite-ONNX/resolve/main/onnx/model.onnx', '5600024376f572a557870a5eb0afb1e5961636bef4e1e22132025467d0f03333'
def ai(ready=True):
    """사진 바탕 지우개(BiRefNet lite, MIT 허락, 224MB). onnxruntime이 없으면 None → 예전 방법. ready=False면 쓸 수 있는지만 봄"""
    global _S
    if '_S' in globals(): return _S
    try:
        import onnxruntime as ort
        if not ready: return True
    except ImportError: _S = None; print('※ 바탕 지우개가 없어 예전 방법으로 오림(흰 음식이 깎이고 그림자가 남을 수 있음) → pip install onnxruntime 하고 다시'); return _S
    import hashlib, urllib.request
    if not os.path.exists(AI[0]):
        print('바탕 지우개 내려받는 중(224MB, 한 번만)'); b = urllib.request.urlopen(AI[1], timeout=300).read(); os.makedirs(os.path.dirname(AI[0]), exist_ok=True)
        if hashlib.sha256(b).hexdigest() != AI[2]: raise SystemExit('바탕 지우개 파일이 온전하지 않음')
        open(AI[0], 'wb').write(b)
    o = ort.SessionOptions(); o.intra_op_num_threads = min(4, os.cpu_count() or 1); o.enable_cpu_mem_arena = False; _S = ort.InferenceSession(AI[0], o, providers=['CPUExecutionProvider']); return _S

def cut_ai(s, stick=False):
    """바둑판·접시·그림자에서 음식만 떼어 냄(한 조각 7초쯤, 한 번 셈한 것은 ~/.cache/charum에 두고 다시 씀). 흰 음식도 깎이지 않음"""
    import hashlib
    H, W = s.shape[:2]; q = max(H, W); y0, x0 = (q - H) // 2, (q - W) // 2; f = os.path.join(os.path.dirname(AI[0]), hashlib.sha1(s.astype(np.uint8).tobytes()).hexdigest() + '.png')
    if os.path.exists(f): m = np.asarray(Image.open(f)).astype(np.float32) / 255
    else:
        p = np.full((q, q, 3), 243, np.uint8); p[y0:y0 + H, x0:x0 + W] = s; a = (np.asarray(Image.fromarray(p).resize((1024, 1024), Image.LANCZOS)).astype(np.float32) / 255 - [.485, .456, .406]) / [.229, .224, .225]
        S_ = ai(); o = S_.run(None, {S_.get_inputs()[0].name: a.transpose(2, 0, 1)[None].astype(np.float32)})[-1].squeeze(); o = o if o.min() >= 0 and o.max() <= 1 else 1 / (1 + np.exp(-o))
        i = Image.fromarray((o * 255).astype(np.uint8)).resize((q, q), Image.LANCZOS).crop((x0, y0, x0 + W, y0 + H)); i.save(f); m = np.asarray(i).astype(np.float32) / 255
    k = m > .5
    if stick:                                                                  # 회오리감자 손잡이처럼 가늘고 길어 놓친 막대를 이어 붙임
        ch = N.median_filter(s.max(2) - s.min(2), 3); x = N.binary_propagation(k, mask=k | (ch > 62)) & ~k; l, n = N.label(x & ~N.binary_dilation(k, iterations=3))
        for i, b in enumerate(N.find_objects(l), 1):
            h, w = b[0].stop - b[0].start, b[1].stop - b[1].start
            if max(h, w) > 24 and min(h, w) < 20: k |= N.binary_dilation(l == i, iterations=5) & x
    l, n = N.label(k)
    if not n: raise SystemExit('조각을 못 찾음')
    z = N.sum(k, l, range(1, n + 1)); k = np.isin(l, 1 + np.nonzero(z > z.max() * .02)[0]); l, n = N.label(~k); z = np.bincount(l.ravel()); v = np.asarray(N.mean(s.max(2) - s.min(2), l, range(n + 1)))
    k |= (l > 0) & ((z[l] < max(60, k.sum() * .0016)) | ((v[l] > 40) & (z[l] < k.sum() * .02)))   # 햄버거 깨처럼 잘게 뚫린 것, 음식 빛깔인데 뚫린 곳(와플 칸)은 메움(도넛 구멍·사이로 보이는 바탕은 둠)
    al = np.clip((G(k.astype(np.float32), .9) - .22) / .6, 0, 1); inn = N.binary_erosion(k, iterations=2); _, (iy, ix) = N.distance_transform_edt(~inn, return_indices=True); c = s.copy(); c[~inn] = (s[iy, ix] * .75 + s * .25)[~inn]
    return crop(c, al)

def cut_soup(s):
    """동그란 국물 → 딱 동그랗게(둘레에 붙은 흰 그릇 테·그림자는 빼고). 곰탕처럼 흰 국물은 바탕과 다른 정도로 테두리를 찾음"""
    def ring(m):
        m = N.binary_fill_holes(N.binary_opening(m, iterations=3)); l, n = N.label(m)
        if not n: return None
        m = l == 1 + np.argmax(N.sum(m, l, range(1, n + 1))); y, x = np.nonzero(m & ~N.binary_erosion(m)); p = least_squares(lambda p: np.hypot(x - p[0], y - p[1]) - p[2], [x.mean(), y.mean(), (x.max() - x.min()) / 2], loss='soft_l1', f_scale=1).x
        return p, np.percentile(np.abs(np.hypot(x - p[0], y - p[1]) - p[2]), 90)
    a = ring(((s.max(2) - s.min(2)) > 30) | (s.mean(2) < 150)); b = ring(255 - s.min(2) > 14)
    def cut(p, k):
        R = p[2] * k; k = int(R) + 2; v, u = np.mgrid[-k:k + 1, -k:k + 1].astype(np.float32)
        c = np.dstack([N.map_coordinates(s[..., j], [v + p[1], u + p[0]], order=1, mode='nearest') for j in range(3)])
        i = Image.fromarray(np.dstack([c, np.clip(R - np.hypot(u, v) + .5, 0, 1) * 255]).clip(0, 255).astype(np.uint8), 'RGBA'); return i, broth(i)
    i, o = cut(a[0], .97) if a and a[1] < 4 and a[0][2] > b[0][2] * .93 else cut(b[0], .955)
    if o.size == i.size and a and a[1] < 9 and b[0][2] > a[0][2] * 1.2: i, o = cut(a[0], .955)   # 그릇 둘레에 그늘이 넓게 져 바탕까지 동그라미로 잡힌 것(김치수제비국, 2026-12-26) → 빛깔 있는 국물로 다시
    return o

def broth(im, seen=None):
    """하얀 그릇째 온 국(2026-12-25부터 '둥근 하얀 그릇에 담은 모양'으로 부탁함)은 그릇 안 국물만 다시 동그랗게 오림. 그릇이 안 보이면 그대로"""
    s = im.width; a = np.asarray(im.convert('RGBA')).astype(np.float32); w = G(a[..., :3].min(2), 1.5); w[a[..., 3] < 200] = 0; th = np.linspace(0, 2 * np.pi, 240, endpoint=False); C, S_ = np.cos(th), np.sin(th)
    at = lambda x, y, r: N.map_coordinates(w, [(y + r * S_) * s, (x + r * C) * s], order=1, mode='constant'); best = (-9., 0, 0, 0)
    for st, rg in ((.02, None), (.006, .02), (.002, .006)):
        A = [np.arange(.38, .62, st), np.arange(.36, .62, st), np.arange(.30, .47, st)] if rg is None else [np.arange(b - rg, b + rg + 1e-6, st) for b in best[1:]]
        for x in A[0]:
            for y in A[1]:
                for r in A[2]:
                    d = at(x, y, r + .012) - at(x, y, r - .012); q = np.percentile(d, 30) + .5 * d.clip(-20, 60).mean()
                    if q > best[0]: best = (q, x, y, r)
    q, x, y, r = best; o = at(x, y, r + .025) if r else np.zeros(1); o = o[o > 5] if (o > 5).mean() > .55 else np.zeros(1); wh = (o > 185).mean(); ok = q > 60 and wh > .45 and r > .33
    if not ok and q > 30 and r > .28:   # 하얀 국물(완탕·고기국수)이나 그릇 둘레 그늘까지 크게 잡힌 것(미역국, 2026-12-26): 국물 바깥이 빙 둘러 고르게 하얀 그릇이면 그릇이 있는 것
        g1, g2 = at(x, y, r + .045), at(x, y, r - .03); g1 = g1[g1 > 5]; ok = bool(len(g1) > .55 * len(g2) and np.percentile(g1, 10) > 100 and np.median(g1) - np.median(g2) > 30)
    if seen is not None: seen.append((round(float(q)), round(float(wh), 2), ok, round(float(r), 3)))
    if not ok: return im
    R = r * s * .985; k = int(R) + 2; v, u = np.mgrid[-k:k + 1, -k:k + 1].astype(np.float32); c = np.dstack([N.map_coordinates(a[..., j], [v + y * s, u + x * s], order=1, mode='nearest') for j in range(3)])
    return Image.fromarray(np.dstack([c, np.clip(R - np.hypot(u, v) + .5, 0, 1) * 255]).clip(0, 255).astype(np.uint8), 'RGBA')

def rrad(th,w,h,r):   # 둥근 네모의 각도별 반지름
    t=np.linspace(0,max(w,h),4000); out=[]
    for a in th:
        x,y=np.abs(np.cos(a))*t,np.abs(np.sin(a))*t; d=np.hypot(np.maximum(x-w/2+r,0),np.maximum(y-h/2+r,0))+np.minimum(np.maximum(x-w/2+r,y-h/2+r),0)-r; out.append(t[np.argmax(d>0)])
    return np.array(out)
def fit(im,w,h,r,inset,rough=.55,film=0.,wall=1.,touch=1.,trim=.965,hold=False,fill=12,give=1.12):
    """w,h,r = 칸 크기(1배). inset = 칸 테두리에서 음식이 닿는 선까지. 돌려줌: 칸 크기 그림(두 배, 닿은 그늘 포함). hold = 칸에 맞춰 늘이지 않고 모양 그대로. fill = 조각 사이 틈을 메우는 정도(고사리·감자튀김처럼 사이로 바닥이 보여야 하면 2)"""
    a=np.asarray(im.convert('RGBA')).astype(np.float32); al=a[...,3]/255; H0,W0=al.shape; cy,cx=(H0-1)/2,(W0-1)/2
    n=720; th=np.arange(n)*2*np.pi/n; R=np.arange(0,int(np.hypot(H0,W0)/2)+2,.5)
    ol=al if al[int(cy)-3:int(cy)+4,int(cx)-3:int(cx)+4].min()>.5 else np.maximum(al,N.binary_fill_holes(np.pad(N.binary_closing(np.pad(al>.5,40),N.generate_binary_structure(2,1),iterations=14),0))[40:-40,40:-40])   # 가운데가 빈 것(빵 네 조각·생선 두 마리)은 틈을 메운 바깥 모양으로 잼
    P=N.map_coordinates(ol,[cy+np.sin(th)[:,None]*R,cx+np.cos(th)[:,None]*R],order=1); rf=np.array([R[np.nonzero(p>.5)[0][-1]] for p in P])
    rf=N.gaussian_filter1d(rf,2,mode='wrap')*trim; base=N.gaussian_filter1d(rf,10,mode='wrap')
    tw,thh,tr=(w-2*inset)*S,(h-2*inset)*S,max(8,(r-inset*.55))*S; rt=rrad(th,tw,thh,tr)
    rn=rt*np.clip(1+rough*(rf/base-1),.90,1.035)                     # 큰 모양은 칸을 따르고, 들쭉날쭉한 결은 남김
    W,H=int(w*S),int(h*S); y,x=np.mgrid[0:H,0:W].astype(np.float32); X,Y=x-W/2+.5,y-H/2+.5; q=np.hypot(X,Y); t=np.mod(np.arctan2(Y,X),2*np.pi)*n/(2*np.pi)
    I=lambda v:N.map_coordinates(np.r_[v,v[:1]],[t],order=1)
    f,g=I(rf),I(rn); k=np.median(rf/rn); u=np.clip(q/g,0,1.2); sc=k*(1-u**2)+(f/g)*u**2; sc=np.where(u>1,f/g,sc)       # 가운데는 그대로, 가장자리로 갈수록 칸에 맞춰 늘임
    sx,sy=cx+X*sc,cy+Y*sc; ins=al>.9
    if hold: kx,ky=tw/W0,thh/H0; kx,ky=min(kx,ky*give),min(ky,kx*give); sx,sy=cx+X/kx,cy+Y/ky
    _,(iy,ix)=N.distance_transform_edt(~N.binary_erosion(ins,iterations=2),return_indices=True)
    solid=a[iy,ix,:3]; far=~N.binary_erosion(ins,iterations=2); solid[far]=G(solid,(2.5,2.5,0))[far]                 # 가장자리에 섞인 흰빛 대신 안쪽 색(깨진 점 없이 부드럽게)
    c=np.dstack([N.map_coordinates(solid[...,j],[sy,sx],order=1,mode='nearest') for j in range(3)])
    m=np.clip((g-q)/2.4+.5,0,1)*(N.map_coordinates(N.binary_closing(np.pad(ins,30),iterations=fill)[30:-30,30:-30].astype(np.float32),[sy,sx],order=1)>.0)
    if hold: m=N.map_coordinates(ins.astype(np.float32),[sy,sx],order=1)
    m=G(m.astype(np.float32),.8 if hold else 1.0); hard=m>.5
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

def join(bowl, soup, ratio=.89, shade=.35, sheen=.13):
    """국물을 그릇에 담음(2026-12-26 선생님: 국이 그릇 바닥에 붙인 그림처럼 깊어 보임 → 다시). 물낯이 그릇 언저리 가까이 올라와 벽은 좁게만 보이고, 그늘은 언저리가 드리운 위쪽에만 얇게.
    ratio 물낯 지름 ÷ 그릇 지름(.825면 깊어 보이고 .93이면 넘칠 듯함)"""
    b = np.asarray(bowl.convert('RGBA')).astype(np.float32); H, W = b.shape[:2]; u = W / 720; R = W * ratio / 2; D = int(round(2 * R)) + 2; p = (W - D) // 2
    s = np.asarray(soup.convert('RGBA').resize((D, D), Image.LANCZOS)).astype(np.float32); f = np.zeros_like(b); f[p:p + D, p:p + D] = s; c, o = f[..., :3].copy(), b[..., :3].copy()
    v, x = np.mgrid[0:H, 0:W].astype(np.float32); x -= W / 2 - .5; v -= H / 2 - .5; r = np.hypot(x, v); a = np.clip(R - r + .5, 0, 1) * f[..., 3] / 255; dn, up = np.maximum(R - r, 0), np.maximum(r - R, 0); mean = s[..., :3][s[..., 3] > 250].mean(0)
    nx, ny = x / np.maximum(r, 1), v / np.maximum(r, 1); lt, tl = nx * .5 + ny * .87, nx * .62 + ny * .78
    c *= (1 - shade * np.clip(-lt, 0, 1) * np.exp(-dn / (15 * u)) - .10 * np.exp(-dn / (9 * u)))[..., None]                       # 언저리가 물낯에 드리운 그늘
    q = G(np.exp(-((r - R * .80) / (R * .075)) ** 2) * np.clip((-tl - .62) / .38, 0, 1) ** .8, 5 * u) + .55 * G(np.exp(-((r - R * .86) / (R * .04)) ** 2) * np.clip((tl - .80) / .20, 0, 1), 4 * u); c += (255 - c) * (sheen * q)[..., None]   # 물낯에 비친 옅은 빛
    c += (255 - c) * (np.exp(-((dn - 2.6 * u) / (1.5 * u)) ** 2) * (r < R) * (.16 + .34 * np.clip(lt, 0, 1)))[..., None]             # 벽을 타고 오른 물낯의 가는 밝은 줄
    k = np.exp(-up / (9 * u)) * .42; o = (o * (1 - k[..., None]) + o / 215 * mean * k[..., None]) * (1 - .30 * np.exp(-up / (1.8 * u)))[..., None]   # 국 빛깔이 벽에 비침 · 닿은 줄
    b[..., :3] = c * a[..., None] + o * (1 - a[..., None]); return Image.fromarray(np.clip(b, 0, 255).astype(np.uint8), 'RGBA')

def rim(key, e, x, y, r):
    """국 그림에 남은 하얀 그릇 테를 빼고 국물만 다시 동그랗게 오림(가운데 x·y와 반지름 r은 그림 너비에 견준 값)"""
    f = os.path.join(M, e['file']); a = np.asarray(Image.open(f).convert('RGBA')).astype(np.float32); s = a.shape[1]; R = r * s; k = int(R) + 2; v, u = np.mgrid[-k:k + 1, -k:k + 1].astype(np.float32)
    c = np.dstack([N.map_coordinates(a[..., j], [v + y * s, u + x * s], order=1, mode='nearest') for j in range(3)]); o = Image.fromarray(np.dstack([c, np.clip(R - np.hypot(u, v) + .5, 0, 1) * 255]).clip(0, 255).astype(np.uint8), 'RGBA'); o.save(f, quality=92, method=6); e['size'] = list(o.size)

def in_bowl(soup):
    """국물을 국그릇에 담아 국 자리에 올림(닿은 그늘 포함)"""
    x, y, w, h, r = SLOT['soup'][0]; b = join(Image.open(os.path.join(M, 'tray/bowl.webp')), soup).resize((round(w * S * .955),) * 2, Image.LANCZOS)
    W = round(w * S); R = b.width / 2; v, u = np.mgrid[0:W, 0:W] - W / 2 + .5; d = (np.hypot(u, v) - R) / S; d2 = (np.hypot(u - 7, v - 10) - R) / S
    sh = (.50 * np.exp(-np.maximum(d, 0) / 3) + .42 * np.exp(-np.maximum(d2, 0) / 9)).clip(0, .8)
    o = Image.fromarray(np.dstack([np.full((W, W), 20), np.full((W, W), 25), np.full((W, W), 28), sh * np.clip(W / 2 - np.hypot(u, v), 0, 1) * 255]).astype(np.uint8), 'RGBA')
    o.alpha_composite(b, ((W - b.width) // 2,) * 2); return o

def place(im, size, box, base=None):
    """늘이지 않고 그대로 놓기(과일·빵·음료): 닿은 자리의 그늘만. size 전체 크기, box 음식이 들어갈 크기(1배)"""
    k = min(box[0] * S / im.width, box[1] * S / im.height); im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS); W, H = round(size[0] * S), round(size[1] * S)
    f = Image.new('RGBA', (W, H)); f.alpha_composite(im, ((W - im.width) // 2, (H - im.height) // 2)); hard = np.asarray(f)[..., 3] > 128
    d = N.distance_transform_edt(~hard) / S; d2 = N.distance_transform_edt(~np.roll(hard, (3 * S, 2 * S), (0, 1))) / S; sh = np.clip(.42 * np.exp(-d / 2) + .30 * np.exp(-d2 / 5) + (.10 * np.exp(-d2 / 14) if base else 0), 0, .75)
    e = np.minimum.reduce([*np.mgrid[0:H, 0:W], H - 1 - np.mgrid[0:H, 0:W][0], W - 1 - np.mgrid[0:H, 0:W][1]]); sh = sh * np.clip(e / (6 * S), 0, 1)
    o = base.copy() if base else Image.new('RGBA', (W, H)); q = Image.fromarray(np.dstack([np.full((H, W), 24), np.full((H, W), 27), np.full((H, W), 30), sh * 255]).astype(np.uint8), 'RGBA')
    if base: q.putalpha(Image.fromarray(np.minimum(np.asarray(q)[..., 3], np.asarray(base)[..., 3])))
    o.alpha_composite(q); o.alpha_composite(f); return o

def on_tray(key, e):
    im = Image.open(os.path.join(M, e['file'])).convert('RGBA'); k = e['slot']; kp = e.get('keep', 0); fg = e.get('fill', 12); T = lambda n: Image.open(os.path.join(M, 'tray', n + '.webp')).convert('RGBA'); film = e.get('film', 0); gv = 1. if kp == 3 else 1.12
    def save(d, o): os.makedirs(os.path.join(M, d), exist_ok=True); o.save(os.path.join(M, d, key + '.webp'), quality=90, method=4); e[d] = f'{d}/{key}.webp'
    if e.get('dam') and k in ('side', 'rice'):   # 덜어 담기(2026-12-25, tools/meal_part.py)
        x, y, w, h, r = SLOT[k][0]; p, o = MP.on_slot(key, e, w, h); save('on', o)
        if k == 'side': b = T('plate' if kp or e['dam'].startswith(('pick', 'one', 'img:1')) else 'dish'); f = MP.put(p, *((198, 170) if kp or e['dam'].startswith('pick') else (172, 164)), .84 * e.get('z', 1), film=0 if e['dam'].startswith('pick') else film, most=1.5 * w * S * .9 / e['size'][0]); b.alpha_composite(f, ((b.width - f.width) // 2, (b.height - f.height) // 2)); save('dish', b)
    elif k == 'soup': save('on', in_bowl(im))
    elif k == 'snack':   # 간식은 대부분 한 개(dam one:번호). z = 접시에서 차지하는 크기(딸기 .4 · 귤 .6 …, 없으면 1)
        p = MP.part(key, e); z = e.get('z', 1)
        if p: os.makedirs(os.path.join(M, 'part'), exist_ok=True); p.save(os.path.join(M, 'part', key + '.webp'), quality=90, method=6); e['part'] = f'part/{key}.webp'; im = p
        else: e.pop('part', None)
        b = T('plate'); save('on', place(im, (b.width / S, b.height / S), (166 * z, 138 * z), b))
    elif k == 'drink':
        p = MP.part(key, e); z = e.get('small', 1)
        if p: p.save(os.path.join(M, 'part', key + '.webp'), quality=90, method=6); e['part'] = f'part/{key}.webp'; im = p
        save('on', place(im, (172, 236), (128 * z, 192 * z)))
    elif k == 'rice': x, y, w, h, r = SLOT[k][0]; save('on', fit(im, w, h, r, 15, rough=.32, touch=.72, film=film, hold=kp > 1, fill=fg, give=gv))
    else:
        x, y, w, h, r = SLOT[k][0]; save('on', fit(im, w, h, r, 14, film=film, hold=kp > 1, fill=fg, give=gv)); b = T('plate' if kp else 'dish'); f = fit(im, 198, 170, 40, 15, wall=.5, hold=True, give=gv) if kp else fit(im, 196, 196, 98, 17, film=film, fill=fg); b.alpha_composite(f, ((b.width - f.width) // 2, (b.height - f.height) // 2)); save('dish', b)
    return key, e

def tray1(a): return on_tray(*a)
def all_on(keys, idx):
    with Pool(min(4, os.cpu_count() or 1)) as p:
        for k, e in p.starmap(on_tray, [(k, idx[k]) for k in keys]): idx[k] = e

def look(keys, idx, out='/tmp/charum-meal.jpg'):
    t = Image.open(os.path.join(M, 'tray/tray.webp')).convert('RGBA'); n = {}
    for k in keys:
        e = idx[k]; s = e['slot']; x, y, *_ = SLOT[s][min(n.get(s, 0), len(SLOT[s]) - 1)]; n[s] = n.get(s, 0) + 1
        i = Image.open(os.path.join(M, e['on'])).convert('RGBA'); t.alpha_composite(i, (round(x * S - i.width / 2), round(y * S - i.height / 2)))
    b = Image.new('RGBA', t.size, (207, 218, 211, 255)); b.alpha_composite(t); b.convert('RGB').save(out, quality=92); print(out)

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); a = ap.add_argument
    a('src', nargs='?'); a('--cells', default='2x2'); a('--kind', default='side', choices=['side', 'rice', 'soup', 'snack', 'drink']); a('--names', default=''); a('--pale', type=float, default=44); a('--film', type=float, default=0); a('--box', default='')
    a('--refit', nargs='?', const='all', default=''); a('--later', action='store_true'); a('--rim', default=''); a('--look', default=''); q = ap.parse_args(); ip = os.path.join(M, 'index.json'); idx = json.load(open(ip, encoding='utf-8'))
    if q.src:
        im = np.asarray(Image.open(q.src).convert('RGBA')).astype(np.float32); A = im[..., 3] / 255; im = im[..., :3]; clear = A.min() < .1; im, A = unlogo(im, A) if clear else (unlogo_flat(im), A); chk = not clear and is_checker(im); print('투명 바탕' if clear else '바탕 지우개로 오림' if q.kind != 'soup' and ai(False) else '그려진 바둑판 → 벗겨 냄' if chk else '흰 바탕')
        if clear and q.kind == 'soup': im = im * A[..., None] + 255 * (1 - A[..., None])
        if q.box: x0, y0, x1, y1 = map(int, q.box.split(',')); im, A = im[y0:y1, x0:x1], A[y0:y1, x0:x1]; q.cells = '1x1'
        cols, rows = map(int, q.cells.split('x')); H, W = im.shape[:2]; names = q.names.split(','); used = []; new = []
        for n, nm in enumerate(names):
            if nm in ('', '-'): continue
            key, ko = nm.split('='); ko, fl, kd, kp, sk = (ko.split(':') + [''] * 4)[:5]; fl = float(fl) if fl else q.film; kd = kd or q.kind; c, r = n % cols, n // cols; b = slice(r * H // rows, (r + 1) * H // rows), slice(c * W // cols, (c + 1) * W // cols); s = im[b]
            o = cut_soup(s) if kd == 'soup' else cut_alpha(s, A[b]) if clear else cut_ai(s, sk == '1') if ai(False) else cut_checker(s) if chk else cut_food(s, kd, q.pale); o.save(os.path.join(M, 'food', key + '.webp'), quality=92, method=6)
            e = idx.get(key, {}); e.update(file=f'food/{key}.webp', name=ko, slot=kd, size=list(o.size)); e.setdefault('names', [])
            if fl: e['film'] = fl
            else: e.pop('film', None)
            e.pop('part', None); e.pop('dam', None); e.pop('stiff', None)   # stiff = 너무 규칙적이라 바꿀 그림(meal-missing.js --old)
            for x in ('on', 'dish') * q.later: e.pop(x, None)   # 있던 그림을 바꿀 때도 --refit new가 다시 담게
            if kd in ('side', 'rice'): e['dam'], e['nat'] = 'as', 1   # nat = 새 말(한 사람 몫, 제각각)로 받은 그림. 새 그림은 이미 한 사람 몫이라 늘이지 않고 그대로(너무 꽉 차 있으면 tools/meal_part.py --set 이름=pile 또는 pick:4)
            if kp: e['keep'] = int(kp)
            idx[key] = e; used.append(ko); new.append(key); print(key, ko, o.size)
        if not q.later: all_on(new, idx)
        if not q.box:
            d = datetime.date.today(); f = f"{next(x for x in names if '=' in x).split('=')[0]}-{d:%Y%m%d}.webp"; lp = os.path.join(M, 'sheets/list.json'); L = json.load(open(lp, encoding='utf-8')); i = 1; why = '받은 원본: ' + ' · '.join(used)
            while next((x for x in L if x['file'] == f and x['why'] != why), None): i += 1; f = re.sub(r'(-\d{8})(-\d+)?\.webp$', rf'\1-{i}.webp', f)   # 같은 날 같은 이름의 다른 원본을 덮어쓰지 않음(2026-12-26)
            
            Image.open(q.src).convert('RGBA' if clear else 'RGB').save(os.path.join(M, 'sheets', f), quality=96, method=3); L = [x for x in L if x['file'] != f] + [{'file': f, 'why': '받은 원본: ' + ' · '.join(used), 'date': str(d), 'until': str(d + datetime.timedelta(days=183)), 'size': [W, H]}]
            json.dump(L, open(lp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for z in filter(None, q.rim.split(',')):   # --rim muguk=.5:.54:.45 — 국 둘레에 하얀 그릇 테가 남은 것
        k, v = z.split('='); rim(k, idx[k], *map(float, v.split(':'))); all_on([k], idx); print('테 뺌', k, idx[k]['size'])
    if q.refit:
        k = [k for k, e in idx.items() if e.get('slot') and (q.refit == 'all' or not e.get('on') or not os.path.exists(os.path.join(M, 'on', k + '.webp')) or k in q.refit.split(','))]; all_on(k, idx); print('다시 담음', len(k))
    json.dump(idx, open(ip, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    if q.look: look(q.look.split(','), idx)
