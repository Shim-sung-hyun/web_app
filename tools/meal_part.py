#!/usr/bin/env python3
"""꽉 차고 가지런한 급식 그림을 한 사람 몫만 자연스럽게 덜어 담기 (016, 2026-12-25 선생님: 너무 꽉 차고 너무 가지런함) — tools/meal-food.py가 불러 씀
  python3 tools/meal_part.py --seg a 'b@0,0,.3,1;.3,0,.6,1'   조각 알아보기(SAM 2.1 hiera small ONNX, Apache-2.0, ~/.cache/charum/sam) → ~/.cache/charum/part/이름.png
  python3 tools/meal_part.py --set a=pile b=pick:4   덜어 담는 법을 index.json "dam"에 적고 part/·on/·dish/를 다시 만듦
  python3 tools/meal_part.py --look a b c              오린 그림을 파란 바탕에 크게(점 자리 눈금) → /tmp/charum-cut.jpg. 새로 오린 것은 모두 이렇게 보고 흰 자국을 찾음
  python3 tools/meal_part.py --trace 귤-1='x,y x,y …'   한 조각의 테두리를 손으로 짚어 떼기 → count/이름-1.webp → --set 이름=img:1. 뒤에 깔려 가려진 조각이 아니라 앞에 놓인 온전한 조각을 고름
  python3 tools/meal_part.py --wipe 'a=250,10,290,56;18,222,40,230,30,280'   그 자리(네모 또는 여러 모서리)의 흰 자국만 지움 → 뒤에 tools/meal-food.py --refit a
담는 법(dam): as 덜지 않고 그대로(칸 벽에 닿지 않게만) · bap[:덮는 것 너비:비율] 흰밥 한 주걱 위에 덮는 것을 얹음(덮밥·비빔밥) · pile[:남길 너비:씨앗] 가운데 덩이만 남김(조각째 남기거나 빼고, 나머지는 조각 사이 틈을 따라 자름) · heap:몇 조각[:씨앗[:돌리는 폭[:번호+번호]]] pick처럼 떼어 두세 겹으로 포개 도톰한 한 무더기로(2026-12-26 선생님: 가지런하지 않되 빈약해 보이면 안 됨 — 여러 조각 반찬은 이것을 먼저 씀) · pick:몇 조각[:씨앗[:돌리는 폭]] 온전한 조각만 골라 겹쳐 흩어 놓음(달걀말이·두부조림처럼 줄 맞춰 놓인 것)
     pile:.72::x = 조각 번호를 안 쓰고 자름(밥은 늘 이렇게)
     one:번호 그 조각 하나만 남김(간식은 대부분 한 개, 2026-12-26 선생님) · less:번호+번호 그 조각만 뺌(X자·꽃잎처럼 놓인 것을 새로 받을 때까지 흐트러뜨림). 번호는 --seg 다음 --nums 이름… 으로 봄(/tmp/charum-nums.jpg) · img:1 / img:3 만들어 둔 하나·서넛 그림 count/이름-1.webp·-3.webp를 그대로(tools/meal-count.html에서 고르신 것)
     뒤에 '/.8' 을 붙이면 칸을 채우는 정도(기본 .86, 새 말로 받은 그림은 .82, 밥 .80). food/의 원래 그림은 그대로 두므로 언제든 되돌릴 수 있음(dam을 as로)."""
import json, os, sys
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as N
G = N.gaussian_filter; S = 2; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); M = os.path.join(ROOT, 'media/meal'); CA = os.path.expanduser('~/.cache/charum/part')
ball = lambda r: np.hypot(*np.mgrid[-r:r + 1, -r:r + 1]) <= r + .3

def blob(H, W, cx, cy, a, b, seed, amp=.09, n=2.35):   # 들쭉날쭉한 덩이까지의 거리(안쪽 음수)
    r = np.random.default_rng(seed); y, x = np.mgrid[0:H, 0:W].astype(np.float32); t = np.arctan2((y - cy) / b, (x - cx) / a)
    k = 1 + sum(amp / (j ** .7) * r.uniform(-1, 1) * np.cos(j * t + r.uniform(0, 6.28)) for j in (2, 3, 4, 5, 7)); return (np.abs((x - cx) / a) ** n + np.abs((y - cy) / b) ** n) ** (1 / n) / k - 1

def labels(key):
    f = os.path.join(CA, key + '.png'); return np.asarray(Image.open(f)) if os.path.exists(f) else None

def pile(im, lab=None, frac=.70, seed=1, band=(.16, .2), lam=60, work=420, need=.55, wide=1.12):
    import maxflow
    k = min(1, work / max(im.size)); sz = (round(im.width * k), round(im.height * k)); hi = im; im = im.resize(sz, Image.LANCZOS); a = np.asarray(im).astype(np.float32); al = a[..., 3] / 255; H, W = al.shape
    L0 = np.asarray(Image.fromarray(lab).resize(sz, Image.NEAREST)) if lab is not None else np.zeros((H, W), np.uint8); s = G(np.dstack([a[..., :3].mean(2), (a[..., 0] - a[..., 1]) * .8, (a[..., 1] - a[..., 2]) * .5]), (.8, .8, 0)); L = s[..., 0]; val = np.clip((N.grey_closing(L, 9) - L) / 28, 0, 1)
    d = blob(H, W, W / 2, H / 2, W * min(frac * wide, .97) / 2, H * frac / 2, seed); INF = 1e6; keep = np.where(d < -band[0], INF, np.clip(-d / band[0], 0, 1) * 3.); drop = np.where((d > band[1]) | (al < .5), INF, np.clip(d / band[1], 0, 1) * 3.); own = np.zeros((H, W), bool)
    for n in np.unique(L0)[1:]:
        m = L0 == n
        if m.sum() < 12: continue
        f, e = (d[m] < 0).mean(), (d[m] < .5).mean()
        if f > need and e > .97: keep[m] = INF; drop[m] = 0; own |= m
        else: keep[m] = 0; drop[m] = INF if f < need else drop[m]
    keep = np.where(al < .5, 0, keep); drop = np.where(al < .5, INF, drop); g = maxflow.Graph[float](); ids = g.add_grid_nodes((H, W))
    def w(ax):
        f = (lambda z: (z[1:], z[:-1])) if ax == 0 else (lambda z: (z[:, 1:], z[:, :-1])); z = np.sqrt((np.diff(s, axis=ax) ** 2).sum(2)); u, v = f(L0); return lam * np.where(u != v, .25, np.where(u > 0, 3., 1.)) * (.03 + np.exp(-z / 6) * np.exp(-np.maximum(*f(val)) * 3.2))
    wy = np.zeros((H, W)); wy[:-1] = w(0); wx = np.zeros((H, W)); wx[:, :-1] = w(1); st = np.zeros((3, 3)); st[2, 1] = 1; g.add_grid_edges(ids, wy, structure=st, symmetric=True); g.add_grid_edges(ids, wx, structure=st.T, symmetric=True); g.add_grid_tedges(ids, keep, drop); g.maxflow(); m = ~g.get_grid_segments(ids)
    m = N.binary_opening(m); e = m & ~N.binary_opening(m, ball(5)) & ~own; ref = np.median(L[m]); m &= ~(e & (L < ref * .82)); m = N.binary_opening(m) | (own & m)   # 조각 사이에 고여 있던 어두운 틈이 뾰족하게 남은 것은 뺌
    l, n = N.label(m); z = N.sum(m, l, range(1, n + 1)); m = np.isin(l, 1 + np.nonzero(z > z.max() * .03)[0]); h = N.binary_fill_holes(m) & ~m; l, n = N.label(h)
    if n: z = np.array(N.sum(h, l, range(1, n + 1))); m |= np.isin(l, 1 + np.nonzero(z < .012 * m.sum())[0])
    A = np.clip((np.asarray(Image.fromarray((G(m.astype(np.float32), .7) * 255).astype(np.uint8)).resize(hi.size, Image.BICUBIC)) / 255 - .3) / .4, 0, 1); o = np.asarray(hi).copy(); o[..., 3] = (o[..., 3] * A).astype(np.uint8); return trim(Image.fromarray(o, 'RGBA'))

def trim(im):
    y, x = np.nonzero(np.asarray(im)[..., 3] > 40); return im.crop((max(0, x.min() - 2), max(0, y.min() - 2), x.max() + 3, y.max() + 3))

def solid(m):   # 볼록한 정도(다른 조각에 가려 파인 것은 낮음)
    import cv2
    c = max(cv2.findContours(m.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea); return cv2.contourArea(c) / max(1, cv2.contourArea(cv2.convexHull(c)))

def pick(im, lab, n=4, seed=1, turn=40, only=None, deep=False):
    """온전한 조각 n개를 골라 겹쳐 흩어 놓음(deep: 두세 겹으로 포갬)"""
    a = np.asarray(im); H, W = lab.shape; P = []; n = int(n)
    for k in np.unique(lab)[1:]:
        m = lab == k; l, c = N.label(m); z = N.sum(m, l, range(1, c + 1)); m = N.binary_fill_holes(l == 1 + int(np.argmax(z)))
        if m.sum() > .012 * H * W: P.append((int(k), int(m.sum()), solid(m), m))
    if only: P = [p for p in P if p[0] in only]
    big = np.percentile([p[1] for p in P], 75); Q = sorted([p for p in P if only or .5 * big < p[1] < 2.2 * big] or P, key=lambda p: -(p[2] * 2 + min(p[1] / big, 1.1))); Q = [p for p in Q if p[2] > Q[0][2] - .06][:round(n * 1.6)] if not only else Q
    r = np.random.default_rng(seed); Q = [Q[i] for i in r.permutation(len(Q))]; C = []
    while len(C) < n: C += Q[:n - len(C)]   # 온전한 조각이 모자라면 한 번 더 쓰되 뒤집음
    C = [(*p, i >= len(Q)) for i, p in enumerate(C)]; C.sort(key=lambda p: 2 * (deep and p[1] < .35 * big) + (p[2] > .93))   # 가려져 파인 조각은 아래에, 작은 조각(당근·고추)은 위에
    T = []
    for i, (_, A, _, m, flip) in enumerate(C):
        m = N.binary_erosion(N.binary_opening(m, ball(3)), iterations=1); al = np.clip((G(m.astype(np.float32), 1.2) - .35) / .3, 0, 1) * (a[..., 3] / 255); t = trim(Image.fromarray(np.dstack([a[..., :3], (al * 255).astype(np.uint8)]), 'RGBA')); t = t.transpose(Image.FLIP_LEFT_RIGHT) if flip else t; T.append(trim(t.rotate(float(r.uniform(-turn, turn)) + (180 if r.random() < .3 and turn > 20 else 0), Image.BICUBIC, expand=True)))
    s = np.sqrt(np.mean([p[1] for p in C])); best = None; q = 6
    small = [np.asarray(t.resize((max(1, t.width // q), max(1, t.height // q))))[..., 3] > 128 for t in T]
    for _ in range(500):   # 여러 자리 가운데 조금씩 겹치면서 흩어진 것을 고름
        z = .82 if deep else 1; rx, ry = s * z * (.42 + .27 * n ** .62) * r.uniform(.8, 1.15), s * z * (.25 + .17 * n ** .62) * r.uniform(.8, 1.15); th = r.uniform(0, 6.28) + np.arange(n) * 6.283 / n + r.uniform(-.5, .5, n); rad = np.sqrt(r.uniform(.25, 1., n)) if n > 2 else np.full(n, .6)
        if n > 4: rad[0] = .1
        if deep and only: th = r.permutation(th)   # 여러 재료가 섞인 것은 같은 것끼리 몰리지 않게
        if deep: rad[-(n // 3 + 1):] *= r.uniform(.3, .7)   # 위에 얹는 것은 안쪽에
        xy = np.c_[np.cos(th) * rad * rx, np.sin(th) * rad * ry]; Z = int(s * 8 // q); cnt = np.zeros((Z, Z), np.int8); see = []
        for (x, y), m in zip(xy, small):
            x0, y0 = int(Z / 2 + x / q - m.shape[1] / 2), int(Z / 2 + y / q - m.shape[0] / 2)
            if x0 < 0 or y0 < 0 or x0 + m.shape[1] > Z or y0 + m.shape[0] > Z: break
            cnt[y0:y0 + m.shape[0], x0:x0 + m.shape[1]] += m; see.append((y0, x0))
        if len(see) < n: continue
        top = np.zeros((Z, Z), np.int8)
        for i, ((y0, x0), m) in enumerate(zip(see, small)): v = top[y0:y0 + m.shape[0], x0:x0 + m.shape[1]]; v[m] = i + 1
        vis = [(top == i + 1).sum() / max(1, m.sum()) for i, m in enumerate(small)]; cov = cnt > 0; l, c = N.label(cov); yy, xx = np.nonzero(cov); asp = (np.ptp(xx) + 1) / (np.ptp(yy) + 1); over = 1 - np.mean(vis)
        sc = abs(over - (.3 if deep else .13)) * 5 + max(0, (.22 if deep else .62) - min(vis)) * 6 + (c - 1) * .5 + abs(asp - 1.3) * .9
        if best is None or sc < best[0]: best = (sc, xy)
    Z = int(s * 8); O = Image.new('RGBA', (Z, Z)); sh = max(2, s / 28)
    for (x, y), t in zip(best[1], T):
        p = (round(Z / 2 + x - t.width / 2), round(Z / 2 + y - t.height / 2)); al = t.getchannel('A'); base = O.getchannel('A')
        for off, bl, v in ((.4, .5, .55), (1.2, 1.8, .40)):   # 아래 조각에 지는 그늘
            g = Image.new('L', (Z, Z)); g.paste(al, (round(p[0] + sh * off * .7), round(p[1] + sh * off))); g = np.asarray(g.filter(ImageFilter.GaussianBlur(float(sh * bl)))) / 255 * v; o = np.asarray(O).astype(np.float32); o[..., :3] *= (1 - g * (np.asarray(base) > 0))[..., None]; O = Image.fromarray(o.clip(0, 255).astype(np.uint8), 'RGBA')
        O.alpha_composite(t, p)
    return trim(O)

def keep_labels(im, lab, on, off=False):
    """고른 조각(on)만 남기거나(off=False) 뺀(off=True) 그림. 번호 없는 자리는 가장 가까운 조각에 붙이고, 조각끼리 맞닿은 데만 새로 자름"""
    a = np.asarray(im); al = a[..., 3] > 60; on = list(on)
    if lab.max() == 1 and not off: lab = (N.binary_fill_holes(N.binary_closing(np.pad(lab == 1, 12), ball(9)))[12:-12, 12:-12] & al).astype(np.uint8); m = lab == 1; m = al & (m | (N.binary_dilation(m, ball(5)) & (N.distance_transform_edt(al) < 7))); m &= (lab == 1) | N.binary_opening(m, ball(5))   # 네모로 하나만 찾은 것(--seg 이름@…): 바깥 테두리까지만 넓힘
    else: _, (iy, ix) = N.distance_transform_edt(lab == 0, return_indices=True); m = np.isin(np.where(al, lab[iy, ix], 0), on); m = al & ~m if off else m
    m = N.binary_opening(m, ball(2)); l, n = N.label(m); z = N.sum(m, l, range(1, n + 1))
    m = np.isin(l, 1 + np.nonzero(z > z.max() * (.004 if off else .5))[0]); m = m if off else N.binary_fill_holes(m) & al; oth = N.binary_dilation(N.binary_opening(al & ~m, ball(4)), ball(4)) & al & ~m; m |= al & ~N.binary_dilation(oth, ball(7)) & N.binary_dilation(m, ball(6)); o = a.copy()
    far = N.distance_transform_edt(~oth) < 4 if oth.any() else np.zeros_like(m)   # 다른 조각과 맞닿은 둘레만 부드럽게, 나머지는 원래 테두리 그대로
    e = np.clip((G(N.binary_erosion(m, iterations=1).astype(np.float32), 1.1) - .3) / .4, 0, 1); k = np.where(far, e, m | (N.binary_dilation(m, iterations=2) & ~al)); o[..., 3] = (a[..., 3] * k).astype(np.uint8); return trim(Image.fromarray(o, 'RGBA'))

def dam_of(e): return e.get('dam', '')
def fill_of(e, d=.86): m = dam_of(e).split('/'); return float(m[1]) if len(m) > 1 else d

def part(key, e):
    """담는 법대로 덜어 낸 그림(없으면 None → food/를 그대로)"""
    m = dam_of(e).split('/')[0].split(':'); im = Image.open(os.path.join(M, e['file'])).convert('RGBA'); sd = sum(map(ord, key)); f = lambda i, d: type(d)(m[i]) if len(m) > i and m[i] else d; rc = e.get('slot') == 'rice'
    if m[0] == 'pile': o = pile(im, None if rc or 'x' in m else labels(key), f(1, .92 if rc else .72), f(2, sd), **(dict(band=(.12, .16), lam=40, work=700, need=.75, wide=1.) if rc else {})); return o if rc else trim(o.rotate(sd * 37 % 13 - 6, Image.BICUBIC, expand=True))
    if m[0] == 'bap':   # 흰밥 한 주걱 위에 얹음: 덮는 것만 덜어 내어 밥보다 조금 작게, 한쪽으로 치우치게
        b = pile(Image.open(os.path.join(M, 'food/rice-white.webp')).convert('RGBA'), None, .92, sd, band=(.12, .16), lam=40, work=700, need=.75, wide=1.); o = pile(im, None, f(1, .8), sd, band=(.12, .16), lam=40, work=700, need=.75, wide=1.)
        z = f(2, .84); k = min(b.width * z / o.width, b.height * z / o.height); o = o.resize((round(o.width * k), round(o.height * k)), Image.LANCZOS); x, y = round((b.width - o.width) * .78), round((b.height - o.height) * .3)
        g = Image.new('L', b.size); g.paste(o.getchannel('A'), (x + 3, y + 5)); g = np.asarray(g.filter(ImageFilter.GaussianBlur(6))).astype(float) / 255; c = np.asarray(b).astype(float); c[..., :3] *= (1 - .38 * g)[..., None]; b = Image.fromarray(c.clip(0, 255).astype(np.uint8), 'RGBA'); b.alpha_composite(o, (x, y)); return b
    if m[0] in ('one', 'less'):
        lab = labels(key); f = os.path.join(M, e.get('part') or f'part/{key}.webp')
        return keep_labels(im, lab, map(int, m[1].split('+')), m[0] == 'less') if lab is not None else Image.open(f).convert('RGBA')   # 조각 번호가 없는 새 컴퓨터에서는 만들어 둔 것을 그대로
    if m[0] == 'img': return Image.open(os.path.join(M, f'count/{key}-{m[1]}.webp')).convert('RGBA')   # 선생님이 고르신 하나(1)·서넛(3)
    if m[0] in ('pick', 'heap'): return pick(im, labels(key), f(1, 4), f(2, sd), f(3, 40.), set(map(int, m[4].split('+'))) if len(m) > 4 else None, m[0] == 'heap')

def wipe(im, P, lo=150):
    """오릴 때 조각 사이에 남은 흰 바탕을 지움. P = 모서리 점 목록들(그림 점 자리). 그 안의 희끄무레한 곳(가장 어두운 색이 lo 위, 색기 60 아래)만 지우고, 떨어져 남은 부스러기도 뺌"""
    from PIL import ImageDraw
    a = np.asarray(im).astype(np.float32); m = Image.new('L', (im.width * 4, im.height * 4)); d = ImageDraw.Draw(m); [d.polygon([(x * 4, y * 4) for x, y in p], fill=255) for p in P]; c = a[..., :3]
    w = (np.asarray(m.resize(im.size, Image.LANCZOS)) > 127) & (c.min(2) > lo) & (c.max(2) - c.min(2) < 60); w = N.binary_opening(w); s = np.clip(G(N.binary_dilation(w, iterations=2).astype(np.float32), .7) * 1.15, 0, 1) * (w | (N.binary_dilation(w, iterations=2) & (c.min(2) > 105)) | (a[..., 3] < 250)); a[..., 3] *= 1 - s
    A = a[..., 3] > 70; l, n = N.label(A); z = N.sum(A, l, range(1, n + 1)); k = np.isin(l, 1 + np.nonzero(z > 110)[0]); a[..., 3] *= N.binary_dilation(k, iterations=2); return Image.fromarray(a.clip(0, 255).astype(np.uint8), 'RGBA')

def on_slot(key, e, w, h, base=None):
    """담는 법대로 칸(w,h)에 담은 그림. part/에 덜어 낸 그림을 남겨 앱의 카드에도 씀"""
    p = part(key, e); f = e.get('part', f'part/{key}.webp'); rc = e.get('slot') == 'rice'; pk = dam_of(e).startswith(('pick', 'heap'))
    if p: os.makedirs(os.path.join(M, 'part'), exist_ok=True); p.save(os.path.join(M, f), quality=90, method=6); e['part'] = f
    else: e.pop('part', None); p = Image.open(os.path.join(M, e['file'])).convert('RGBA')
    return p, put(p, w, h, fill_of(e, .80 if rc else .82 if e.get('nat') else .86) * e.get('z', 1), film=0 if pk else e.get('film', 0), seed=sum(map(ord, key)), most=1.5 * w * S * .92 / e['size'][0] if pk else 0)

def put(im, w, h, fill=.86, rot=0, film=0, seed=1, base=None, most=0):
    """칸(w,h)에 벽에 닿지 않게 놓음: 소복한 그늘과 닿은 그늘, 국물(film). most = 이보다 크게 늘이지 않음. 돌려줌: 칸 크기 두 배 그림"""
    if rot: im = trim(im.rotate(rot, Image.BICUBIC, expand=True))
    k = min(w * S * fill / im.width, h * S * min(.92, fill + .03) / im.height, most or 9); im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS); W, H = int(w * S), int(h * S); r = np.random.default_rng(seed); q = lambda v: v * r.uniform(-.3, .3)
    f = Image.new('RGBA', (W, H)); f.alpha_composite(im, (round((W - im.width) / 2 + q((W - im.width) / 2)), round((H - im.height) / 2 + q((H - im.height) / 2)))); a = np.asarray(f).astype(np.float32); m = a[..., 3] / 255; hard = m > .5
    _, (iy, ix) = N.distance_transform_edt(~N.binary_erosion(hard, iterations=1), return_indices=True); c = a[iy, ix, :3]; di, do = N.distance_transform_edt(hard) / S, N.distance_transform_edt(~hard) / S
    ny, nx = np.gradient(G(m, 9 * S)); nn = np.hypot(nx, ny) + 1e-6; v = (nx * .55 + ny * .83) / nn; lr, ul = np.clip(-v, 0, 1) * np.exp(-di / 16), np.clip(v, 0, 1) * np.exp(-di / 14)
    c = c * (1 - .17 * np.exp(-di / 2.2) - .10 * np.exp(-di / 8))[..., None] * (1 - .16 * lr)[..., None]; c = c + (255 - c) * (.05 * ul)[..., None]; d2 = N.distance_transform_edt(~np.roll(hard, (4 * S, 3 * S), (0, 1))) / S
    sh = np.clip(.42 * np.exp(-do / 2) + .26 * np.exp(-d2 / 5) + .10 * np.exp(-d2 / 14), 0, .8); tint = np.array([N.mean(c[..., j], hard) for j in range(3)]); col = tint * .22 + np.array([18, 21, 23]) * .7; A, cr = sh, np.broadcast_to(col, c.shape)
    if film:
        film *= .55; nz = G(r.normal(size=(H, W)), 7 * S); nz /= nz.std(); fa = .62 * np.clip((film * (1 + .7 * nz) - do) / .7 + .5, 0, 1) * np.clip(1.15 - do / (film * 2.2), 0, 1); fc = np.percentile(c[hard & (di < 12)], 62, axis=0) * .88; A = fa + sh * (1 - fa); cr = (fc * fa[..., None] + col * (sh * (1 - fa))[..., None]) / np.maximum(A, 1e-4)[..., None]
    if base is None: e = np.minimum.reduce([*np.mgrid[0:H, 0:W], *(np.array([H - 1, W - 1])[:, None, None] - np.mgrid[0:H, 0:W])]); A = A * np.clip(e / (5 * S), 0, 1)
    oa = m + A * (1 - m); oc = (c * m[..., None] + cr * (A * (1 - m))[..., None]) / np.maximum(oa, 1e-4)[..., None]; return Image.fromarray(np.dstack([oc, oa * 255]).clip(0, 255).astype(np.uint8), 'RGBA')

def seg(im, grid=15, t=4, lo=.0035, hi=.34, boxes=None):
    """SAM으로 조각 번호 그림 만들기. boxes = [(왼쪽, 위, 오른쪽, 아래) 0~1, …]이면 그 네모 안의 조각만"""
    import onnxruntime as rt
    D = os.path.expanduser('~/.cache/charum/sam'); so = rt.SessionOptions(); so.intra_op_num_threads = t; so.inter_op_num_threads = 1; ses = lambda n: rt.InferenceSession(next(os.path.join(d, f) for d, _, fs in os.walk(D) for f in fs if f.startswith(n) and f.endswith('.onnx')), so); enc, dec = ses('vision_encoder'), ses('prompt_encoder_mask_decoder')
    W, H = im.size; k = 1024 / max(W, H); w, h = round(W * k), round(H * k); b = Image.new('RGBA', (1024, 1024), (238, 238, 238, 255)); q = im.resize((w, h), Image.LANCZOS); b.alpha_composite(q, (0, 0)); a = np.asarray(q)[..., 3] > 128
    e = enc.run(None, {'pixel_values': ((np.asarray(b.convert('RGB')).astype(np.float32) / 255 - [.485, .456, .406]) / [.229, .224, .225]).transpose(2, 0, 1)[None].astype(np.float32)}); sc = .25
    def ask(n, pts, bx): return dec.run(None, {'input_points': pts, 'input_labels': np.ones(pts.shape[:3], np.int64), 'input_boxes': bx, **{f'image_embeddings.{i}': np.repeat(v, n, 0) for i, v in enumerate(e)}})
    lab = np.zeros((H, W), np.uint8); up = lambda m: np.asarray(Image.fromarray(m[:round(h * sc), :round(w * sc)]).resize((W, H), Image.BICUBIC)) > 0
    if boxes:
        for n, (x0, y0, x1, y1) in enumerate(boxes, 1): iou, pm, _ = ask(1, np.zeros((1, 1, 0, 2), np.float32), np.array([[[x0 * w, y0 * h, x1 * w, y1 * h]]], np.float32)); lab[up(pm[0, 0, int(np.argmax(iou[0, 0]))])] = n
        lab[np.asarray(im)[..., 3] < 128] = 0; return lab, len(boxes)
    st = max(w, h) / grid; P = [(i, j) for j in np.arange(st / 2, h, st) for i in np.arange(st / 2, w, st) if a[int(j), int(i)]]; np.random.default_rng(0).shuffle(P); P = [tuple(p) for p in P]; aw = np.zeros((256, 256), bool); z = np.asarray(q.resize((max(1, round(w * sc)), max(1, round(h * sc)))))[..., 3] > 128; aw[:z.shape[0], :z.shape[1]] = z; ar = aw.sum(); cov = np.zeros((256, 256), bool); R = []
    while P:
        B = []
        while P and len(B) < 8:
            p = P.pop()
            if not cov[min(255, int(p[1] * sc)), min(255, int(p[0] * sc))]: B.append(p)
        if not B: break
        iou, pm, _ = ask(len(B), np.array(B, np.float32)[:, None, None, :], np.zeros((len(B), 0, 4), np.float32))
        for i in range(len(B)):
            for j in range(3):
                m = pm[i, 0, j]; s = (m > 1).sum() / max(1, (m > -1).sum()); g = m > 0; A = (g & aw).sum() / ar
                if iou[i, 0, j] > .78 and s > .84 and lo < A < hi and (g & ~aw).sum() < .14 * g.sum():
                    R.append((float(iou[i, 0, j]) * s, m, A))
                    if iou[i, 0, j] > .9 and s > .92 and A < .16: cov |= g
    R.sort(key=lambda v: -v[0]); K = []; out = []
    for s, m, A in R:
        if all(((m > 0) & (o > 0)).sum() / ((m > 0) | (o > 0)).sum() < .6 for _, o, _ in K): K.append((s, m, A))
    for s, m, A in K:   # 여러 조각을 한데 묶은 것은 뺌
        n = [o for _, o, B in K if B < A * .7 and ((o > 0) & (m > 0)).sum() > .8 * (o > 0).sum()]; c = np.zeros((256, 256), bool)
        for o in n: c |= o > 0
        if len(n) < 2 or (c & (m > 0)).sum() <= .55 * (m > 0).sum(): out.append((A, m))
    out.sort(key=lambda v: -v[0])
    for n, (A, m) in enumerate(out[:250], 1): lab[up(m)] = n
    lab[np.asarray(im)[..., 3] < 128] = 0; return lab, len(out)

if __name__ == '__main__':
    A = sys.argv[1:]; ip = os.path.join(M, 'index.json'); X = json.load(open(ip, encoding='utf-8')); os.makedirs(CA, exist_ok=True); im = lambda k: Image.open(os.path.join(M, X[k]['file'])).convert('RGBA')
    if A[:1] == ['--seg']:   # 이름 또는 이름@x0,y0,x1,y1;x0,…(0~1, 그 네모의 조각만)
        for z in A[1:]:
            k, _, b = z.partition('@'); l, n = seg(im(k), boxes=[tuple(map(float, q.split(','))) for q in b.split(';')] if b else None); Image.fromarray(l).save(os.path.join(CA, k + '.png')); print(k, n, flush=True)
    elif A[:1] == ['--set']:
        import importlib.util as iu
        sp = iu.spec_from_file_location('mf', os.path.join(ROOT, 'tools/meal-food.py')); mf = iu.module_from_spec(sp); sys.modules['mf'] = mf; sp.loader.exec_module(mf); K = [z.split('=') for z in A[1:]]
        for k, d in K:
            if (d[:3] == 'one' or d[:4] == 'less') and not os.path.exists(os.path.join(CA, k + '.png')): raise SystemExit(k + ': --seg 먼저')
            if d.startswith('pi') and (d[:4] == 'pick' or X[k].get('slot') != 'rice' and '::x' not in d) and not os.path.exists(os.path.join(CA, k + '.png')): Image.fromarray(seg(im(k))[0]).save(os.path.join(CA, k + '.png'))
            X[k]['dam'] = d
        from multiprocessing import Pool
        with Pool(3) as q:
            for n, (k, e) in enumerate(q.imap(mf.tray1, [(k, X[k]) for k, _ in K]), 1):
                X[k] = e; print(n, k, e['dam'], flush=True)
                if n % 10 == 0 or n == len(K): json.dump(X, open(ip, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    elif A[:1] == ['--nums']:   # 조각마다 번호와 테두리 → /tmp/charum-nums.jpg
        from PIL import ImageDraw, ImageFont
        fo = ImageFont.load_default(26); c = min(7, max(3, round(len(A[1:]) ** .5 + .4))); w = 1890 // c; W = Image.new('RGB', (c * w, w * -(-len(A[1:]) // c)), '#3060a0'); d = ImageDraw.Draw(W)
        for i, k in enumerate(A[1:]):
            q = im(k); lab = labels(k); b = np.asarray(q).copy(); ed = (N.grey_dilation(lab, 5) != N.grey_erosion(lab, 5)); b[ed] = (255, 0, 200, 255); z = (w - 10) / max(q.size); b = Image.fromarray(b).resize((round(q.width * z), round(q.height * z)), Image.LANCZOS); X0, Y0 = i % c * w + 5, i // c * w + 5; W.paste(b, (X0, Y0), b)
            for n in np.unique(lab)[1:]:
                y, x = np.nonzero(N.binary_erosion(lab == n, iterations=int(max(1, N.distance_transform_edt(lab == n).max() * .8))) if (lab == n).sum() > 40 else lab == n); len(x) and d.text((X0 + x.mean() * z, Y0 + y.mean() * z), str(n), fill='white', font=fo, stroke_width=3, stroke_fill='black', anchor='mm')
            d.text((X0, Y0), k, fill='yellow')
        W.save('/tmp/charum-nums.jpg', quality=88)
    elif A[:1] == ['--look']:   # 오린 그림을 파란 바탕에 크게, 점 자리 눈금과 함께(여섯 가지까지) → /tmp/charum-cut.jpg
        from PIL import ImageDraw
        W = Image.new('RGB', (1920, 640 * -(-len(A[1:]) // 3)), '#3060a0'); d = ImageDraw.Draw(W)
        for i, k in enumerate(A[1:]):
            q = im(k); z = 610 / max(q.size); X0, Y0 = i % 3 * 640 + 20, i // 3 * 640 + 20; b = q.resize((round(q.width * z), round(q.height * z)), Image.LANCZOS); W.paste(b, (X0, Y0), b)
            for v in range(0, max(q.size), 20): d.line((X0 + v * z, Y0 - 6, X0 + v * z, Y0), fill='yellow'); d.line((X0 - 6, Y0 + v * z, X0, Y0 + v * z), fill='yellow'); v % 60 or (d.text((X0 + v * z, Y0 - 18), str(v), fill='yellow'), d.text((X0 - 19, Y0 + v * z), str(v), fill='yellow'))
        W.save('/tmp/charum-cut.jpg', quality=90)
    elif A[:1] == ['--trace']:   # 이름-1='x,y x,y …' (--look의 점 자리를 시계 방향으로, 부드러운 선으로 이음. 앞에 ! 를 붙이면 곧은 선) → count/이름-1.webp. 다른 조각과 맞닿은 데만 정확히 짚고 바깥은 넉넉히
        from PIL import ImageDraw
        for z in A[1:]:
            n, b = z.split('='); k = n.rsplit('-', 1)[0]; q = im(k); p = np.array([list(map(float, v.split(','))) for v in b.lstrip('!').split()]); T = np.linspace(0, 1, 14, endpoint=False)[:, None]; f = lambda i: p[i % len(p)]
            if b[0] != '!': p = np.concatenate([.5 * (2 * f(i) + (f(i + 1) - f(i - 1)) * T + (2 * f(i - 1) - 5 * f(i) + 4 * f(i + 1) - f(i + 2)) * T ** 2 + (3 * f(i) - f(i - 1) - 3 * f(i + 1) + f(i + 2)) * T ** 3) for i in range(len(p))])
            m = Image.new('L', (q.width * 4, q.height * 4)); ImageDraw.Draw(m).polygon([tuple(v * 4) for v in p], fill=255); a = np.asarray(q).copy(); a[..., 3] = (a[..., 3] * np.clip(G(np.asarray(m.resize(q.size, Image.LANCZOS)).astype(np.float32) / 255, .6) * 1.25 - .2, 0, 1)).astype(np.uint8); o = trim(Image.fromarray(a, 'RGBA')); o.thumbnail((360, 360), Image.LANCZOS); o.save(os.path.join(M, 'count', n + '.webp'), quality=88, method=6); print(n, o.size)
    elif A[:1] == ['--wipe']:   # 이름=x,y,x,y,x,y[;둘째 자리…] (점이 둘이면 네모)[@110 = 그늘진 흰 바탕까지]
        for z in A[1:]:
            k, b = z.split('='); b, _, lo = b.partition('@'); P = [list(map(int, p.split(','))) for p in b.split(';')]; P = [[(p[0], p[1]), (p[2], p[1]), (p[2], p[3]), (p[0], p[3])] if len(p) == 4 else list(zip(p[::2], p[1::2])) for p in P]; wipe(im(k), P, int(lo or 150)).save(os.path.join(M, X[k]['file']), quality=92, method=6); print(k, len(P))
    else: print(__doc__)
