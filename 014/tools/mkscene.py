# 014 장면 칸 그림: <이름>-1·-2·-3.webp를 멈춘 그림(<이름>-c.webp)과 같은 자리로 잘라 <이름>-1-c… 를 만든다(2026-12-04).
# 내 말판은 누른 큰 칸에서 장면을 넘기므로, 크기가 같아야 그림이 커졌다 작아졌다 하지 않는다.
# 장면을 새로 넣으면 SCENES에 더하고 돌림: python3 014/tools/mkscene.py
import numpy as np
from PIL import Image
SCENES = ['tada', 'naerida', 'sinda', 'beotda', 'yeolda', 'datda', 'ireoseoda', 'anda']
UP = {}   # masida(윗몸)는 멈춘 그림 옷이 회색이라 색이 맞지 않음 — 내 말판에 마셔요 칸이 생기면 그때 mkcell의 pop()을 함께 씀
def box(b):
    if b in UP: x, y, s = UP[b]; return (x, y, x + s, y + s)
    im = Image.open(f'media/actions/{b}.webp').convert('RGB')   # mkcell.py 온몸 낱말과 같은 셈
    a = np.asarray(im).min(2) < 235; ys, xs = np.where(a)
    s = min(512, max(xs.max() - xs.min(), ys.max() - ys.min()) + 20); cx = (xs.min() + xs.max()) // 2; cy = (ys.min() + ys.max()) // 2
    x = max(0, min(512 - s, cx - s // 2)); y = max(0, min(512 - s, cy - s // 2)); return (x, y, x + s, y + s)
for b in SCENES + list(UP):
    bx = box(b)
    for i in (1, 2, 3):
        Image.open(f'media/actions/{b}-{i}.webp').convert('RGB').crop(bx).resize((384, 384), Image.LANCZOS).save(f'media/actions/{b}-{i}-c.webp', quality=82)
    print(b, bx, end=' | ')
