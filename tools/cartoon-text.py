#!/usr/bin/env python3
"""만화풍 그림의 뭉개진 글자 고치기 (2026-12-07)

그림 모델(그림 당번)은 작은 한글을 잘 못 그린다. 뭉개진 자리를 둘레 색으로 덮고 바른 글자를 다시 쓴다.
  python3 tools/cartoon-text.py --id parking-sign --box 27,56,142,74 --text "협조부탁드립니다" --color 2b3a6b
  python3 tools/cartoon-text.py --id manhole --circle 250,250,40 --text "오수" --color 5a3d2e --emboss
  --file 그림 파일(기본 media/photos/<id>/cartoon.webp) · --fill 덮을 색(기본: 자리 둘레 색의 가운데 값)
  --nofill 덮지 않고 글자만(빛깔이 고르지 않은 바탕 — 수영모 위 흰 글자, 2026-12-12 010) · --size 글자 크기(기본: 자리에 꽉 차게) · --emboss 새긴 글자처럼(밝은 테두리) · --stroke 글자 테두리 색 · --check 바꾸지 않고 /tmp에 미리보기
글꼴: 나눔휴먼 Bold(media/fonts/malgil/nh-700.woff2, 자주 쓰는 2,350자) — fonttools·brotli 필요(pip install fonttools brotli).
고친 것은 media/photos/cartoon-log.json의 그 사진 줄 "text"에 남는다(그림 당번이 --redo로 다시 그리면 다시 고쳐야 함).
"""
import argparse, json, os, statistics, tempfile
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WOFF = os.path.join(ROOT, 'media', 'fonts', 'malgil', 'nh-700.woff2')
LOG = os.path.join(ROOT, 'media', 'photos', 'cartoon-log.json')


def font_path():
    out = os.path.join(tempfile.gettempdir(), 'charum-nh-700.ttf')
    if not os.path.exists(out):
        from fontTools.ttLib import TTFont
        f = TTFont(WOFF); f.flavor = None; f.save(out)
    return out


def hexrgb(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--id'); ap.add_argument('--file')
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument('--box', help='x0,y0,x1,y1'); g.add_argument('--circle', help='cx,cy,r')
    g.add_argument('--poly', help='x,y,x,y,… 기운 자리(덮기는 다각형, 글자는 그 안의 가운데)')
    ap.add_argument('--text', required=True); ap.add_argument('--color', default='222222')
    ap.add_argument('--fill'); ap.add_argument('--nofill', action='store_true'); ap.add_argument('--size', type=int); ap.add_argument('--emboss', action='store_true')
    ap.add_argument('--stroke', help='글자 테두리 색(예: 3a2a1a)'); ap.add_argument('--check', action='store_true')
    a = ap.parse_args()
    path = a.file or os.path.join(ROOT, 'media', 'photos', a.id, 'cartoon.webp')
    im = Image.open(path).convert('RGBA'); px = im.load()
    poly = None
    if a.poly:
        v = list(map(int, a.poly.split(','))); poly = list(zip(v[::2], v[1::2]))
        xs, ys = [p[0] for p in poly], [p[1] for p in poly]
        a.box = f'{min(xs)},{min(ys)},{max(xs)},{max(ys)}'
    if a.box:
        x0, y0, x1, y1 = map(int, a.box.split(','))
        ring = [(x, y) for x in range(x0, x1) for y in (y0 - 2, y1 + 1)] + [(x, y) for y in range(y0, y1) for x in (x0 - 2, x1 + 1)]
    else:
        cx, cy, r = map(int, a.circle.split(',')); x0, y0, x1, y1 = cx - r, cy - r, cx + r, cy + r
        import math
        ring = [(int(cx + (r + 2) * math.cos(t / 30)), int(cy + (r + 2) * math.sin(t / 30))) for t in range(189)]
    if a.fill:
        fill = hexrgb(a.fill)
    else:
        cs = [px[x, y][:3] for x, y in ring if 0 <= x < im.width and 0 <= y < im.height and px[x, y][3] > 200]
        fill = tuple(int(statistics.median(c[i] for c in cs)) for i in range(3))
    d = ImageDraw.Draw(im)
    if a.nofill: pass
    elif poly: d.polygon(poly, fill=fill + (255,))
    elif a.box: d.rectangle((x0, y0, x1, y1), fill=fill + (255,))
    else: d.ellipse((x0, y0, x1, y1), fill=fill + (255,))
    w, h = x1 - x0, y1 - y0
    size = a.size or 4
    if not a.size:
        while True:
            f = ImageFont.truetype(font_path(), size + 1); b = d.textbbox((0, 0), a.text, font=f)
            lim = (w * 0.6, h * 0.6) if poly else (w * 0.92, h * 0.86) if a.box else (w * 0.66, h * 0.5)
            if b[2] - b[0] > lim[0] or b[3] - b[1] > lim[1]: break
            size += 1
    f = ImageFont.truetype(font_path(), size)
    c = ((x0 + x1) / 2, (y0 + y1) / 2); col = hexrgb(a.color)
    if a.emboss:
        lite = tuple(min(255, v + 60) for v in fill)
        d.text((c[0] + 1, c[1] + 1), a.text, font=f, fill=lite + (255,), anchor='mm')
    if a.stroke: d.text(c, a.text, font=f, fill=col + (255,), anchor='mm', stroke_width=max(1, size // 12), stroke_fill=hexrgb(a.stroke) + (255,))
    else: d.text(c, a.text, font=f, fill=col + (255,), anchor='mm')
    if a.check:
        out = os.path.join(tempfile.gettempdir(), 'cartoon-text-check.png'); im.save(out); print('미리보기', out); return
    im.save(path, 'WEBP', quality=90, method=6)
    if a.id and os.path.exists(LOG):
        log = json.load(open(LOG, encoding='utf-8')); r = log.setdefault(a.id, {})
        r.setdefault('text', []); r['text'].append(a.text)
        json.dump(log, open(LOG, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('고침', path, a.text, '크기', size)


if __name__ == '__main__':
    main()
