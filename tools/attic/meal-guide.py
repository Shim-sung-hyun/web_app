#!/usr/bin/env python3
"""급식 그림 '자리 그림' 만들기 (016, 2026-12-27 — 462번이 네 칸 모두 주사위 다섯 꼴로 나와서): 음식을 놓을 자리를 회색 덩어리로 대강 그린 한 장. 제미나이에 글과 함께 붙임
  python3 tools/meal-guide.py 462   → media/prompts/guide/016-462.png (칸마다 윤곽은 meal-prompt.py의 form()과 같은 차례·좌우)"""
import math, os, random, sys
from PIL import Image, ImageDraw, ImageFilter
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# 두툼한 쪽이 왼쪽일 때의 덩어리 자리(칸 가운데가 0,0) — (가로, 세로, 크기). 0 들쭉날쭉 가로 · 1 물방울 · 2 쉼표 · 3 구름 조각
C = [[(-.25, -.04, .17), (-.1, .1, .16), (-.22, .12, .13), (-.05, -.09, .15), (.1, .02, .14), (.2, .1, .1), (.27, -.02, .1)], [(-.22, -.12, .17), (-.05, -.15, .14), (-.18, .03, .16), (.0, -.01, .16), (.11, .08, .13), (.21, .02, .1), (.24, .15, .1)], [(-.23, -.07, .17), (-.24, .1, .14), (-.08, .05, .17), (.03, -.09, .14), (.14, -.02, .13), (.22, .08, .11), (.27, .18, .08)], [(-.27, -.02, .15), (-.13, -.12, .16), (.03, -.13, .15), (-.13, .08, .17), (.03, .02, .15), (.17, -.08, .13), (.29, -.03, .09)]]
def blob(d, x, y, r, s, rng, g):
    t0 = rng.random() * 6.28; sq = rng.uniform(.68, .95); a = rng.random() * 3.14; w = [rng.uniform(.86, 1.12) for _ in range(9)]; P = []
    for i in range(72):
        u = i / 72 * 9; j = int(u); q = u - j; q = q * q * (3 - 2 * q); k = r * (w[j] * (1 - q) + w[(j + 1) % 9] * q); t = t0 + i / 72 * 6.2832; px, py = k * math.cos(t), k * sq * math.sin(t); P.append((x + px * math.cos(a) - py * math.sin(a), y + px * math.sin(a) + py * math.cos(a)))
    d.polygon(P, fill=(g, g, g)); d.line(P + P[:2], fill=(g - 55,) * 3, width=max(2, s // 200), joint='curve')
for n in map(int, sys.argv[1:]):
    rng = random.Random(n); s = 1024; H = Image.new('RGB', (s, s), 'white'); d = ImageDraw.Draw(H); c = s // 2
    for i in range(4):
        left = (n + i // 2 + i) % 2; cx, cy = c * (i % 2) + c / 2, c * (i // 2) + c / 2; L = list(C[(n + i) % 4]); L = sorted(L, key=lambda q: q[2]) if rng.random() < .5 else rng.sample(L, len(L))
        for x, y, r in L: blob(d, cx + (x if left else -x) * c * .98, cy + y * c * .98, r * c * rng.uniform(.95, 1.12), s, rng, rng.choice((168, 182, 196, 208)))
    os.makedirs(R + '/media/prompts/guide', exist_ok=True); f = f'{R}/media/prompts/guide/016-{n}.png'; H.filter(ImageFilter.GaussianBlur(.8)).quantize(32).save(f, optimize=True); print(f, os.path.getsize(f))
