#!/usr/bin/env python3
"""흰 바탕을 투명하게(그 자리에서, 크기·자리는 그대로) — 2026-12-16 선생님: 그림의 흰 바탕을 모두 투명하게.

  python3 tools/white-bg.py 그림.webp [그림2.webp ...]     # 고쳐 씀(webp·png만 — jpg는 투명이 안 돼서 건너뜀)
  python3 tools/white-bg.py --check 그림.webp ...          # 고치지 않고 어두운 바탕에 얹은 미리보기 한 장(/tmp/white-bg-check.jpg)

가장자리에서 이어진 흰색(밝기 240↑·무채색)만 지움 → 그림 안 흰 신발·흰 컵·눈은 테두리선에 막혀 남음.
물체 둘레 2점은 흰 기를 빼고 반투명으로(어두운 바탕에서 흰 테두리가 안 보이게). 이미 투명한 그림은 건너뜀.
자르지 않음(장면 1·2·3처럼 같은 자리로 맞춘 그림이 어긋나지 않게). bing-cut.py는 빙 연필풍 원본 자르기용.
"""
import sys
from collections import deque
import numpy as np
from PIL import Image


def flood(free):
    H, W = free.shape; out = np.zeros_like(free); q = deque()
    for x in range(W):
        for y in (0, H - 1):
            if free[y, x] and not out[y, x]: out[y, x] = 1; q.append((y, x))
    for y in range(H):
        for x in (0, W - 1):
            if free[y, x] and not out[y, x]: out[y, x] = 1; q.append((y, x))
    while q:
        y, x = q.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < H and 0 <= nx < W and free[ny, nx] and not out[ny, nx]: out[ny, nx] = 1; q.append((ny, nx))
    return out.astype(bool)


def grow(m, n=1):
    for _ in range(n):
        g = m.copy(); g[1:] |= m[:-1]; g[:-1] |= m[1:]; g[:, 1:] |= m[:, :-1]; g[:, :-1] |= m[:, 1:]; m = g
    return m


def clear(im):
    a0 = np.asarray(im.convert('RGBA')).astype(float)
    if a0[..., 3].min() < 250: return None                       # 이미 투명
    rgb = a0[..., :3]; lo = rgb.min(2); hi = rgb.max(2)
    bg = flood((lo >= 240) & (hi - lo <= 14))
    if bg.mean() < 0.05: return None                              # 흰 바탕이 아님
    alpha = np.full(lo.shape, 255.)
    alpha[bg] = 0
    band = grow(bg, 2) & ~bg & (hi - lo <= 40)                    # 둘레의 섞인 점: 흰 기만큼 투명, 색은 흰 기를 뺀 색
    t = np.clip((255 - lo[band]) / 75., 0, 1)
    alpha[band] = np.maximum(t * 255, 0)
    keep = band & (alpha > 0)
    k = (alpha[keep] / 255.)[:, None]
    rgb[keep] = np.clip((rgb[keep] - (1 - k) * 255) / np.maximum(k, 1e-3), 0, 255)
    out = np.dstack([rgb, alpha]).astype(np.uint8)
    return Image.fromarray(out, 'RGBA')


def main(args):
    check = '--check' in args; files = [a for a in args if not a.startswith('--')]
    shots = []
    for f in files:
        if f.lower().endswith(('.jpg', '.jpeg')): print('건너뜀(jpg):', f); continue
        im = Image.open(f); out = clear(im)
        if out is None: print('그대로:', f); continue
        if check: shots.append((f, out)); continue
        out.save(f, 'WEBP', quality=90, method=6) if f.lower().endswith('.webp') else out.save(f, optimize=True)
        print('투명:', f)
    if check and shots:
        W = 6; S = 200; sh = Image.new('RGB', (W * S, ((len(shots) + W - 1) // W) * S), (60, 70, 80))
        for k, (f, o) in enumerate(shots):
            o = o.copy(); o.thumbnail((S - 8, S - 8)); sh.paste(o, ((k % W) * S + 4, (k // W) * S + 4), o)
        sh.save('/tmp/white-bg-check.jpg', quality=85); print('미리보기 /tmp/white-bg-check.jpg', len(shots))


if __name__ == '__main__':
    main(sys.argv[1:])
