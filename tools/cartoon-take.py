#!/usr/bin/env python3
"""선생님이 직접 그린(또는 받은) 그림을 사진 모음의 만화풍 그림으로 넣는다.

  python3 tools/cartoon-take.py --id eraser 그림.webp      # 대화에 붙인 그림 하나
  python3 tools/cartoon-take.py --inbox ../charum-inbox    # share-review.php '그림 올리기'로 올린 것 모두

흰 배경을 빼고(photo-cartoon.py의 cut_white) 긴 변 512로 media/photos/<id>/cartoon.webp에 저장,
photos.json의 files.cartoon과 cartoon-log.json을 고친다. --inbox면 넣은 파일을 charum-inbox에서 지운다(커밋은 직접).
끝나면 tools/media-index.py를 돌린다.
"""
import argparse, importlib.util, json, os, sys, time
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location('pc', os.path.join(ROOT, 'tools', 'photo-cartoon.py'))
pc = importlib.util.module_from_spec(spec); spec.loader.exec_module(pc)

ap = argparse.ArgumentParser()
ap.add_argument('--id'); ap.add_argument('file', nargs='?'); ap.add_argument('--inbox')
a = ap.parse_args()
jobs = []
if a.inbox:
    d = os.path.join(a.inbox, 'cartoon')
    for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if f.endswith('.webp'): jobs.append((f[:-5], os.path.join(d, f)))
elif a.id and a.file:
    jobs.append((a.id, a.file))
else:
    sys.exit('--id 와 그림 파일, 또는 --inbox 를 주세요')

pj = os.path.join(ROOT, 'media/photos/photos.json'); lj = os.path.join(ROOT, 'media/photos/cartoon-log.json')
data = json.load(open(pj)); P = {p['id']: p for p in data['photos']}
log = json.load(open(lj))
# 승인 전 대기함(charum-inbox pending/)의 사진이면 그쪽에 넣음(2026-12-10)
qj = os.path.join(a.inbox, 'pending', 'pending.json') if a.inbox else None
pend = json.load(open(qj)) if qj and os.path.exists(qj) else {'items': []}
Q = {p['id']: p for p in pend['items']}
for pid, path in jobs:
    if pid not in P and pid in Q:
        pc.cut_white(Image.open(path)).save(os.path.join(a.inbox, 'pending', pid, 'cartoon.webp'), 'WEBP', quality=88, method=6)
        Q[pid].setdefault('files', {})['cartoon'] = pid + '/cartoon.webp'
        print('넣음(대기함)', pid); os.remove(path); continue
    if pid not in P: print('없는 사진 id:', pid); continue
    out = pc.cut_white(Image.open(path))
    out.save(os.path.join(ROOT, 'media/photos', pid, 'cartoon.webp'), 'WEBP', quality=88, method=6)
    P[pid].setdefault('files', {})['cartoon'] = pid + '/cartoon.webp'
    log[pid] = {'done': time.strftime('%Y-%m-%d'), 'model': '선생님 그림'}
    print('넣음', pid, out.size)
    if a.inbox: os.remove(path)
json.dump(data, open(pj, 'w'), ensure_ascii=False, indent=1)
json.dump(log, open(lj, 'w'), ensure_ascii=False, indent=1)
if Q: json.dump(pend, open(qj, 'w'), ensure_ascii=False, indent=1)
