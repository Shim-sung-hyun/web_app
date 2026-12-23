"""소스 한 숟가락 그림(투명 바탕 한 장) → media/meal/sauce/이름.webp (016 오늘 뭐먹?)
쓰기: python3 tools/meal-sauce.py 원본 --cells 3x2 --names ssamjang=쌈장,cho-gochujang=초고추장,…
조각마다 로고를 지우고 오려, 밑에 닿은 그늘을 얇게 넣고 폭 240으로 줄임. 이름은 sauce/list.json에. 원본은 sheets/에 보관(tools/meal-food.py와 같은 짜임)"""
import argparse, datetime, importlib.util, json, os
import numpy as np
from PIL import Image, ImageFilter
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); M = os.path.join(R, 'media/meal')
s = importlib.util.spec_from_file_location('mf', os.path.join(R, 'tools/meal-food.py')); mf = importlib.util.module_from_spec(s); s.loader.exec_module(mf)
p = argparse.ArgumentParser(); p.add_argument('src'); p.add_argument('--cells', default='3x2'); p.add_argument('--names', required=True); a = p.parse_args()
im = Image.open(a.src).convert('RGBA'); A = np.asarray(im).astype(np.float32); c, al = mf.unlogo(A[..., :3], A[..., 3] / 255)
nx, ny = map(int, a.cells.split('x')); H, W = al.shape; O = os.path.join(M, 'sauce'); os.makedirs(O, exist_ok=True)
L = os.path.join(O, 'list.json'); D = json.load(open(L)) if os.path.exists(L) else {}; ks = []
for n, q in enumerate(a.names.split(',')):
    k, name = q.split('='); y, x = divmod(n, nx); b = slice(y * H // ny, (y + 1) * H // ny), slice(x * W // nx, (x + 1) * W // nx)
    f = mf.cut_alpha(c[b], al[b]); f = f.resize((224, round(f.height * 224 / f.width)), Image.LANCZOS)
    z = Image.new('RGBA', (240, f.height + 16)); sh = Image.new('L', z.size); sh.paste(f.getchannel('A').point(lambda v: v * .5), (10, 11)); dark = Image.new('RGBA', z.size, (25, 18, 10, 255)); dark.putalpha(sh.filter(ImageFilter.GaussianBlur(3.2)))
    z.alpha_composite(dark); z.alpha_composite(f, (7, 6)); z.save(os.path.join(O, k + '.webp'), quality=90, method=6); D[k] = name; ks.append(k); print(k, name, z.size)
json.dump(D, open(L, 'w'), ensure_ascii=False, indent=1)
S = os.path.join(M, 'sheets'); t = datetime.date.today(); fn = f'sauce-{ks[0]}-{t:%Y%m%d}.webp'; im.save(os.path.join(S, fn), quality=92, method=6); lp = os.path.join(S, 'list.json')
B = [x for x in json.load(open(lp, encoding='utf-8')) if x['file'] != fn] + [{'file': fn, 'why': '받은 원본: ' + ' · '.join(D[k] for k in ks), 'date': str(t), 'until': str(t + datetime.timedelta(days=183)), 'size': [W, H]}]
json.dump(B, open(lp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print('원본', fn)
