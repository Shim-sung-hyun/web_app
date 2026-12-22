#!/usr/bin/env python3
"""사진 모음 → 만화풍 그림 (그림 당번, 2026-12-07)

media/photos/photos.json 가운데 만화풍 그림(files.cartoon)이 없는 사진을 골라
Cloudflare Workers AI(FLUX.2 klein)로 그림체 본보기(tools/photo-cartoon-style.jpg)와 같은 만화풍으로 다시 그린다.
→ media/photos/<id>/cartoon.webp (바탕 투명, 긴 쪽 512) + photos.json files.cartoon.

GitHub Actions(.github/workflows/photo-cartoon.yml)가 몇 시간마다 저절로 돌린다. 손으로 돌릴 때:
  CF_ACCOUNT_ID=... CF_API_TOKEN=... python3 tools/photo-cartoon.py [--max 4] [--id glue-stick] [--redo]
승인 전 사진(비공개 charum-inbox의 pending/)도 같은 방법으로 그린다(2026-12-10, charum-inbox의 Actions가 돌림):
  python3 tools/photo-cartoon.py --list ../charum-inbox/pending/pending.json
--redo-file(기본 media/photos/cartoon-redo.json)에 적힌 id는 있는 그림도 다시 그리고, 그린 id는 그 목록에서 지운다
(사진 나눔 승인 화면의 '그림 고치기'가 적음).
그날 Cloudflare 무료 사용량이 다 차면 멈추고, 다음 차례에 남은 것부터 잇는다.
한 사진이 세 번 실패하면 건너뛴다(기록 media/photos/cartoon-log.json, 다시 하려면 --redo 또는 기록에서 그 줄을 지움).
"""
import argparse, base64, io, json, os, sys, time, urllib.request, urllib.error, uuid
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PH = os.path.join(ROOT, 'media', 'photos')
LIST = os.path.join(PH, 'photos.json')
LOG = os.path.join(PH, 'cartoon-log.json')
STYLE = os.path.join(ROOT, 'tools', 'photo-cartoon-style.jpg')
MODEL = '@cf/black-forest-labs/flux-2-klein-4b'
TRIES = 3

PROMPT = ("Image 1 is a real photo. Image 2 shows the drawing style to copy. "
          "Redraw the main subject of image 1 ({name}) as ONE cartoon illustration in exactly the style of image 2: "
          "hand-drawn dark brown-black outlines of even weight, soft natural colors with gentle hand-painted shading, "
          "a friendly simple storybook look. Keep the real shape, proportions, colors and parts of the subject from image 1 "
          "so it is easy to recognise. Show the whole subject, centered, nothing cut off. "
          "Plain pure white background, no scenery, no table, no floor, no shadow, no frame, no added text. "
          "Do not copy the flowers, snail, log or bee from image 2 — only their drawing style. "
          "Draw nothing that is not in image 1. Do not add faces, eyes or smiles to objects. "
          "Keep the real outline of the object: do not add holes or change its silhouette.")


def jpg_bytes(im, side=768):
    im = im.convert('RGB'); im.thumbnail((side, side))
    b = io.BytesIO(); im.save(b, 'JPEG', quality=90); return b.getvalue()


def multipart(fields, files):
    bd = uuid.uuid4().hex; out = io.BytesIO()
    for k, v in fields.items():
        out.write(f'--{bd}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
    for k, (fn, data) in files.items():
        out.write(f'--{bd}\r\nContent-Disposition: form-data; name="{k}"; filename="{fn}"\r\nContent-Type: image/jpeg\r\n\r\n'.encode())
        out.write(data); out.write(b'\r\n')
    out.write(f'--{bd}--\r\n'.encode())
    return out.getvalue(), f'multipart/form-data; boundary={bd}'


class Limit(Exception):
    pass


def draw(acc, tok, photo, name):
    body, ctype = multipart({'prompt': PROMPT.format(name=name), 'width': '768', 'height': '768'},
                            {'input_image_0': ('photo.jpg', jpg_bytes(photo)),
                             'input_image_1': ('style.jpg', open(STYLE, 'rb').read())})
    req = urllib.request.Request(f'https://api.cloudflare.com/client/v4/accounts/{acc}/ai/run/{MODEL}', data=body,
                                 headers={'Authorization': f'Bearer {tok}', 'Content-Type': ctype}, method='POST')
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            j = json.loads(r.read())
    except urllib.error.HTTPError as e:
        txt = e.read().decode('utf-8', 'replace')
        if e.code == 429 or 'neuron' in txt.lower() or 'daily' in txt.lower():
            raise Limit(txt[:300])
        if e.code in (401, 403):
            sys.exit(f'Cloudflare 열쇠가 맞지 않아요({e.code}): {txt[:300]}')
        raise RuntimeError(f'{e.code} {txt[:300]}')
    img = (j.get('result') or {}).get('image') or j.get('image')
    if not img:
        raise RuntimeError('응답에 그림이 없음: ' + json.dumps(j)[:300])
    return Image.open(io.BytesIO(base64.b64decode(img)))


def cut_white(im, thresh=28):
    """가장자리에서 이어진 흰 바탕만 투명하게(물건 안의 흰 부분은 남김)."""
    rgb = im.convert('RGB'); w, h = rgb.size
    mark = rgb.copy()
    for x, y in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1), (w // 2, 0), (w // 2, h - 1), (0, h // 2), (w - 1, h // 2)]:
        if sum(mark.getpixel((x, y))) > 3 * (255 - thresh):
            ImageDraw.floodfill(mark, (x, y), (255, 0, 255), thresh=thresh)
    a = Image.new('L', (w, h), 255); px = mark.load(); pa = a.load()
    for yy in range(h):
        for xx in range(w):
            if px[xx, yy] == (255, 0, 255):
                pa[xx, yy] = 0
    out = rgb.convert('RGBA'); out.putalpha(a)
    box = a.getbbox()
    if box:
        p = 12; out = out.crop((max(0, box[0] - p), max(0, box[1] - p), min(w, box[2] + p), min(h, box[3] + p)))
    out.thumbnail((512, 512), Image.LANCZOS)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--max', type=int, default=int(os.environ.get('MAX') or 8))
    ap.add_argument('--id', action='append', help='이 사진만(여러 번 또는 쉼표로)')
    ap.add_argument('--redo', action='store_true', help='이미 있거나 세 번 실패한 것도 다시')
    ap.add_argument('--list', default=LIST, help='목록 파일(사진 모음 photos.json 또는 대기함 pending.json) — 사진·그림은 그 옆 폴더')
    ap.add_argument('--redo-file', default=None, help='다시 그릴 id 목록(json 배열)')
    a = ap.parse_args()
    if a.id: a.id = [x.strip() for s in a.id for x in s.split(',') if x.strip()]
    acc, tok = os.environ.get('CF_ACCOUNT_ID', '').strip(), os.environ.get('CF_API_TOKEN', '').strip()
    if not acc or not tok:
        print('CF_ACCOUNT_ID·CF_API_TOKEN이 아직 없어요(GitHub 저장소 Settings → Secrets) — 쉬어 감'); return
    lst = os.path.abspath(a.list); ph = os.path.dirname(lst)
    logf = os.path.join(ph, 'cartoon-log.json')
    redof = a.redo_file or os.path.join(ph, 'cartoon-redo.json')
    redo = set(json.load(open(redof, encoding='utf-8'))) if os.path.exists(redof) else set()
    d = json.load(open(lst, encoding='utf-8'))
    items = d['photos'] if 'photos' in d else d['items']
    log = json.load(open(logf, encoding='utf-8')) if os.path.exists(logf) else {}
    todo = []
    for p in items:
        if not p.get('files', {}).get('photo'): continue          # 그림만 나눈 사진(사진 없음)
        if p.get('rights', {}).get('license'): continue             # 남이 찍은 무료 사진(CC BY)은 우리 그림으로 바꾸지 않음
        if a.id and p['id'] not in a.id: continue
        again = a.redo or p['id'] in redo
        if not again and (p.get('files', {}).get('cartoon') or log.get(p['id'], {}).get('tries', 0) >= TRIES): continue
        todo.append(p)
    todo.sort(key=lambda p: p['id'] not in redo)                   # 고쳐 달라는 것 먼저
    print(f'그릴 사진 {len(todo)}장, 이번에 많아야 {a.max}장')
    done = 0
    for p in todo[:a.max]:
        name = p['id'].replace('-', ' ').rstrip('0123456789 ')
        if p.get('objects'): name += f' (Korean: {p["objects"][0]})'
        try:
            out = cut_white(draw(acc, tok, Image.open(os.path.join(ph, p['files']['photo'])), name))
        except Limit as e:
            print('오늘 Cloudflare 사용량이 다 찼어요 — 다음 차례에 이어서:', e); break
        except Exception as e:
            r = log.setdefault(p['id'], {}); r['tries'] = r.get('tries', 0) + 1; r['error'] = str(e)[:200]; r['date'] = time.strftime('%Y-%m-%d')
            print('실패', p['id'], e); continue
        out.save(os.path.join(ph, p['id'], 'cartoon.webp'), 'WEBP', quality=88, method=6)
        p.setdefault('files', {})['cartoon'] = p['id'] + '/cartoon.webp'
        log[p['id']] = {'done': time.strftime('%Y-%m-%d'), 'model': MODEL}
        redo.discard(p['id'])
        done += 1; print('그림', p['id'])
    json.dump(d, open(lst, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump(log, open(logf, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    if os.path.exists(redof):
        if redo: json.dump(sorted(redo), open(redof, 'w', encoding='utf-8'), ensure_ascii=False)
        else: os.remove(redof)
    print(f'이번에 {done}장 그림')


if __name__ == '__main__':
    main()
