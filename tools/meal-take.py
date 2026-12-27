#!/usr/bin/env python3
"""받은 급식 그림 한 묶음을 앱에 넣기 (016, 2026-12-27) — 세션마다 손으로 하던 일을 네 단계로 묶음.
  python3 tools/meal-take.py open 받은.zip --dir 폴더     풀어서 01.png…로 이름 붙이고(폴더/z) 한눈에 볼 그림 v0.jpg…를 만듦 → 하나씩 봄(열두 장씩, 왼쪽부터)
  python3 tools/meal-take.py cut "1:532 2:531 …" --skip id,id --dir 폴더   그림 번호:장 번호(next.json). 뒤에서 돌릴 것(한 장에 1분, 메모리 6GB) — 둘씩 나란히. 기록 폴더/o1·o2
  python3 tools/meal-take.py look --dir 폴더             오린 것을 모아 봄(c0.jpg…). 잘린 것·그릇에 담긴 것·다른 음식이 있으면 그 id를 폴더/drop.txt에 적음
  python3 tools/meal-take.py put 폴더/reg.txt --dir 폴더 [--stiff id,id]   앱에 넣음: 그림 합치기 → 식판에 담기(--refit new) → 규칙·끝말(match.json) → say.json · ALIKE · meal-cost.js · meal-nutri.js → next.json에서 받은 장 지움
reg.txt 한 줄: id ¦ 설명(뒤에 '음식이에요'가 붙음. 예: 감자에 치즈를 얹어 구운) ¦ 눈으로 가르기 어려운 짝 id(ALIKE) ¦ 재료와 g(meal-cost.js에 있는 이름만) ¦ 영양이 비슷한 id[*배]
  이미 앱에 있던 그림을 바꾸는 것(next.json "again")은 reg.txt에 안 적음. put은 적기 전에 이름을 모두 살펴 틀린 것이 있으면 아무것도 바꾸지 않고 멈춤.
넣은 뒤: node tools/meal-cost.js · node tools/meal-nutri.js · node --max-old-space-size=1200 tools/meal-missing.js --who 넣은id들(새 그림에 붙는 이름을 한 줄도 빠짐없이 읽기 — 부탁해 둔 음식은 --changed에 안 나옴) · --changed · media-index.py · check-files.py"""
import datetime, glob, hashlib, json, os, re, shutil, subprocess, sys, zipfile
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P = lambda *a: os.path.join(R, *a); A = sys.argv[1:]
if len(A) < 2 or '--dir' not in A: sys.exit(__doc__)
def opt(k):
    if k not in A: return ''
    i = A.index(k); v = A[i + 1]; del A[i:i + 2]; return v
D = os.path.abspath(opt('--dir')); skip = {x for x in opt('--skip').split(',') if x}; stiff = [x for x in opt('--stiff').split(',') if x]; cmd = A[0]; os.makedirs(D, exist_ok=True)
J = lambda p: json.load(open(p, encoding='utf-8')); M = lambda *a: P('media/meal', *a)
def save(p, o):   # 들여쓰기와 끝줄을 원래대로
    r = open(p, encoding='utf-8').read(); n = re.match(r'[\[{]\n( *)', r); open(p, 'w', encoding='utf-8').write(json.dumps(o, ensure_ascii=False, indent=len(n[1]) if n else None) + ('\n' if r.endswith('\n') else ''))
def board(I, w, h, col, row, name, tag=None):
    from PIL import Image, ImageDraw
    for q in range(0, len(I), col * row):
        W = Image.new('RGB', (col * (w + 4), row * (h + 24)), (205, 212, 216)); d = ImageDraw.Draw(W)
        for j, (k, p) in enumerate(I[q:q + col * row]):
            im = Image.open(p).convert('RGBA'); im.thumbnail((w, h)); x, y = j % col * (w + 4), j // col * (h + 24); W.paste(im, (x + (w - im.width) // 2, y + (h - im.height) // 2), im); d.text((x + 4, y + h + 6), k, fill='black')
        W.save(f'{D}/{name}{q // (col * row)}.jpg', quality=88); print(f'{D}/{name}{q // (col * row)}.jpg')
def lane(l): return f'{D}/lane{l}'
if cmd == 'open':
    os.makedirs(D + '/z', exist_ok=True); n = 0; z = zipfile.ZipFile(A[1])
    for i in z.infolist():
        b = i.filename.split('/')[-1]
        if i.is_dir() or '__MACOSX' in i.filename or b.startswith('.') or not re.search(r'\.(png|jpe?g|webp)$', b, re.I): continue
        n += 1; open(f'{D}/z/{n:02d}.png', 'wb').write(z.read(i))
    print(n, '장'); board([(os.path.basename(f)[:2], f) for f in sorted(glob.glob(D + '/z/*.png'))], 436, 436, 4, 3, 'v')
elif cmd == 'cut':
    T = {s['n']: s['pieces'] for s in J(M('next.json'))['sheets']}; mp = {int(a): int(b) for a, b in (x.split(':') for x in A[1].split())}; assert len(set(mp.values())) == len(mp), '같은 장이 두 번'; bad = [n for n in mp.values() if n not in T]; assert not bad, ('부탁한 장이 아님', bad)
    json.dump({'map': mp, 'skip': sorted(skip)}, open(D + '/map.json', 'w')); shutil.copy(M('next.json'), D + '/next-old.json'); L = {'1': [], '2': []}
    for i, (f, n) in enumerate(mp.items()): L['12'[i % 2]].append((f, ','.join('-' if p['id'] in skip else p['id'] + '=' + p['name'] + ('::' + p['kind'] if p['kind'] != 'side' else '') for p in T[n])))
    pr = []
    for l in '12':
        B = lane(l); shutil.rmtree(B, ignore_errors=True); shutil.copytree(P('tools'), B + '/tools', ignore=shutil.ignore_patterns('__pycache__')); shutil.copytree(P('016/sketch'), B + '/016/sketch'); [os.makedirs(f'{B}/media/meal/{x}') for x in ('food', 'sheets')]
        for f in ('index', 'match', 'count'): shutil.copy(M(f + '.json'), B + '/media/meal/')
        open(B + '/media/meal/sheets/list.json', 'w').write('[]')
        sh = '\n'.join(f"for t in 1 2 3; do '{sys.executable}' tools/meal-food.py {D}/z/{f:02d}.png --cells 2x2 --kind side --later '--names={v}' && break; [ $t = 3 ] && echo '못 함 {f}'; sleep 5; done" for f, v in L[l]) + f"\necho '끝 {l}'"
        pr.append(subprocess.Popen(['bash', '-c', ('sleep 20\n' if l == '2' else '') + sh], cwd=B, stdout=open(f'{D}/o{l}', 'w'), stderr=subprocess.STDOUT))
    [p.wait() for p in pr]; o = open(D + '/o1').read() + open(D + '/o2').read(); print('오린 것', len(re.findall(r'\(\d+, \d+\)', o)), *re.findall('못 함.*|끝 .', o))
elif cmd == 'look':
    I = [(os.path.basename(f)[:-5], f) for l in '12' for f in sorted(glob.glob(lane(l) + '/media/meal/food/*.webp'))]; print(len(I)); board(I, 196, 180, 9, 6, 'c')
elif cmd == 'put':
    m = J(D + '/map.json'); skip |= set(m['skip']); drop = set(open(D + '/drop.txt').read().split()) if os.path.exists(D + '/drop.txt') else set(); X = J(M('index.json')); old = set(X)
    PC = {p['id']: p for s in J(D + '/next-old.json')['sheets'] if s['n'] in m['map'].values() for p in s['pieces'] if p['id'] not in skip | drop}
    G = [[y.strip() for y in x.split('¦')] for x in open(A[1], encoding='utf-8').read().split('\n') if x.strip() and not x.startswith('#')]; G = [g for g in G if g[0] in PC]; new = {g[0] for g in G}
    c = open(P('tools/meal-cost.js'), encoding='utf-8').read(); ing = set(re.findall(r'(?m)^(?:const LIVE = `)?([가-힣]+) 0[12] ', c)) | set(re.findall(r'([가-힣]+) \d+', re.search(r'const FIX = `([^`]*)`', c)[1])) | set('소고기 소양지 소갈비 닭고기 달걀 우유 돼지앞다리 돼지목살 돼지갈비 돼지삼겹살'.split()); err = [('reg.txt에 없음', k) for k in PC if k not in new and k not in old]
    for g in G:
        err += [('칸 수', g[0])] if len(g) != 5 else [('재료', g[0], w) for w in re.findall('[가-힣]+', g[3]) if w not in ing] + ([('영양', g[0], g[4])] if g[4].split('*')[0] not in old else []) + ([('짝', g[0], g[2])] if g[2] not in old | new else [])
    F = {}
    for l in '12':
        for f in glob.glob(lane(l) + '/media/meal/food/*.webp'): F.setdefault(os.path.basename(f)[:-5], (l, f))
    err += [('못 오림', k) for k in PC if k not in F]; lk = lambda s: json.loads(s.strip().rstrip(',')) if s.strip().startswith('["') else None; T = open(M('match.json'), encoding='utf-8').read().split('\n')
    try: json.loads('\n'.join(T))
    except Exception as e: err.append(('match.json', str(e)))
    if err: print(*err, sep='\n'); sys.exit('바꾼 것 없음 — 위를 고친 뒤 다시')
    Y = {l: J(lane(l) + '/media/meal/index.json') for l in '12'}; SL = J(M('sheets/list.json')); n = 0
    for l in '12':
        for e in J(lane(l) + '/media/meal/sheets/list.json'):
            f0 = f = e['file']; i = 1
            while any(x['file'] == f and x['why'] != e['why'] for x in SL): i += 1; f = f0.replace('.webp', f'-{i}.webp')
            shutil.copy(f'{lane(l)}/media/meal/sheets/{f0}', M('sheets', f)); e['file'] = f; SL = [x for x in SL if x['file'] != f] + [e]
    lst = P('media/archive/list.json'); at = open(lst, encoding='utf-8').read(); ar = []; day = str((datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=9)).date())
    for k in PC:
        l, f = F[k]
        if k in old and os.path.exists(M('food', k + '.webp')):   # 바꾸는 그림은 보관함으로
            o = open(M('food', k + '.webp'), 'rb').read(); q = 1; g = P(f'media/archive/replaced/meal/food/{k}.webp'); os.makedirs(os.path.dirname(g), exist_ok=True)
            while os.path.exists(g): q += 1; g = P(f'media/archive/replaced/meal/food/{k}-{q}.webp')
            open(g, 'wb').write(o); n += 1; ar.append(json.dumps({'file': os.path.relpath(g, P('media/archive')), 'from': f'media/meal/food/{k}.webp', 'kind': 'replaced', 'date': day, 'why': '이상하던 그림을 새 그림으로 다시 받음', 'source': 'meal-take.py', 'sha': hashlib.sha1(o).hexdigest()}, ensure_ascii=False))
        shutil.copy(f, M('food', k + '.webp')); X[k] = {**{a: b for a, b in Y[l][k].items() if a not in ('stiff', 'part', 'on')}}
    if ar: at = at.rstrip()[:-1].rstrip() + ',\n' + ',\n'.join(ar) + '\n]\n'; json.loads(at); open(lst, 'w', encoding='utf-8').write(at)
    for k in stiff: X[k]['stiff'] = 1
    save(M('index.json'), X); save(M('sheets/list.json'), SL)
    def tag(k, name):
        r = [i for i, s in enumerate(T) if s.strip().startswith('["') and len(e := lk(s) or []) == 4 and e[0] == name]; assert len(r) == 1, ('끝말', name); e = lk(T[r[0]]); e[3] = (e[3] + ' ' + k).strip(); T[r[0]] = re.match(r'\s*', T[r[0]])[0] + json.dumps(e, ensure_ascii=False) + (',' if T[r[0]].rstrip().endswith(',') else '')
    for g in G: [tag(g[0], w) for w in (PC[g[0]].get('ends') or '').split()]
    i = next(i for i, s in enumerate(T) if '"rules"' in s); T[i + 1:i + 1] = [json.dumps([g[0], PC[g[0]]['rule']], ensure_ascii=False) + ',' for g in G if PC[g[0]].get('rule')]; t = '\n'.join(T); json.loads(t); open(M('match.json'), 'w', encoding='utf-8').write(t)
    s = J(M('say.json')); s.update({PC[g[0]]['name']: g[1] for g in G}); save(M('say.json'), s)
    h = P('016/today-meal.html'); H = open(h, encoding='utf-8').read(); a = H.index('ALIKE = ['); b = H.index(']', a); Z = H[a:b]
    for g in G:
        q = [x for x in re.finditer(r"'([a-z0-9 -]+)'", Z) if g[2] in x[1].split()]; Z = Z[:q[0].start(1)] + g[0] + ' ' + Z[q[0].start(1):] if q else Z.rstrip() + f", '{g[2]} {g[0]}'"
    open(h, 'w', encoding='utf-8').write(H[:a] + Z + H[b:])
    def ins(p, k, o): s = open(p, encoding='utf-8').read(); assert s.count(k) == 1; open(p, 'w', encoding='utf-8').write(s.replace(k, '\n' + o + k))
    w = [g[0] + '=' + g[4] for g in G]
    if G: ins(P('tools/meal-cost.js'), '\nyeondubu-salad: 두부60', '\n'.join(g[0] + ': ' + g[3] for g in G)); ins(P('tools/meal-nutri.js'), '\nyeondubu-salad=salad*1.3', '\n'.join(' '.join(w[i:i + 9]) for i in range(0, len(w), 9)))
    N = J(M('next.json')); N['sheets'] = [s for s in N['sheets'] if s['n'] not in m['map'].values()]; json.dump(N, open(M('next.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('넣음', len(PC), '새 음식', len(G), '옛 그림 보관', n, '뺀 것', sorted(skip | drop)); subprocess.run([sys.executable, P('tools/meal-food.py'), '--refit', ','.join(PC)], check=True)
    print('꼭 읽기(부탁할 때 이미 이어져 --changed에는 안 나옴):\nnode --max-old-space-size=1200 tools/meal-missing.js --who ' + ','.join(g[0] for g in G))
