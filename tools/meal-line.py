#!/usr/bin/env python3
"""급식 그림 → 색칠 도안 (016 오늘 뭐먹?, Cloudflare FLUX.2 klein, 2026-12-24 시험)

색칠 도안 묶음 그림(media/prompts/color-sheets/color-N.jpg, 가로 셋 세로 둘)을 한 칸씩 잘라
검은 선만 있는 도안으로 바꿔 --out 폴더에 넣는다. 두 가지로 그려 견줌: a = 글만, b = 글 + 그림체 본보기(제미나이로 받은 도안 한 칸).
  CF_ACCOUNT_ID=... CF_API_TOKEN=... python3 tools/meal-line.py 116 --names "napa kimchi|..." --out 폴더
열쇠는 GitHub 비밀 칸에만 있어 .github/workflows/meal-line.yml이 돌린다.
"""
import argparse, base64, io, json, os, sys, urllib.request, urllib.error, uuid
from concurrent.futures import ThreadPoolExecutor
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL = '@cf/black-forest-labs/flux-2-klein-4b'
REF = os.path.join(ROOT, 'media', 'meal', 'sheets', 'color-116-20261224.webp')
P = ("Turn the food in image 1 ({name}) into a black and white coloring book page. "
     "Clean bold black outlines of even thickness on a pure white background. Only lines: no color, no gray, no shading, "
     "no hatching, no solid black areas. Every line is closed so each area can be colored in. "
     "Keep the same food, the same shape, the same arrangement and the same position as image 1. "
     "Simplify: large clear areas, fewer and bigger pieces, leave out sesame seeds, chili flakes and tiny texture. "
     "Realistic shape of the real food, not cute, no face, no plate, no text.")
S = " Copy only the line drawing style of image 2, not its food."


def cell(path, i):
    im = Image.open(path).convert('RGB'); w, h = im.width // 3, im.height // 2
    x, y = i % 3 * w, i // 3 * h
    return im.crop((x, y, x + w, y + h)).resize((768, 768), Image.LANCZOS)


def jpg(im):
    b = io.BytesIO(); im.save(b, 'JPEG', quality=92); return b.getvalue()


def draw(acc, tok, prompt, ims):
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
        raise RuntimeError(f'{e.code} ' + e.read().decode('utf-8', 'replace')[:300])
    return Image.open(io.BytesIO(base64.b64decode((j.get('result') or j)['image'])))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('sheet'); ap.add_argument('--names', required=True); ap.add_argument('--out', required=True)
    a = ap.parse_args()
    acc, tok = os.environ.get('CF_ACCOUNT_ID', '').strip(), os.environ.get('CF_API_TOKEN', '').strip()
    if not acc or not tok: sys.exit('CF_ACCOUNT_ID·CF_API_TOKEN이 없음')
    os.makedirs(a.out, exist_ok=True)
    src = os.path.join(ROOT, 'media', 'prompts', 'color-sheets', f'color-{a.sheet}.jpg')

    def one(t):
        i, name, k = t
        ims = [cell(src, i)] + ([cell(REF, 3 if i == 5 else 5)] if k == 'b' else [])   # 본보기 = 와플(와플 차례엔 브로콜리)
        try:
            draw(acc, tok, P.format(name=name) + (S if k == 'b' else ''), ims).convert('L').save(os.path.join(a.out, f'{a.sheet}-{i + 1}{k}.webp'), quality=92)
            print('그림', i + 1, k, name); return 1
        except Exception as e:
            print('실패', i + 1, k, name, e); return 0
    with ThreadPoolExecutor(3) as ex:
        n = sum(ex.map(one, [(i, x.strip(), k) for i, x in enumerate(a.names.split('|')) for k in 'ab']))
    if not n: sys.exit('한 장도 못 그림')


main()
