#!/usr/bin/env python3
"""급식 그림 자동 그리기 시험 (016 오늘 뭐먹?, 2026-12-24 선생님) — 아직 시험만, 앱에 저절로 넣지 않음

media/meal/next.json(받을 그림)에서 영어 설명 "en"이 있는 음식을 Cloudflare Workers AI(색칠 당번과 같은 FLUX.2 klein)로 그려
media/meal/draft/<id>-a.webp(글만) · <id>-b.webp(우리 그림 하나를 사진 느낌 본보기로)에 둔다. 사람이 보고 고른 것만 tools/meal-food.py로 넣는다.
  CF_ACCOUNT_ID=... CF_API_TOKEN=... python3 tools/meal-draw.py [--ids a,b] [--max 4]
"""
import argparse, importlib.util, json, os
from PIL import Image

H = os.path.dirname(os.path.abspath(__file__)); M = os.path.join(os.path.dirname(H), 'media', 'meal'); D = os.path.join(M, 'draft')
s = importlib.util.spec_from_file_location('line', os.path.join(H, 'meal-line.py')); L = importlib.util.module_from_spec(s); s.loader.exec_module(L)
P = ('Photorealistic food photo, viewed straight from above, on a pure white background with no shadow. {en} '
     'Only the food: no plate, no bowl, no tray, no hands, no text. Natural, slightly uneven home-style school lunch food, soft daylight.')
Q = ' Match the photo style, lighting and camera angle of image 1, but draw the food described here, not the food in image 1.'

if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('--ids', default=''); a.add_argument('--max', type=int, default=4); q = a.parse_args()
    N = json.load(open(os.path.join(M, 'next.json'), encoding='utf-8')); ps = [p for p in [x for sh in N['sheets'] for x in sh['pieces']] + N.get('trial', []) if p.get('en')]
    ids = [x for x in q.ids.split(',') if x]; ps = [p for p in ps if (p['id'] in ids if ids else not os.path.exists(os.path.join(D, p['id'] + '-a.webp')))][:q.max]
    acc, tok = os.environ['CF_ACCOUNT_ID'], os.environ['CF_API_TOKEN']; os.makedirs(D, exist_ok=True)
    for p in ps:
        for k in 'ab':
            ims = []
            if k == 'b':
                r = Image.open(os.path.join(M, 'food', p.get('like', 'kimchi') + '.webp')).convert('RGBA'); w = Image.new('RGBA', r.size, 'white'); w.alpha_composite(r); ims = [w.convert('RGB')]
            try: L.ask(acc, tok, P.format(en=p['en']) + (Q if ims else ''), ims).convert('RGB').save(os.path.join(D, f"{p['id']}-{k}.webp"), quality=90); print(p['id'], k, '그림')
            except L.Limit as e: print('오늘 몫이 참:', str(e)[:120]); raise SystemExit(0)
            except Exception as e: print(p['id'], k, '못 그림', str(e)[:200])
