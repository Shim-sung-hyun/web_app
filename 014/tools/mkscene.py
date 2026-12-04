# 014 장면 칸 그림: <이름>-1·-2·-3.webp를 멈춘 그림(<이름>-c.webp)과 같은 자리로 잘라 <이름>-1-c… 를 만든다(2026-12-04).
# 내 말판은 누른 큰 칸에서 장면을 넘기므로, 크기가 같아야 그림이 커졌다 작아졌다 하지 않는다.
# 장면을 새로 넣으면 SCENES에 더하고 돌림: python3 014/tools/mkscene.py
import numpy as np
from PIL import Image
SCENES = ['tada', 'naerida', 'sinda', 'beotda', 'yeolda', 'datda', 'ireoseoda', 'anda']
UP = {'masida': (0, 0, 512)}   # 윗몸 낱말(장면 원본은 멈춘 그림보다 크게 찍혀 있어 통째로), 옷을 회색으로 하는 pop()도 같이
exec(open('014/tools/mkcell.py', encoding='utf-8').read().split('import sys,glob,os')[0])   # pop() 가져오기
def box(b):
    if b in UP: x, y, s = UP[b]; return (x, y, x + s, y + s)
    im = Image.open(f'media/actions/{b}.webp').convert('RGB')   # mkcell.py 온몸 낱말과 같은 셈
    a = np.asarray(im).min(2) < 235; ys, xs = np.where(a)
    s = min(512, max(xs.max() - xs.min(), ys.max() - ys.min()) + 20); cx = (xs.min() + xs.max()) // 2; cy = (ys.min() + ys.max()) // 2
    x = max(0, min(512 - s, cx - s // 2)); y = max(0, min(512 - s, cy - s // 2)); return (x, y, x + s, y + s)
for b in SCENES + list(UP):
    bx = box(b)
    for i in (1, 2, 3):
        c = Image.open(f'media/actions/{b}-{i}.webp').convert('RGB').crop(bx)
        if b in UP: c = pop(c)
        c.resize((384, 384), Image.LANCZOS).save(f'media/actions/{b}-{i}-c.webp', quality=82)
    print(b, bx, end=' | ')
