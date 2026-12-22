# 014 장면 칸 그림: <이름>-1·-2·-3.webp를 멈춘 그림(<이름>-c.webp)과 같은 자리로 잘라 <이름>-1-c… 를 만든다(2026-12-04).
# 내 말판은 누른 큰 칸에서 장면을 넘기므로, 크기가 같아야 그림이 커졌다 작아졌다 하지 않는다.
# 장면을 새로 넣으면 SCENES에 더하고 돌림: python3 014/tools/mkscene.py
# 그림 하나만: python3 014/tools/mkscene.py jada (이름을 안 쓰면 모두)
# 2026-12-22: 원본이 투명 그림이 된 뒤로 그냥 RGB로 바꾸면 투명한 곳의 찌꺼기 색(회색 조각)이 드러남(자다 1·2) → 흰 바탕에 얹어 재고, 칸 그림은 투명한 채로 자름
# 타요·내려요는 cut-intake.py(BOARD)가 칸 그림까지 만듦(2026-12-22)
import sys
import numpy as np
from PIL import Image
SCENES = ['sinda', 'beotda', 'yeolda', 'datda', 'ireoseoda', 'anda',
          'juda', 'ye', 'aniyo', 'eopseojida', 'sikkeureopda', 'deomeokda', 'geumanmeokda', 'hwajangsil', 'dowajuda', 'gada',
          'bakk', 'gongnori', 'jajeongeotada', 'kikbodeutada', 'swida', 'jada', 'gidarida', 'chupda', 'deopda', 'mateopda', 'otipgi', 'geumanmeokda-b', 'baegopeuda']   # 2026-12-04 장면 묶음
UP = {'masida': (0, 0, 512)}   # 윗몸 낱말(장면 원본은 멈춘 그림보다 크게 찍혀 있어 통째로), 옷을 회색으로 하는 pop()도 같이
_src = open('014/tools/mkcell.py', encoding='utf-8').read()
exec(_src.split('import sys,glob,os')[0])   # pop() 가져오기
_ns = {}; exec('UP=' + _src.split('UP=', 1)[1].split('}', 1)[0] + '}', _ns)
for b in ('jollida',): UP[b] = _ns['UP'][b]   # 멈춘 그림이 mkcell 윗몸 낱말인 장면은 같은 상자·회색 옷으로
GREY = {'dowajuda'}
NEW = set(SCENES[6:])   # 새 장면: 세 장 모두 들어가는 상자로 자르고 멈춘 그림 칸(-c)도 같은 상자로 다시 씀(손·공·문이 잘리지 않게)
def white(p):
    a = Image.open(p).convert('RGBA'); w = Image.new('RGBA', a.size, 'white'); w.alpha_composite(a); return w.convert('RGB')
def keep(p):   # 투명한 곳의 색도 흰색으로 — 줄일 때 가장자리에 찌꺼기 색이 번지지 않게
    a = Image.open(p).convert('RGBA'); w = white(p); w.putalpha(a.getchannel('A')); return w
def box(b):
    if b in UP: x, y, s = UP[b]; return (x, y, x + s, y + s)
    names = [b] + ([f'{b}-{i}' for i in (1, 2, 3)] if b in NEW else [])
    a = np.zeros((512, 512), bool)
    for n in names: a |= np.asarray(white(f'media/actions/{n}.webp')).min(2) < 235   # mkcell.py 온몸 낱말과 같은 셈
    ys, xs = np.where(a)
    s = min(512, max(xs.max() - xs.min(), ys.max() - ys.min()) + 20); cx = (xs.min() + xs.max()) // 2; cy = (ys.min() + ys.max()) // 2
    x = max(0, min(512 - s, cx - s // 2)); y = max(0, min(512 - s, cy - s // 2)); return (x, y, x + s, y + s)
for b in sys.argv[1:] or SCENES + list(UP):
    bx = box(b)
    for i in (1, 2, 3):
        c = (white if b in UP else keep)(f'media/actions/{b}-{i}.webp').crop(bx)
        if b in UP: c.resize((512, 512), Image.LANCZOS).save(f'media/actions/{b}-{i}-k.webp', quality=86); c = pop(c)   # 원래 색 판(-k)도
        c.resize((384, 384), Image.LANCZOS).save(f'media/actions/{b}-{i}-c.webp', quality=82)
    if b in NEW: keep(f'media/actions/{b}.webp').crop(bx).resize((384, 384), Image.LANCZOS).save(f'media/actions/{b}-c.webp', quality=82)
    print(b, [int(v) for v in bx], end=' | ')
    if b in GREY:   # 네모 묶음(회색 옷)에서도 쓰는 온몸 그림: 옷을 회색으로 한 -g(투명한 곳은 -c와 같게)
        for n in (b, f'{b}-1', f'{b}-2', f'{b}-3'):
            q = Image.open(f'media/actions/{n}-c.webp').convert('RGBA'); g = pop(white(f'media/actions/{n}-c.webp').resize((512, 512), Image.LANCZOS)).resize((384, 384), Image.LANCZOS)
            g.putalpha(q.getchannel('A')); g.save(f'media/actions/{n}-g.webp', quality=84)
