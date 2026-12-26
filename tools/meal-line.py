#!/usr/bin/env python3
"""색칠 당번 — 급식 그림을 색칠 도안으로 (016 오늘 뭐먹?, 2026-12-24 선생님)

media/meal/food의 음식 그림을 Cloudflare Workers AI(FLUX.2 klein)로 검은 선만 있는 도안으로 바꾼다.
→ media/meal/line/<id>.webp (흰 바탕 검은 선), 기록 media/meal/line/list.json {id: {state, try, ink, date}}
  state  new = 선생님이 아직 안 봄 · ok = 써도 됨 · redo = 다시 그리기 · no = 안 씀(다시 안 그림)
  src    그 도안을 그릴 때 쓴 음식 사진(food/)의 지문. 사진이 바뀌면 저절로 다시 그림(2026-12-25 선생님: 음식 그림을 바꾸는 대로 도안도 전부 다시)
  next   {try, ink, src, date} 새 사진으로 다시 그린 도안(line/next/<id>.webp). 선생님이 고르실 때까지 앱은 쓰던 도안(ok)을 임시로 씀.
         --mark ok=이면 새것이 그 자리로 가고 옛 도안은 보관함(media/archive), redo=면 새것만 다시 그림, no=면 둘 다 안 씀
아직 가지런한 옛 사진(반찬·밥 가운데 index.json "nat" 없음)과 "stiff"인 것, 새 그림을 부탁해 둔 것(next.json)은 새 사진이 올 때까지 그리지 않음 — 곧 다시 그려야 하므로.
차례는 media/meal/line/order.json(자주 나오는 음식 먼저), 거기 없는 새 음식은 그 뒤.
.github/workflows/meal-line.yml이 날마다 한 번, 그날 남은 무료 사용량만큼 돌린다(차면 멈추고 다음 날 이어서). 순서: 사진이 바뀐 것·다시 그릴 것 → 처음 그리는 것.
선생님은 tools/meal-line.html에서 보고 고른 글을 Claude에게 주고, Claude가 --mark로 적는다.
  CF_ACCOUNT_ID=... CF_API_TOKEN=... python3 tools/meal-line.py [--max 80] [--ids a,b]
  python3 tools/meal-line.py --mark ok=a,b redo=c no=d
  python3 tools/meal-line.py --unframe egg-fry:1,dakbokkeum   식판 칸 모양 바깥 테두리를 지움(:몇 겹, opencv·scipy 필요, 꼭 눈으로 확인)
  python3 tools/meal-line.py --left        몇 가지 남았는지
"""
import argparse, base64, hashlib, io, json, os, subprocess, sys, time, urllib.request, urllib.error, uuid
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
M = os.path.join(ROOT, 'media', 'meal'); D = os.path.join(M, 'line'); LOG = os.path.join(D, 'list.json')
MODEL = '@cf/black-forest-labs/flux-2-klein-4b'
REF = os.path.join(M, 'sheets', 'color-116-20261224.webp')
TRIES = 3          # 그리기가 거푸 실패하면 그만
DENSE = {'rice': .17}  # 다른 것은 .27 — 선이 이보다 빽빽하면 더 단순하게 한 번 더 그려 덜 빽빽한 쪽을 씀

P = ("Turn the food in image 1 into a black and white coloring book page. "
     "Bold black outlines of even thickness on a pure white background. Only lines: no color, no gray, no shading, "
     "no hatching, no solid black areas. Every line is closed so each area can be colored in. "
     "Keep the same food, the same shape, the same arrangement and the same position as image 1. "
     "Simplify: large clear areas, fewer and bigger pieces, leave out sesame seeds, chili flakes, chopped garnish, sauce edges and tiny texture. "
     "Realistic shape of the real food, not cute, no face, no plate, no shadow. {more}"
     "Copy only the line drawing style of image 2, not its food.")
LIKE = "Copy only the line drawing style of image 2, not its food."
MORE = {'side': "The food was photographed as a pile with a rounded square edge of sauce or juice under it. That square edge is NOT food: never draw a frame, a border, a tray or any line around the whole pile. Draw only the separate pieces of food lying on empty white paper, so the outside edge of the drawing is just the edges of the outermost pieces. ",
        'rice': "Draw the rice as one smooth mound that is mostly empty white, with only about twenty big rice grains far apart. Draw the other ingredients big and clear. ",
        'soup': "Keep the round edge as one clean circle. The broth stays empty white. ",
        'drink': "Keep any letters exactly as they are, as outlined letters. ", 'snack': "Keep any letters exactly as they are, as outlined letters. "}
SIMPLE = {'rice': "Draw it very simply for a small child to color: about ten big shapes in total, wide empty white areas between lines, no texture at all. "}
SIMPLE2 = "Draw fewer, thicker and bigger pieces, each about twice as wide as in image 1, still covering the whole food evenly from edge to edge with no empty middle. "

HINT = {'watermelon': "It is a triangular wedge of watermelon: draw two curved lines along the wide bottom edge for the thick rind, and about six large teardrop seeds in the flesh. ",
        'tteokgalbi': "They are two flat round meat patties, not flowers: smooth, slightly bumpy oval outlines, with a few short curved grill lines on top of each. "}


class Limit(Exception):
    pass


class Gray(Exception):
    """선이 아니라 회색 사진처럼 나옴(본보기가 비쳐 나온 것도)."""


def J(p, d=None):
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else d


def shot(e):
    """도안의 본이 되는 사진. 한 개만 남긴 간식(index.json dam "one:번호")은 그 한 개"""
    return os.path.join(M, e['part'] if e.get('dam', '').startswith(('one', 'img')) and e.get('part') else e['file'])


def src(e):
    return hashlib.sha1(open(shot(e), 'rb').read()).hexdigest()[:10]


ASKED = {p['id'] for s in J(os.path.join(M, 'next.json'), {'sheets': []})['sheets'] for p in s['pieces']}


def wait(k, e):
    """곧 새 사진으로 바뀔 음식인가 — 아직 가지런한 옛 사진, 너무 규칙적이라 바꿀 것(stiff), 새 그림을 부탁해 둔 것(next.json)"""
    return e['slot'] in ('side', 'rice') and not e.get('nat') or bool(e.get('stiff')) or k in ASKED


def jpg(im):
    b = io.BytesIO(); im.save(b, 'JPEG', quality=92); return b.getvalue()


def ask(acc, tok, prompt, ims):
    from PIL import Image
    bd = uuid.uuid4().hex; o = io.BytesIO()
    for k, v in {'prompt': prompt, 'width': '1024', 'height': '1024'}.items():
        o.write(f'--{bd}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
    for n, im in enumerate(ims):
        o.write(f'--{bd}\r\nContent-Disposition: form-data; name="input_image_{n}"; filename="{n}.jpg"\r\nContent-Type: image/jpeg\r\n\r\n'.encode())
        o.write(jpg(im)); o.write(b'\r\n')
    o.write(f'--{bd}--\r\n'.encode())
    req = urllib.request.Request(f'https://api.cloudflare.com/client/v4/accounts/{acc}/ai/run/{MODEL}', data=o.getvalue(),
                                 headers={'Authorization': f'Bearer {tok}', 'Content-Type': f'multipart/form-data; boundary={bd}'})
    try:
        with urllib.request.urlopen(req, timeout=180) as r: j = json.loads(r.read())
    except urllib.error.HTTPError as e:
        t = e.read().decode('utf-8', 'replace')[:300]
        if e.code == 429 or 'neuron' in t.lower() or 'daily' in t.lower(): raise Limit(t)
        if e.code in (401, 403): raise Limit(f'열쇠가 맞지 않음({e.code}) {t}')
        raise RuntimeError(f'{e.code} {t}')
    return Image.open(io.BytesIO(base64.b64decode((j.get('result') or j)['image'])))


NAT = ("The pieces lie loosely on empty white paper, and there may be a little sauce or juice under them. Sauce and juice are NOT outlines: never draw a frame, a border, a tray or any line around the whole pile. "
       "Draw only the separate pieces of food, so the outside edge of the drawing is just the edges of the outermost pieces. ")


def tidy(im):
    """흐린 얼룩은 하얗게, 선은 까맣게, 둘레는 자름. 돌려주는 것: 그림, 빽빽한 정도(그림 네모에서 선이 차지한 몫)."""
    from PIL import Image
    g = im.convert('L').point(lambda v: 0 if v < 60 else 255 if v > 190 else round((v - 60) * 255 / 130))
    h = im.convert('L').histogram(); gray = sum(h[70:225]) / sum(h)
    if gray > .12: raise Gray(f'회색이 많음 {gray:.2f}')
    box = g.point(lambda v: 255 if v < 128 else 0).getbbox()
    if not box: raise RuntimeError('빈 그림')
    c = g.crop(box); h = c.histogram(); ink = sum(h[:128]) / (c.width * c.height)
    p = 14; o = Image.new('L', (c.width + 2 * p, c.height + 2 * p), 255); o.paste(c, (p, p)); o.thumbnail((800, 800), Image.LANCZOS)
    return o, round(ink, 3)


def put(im, f):
    # 바탕을 새하얗게(출력할 때 옅은 네모가 안 보이게), 파일도 더 작음
    im.point(lambda v: 255 if v > 232 else 0 if v < 24 else v // 16 * 17).convert('RGB').save(f, 'WEBP', lossless=True, method=6)


def one(acc, tok, k, e, again=False):
    from PIL import Image, ImageFilter
    m = Image.open(shot(e)).convert('RGBA')
    z = min(650 / m.width, 650 / m.height); m = m.resize((round(m.width * z), round(m.height * z)), Image.LANCZOS)
    s = Image.new('RGB', (768, 768), 'white'); s.paste(m, (384 - m.width // 2, 384 - m.height // 2), m)
    r = Image.open(REF).convert('RGB'); w, h = r.width // 3, r.height // 2
    i = 3 if k == 'waffle' else 5                                   # 본보기 = 와플(와플 차례엔 브로콜리)
    ref = r.crop((i % 3 * w, i // 3 * h, (i % 3 + 1) * w, (i // 3 + 1) * h)).resize((512, 512), Image.LANCZOS)
    slot = e['slot'] if e['slot'] != 'rice' or e['name'].endswith('밥') else 'side'      # 밥 자리에 놓는 국수·덮밥 아닌 것에는 밥알 말을 쓰지 않음
    more = NAT if slot == 'side' and e.get('nat') else MORE.get(slot, ''); more = HINT.get(k, '') + more; again = again or slot == 'snack' and e.get('dam', '').startswith(('one', 'img')); ims = lambda x: [x] if again else [x, ref]                # 다시 그릴 때는 본보기를 뺌(본보기 와플이 섞여 나오기도 해서). 한 개짜리 간식은 처음부터 뺌(젤리·롤케이크가 와플로 나옴)
    Q = P.replace(LIKE, '') if again else P
    try: a = tidy(ask(acc, tok, Q.format(more=more), ims(s)))
    except Gray: a = tidy(ask(acc, tok, P.format(more=more).replace(LIKE, ''), [s]))   # 본보기 없이 한 번 더
    if a[1] > DENSE.get(slot, .27):
        try:
            b = tidy(ask(acc, tok, Q.format(more=more + SIMPLE.get(slot, SIMPLE2)), ims(s.filter(ImageFilter.MedianFilter(9)) if slot == 'rice' else s)))
            if b[1] < a[1]: a = b
        except (Limit, Gray): pass
    return a


def unframe(g, sol=.8):
    """바깥 테두리에 닿은 빈 바닥(오목한 틈 = 양념·접시)을 바깥으로 터서 테두리 선을 한 겹 지움. 케이크·피자처럼 테두리가 음식 모양인 것에는 쓰지 않음"""
    import cv2, numpy as np
    from scipy import ndimage as nd
    T = 11; g = cv2.copyMakeBorder(g, 6, 6, 6, 6, cv2.BORDER_CONSTANT, value=255); ink = g < 150
    lab, n = nd.label(~ink); out = lab == lab[0, 0]; near = cv2.dilate(out.astype(np.uint8), np.ones((2 * T + 1,) * 2, np.uint8)) > 0
    area = np.bincount(lab.ravel()); bad = []
    for i in range(1, n + 1):
        if i == lab[0, 0] or area[i] < 150: continue
        r = lab == i
        if (r & near).sum() < 40: continue
        c = max(cv2.findContours(r.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)
        if area[i] / max(cv2.contourArea(cv2.convexHull(c)), 1) < sol: bad.append(i)
    if not bad: return g
    B = np.isin(lab, bad); keep = ~(out | B) & ~ink; far = nd.distance_transform_edt
    db, do = far(~B), far(~out); dk = far(~keep) if keep.any() else np.full(g.shape, 1e9)
    er = ink & (db < T) & (do < T) & (dk > np.maximum(db, do) + 1.5); h = g.copy(); h[cv2.dilate(er.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0] = 255
    k, _ = nd.label(h < 150); sz = np.bincount(k.ravel()); h[(sz[k] < 60) & (k > 0)] = 255
    return h


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--max', type=int, default=200); ap.add_argument('--ids', default='')
    ap.add_argument('--mark', nargs='+'); ap.add_argument('--unframe', default=''); ap.add_argument('--left', action='store_true')
    a = ap.parse_args()
    X = {k: v for k, v in J(os.path.join(M, 'index.json')).items() if v.get('slot')}; L = J(LOG, {})
    save = lambda: open(LOG, 'w', encoding='utf-8').write(json.dumps({k: L[k] for k in sorted(L)}, ensure_ascii=False, indent=0) + '\n')
    if a.mark:
        for s in a.mark:
            st, ids = s.split('=', 1)
            if st not in ('ok', 'redo', 'no', 'new'): sys.exit('ok·redo·no·new 가운데 하나: ' + s)
            for k in ids.split(','):
                if k not in X: sys.exit('없는 음식: ' + k)
                e = L.setdefault(k, {}); n = e.get('next'); n = n if n and n.get('try') else None; f, g = os.path.join(D, k + '.webp'), os.path.join(D, 'next', k + '.webp')
                if n and st == 'redo': n.update(state='redo', fail=0); continue
                if n and st == 'ok':
                    subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'trash.py'), os.path.relpath(f, ROOT), '--kind', 'replaced', '--why', '새 사진으로 다시 그린 도안으로 바꿈(016)'], check=True, stdout=subprocess.DEVNULL)
                    os.replace(g, f); e.update({x: n[x] for x in ('try', 'ink', 'src', 'date')}); e.pop('next'); e.pop('fail', None)
                elif st == 'no': n and (os.remove(g), e.update(src=n['src'], **{'try': n['try']})); e.pop('next', None)
                e.update(state=st)
                if st == 'redo': L[k]['fail'] = 0
        save(); print('적음'); return
    if a.unframe:
        import numpy as np
        from PIL import Image
        for s in a.unframe.split(','):
            k, _, n = s.partition(':'); o = L[k]['next'] if L[k].get('next', {}).get('try') else L[k]; f = os.path.join(D, '' if o is L[k] else 'next', k + '.webp'); g = np.array(Image.open(f).convert('L'))
            for _ in range(int(n or 1)): g = unframe(g)
            im, ink = tidy(Image.fromarray(g)); put(im, f); o.update(ink=ink, state='new'); o['try'] += 1; print('테두리 지움', k, ink)
        save(); return
    order = [k for k in J(os.path.join(D, 'order.json'), []) if k in X]; seen = set(order); order += [k for k in X if k not in seen]
    now = {k: src(X[k]) for k in order}
    def why(k):
        e = L.get(k); n = e and e.get('next')
        if wait(k, X[k]): return '새 사진 기다림' if not e or e.get('state') == 'redo' else ''
        if not e or 'state' not in e: return '처음'
        if e['state'] == 'no' and not e.get('try'): return ''
        if (n or e).get('src') != now[k]: return '사진 바뀜'
        return '다시' if (n or e).get('state') == 'redo' and (n or e).get('fail', 0) < TRIES else ''
    W = {k: why(k) for k in order}; todo = [k for k in order if W[k] in ('처음', '사진 바뀜', '다시')]
    todo.sort(key=lambda k: W[k] == '처음')                              # 다시 그릴 것 먼저
    if a.ids: todo = [k for k in a.ids.split(',') if k in X]
    print(f'남은 음식 {len(todo)}가지 / 모두 {len(X)}가지 —', ', '.join(f'{w} {sum(v == w for v in W.values())}' for w in ('사진 바뀜', '다시', '처음', '새 사진 기다림')), f'· 도안은 있지만 사진이 곧 바뀔 것 {sum(wait(k, X[k]) and not W[k] for k in order)}')
    if a.left: return
    acc, tok = os.environ.get('CF_ACCOUNT_ID', '').strip(), os.environ.get('CF_API_TOKEN', '').strip()
    if not acc or not tok: print('CF_ACCOUNT_ID·CF_API_TOKEN이 없음 — 쉬어 감'); return
    stop = []

    def run(k):
        if stop: return 0
        e = L.setdefault(k, {}); old = e.get('state') == 'ok'               # 쓰던 도안이 있으면 그대로 두고 새것은 next로
        o = e.setdefault('next', {}) if old else e; same = o.get('src') == now[k] and bool(o.get('try'))
        if not same: o.pop('fail', None)
        try:
            im, ink = one(acc, tok, k, X[k], same)
        except Limit as x:
            if not stop: print('오늘은 여기까지(사용량이 다 찼거나 열쇠 문제):', x)
            stop.append(1)
            if old and not o: e.pop('next')
            if 'state' not in e: L.pop(k, None)
            return 0
        except Exception as x:
            o.update(state='redo', src=now[k], fail=o.get('fail', 0) + 1) if old else (e.setdefault('state', 'redo'), e.update(fail=e.get('fail', 0) + 1, src=now[k]))
            print('실패', k, str(x)[:200]); return 0
        os.makedirs(os.path.join(D, 'next'), exist_ok=True); put(im, os.path.join(D, 'next' if old else '', k + '.webp'))
        o.update(state='new', ink=ink, src=now[k], date=time.strftime('%Y-%m-%d')); o['try'] = max(o.get('try', 0), e.get('try', 0)) + 1; o.pop('fail', None)
        print('그림', k, X[k]['name'], ink, '(쓰던 것은 그대로 둠)' if old else ''); return 1
    with ThreadPoolExecutor(3) as ex: n = sum(ex.map(run, todo[:a.max]))
    save(); print(f'{n}가지 그림')


if __name__ == '__main__': main()
