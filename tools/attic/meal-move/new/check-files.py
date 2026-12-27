#!/usr/bin/env python3
"""없는 파일 검사 — python3 tools/check-files.py
화면(html)과 급식 그림 목록(media/meal/index.json)이 가리키는 파일이 이 저장소에 다 있는지, 앱 주소에서 뺀 폴더를 화면이 부르지 않는지 본다. 하나라도 걸리면 끝 상태 1.
web_app의 파일(로고·글꼴·아이콘)은 옆 폴더에 web_app이 있을 때만 본다."""
import glob, json, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); H = 'https://shim-sung-hyun.github.io/'; bad = []; n = 0; OK = {'media/brand/charum-logo.png'}   # 없으면 앱이 다른 주소로 대신 씀
def need(root, rel, who):
    global n
    rel = re.split('[?#]', rel)[0]
    if not rel or rel in OK or '$' in rel: return
    n += 1
    if not os.path.exists(os.path.join(root, rel)): bad.append((rel, who))
    if root == R and rel.startswith(('media/meal/sheets/', 'media/archive/')): bad.append((rel + ' (앱 주소에서 뺀 폴더)', who))
W = os.path.join(R, '../web_app')
for f in glob.glob(R + '/**/*.html', recursive=True) + glob.glob(R + '/016/*.webmanifest'):
    t = open(f, encoding='utf-8').read(); w = os.path.relpath(f, R)
    for u in re.findall(re.escape(H) + r'([^\s\'"`<>()\\]+)', t):
        if u.startswith('charum-meal/'): need(R, u[12:], w)
        elif u.startswith('web_app/') and os.path.isdir(W): need(W, u[8:], w)
    for u in re.findall(r"MEAL \+ '([\w./-]+\.\w+)'", t): need(R, 'media/meal/' + u, w)
for k, e in json.load(open(R + '/media/meal/index.json', encoding='utf-8')).items():
    if e.get('slot'):
        for d in ['file', 'on'] + ['dish'] * (e['slot'] == 'side') + ['part'] * bool(e.get('part')): need(R, 'media/meal/' + (e.get(d) or f'{d}/{k}.webp (안 담음: tools/meal-food.py --refit new)'), 'meal/index.json')
for b in bad: print('  %s   ← %s' % b)
print(f'없는 파일 {len(bad)} (모두 {n}곳 확인)'); sys.exit(bool(bad))
