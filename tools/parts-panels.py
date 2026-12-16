#!/usr/bin/env python3
"""물질 묶음 그림(010 '무엇으로 만들었을까') — 제미나이가 그린 칸 그림 한 장을 앱 그림으로 (2026-12-14)

제미나이 그림 한 장 = 칸 여러 개(1 원래 물체, 2 그 물질만, 3 …, 위에 제목·칸 이름 글자).
이 도구가 하는 일:
  1. 칸을 나누고(가로 줄 수×세로 줄 수) 글자 줄을 잘라 냄, 모든 칸을 원래 물체 자리로 똑같이 자름
  2. 흐린 정도를 고르게: 원래 칸과 견줘 흐리게 된 곳만 골라 원래 진하기의 6%(--fade)로, --zero 물질은 0%(흰색)
  3. media/materials/parts/<키>.webp, <키>-<물질>.webp(흰 바탕은 투명, 2026-12-16) 로 넣고 index.json(w·h·m)과 칸 지도(hit, '같은 물질 찾기'에서 누른 곳의 물질)를 고침
키 = <사진 id>-<물체 차례 oi> (예: washbasin-0). 물질은 칸 차례대로, 원래 물체 칸은 base, 안 쓰는 칸은 -
  (바퀴처럼 칸 1이 차 전체이고 칸 2가 쓸 그림이면 'ref,base,rubber,metal' — ref 칸은 흐림을 견줄 때만 씀)

쓰는 법
  python3 tools/parts-panels.py 그림.png --key washbasin-0 --grid 1x3 --mats base,ceramic,metal --zero ceramic,metal
  python3 tools/parts-panels.py 그림.png --key board-0 --grid 2x2 --mats base,glass,metal,plastic
  python3 tools/parts-panels.py --hit            칸 지도만 다시(그림을 손으로 고친 뒤)
  --gray      점선을 모두 옅은 회색 하나로 · 칸 이름 intro = 처음 보여 줄 색 그림(<키>-intro.webp)
  --dash      점선 방식 그림(2026-12-15~): 흐림 고르기 안 함, 칸 지도에서 점선 뺌
  --card      칸이 둥근 카드(제목 태그) 모양일 때 — 빈 카드(-) 하나가 있어야 함
  base가 없으면(물질 칸만 있으면) 물질 칸을 모아 원래 물체 그림을 만듦(점선 방식)
  --top 180   글자 줄 아래 자를 자리(px)를 손으로 — 물체 머리가 잘릴 때(우쿨렐레)
  --key를 여럿(쉼표) 주면 같은 그림을 여러 물체에 씀(소화기 둘)
넣은 뒤: python3 tools/media-index.py, 앱에서 사진 수업으로 확인. 앱이 그 물체의 보이는 부분 물질이 묶음에 다 있을 때만 씀.
손질이 더 필요한 칸(가리는 물질 지우기 등)은 cv2.inpaint로 따로 — 지난 손질은 010/README.txt.
"""
import argparse, json, os, sys
import numpy as np
from PIL import Image, ImageDraw
import cv2
import importlib.util as _u
_s = _u.spec_from_file_location('white_bg', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'white-bg.py')); WB = _u.module_from_spec(_s); _s.loader.exec_module(WB)


def rd_gray(path):
    """묶음 그림(투명 바탕 webp, 2026-12-16)을 흰 바탕에 얹은 회색조로"""
    im = Image.open(path).convert('RGBA'); bg = Image.new('RGBA', im.size, (255, 255, 255, 255)); bg.alpha_composite(im)
    return np.asarray(bg.convert('L'))


def save_part(path, bgr):
    """흰 바탕을 투명하게 webp로(앱은 .webp를 부름, 선생님 2026-12-16: 그림 바탕은 모두 투명)"""
    im = Image.fromarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)); out = WB.clear(im) or im.convert('RGBA')
    os.makedirs(P + 'src', exist_ok=True); im.convert('RGB').save(P + 'src/' + os.path.basename(path)[:-5] + '.jpg', quality=92)   # 원본(손질·다시 자르기용)
    out.save(path, 'WEBP', quality=90, method=6)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(ROOT, 'media/materials/parts/')


def dark(im): return 255 - cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)


def dividers(a, n, axis):
    L = a.shape[1] if axis == 1 else a.shape[0]; cuts = [0]
    for i in range(1, n):
        c = int(L * i / n); lo, hi = c - L // (n * 4), c + L // (n * 4)
        sl = a[:, lo:hi] if axis == 1 else a[lo:hi, :]
        prof = ((sl < 235) & (sl > 150)).mean(0 if axis == 1 else 1)
        cuts.append(lo + int(np.argmax(prof)))
    cuts.append(L); return cuts


def find_cards(im, n):
    """카드 모양 칸(둥근 테두리) n개를 찾아 읽는 차례(위→아래, 왼→오른)로"""
    g = np.asarray(im.convert('L')); m = ((g < 235).astype(np.uint8)) * 255
    m = cv2.dilate(m, np.ones((5, 5), np.uint8))
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    bx = sorted([cv2.boundingRect(c) for c in cs], key=lambda b: -b[2] * b[3])[:n]
    if len(bx) < n: raise SystemExit('카드를 %d개만 찾음' % len(bx))
    H = g.shape[0]; return sorted(bx, key=lambda b: (round(b[1] / (H * 0.1)), b[0]))


def card_inset(cell):
    """빈 카드 안의 점선 네모까지 거리(왼·위·오른·아래) — 가운데서 바깥으로 처음 만나는 줄"""
    g = np.asarray(cell.convert('L')) < 225; H, W = g.shape
    col = g[int(H * .2):int(H * .8)].mean(0); row = g[:, int(W * .2):int(W * .8)].mean(1)
    def first(prof, rng):
        for i in rng:
            if prof[i] > 0.25: return i
        return None
    l = first(col, range(W // 2, -1, -1)); r = first(col, range(W // 2, W)); t = first(row, range(H // 2, -1, -1)); b = first(row, range(H // 2, H))
    return (l or 0) + 6, (t or 0) + 6, W - (r or W) + 6, H - (b or H) + 6


def compose(cells, mats):
    """원래 물체 칸이 없을 때: 물질 칸을 겹쳐 한 장으로. 자리마다 가장 진한(색이 짙은) 칸의 색을 씀 —
    옅은 회색 가는 점선은 빼고(시곗바늘처럼 가늘어도 진하면 남김), 유리 뒤 글자판도 살아남게"""
    h, w = np.asarray(cells[0]).shape[:2]; best = np.zeros((h, w), np.float32); out = np.full((h, w, 3), 255, np.uint8)
    for p, m in zip(cells, mats):
        if m in ('-', 'ref', 'base', 'intro'): continue
        a = np.asarray(p); hsv = cv2.cvtColor(a, cv2.COLOR_RGB2HSV); g = cv2.cvtColor(a, cv2.COLOR_RGB2GRAY).astype(np.float32); sat = hsv[..., 1].astype(np.float32)
        raw = (((g < 246) | (sat > 25)).astype(np.uint8)) * 255
        op = cv2.morphologyEx(raw, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))) > 0
        keep = op | ((raw > 0) & ((g < 130) | (sat > 45)))
        ink = np.where(keep, (255 - g) + sat * 0.5 + 1, 0)
        sel = ink > best; best[sel] = ink[sel]; out[sel] = a[sel]
    return Image.fromarray(out)


def gray_dash(c):
    """점선(가는 선)만 옅은 회색 하나로 — 물질 덩어리는 그대로 둠"""
    hsv = cv2.cvtColor(c, cv2.COLOR_BGR2HSV); g = cv2.cvtColor(c, cv2.COLOR_BGR2GRAY).astype(np.float32)
    nw = ((g < 240) | (hsv[..., 1] > 30)).astype(np.uint8)
    blob = cv2.dilate(cv2.morphologyEx(nw, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))), np.ones((5, 5), np.uint8)) > 0
    d = (nw > 0) & ~blob
    al = np.clip((250 - g) / 70, 0, 1)[..., None]; o = c.astype(np.float32); t = 255 * (1 - al) + 180 * al
    o[d] = t[d]; return o.astype(np.uint8)


def content_top(p):
    g = np.asarray(p.convert('L')).astype(int); rows = (g < 235).mean(1) > 0.004
    last = 0; inb = False
    for i in range(int(len(rows) * 0.42)):
        if rows[i]: inb = True
        elif inb: last = i; inb = False
    return last


def fade(img, ref, lvl):
    dr = dark(ref); dp = dark(img)
    (dx, dy), _ = cv2.phaseCorrelate(cv2.GaussianBlur(dr, (0, 0), 2), cv2.GaussianBlur(dp, (0, 0), 2))
    drs = cv2.warpAffine(dr, np.float32([[1, 0, dx], [0, 1, dy]]), (dr.shape[1], dr.shape[0]), borderValue=0)
    drs = cv2.dilate(drs, np.ones((3, 3)))
    r = dp / np.maximum(drs, 1)
    w = np.clip((0.62 - r) / 0.2, 0, 1); w[drs < 30] = 0
    hole = ((w < 0.5) & (drs < 30)).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(hole, connectivity=4)
    Hh, Ww = hole.shape; ghost = w >= 0.5
    for i in range(1, n):
        x, y, bw, bh, ar = st[i]
        if x == 0 or y == 0 or x + bw >= Ww or y + bh >= Hh or ar > Hh * Ww * 0.05: continue
        ring = cv2.dilate((lab == i).astype(np.uint8), np.ones((5, 5))) > 0
        if ghost[ring & (lab != i)].mean() > 0.6: w[lab == i] = 1
    w = cv2.GaussianBlur(w, (0, 0), 1.2)
    g = r[(w > 0.9) & (drs > 40)]; gm = float(np.median(g)) if g.size else 0.2
    k = 0 if lvl == 0 else min(1, lvl / max(gm, 1e-3))
    f = (1 - w) + w * k
    return np.clip(255 - (255 - img.astype(np.float32)) * f[..., None], 0, 255).astype(np.uint8)


def build_hit(idx, keys=None, C=40):
    for k, v in idx.items():
        if keys and k not in keys: continue
        rows = max(1, round(C * v['h'] / v['w']))
        db = cv2.dilate(255 - rd_gray(P + k + '.webp').astype(np.float32), np.ones((7, 7)))
        cov = []
        for m in v['m']:
            a = 255 - rd_gray(P + k + '-' + m + '.webp').astype(np.float32)
            real = ((a > 22) & (a > 0.5 * db)).astype(np.uint8) * 255
            if v.get('dash'): real = cv2.morphologyEx(real, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))   # 점선 빼기
            cov.append(np.asarray(Image.fromarray(real).resize((C, rows), Image.BOX)) / 255.)
        cov = np.stack(cov); best = cov.argmax(0); mx = cov.max(0)
        order = np.argsort(cov.reshape(len(cov), -1).sum(1))   # 작은 물질(나사·걸쇠)을 먼저
        for r in range(rows):
            for c in range(C):
                for i in order:
                    if cov[i, r, c] > 0.3: best[r, c] = i; break
        keep = mx > 0.12
        if v.get('hitadd'):   # 손으로 정한 자리(2026-12-16): 흰 부분·가는 줄처럼 칸 지도에 잘 안 잡히는 물질
            # 항목: [x0,y0,x1,y1] 상자 · {p:[[x,y]…]} 다각형(0~1) → 그 자리를 그 물질로(물체가 있는 칸)
            #       {soft:1} 물체 윤곽 안의 빈 칸을 모두 그 물질로 · {soft:1, b:[…]} 또는 {soft:1, p:[…]} 그 자리 안의 빈 칸만
            A = np.asarray(Image.open(P + k + '.webp').convert('RGBA').split()[-1])
            al = np.asarray(Image.fromarray(A).resize((C, rows), Image.BOX)) / 255.
            sil = cv2.morphologyEx((A > 128).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))   # 투명 작업에 먹힌 틈까지 메운 윤곽
            cs, _ = cv2.findContours(sil, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE); cv2.drawContours(sil, cs, -1, 1, -1)
            sil = np.asarray(Image.fromarray(sil * 255).resize((C, rows), Image.BOX)) / 255.
            def where(e, r, c):
                x, y = (c + .5) / C, (r + .5) / rows
                if isinstance(e, list): return e[0] <= x < e[2] and e[1] <= y < e[3]
                if 'p' in e: return cv2.pointPolygonTest(np.float32(e['p']), (x, y), True) > -0.6 / C
                if 'b' in e: return e['b'][0] <= x < e['b'][2] and e['b'][1] <= y < e['b'][3]
                return True
            for soft in (False, True):   # 정한 자리 먼저, 빈 칸 채우기는 나중에
                for m, ents in v['hitadd'].items():
                    if m not in v['m']: continue
                    for e in ents:
                        if bool(isinstance(e, dict) and e.get('soft')) != soft: continue
                        for r in range(rows):
                            for c in range(C):
                                if not where(e, r, c): continue
                                if soft and (keep[r, c] or sil[r, c] < 0.4): continue
                                if not soft and al[r, c] <= 0.3: continue
                                best[r, c] = v['m'].index(m); keep[r, c] = True
        v['hit'] = [''.join(str(best[r, c]) if keep[r, c] else '.' for c in range(C)) for r in range(rows)]


def fit_alpha(idx, keys=None):
    """바탕 투명(2026-12-16 선생님 "그림을 겹쳐서 지우는 방식"): 원래 그림과 물질 칸 그림(점선)을 모두 겹쳐,
    어느 그림에서나 흰 곳이면서 바깥에서 이어지는 곳만 바탕으로 지움 — 점선이 울타리라 흰 물체(세면대 테두리)는 안 지워짐.
    그림의 색은 그대로 두고 투명도만 바꿈(webp exact — 다시 돌려도 같음). index.json에서
      holes:[[x,y]…]   막힌 흰 바탕(허리띠 고리 안·책상 다리 사이) 자리
      shadow:[[x,y]…]  바닥 그림자 덩어리 자리(옅기 shadowMin, 기본 222)
      cut:1            점선 테두리 밖 옅은 회색 그림자를 사진 바탕 지우개(rembg)로 찾아 지움
      erase:[[x0,y0,x1,y1]…] 그 네모 안을 모두 지움(바탕에 남은 글자 등)
      keep:1           손대지 않음(바퀴처럼 둘레에 점선 배경 그림이 있을 때 — 지금 투명 그대로)
    색은 src/이름.jpg(투명하게 하기 전 원본)에서. 선생님이 손질한 투명 지도 hand/<키>.png가 있으면 그것을 씀.
    묶음 그림을 다시 넣으면 저절로 돌고, --alpha로 따로 돌림"""
    for k, v in idx.items():
        if keys and k not in keys or v.get('keep'): continue   # keep:1 — 손대지 않음(바퀴: 둘레 점선 배경 그림이 있어 선생님이 지운 그대로)
        fs = [P + k + suf + '.webp' for suf in [''] + ['-' + m for m in v['m']] + (['-intro'] if v.get('intro') else [])]
        fs = [f for f in fs if os.path.exists(f)]
        def rgba(f):   # 색은 원본(src/이름.jpg)에서 — 지운 자리 밑의 색이 뭉개지지 않게
            im = np.asarray(Image.open(f).convert('RGBA')).copy(); sf = P + 'src/' + os.path.basename(f)[:-5] + '.jpg'
            if os.path.exists(sf):
                o = np.asarray(Image.open(sf).convert('RGB'))
                if o.shape[:2] != im.shape[:2]: im = np.dstack([o, np.full(o.shape[:2], 255, np.uint8)])   # 원본 크기가 바뀜(잘린 곳 이어 붙임) — 원본으로 새로
                else: im[..., :3] = o
            return im
        ims = [rgba(f) for f in fs]
        hand = P + 'hand/' + k + '.png'   # 선생님이 소품 손질 화면(media/stage/touchup.html)에서 손질해 저장한 투명 지도 — 있으면 그대로 씀
        if os.path.exists(hand):
            al = np.asarray(Image.open(hand).convert('L'))
            for f, im in zip(fs, ims):
                out = im.copy(); out[..., 3] = al; Image.fromarray(out).save(f, 'WEBP', quality=90, method=6, exact=True)
            continue
        rgb = ims[0][..., :3].astype(np.int16); H, W = rgb.shape[:2]
        white = np.ones((H, W), bool); line = np.zeros((H, W), np.uint8)
        for im in ims:
            mn = im[..., :3].min(2); white &= mn > 235; line |= (mn < 200).astype(np.uint8)
        k5 = np.ones((5, 5), np.uint8)
        free = white & ~(cv2.dilate(line, k5) > 0)
        n, lab = cv2.connectedComponents(free.astype(np.uint8), connectivity=4)
        edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
        bg = np.isin(lab, list(edge))
        bg |= (cv2.dilate(bg.astype(np.uint8), k5) > 0) & white   # 울타리 두께만큼 남은 흰 테두리
        def seed_comp(mask, pts, what):
            n, lab = cv2.connectedComponents(mask.astype(np.uint8), connectivity=8); out = np.zeros((H, W), bool)
            for x, y in pts:
                px, py = min(int(x * W), W - 1), min(int(y * H), H - 1); i = lab[py, px]
                if i: out |= lab == i
                elif not bg[py, px]: print('  ', k, what, x, y, '자리에 덩어리가 없음 — 다시 보기')
            return out
        if v.get('holes'): bg |= cv2.dilate(seed_comp(cv2.morphologyEx(white.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)) > 0, v['holes'], '막힌 곳').astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
        light = (rgb.min(2) > 140) & (np.ptp(rgb, 2) < 25)
        C = cv2.morphologyEx(line, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8)); cs, _ = cv2.findContours(C, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        M = np.zeros((H, W), np.uint8); cv2.drawContours(M, cs, -1, 1, -1); M = M > 0   # 점선 그림을 겹친 물체 테두리 안 — 그림자는 이 밖에서만 지움
        if v.get('shadow'): bg |= seed_comp((rgb.min(2) > v.get('shadowMin', 222)) & (np.ptp(rgb, 2) < 14) & ~bg & ~M, v['shadow'], '그림자')
        if v.get('cut'):
            from rembg import remove, new_session
            global _RB
            if '_RB' not in globals(): _RB = new_session('isnet-general-use')
            ra = np.asarray(remove(Image.fromarray(rgb.astype(np.uint8)), session=_RB))[..., 3]
            rm = (ra < 128) & light & ~M & ~bg
            n, lab = cv2.connectedComponents(rm.astype(np.uint8), connectivity=8)
            touch = set(np.unique(lab[(cv2.dilate(bg.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0) & rm])) - {0}
            bg |= np.isin(lab, list(touch))
        for x0, y0, x1, y1 in v.get('erase', []): bg[int(y0 * H):int(y1 * H), int(x0 * W):int(x1 * W)] = True
        if bg.any():   # 지운 자리에 붙어 남은 옅은 줄
            bg |= (cv2.dilate(bg.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0) & light & (rgb.min(2) > 215)
        al = cv2.GaussianBlur((~bg).astype(np.float32) * 255, (3, 3), 0).astype(np.uint8)
        for f, im in zip(fs, ims):
            out = im.copy(); out[..., 3] = al
            Image.fromarray(out).save(f, 'WEBP', quality=90, method=6, exact=True)


def save_idx(idx): json.dump(idx, open(P + 'index.json', 'w'), ensure_ascii=False, separators=(',', ':'))


SHEETS = P + 'sheets/'
KEEP_DAYS = 183   # 뭉치그림(그림판) 원본은 6개월 보관(선생님 2026-12-16), 쓸데 없어지면 --sheets로 보고 지움


def keep_sheet(src, keys, why='넣을 때 쓴 원본'):
    """넣는 데 쓴 뭉치그림 원본을 sheets/에 보관하고 list.json에 적음(같은 그림이면 다시 넣지 않음)"""
    import hashlib, datetime, shutil
    os.makedirs(SHEETS, exist_ok=True); L = json.load(open(SHEETS + 'list.json')) if os.path.exists(SHEETS + 'list.json') else []
    sha = hashlib.sha1(open(src, 'rb').read()).hexdigest()[:12]
    for e in L:
        if e['sha'] == sha:
            for k in keys:
                if k not in e['keys']: e['keys'].append(k)
            break
    else:
        d = datetime.date.today(); ext = os.path.splitext(src)[1].lower() or '.png'
        name = keys[0] + '-' + d.strftime('%Y%m%d') + '-' + sha[:6] + ext; shutil.copyfile(src, SHEETS + name)
        L.append({'file': name, 'keys': list(keys), 'date': d.isoformat(), 'until': (d + datetime.timedelta(days=KEEP_DAYS)).isoformat(), 'why': why, 'sha': sha})
        print('  원본 보관', 'sheets/' + name)
    json.dump(L, open(SHEETS + 'list.json', 'w'), ensure_ascii=False, indent=1)


def list_sheets():
    import datetime
    L = json.load(open(SHEETS + 'list.json')) if os.path.exists(SHEETS + 'list.json') else []; t = datetime.date.today().isoformat()
    for e in L: print(('지울 때 됨 ' if e['until'] <= t else '보관 ') + e['until'], e['file'], ','.join(e['keys']), e.get('why', ''))
    print(len(L), '장 — 지울 때가 된 것도 아직 쓸 데가 있으면 until을 늘림, 쓸데 없으면 파일과 줄을 지움')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('image', nargs='?'); ap.add_argument('--key'); ap.add_argument('--grid', default='1x3')
    ap.add_argument('--mats'); ap.add_argument('--zero', default=''); ap.add_argument('--fade', type=float, default=0.06)
    ap.add_argument('--top', type=int); ap.add_argument('--hit', action='store_true')
    ap.add_argument('--alpha', action='store_true')   # 투명한 곳을 원래 그림 바깥 모양에 맞춤(점선 안쪽 흰색, 막힌 곳 holes) — --key로 몇 개만
    ap.add_argument('--dash', action='store_true')   # 점선 방식(다른 물질은 회색 점선만): 그림 손대지 않고, 칸 지도에서 가는 선은 뺌
    ap.add_argument('--inset', type=int)   # --card에서 빈 카드 점선 대신 테두리 안쪽 몇 px로(물체가 카드를 꽉 채울 때 — 버스)
    ap.add_argument('--wipe')   # 칸마다 흰색으로 지울 곳 x0,y0,x1,y1(칸 이름표가 그림에 걸칠 때)
    ap.add_argument('--pad', type=int, default=12)   # 자를 때 둘레 여유(옅은 점선이 잘릴 때 늘림)
    ap.add_argument('--gray', action='store_true')   # 점선을 모두 옅은 회색 하나로(빨갛게 물든 점선 등)
    ap.add_argument('--card', action='store_true')   # 칸이 둥근 카드 모양: 카드를 찾아 빈 카드(-)의 점선 네모 안쪽으로 자름
    ap.add_argument('--sheets', action='store_true')   # 보관한 뭉치그림 원본 목록(6개월 지났는지)
    ap.add_argument('--keep')   # 뭉치그림 원본만 보관: --keep 그림 --key 이름[,이름] [--why 까닭]
    ap.add_argument('--why', default='넣을 때 쓴 원본')
    a = ap.parse_args()
    if a.sheets: list_sheets(); return
    if a.keep: keep_sheet(a.keep, a.key.split(','), a.why); return
    idx = json.load(open(P + 'index.json'))
    if a.alpha and not a.image:
        fit_alpha(idx, a.key.split(',') if a.key else None); print('투명 맞춤', a.key or '모두'); return
    if a.hit and not a.image:
        build_hit(idx); save_idx(idx); print('칸 지도', len(idx), '개'); return
    if not (a.image and a.key and a.mats): ap.error('그림, --key, --mats 가 필요합니다')
    R, Cn = map(int, a.grid.lower().split('x')); mats = a.mats.split(','); zero = set(filter(None, a.zero.split(',')))
    if len(mats) != R * Cn: ap.error('--mats 개수가 칸 수(%d)와 다릅니다' % (R * Cn))
    im = Image.open(a.image).convert('RGB'); g = np.asarray(im.convert('L'))
    if a.card:
        bx = find_cards(im, R * Cn); xs = [b[0] for b in bx]; ys = [b[1] for b in bx]
        emp = mats.index('-'); x, y, bw, bh = bx[emp]
        il, it, ir, ib = (a.inset,) * 4 if a.inset is not None else card_inset(im.crop((x, y, x + bw, y + bh)))
        cells = [im.crop((x + il, y + it, x + bw - ir, y + bh - ib)) for x, y, bw, bh in bx]
    else:
        xs = dividers(g, Cn, 1); ys = dividers(g, R, 0) if R > 1 else [0, g.shape[0]]
        cells = [im.crop((xs[c] + 4, ys[r] + 4, xs[c + 1] - 4, ys[r + 1] - 4)) for r in range(R) for c in range(Cn)]
    if a.wipe:
        x0, y0, x1, y1 = map(int, a.wipe.split(','))
        for p in cells: ImageDraw.Draw(p).rectangle([x0, y0, x1, y1], fill='white')
    # 글자 줄은 줄마다 따로 잘라 냄(맨 윗줄만 큰 제목이 있음), 크기는 흰색으로 채워 맞춤
    ts = []
    for r in range(0 if a.card else R):
        row = cells[r * Cn:(r + 1) * Cn]
        tr = a.top if (a.top is not None and r == 0) else max(content_top(p) for p in row) + 6
        ts.append(tr)
        for c in range(Cn): cells[r * Cn + c] = row[c].crop((0, tr, row[c].size[0], row[c].size[1]))
    t = ts
    w = max(p.size[0] for p in cells); h = max(p.size[1] for p in cells)
    for i, p in enumerate(cells):   # 물체가 칸 가장자리에 닿으면 잘렸을 수 있음(허리띠 고리 끝 2026-12-16)
        if mats[i] == '-': continue
        q = np.asarray(p.convert('L')) < 200; sides = [n for n, e in (('왼쪽', q[:, :3]), ('오른쪽', q[:, -3:]), ('아래', q[-3:])) if e.sum() > 4]
        if sides: print('  주의:', mats[i], '칸 그림이', '·'.join(sides), '가장자리에 닿음 — 잘렸으면 --inset을 줄이거나 --wipe로 이름표만 지움')
    def padw(p): q = Image.new('RGB', (w, h), 'white'); q.paste(p, (0, 0)); return q
    cells = [padw(p) for p in cells]
    if 'base' not in mats:   # 원래 물체 칸이 없는 그림(2026-12-16): 물질 칸을 모아 만듦
        cells.append(compose(cells, mats)); mats = mats + ['base']; a.dash = True
    bi = mats.index('base')
    # 칸마다 물체 자리가 조금씩 다름(아래 줄 칸 이름이 두 줄 등) → 원래 물체 칸에 맞춰 옮김
    bc = cv2.cvtColor(np.asarray(cells[bi]), cv2.COLOR_RGB2BGR); bd = cv2.GaussianBlur(dark(bc), (0, 0), 3)
    for i, p in enumerate(cells):
        if i == bi or a.dash: continue   # 점선 칸은 잉크가 적어 맞추기가 틀림 — 제미나이가 같은 자리에 그림
        c = cv2.cvtColor(np.asarray(p), cv2.COLOR_RGB2BGR)
        (dx, dy), _ = cv2.phaseCorrelate(bd, cv2.GaussianBlur(dark(c), (0, 0), 3))
        if abs(dx) > 1 or abs(dy) > 1:
            c = cv2.warpAffine(c, np.float32([[1, 0, -dx], [0, 1, -dy]]), (w, h), borderValue=(255, 255, 255))
            cells[i] = Image.fromarray(cv2.cvtColor(c, cv2.COLOR_BGR2RGB))
    if a.dash:   # 칸마다 튀어나온 것(꺼내 그린 고무 링 등)까지 — 칸 가장자리의 나눔 선은 뺌
        u = np.zeros((h, w), bool)
        for p, m in zip(cells, mats):
            if m == 'intro': continue   # 처음 보여 줄 색 그림은 칸을 꽉 채움 — 자르는 틀은 나머지 칸으로
            q = np.asarray(p.convert('L')) < 240; q[:, :6] = False; q[:, -6:] = False; q[:4] = False; q[-4:] = False; u |= q
        yy, xx = np.where(u)
    else: yy, xx = np.where(np.asarray(cells[bi].convert('L')) < 240)
    pad = a.pad
    box = (max(0, xx.min() - pad), max(0, yy.min() - pad), min(w, xx.max() + pad), min(h, yy.max() + pad))
    cv = {m: cv2.cvtColor(np.asarray(p.crop(box)), cv2.COLOR_RGB2BGR) for p, m in zip(cells, mats) if m != '-'}
    ref = cv.get('ref', cv['base'])
    base = fade(cv['base'], ref, a.fade) if 'ref' in cv else cv['base']
    out = {'': gray_dash(base) if a.gray else base}
    for m in mats:
        if m in ('base', 'ref', '-'): continue
        if a.gray and m != 'intro': cv[m] = gray_dash(cv[m])
        out['-' + m] = cv[m] if a.dash else fade(cv[m], ref, 0 if m in zero else a.fade)
    keys = a.key.split(',')
    for k in keys:
        for suf, img in out.items(): save_part(P + k + suf + '.webp', img)
        old_pb = (idx.get(k) or {}).get('pb'); old_ha = (idx.get(k) or {}).get('hitadd'); old_sh = (idx.get(k) or {}).get('shown'); old_ho = (idx.get(k) or {}).get('holes'); old_sw = {f: (idx.get(k) or {}).get(f) for f in ('shadow', 'shadowMin', 'cut', 'erase') if (idx.get(k) or {}).get(f) is not None}
        idx[k] = {'w': base.shape[1], 'h': base.shape[0], 'm': [m for m in mats if m not in ('base', 'ref', '-', 'intro')]}
        if old_pb:   # 같은 물질 부분 자리(물질 고르기 깜빡임) — 그림을 바꿨으면 자리가 맞는지 다시 봄
            idx[k]['pb'] = old_pb; print('  ', k, 'pb(부분 자리) 그대로 둠 — 새 그림에 맞는지 확인')
        if old_sh: idx[k]['shown'] = old_sh
        if old_ho: idx[k]['holes'] = old_ho
        idx[k].update(old_sw)
        if os.path.exists(P + 'hand/' + k + '.png'): os.remove(P + 'hand/' + k + '.png'); print('  ', k, '그림이 바뀌어 손질한 투명 지도(hand)는 지움')
        if old_ha:
            idx[k]['hitadd'] = old_ha; print('  ', k, 'hitadd(손으로 정한 칸) 그대로 둠 — 새 그림에 맞는지 확인')
        if 'intro' in mats: idx[k]['intro'] = 1
        if a.dash: idx[k]['dash'] = 1
    fit_alpha(idx, set(keys)); build_hit(idx, set(keys)); save_idx(idx)
    keep_sheet(a.image, keys, a.why)
    print('넣음', keys, idx[keys[0]]['m'], '칸', xs, ys, '글자 아래', t)


if __name__ == '__main__':
    main()
