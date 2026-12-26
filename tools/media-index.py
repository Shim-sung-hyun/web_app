#!/usr/bin/env python3
"""차름 자료 전체 목록 만들기 — media/ 의 모든 그림·사진·소리를 media/catalog.json 하나로 (2026-11-22)

    python3 tools/media-index.py           # 목록을 다시 만듦(그림·소리를 넣거나 옮긴 뒤 꼭)
    python3 tools/media-index.py --check   # 목록이 낡았는지만 봄(목록에 없는 파일·없어진 파일) — 낡았으면 1을 돌려줌

- 손으로 쓰지 않는다. 폴더마다 이미 있는 목록(낱말 pics.json · 사진 photos.json · 동물 index.json · 무대 index.json·props.json ·
  보관함 list.json · 목소리 index.json)에서 이름을 모으고, 이름이 없으면 파일 이름(영어)을 media/synonyms.json 의 "en"으로 한글로.
- 한 줄 = 파일 하나: path(media/ 뒤) · names(찾을 이름들) · kind(그림·사진·배경·소품·선 그림·원본·글꼴) · style(그림풍) ·
  group(무리) · used_by(쓰는 앱 — 앱 html이 그 폴더 주소를 부르는지로) · archived(보관함이면 true).
- 목소리는 파일마다 적지 않고 묶음(voice/<묶음>)마다 한 줄 — 같은 말이 있는지는 find-media.py --say 가 이름(SHA-1)으로 봄.
- 목소리 글 목록 media/voice/texts.json(2026-12-09): 소리 파일 이름(문장 SHA-1 앞 16자리) → 그 소리가 읽는 문장.
  이름만으로는 글을 되살릴 수 없어서, 저장소의 앱·목록 글과 git 옛 기록에서 문장 후보를 모아 SHA-1이 맞는 것만 적음.
  한 번 찾은 글은 지우지 않고 남김(옛 기록이 없는 얕은 복제에서 돌려도 줄지 않게). 자료실(library.html)이 낱말로 찾을 때 씀.
- 파일이 아닌 그림(앱 코드로 그린 도형·퍼즐 조각 등)은 media/synonyms.json 의 "code" 에서 함께 올림.
찾기는 tools/find-media.py.
"""
import glob, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
M = os.path.join(ROOT, 'media')
OUT = os.path.join(M, 'catalog.json')
SYN = os.path.join(M, 'synonyms.json')
EXT = re.compile(r'\.(webp|jpe?g|png|gif|svg|mp3|wav|ogg|m4a|mp4|ttf|otf|woff2?)$', re.I)


def J(p, d=None):
    p = os.path.join(M, p)
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else d


syn = J('synonyms.json', {})
EN = syn.get('en', {})
try:   # 014 서술어 그림: 파일 이름(gada-l …)의 한글은 낱말표에서 — AI가 지은 이름이 '브러다'처럼 틀렸음(2026-12-23)
    with open(os.path.join(ROOT, '014', 'tools', 'learn-list.py'), encoding='utf-8') as f:
        for i, w, h in re.findall(r"\('([a-z]+)','([가-힣 ]+다)','([가-힣 ]+요)'", f.read()):
            v = EN.get(i, []); v = v if isinstance(v, list) else [v]; EN[i] = v + [x for x in (w, h) if x not in v]
except OSError: pass
PLACE = {k.split('/')[-1]: v.get('name', '') for k, v in (J('stage/index.json', {}) or {}).items()}
ROM = {}   # 로마자 파일 이름 → 한글(낱말·동물 목록에서): gom → 곰, tokki → 토끼
for d in ((J('words/pics.json', {}) or {}), ((J('animals/index.json', {}) or {}).get('pics') or {})):
    for name, f in d.items(): ROM.setdefault(os.path.splitext(f)[0].lower(), name)


def stem_names(stem):
    """파일 이름(영어)에서 찾을 이름 — 번호·-s·-sk 등 꼬리를 떼고 synonyms.json en으로 한글"""
    s = re.sub(r'(-s?\d+|-sk|-old|-big|-small|-s|-cartoon|-fly|-cling|_open|_yum)+$', '', stem.lower())
    s = re.sub(r'(?<=[a-z])\d$', '', s)   # cloud2 → cloud
    out = [s]
    for part in [s] + re.split(r'[-_]', s):
        if part in EN: out += EN[part] if isinstance(EN[part], list) else [EN[part]]
        if part in PLACE and PLACE[part]: out.append(PLACE[part])
        if part in ROM: out.append(ROM[part])
    return out


cat = {}


def put(path, names=(), kind='그림', style='', group='', extra=None):
    e = cat.setdefault(path, {'path': path, 'names': [], 'kind': kind, 'style': style, 'group': group})
    for n in names:
        if n and n not in e['names']: e['names'].append(n)
    if extra: e.update(extra)


# 낱말 그림
for name, f in (J('words/pics.json', {}) or {}).items():
    put('words/' + f, [name], '그림', '낱말 그림체(만화풍)', 'words')
# 동물 — 보관함에 같은 이름의 만화풍이 있으면 지금 것은 연필풍
cart = {os.path.basename(p) for p in glob.glob(os.path.join(M, 'archive', 'cartoon', 'animals', '*'))}
try:   # git 기록에서 '연필풍' 커밋이 손댄 동물 그림도 연필풍
    import subprocess
    log = subprocess.run(['git', 'log', '--format=@%s', '--name-only', '--', 'media/animals'], cwd=ROOT, capture_output=True, text=True).stdout
    pen = False
    for ln in log.splitlines():
        if ln.startswith('@'): pen = '연필풍' in ln
        elif pen and ln.strip(): cart.add(os.path.basename(ln.strip()))
except Exception: pass
for name, f in ((J('animals/index.json', {}) or {}).get('pics') or {}).items():
    put('animals/' + f, [name], '그림', '빙 연필풍' if f in cart else '낱말 그림체(만화풍)', 'animals')
# 사진 모음
ph = J('photos/photos.json', {}) or {}
clog = J('photos/cartoon-log.json', {}) or {}   # 만화풍 그림을 누가 그렸나(그림 당번 / 선생님)
for it in ph.get('photos', []):
    nm = [it.get('title', '')] + it.get('objects', []) + it.get('tags', []) + [it.get('category', '')]
    cstyle = '선생님 그림(사진을 만화풍으로)' if str(clog.get(it.get('id'), {}).get('model', '')).startswith('선생님') else '그림 당번(사진을 만화풍으로)'
    for k, f in (it.get('files') or {}).items():
        put('photos/' + f, nm, {'photo': '사진', 'art': '그림', 'line': '선 그림', 'cartoon': '그림'}.get(k, '사진'),
            {'photo': '실제 사진', 'art': '사진을 그림으로(일상 그림)', 'line': '색칠 도안', 'cartoon': cstyle}.get(k, ''), 'photos')
# 무대(지금) — 소품실 이름
for key, p in (J('stage/props.json', {}) or {}).items():
    put(f"stage/{p['place']}/items/{p['file']}.webp", [p.get('name', ''), p.get('kind', ''), p.get('placeName', '')] + stem_names(p['file']),
        '무대 소품', '빙 연필풍', 'stage', {'place': p.get('placeName', '')})
for key, v in (J('stage/index.json', {}) or {}).items():
    for b in v.get('bg', []):
        put(f'stage/{key}/{b}.jpg', [v.get('name', '') + ' 배경', v.get('name', ''), '배경'], '배경', '빙 연필풍', 'stage', {'place': v.get('name', '')})
for key, v in (J('stage/legacy/index.json', {}) or {}).items():
    for sub in ('items', 'front', 'far', 'skirt'):
        for f in v.get(sub, []):
            put(f'stage/legacy/{key}/{sub}/{f}.webp', stem_names(f) + [v.get('name', '')], '무대 소품', '옛 무대(덮개 방식)', 'stage-legacy', {'place': v.get('name', '')})
    for b in v.get('bg', []):
        put(f'stage/legacy/{key}/{b}.jpg', [v.get('name', '') + ' 배경', '배경'], '배경', '옛 무대(덮개 방식)', 'stage-legacy')
# 보관함
for e in (J('archive/list.json', []) or []):
    orig = e.get('from', '')
    nm = []
    base = os.path.basename(orig)
    for name, f in ((J('animals/index.json', {}) or {}).get('pics') or {}).items():
        if f == base: nm.append(name)
    nm += stem_names(os.path.splitext(base)[0])
    style = {'cartoon': '만화풍(바꾸기 전)', 'replaced': '다시 받기 전', 'unused': '안 쓰게 된 것'}.get(e.get('kind'), '')
    put('archive/' + e['file'], nm, '소리' if orig.endswith('.mp3') else '그림', style, 'archive', {'archived': True, 'why': e.get('why', '')[:120]})

STYLE = {  # 폴더마다 그림풍(목록이 없는 곳)
    'habitats/props/': ('소품', '만화풍(008·009 옛 서식지)'), 'habitats/game/': ('배경', '만화풍(008 옛 숨은 동물 찾기)'),
    'habitats/': ('배경', '만화풍(008·009 옛 서식지)'), 'play/feed/food/': ('그림', '낱말 그림체(만화풍)'),
    'play/feed/animal/': ('그림', '낱말 그림체(만화풍) — 입 벌린·먹는 동물'), 'play/body/': ('그림', '스티커 몸 그림'),
    'materials/inside/': ('그림', '속 보기(빙)'), 'materials/': ('사진', '물질 결·조각(빙 사진풍)'),
    'stage/nature/': ('원본', '받은 원본(손질용)'), 'animals/': ('그림', '낱말 그림체(만화풍)'),
    'photos/': ('사진', '실제 사진'), 'fonts/': ('글꼴', ''), 'brand/': ('그림', '차름 로고'), 'prompts/': ('그림', '빙에 같이 붙이는 그림풍 견본'),
    'words/': ('그림', '낱말 그림체(만화풍)'),
}
# 선생님들이 보낸 자료(2026-11-26 자료 기증) — media/contrib/list.json: [{file, names, kind, style, by(표시할 이름, 없으면 ''), made, tool, say, added}]
for e in (J('contrib/list.json', []) or []):
    ex = {k: e[k] for k in ('by', 'made', 'tool', 'say', 'added') if e.get(k)}
    put('contrib/' + e['file'], e.get('names', []), e.get('kind', '그림'), e.get('style', ''), 'contrib', ex)
# 010 물질 묶음 그림(materials/parts/<사진id>-<물체 차례>[-<물질>].jpg) — 물체 이름은 010 SCENES에서(2026-12-16 선생님: 체중계가 자료실에 안 보임)
MAT_KO = {'metal': '쇠', 'glass': '유리', 'plastic': '플라스틱', 'wood': '나무', 'leather': '가죽', 'rubber': '고무',
          'paper': '종이', 'cloth': '천', 'stone': '돌', 'ceramic': '도자기', 'fabric': '천'}
def scene_objects():
    """010/material-sort(-beta).html 의 SCENES → {'shoe-rack-2': ('체중계', '신발장')}"""
    out = {}
    for fn in ('010/material-sort.html', '010/material-sort-beta.html'):
        try: src = open(os.path.join(ROOT, fn), encoding='utf-8').read()
        except OSError: continue
        for m in re.finditer(r"\{id:'([\w-]+)',(?:src:[^,]*,)?t:'([^']*)'.*?,o:\[", src):
            SCN[m.group(1)] = m.group(2)
            i, depth, k, start = m.end(), 1, 0, None
            while i < len(src) and depth:
                ch = src[i]
                if ch == "'":
                    j = src.index("'", i + 1)
                    if depth == 2 and start is not None: out[f'{m.group(1)}-{k}'] = (src[i + 1:j], m.group(2)); k += 1; start = None
                    i = j
                elif ch == '[':
                    depth += 1
                    if depth == 2: start = i
                elif ch == ']': depth -= 1
                i += 1
    return out
SCN = {}   # 010 사진(장면) id → 제목
OBJ = scene_objects()
for fn in sorted(os.listdir(os.path.join(M, 'materials/parts'))) if os.path.isdir(os.path.join(M, 'materials/parts')) else []:
    mm = re.match(r'(.+?-\d+)(?:-(intro|[a-z]+))?\.(jpg|png|webp)$', fn)
    if not mm or mm.group(1) not in OBJ: continue
    obj, photo = OBJ[mm.group(1)]
    nm = [obj, photo, '물질'] + ([MAT_KO[mm.group(2)]] if mm.group(2) in MAT_KO else [])
    put('materials/parts/' + fn, nm, '그림', '물질 묶음 그림(010)', 'materials', {'part': mm.group(2) or ''})
# 급식 그림(016, meal/index.json — 2026-12-22)
for k, e in (J('meal/index.json', {}) or {}).items():
    put('meal/' + e['file'], [e['name'], *e.get('names', [])], '그림', '사진풍 급식(위에서 본 모습, 바탕 투명)', 'meal', {'part': e.get('kind', '')})
    for d, w in (('on', '식판에 담은 것'), ('part', '한 사람 몫만 덜어 담은 것'), ('dish', '특별반찬 그릇에 담은 것')):
        if e.get(d): put('meal/' + e[d], [e['name'], *e.get('names', [])], '그림', f'사진풍 급식({w})', 'meal', {'part': d})
for f in sorted(glob.glob(os.path.join(ROOT, 'media/meal/count/*.webp'))):   # 하나·서넛으로 놓은 모습(tools/meal-count.html)
    k, w = os.path.basename(f)[:-5].rsplit('-', 1); e = (J('meal/index.json', {}) or {}).get(k); e and put(f'meal/count/{os.path.basename(f)}', [e['name'], *e.get('names', [])], '그림', f"사진풍 급식({'하나만' if w == '1' else '서너 개'} 놓은 것)", 'meal', {'part': 'count'})
for d in ('food', 'part', 'line'):   # 다시 받아 바꾼 옛 급식 그림(보관함)도 같은 이름으로
    for f in sorted(glob.glob(os.path.join(ROOT, 'media/archive/replaced/meal', d, '*.webp'))):
        e = (J('meal/index.json', {}) or {}).get(os.path.basename(f)[:-5]); e and put(f'archive/replaced/meal/{d}/{os.path.basename(f)}', [e['name'], *e.get('names', [])], '그림', '색칠 도안(옛것)' if d == 'line' else '사진풍 급식(옛 그림, 가지런하고 꽉 참)', 'archive', {'part': d})
for k, e in (J('meal/line/list.json', {}) or {}).items():
    if e.get('try') and e.get('state') in ('new', 'ok'): put(f'meal/line/{k}.webp', [((J('meal/index.json', {}) or {}).get(k) or {}).get('name', k), '색칠 도안'], '그림', '색칠 도안(검은 선, 흰 바탕)', 'meal', {'part': 'line'})
for k, e in (J('meal/line/list.json', {}) or {}).items():
    if (e.get('next') or {}).get('try'): put(f'meal/line/next/{k}.webp', [((J('meal/index.json', {}) or {}).get(k) or {}).get('name', k), '색칠 도안'], '그림', '색칠 도안(새 사진으로 다시 그림, 아직 안 고름)', 'meal', {'part': 'line'})
for k, n in (J('meal/sauce/list.json', {}) or {}).items(): put(f'meal/sauce/{k}.webp', [n, '소스'], '그림', '사진풍 급식(소스 한 숟가락, 바탕 투명)', 'meal')
# 남은 파일 — 폴더 그림풍 + 파일 이름
for r, ds, fs in os.walk(M):
    rel_r = os.path.relpath(r, M).replace(os.sep, '/')
    if rel_r.startswith('voice') or rel_r.startswith('archive'): continue
    for f in fs:
        if not EXT.search(f): continue
        rel = (rel_r + '/' + f) if rel_r != '.' else f
        if rel in cat: continue
        k, st = next((v for p, v in sorted(STYLE.items(), key=lambda x: -len(x[0])) if rel.startswith(p)), ('그림', ''))
        if rel.startswith('animals/') and f in cart: st = '빙 연필풍'
        stem = os.path.splitext(f)[0]
        nm = stem_names(stem)
        m = re.match(r'stage/nature/([^/]+)/', rel)
        if m: nm.append(PLACE.get(m.group(1), ''))
        if rel.startswith('habitats/') and stem in PLACE: nm += [PLACE[stem], '배경']
        put(rel, nm, k, st, rel.split('/')[0])
# 목소리 묶음
for ij in sorted(glob.glob(os.path.join(M, 'voice', '*', 'index.json'))):
    d = os.path.basename(os.path.dirname(ij)); v = json.load(open(ij, encoding='utf-8'))
    ub = sorted({a for x in (v.get('used_by') or {}).values() for a in (x if isinstance(x, list) else [x])}) if isinstance(v.get('used_by'), dict) else []
    put(f'voice/{d}/', [d, str(v.get('voice', ''))], '소리 묶음', f"{v.get('voice', '')} 빠르기 {v.get('rate', '')}".strip(), 'voice',
        {'count': len(v.get('files', [])), 'used_by': ub})
# 코드로 그린 그림(파일 없음)
for c in syn.get('code', []):
    put('code:' + c['where'], c.get('names', []), '코드 그림', c.get('style', '앱 코드로 그림'), 'code', {'used_by': c.get('used_by', [])})

# 쓰는 앱 — 앱 html이 부르는 media 폴더(주소 꼴이 여러 가지라 폴더 단위로)
apps = sorted(glob.glob(os.path.join(ROOT, '[0-9][0-9][0-9]', '*.html')))
use = {}
for a in apps:
    app = os.path.basename(os.path.dirname(a)); s = open(a, encoding='utf-8', errors='ignore').read()
    for m in set(re.findall(r'media/([a-z0-9_-]+(?:/[a-z0-9_-]+){0,2})/', s)):
        use.setdefault(m, set()).add(app)
for e in cat.values():
    if 'used_by' in e or e['group'] in ('archive', 'code'): continue
    folders = [k for k in use if e['path'].startswith(k + '/')]
    e['used_by'] = sorted({a for k in folders for a in use[k]})

items = sorted((e for e in cat.values() if e['path'].startswith(('code:', 'voice/')) or os.path.exists(os.path.join(M, e['path']))),
               key=lambda e: e['path'])   # 차림표에만 있고 파일이 없는 것(옛 무대의 받지 못한 소품 등)은 뺌
for e in items:
    e['names'] = [n for n in e['names'] if n and n.strip()]

# 한글 이름이 없는 파일에 이름 붙이기(2026-12-16 선생님: 영어로 된 것도 한글로 찾게, 저절로)
#  ① 사진 모음 id(photos.json 제목) ② 010 물체·장면(SCENES) ③ synonyms.json "auto"(tools/name-fill.py가 Cloudflare AI로 채움)
PHT = {p['id']: p.get('title', '') for p in (J('photos/photos.json', {}) or {}).get('photos', [])}
AUTO = syn.get('auto', {})
SHT = {}   # 뭉치그림 원본(sheets/)은 그 폴더 list.json에 적은 쓰임을 이름으로
for f in glob.glob(os.path.join(M, '**', 'sheets', 'list.json'), recursive=True):
    d = os.path.relpath(os.path.dirname(f), M).replace(os.sep, '/')
    for x in json.load(open(f, encoding='utf-8')):
        if isinstance(x, dict) and x.get('file'): SHT[d + '/' + x['file']] = x.get('uses') or x.get('why') or ''
HAN = re.compile('[가-힣]')
for e in items:
    if e['group'] in ('voice', 'code') or e['kind'] == '소리' or any(HAN.search(n) for n in e['names']): continue
    stem = os.path.splitext(os.path.basename(e['path']))[0].lower()
    add = []
    m = re.search(r'photos/([a-z0-9-]+)/', e['path'])
    if m and PHT.get(m.group(1)): add.append(PHT[m.group(1)])
    base = stem
    while True:   # 날짜·old 꼬리를 떼고, 끝 조각을 하나씩 떼며 010 물체 → 장면 → 사진 모음 순으로 찾음
        b2 = re.sub(r'-(old\d*|\d{8}[a-z]?|intro)$', '', base)
        if b2 == base: break
        base = b2
    parts = base.split('-')
    for n in range(len(parts), 0, -1):
        k = '-'.join(parts[:n])
        if k in OBJ: add += [OBJ[k][0], OBJ[k][1]]; break
        if k in SCN or 'w-' + k in SCN: add.append(SCN.get(k) or SCN['w-' + k]); break
        if k in PHT and PHT[k]: add.append(PHT[k]); break
    if SHT.get(e['path']): add.append(SHT[e['path']])
    for k in (stem, base, (e['names'] or [''])[0]):
        v = AUTO.get(k)
        if v: add += v if isinstance(v, list) else [v]
    for p in parts:
        if p in MAT_KO: add.append(MAT_KO[p])
    e['names'] += [n for n in dict.fromkeys(add) if n and n not in e['names']]


def write():
    head = {'about': '차름 자료 전체 목록 — tools/media-index.py가 만듦(손으로 고치지 않음). 찾기: python3 tools/find-media.py 낱말',
            'count': len(items), 'base': 'https://shim-sung-hyun.github.io/web_app/media/'}
    with open(OUT, 'w', encoding='utf-8') as f:
        f.write('{\n' + ',\n'.join(f'"{k}": {json.dumps(v, ensure_ascii=False)}' for k, v in head.items()) + ',\n"items": [\n')
        f.write(',\n'.join(json.dumps(e, ensure_ascii=False) for e in items) + '\n]}\n')


def files_on_disk():
    out = set()
    for r, ds, fs in os.walk(M):
        rel_r = os.path.relpath(r, M).replace(os.sep, '/')
        if rel_r.startswith('voice'): continue
        for f in fs:
            if EXT.search(f): out.add((rel_r + '/' + f) if rel_r != '.' else f)
    return out


def voice_texts():
    """소리 파일 이름 → 문장. 앱 글·목록·git 옛 기록에서 후보를 모아 SHA-1이 맞는 것만"""
    import hashlib, subprocess
    out_p = os.path.join(M, 'voice', 'texts.json')
    old = (json.load(open(out_p, encoding='utf-8')).get('texts') or {}) if os.path.exists(out_p) else {}
    names = set()
    for ij in glob.glob(os.path.join(M, 'voice', '*', 'index.json')):
        names |= set(json.load(open(ij, encoding='utf-8')).get('files') or [])
    sh = lambda t: hashlib.sha1(t.encode('utf-8')).hexdigest()[:16]
    found = {h: t for h, t in old.items() if h in names}
    want = names - set(found)
    HAN = re.compile('[가-힣]')
    lit = re.compile(r"'((?:[^'\\\n]|\\.)*)'|\"((?:[^\"\\\n]|\\.)*)\"|`((?:[^`\\]|\\.)*)`")
    texts = []
    ls = subprocess.run(['git', 'ls-files'], cwd=ROOT, capture_output=True, text=True).stdout.split('\n')
    for f in ls:
        if not re.search(r'\.(html|js|json|txt|md|py)$', f) or re.match(r'media/(voice/[^/]+/index|catalog|.*photos)\.json$', f): continue
        try: texts.append(open(os.path.join(ROOT, f), encoding='utf-8').read())
        except Exception: pass
    log = subprocess.run(['git', 'log', '-p', '--no-color', '--format=', '--', '*.html', '*.js', '*.txt', '*.md', '*.json',
                          ':!media/voice/*/index.json', ':!media/catalog.json'], cwd=ROOT, capture_output=True, text=True, errors='ignore').stdout
    texts.append('\n'.join(l[1:] for l in log.split('\n') if l[:1] in '+-' and HAN.search(l)))
    def try_(t):
        t = t.strip()
        if t and HAN.search(t):
            h = sh(t)
            if h in want: found[h] = t; want.discard(h)
    for s in texts:
        if not want: break
        pieces = [next(g for g in m.groups() if g is not None) for m in lit.finditer(s)] + s.split('\n')
        for t in pieces:
            if not HAN.search(t): continue
            t = t.replace('\\"', '"').replace("\\'", "'")
            for part in re.split(r'\$\{[^}]*\}|<[^>]*>|\\n|\n|[|=\[\]{}`]', t) + re.split(r'\$\{[^}]*\}|<[^>]*>|\\n|\n|[|/=\[\]{}"\'`]', t):
                for q in (part, part.strip('"\'')):
                    try_(q)
                    sents = [x.strip() for x in re.split(r'(?<=[.!?,])\s+', q.strip()) if x.strip()]
                    for i in range(len(sents)):
                        for j in range(i + 1, min(len(sents), i + 4) + 1): try_(' '.join(sents[i:j]))
                    for w in re.findall('[가-힣]+', q):
                        for x in (w, w + '.', w + '?'): try_(x)
    for c in range(0xAC00, 0xD7A4):   # 한 글자 소리("가.")
        try_(chr(c)); try_(chr(c) + '.')
    SINO = ['', '일', '이', '삼', '사', '오', '육', '칠', '팔', '구']   # 005·006 수 조각(삼천·오백만 …)
    for d in range(1, 10):
        for u in ['천', '백', '십', '']:
            for g in ['', '만', '억', '조']:
                for e in ['', '.', ',', '?']: try_(('' if d == 1 and u else SINO[d]) + u + g + e)
    for g in ['만', '억', '조', '영']: try_(g)
    s4 = open(os.path.join(ROOT, '004', 'poem-recite.html'), encoding='utf-8').read() if os.path.exists(os.path.join(ROOT, '004', 'poem-recite.html')) else ''
    for key, ti, au, body in re.findall(r"(\w+):\{label:'[^']*',title:'([^']*)',author:'([^']*)',body:\[(.*?)\]", s4):   # 시: sha1("시|줄 번호|줄 글"), 0 제목·1 지은이·2부터 줄
        lines = re.findall(r"'((?:[^'\\]|\\.)*)'", body)
        for seq in ([ti, au] + [x for x in lines if x], [ti, au] + lines):
            for k, t in enumerate(seq):
                h = sh(f'{key}|{k}|{t}')
                if t and h in want: found[h] = t; want.discard(h)
    with open(out_p, 'w', encoding='utf-8') as f:
        f.write('{"about": "소리 파일 이름(문장 SHA-1 앞 16자리) → 그 소리가 읽는 문장. tools/media-index.py가 만듦(손으로 고치지 않음)",\n')
        f.write(f'"count": {len(found)}, "unknown": {len(want)},\n"texts": {{\n')
        f.write(',\n'.join(f'{json.dumps(h)}: {json.dumps(found[h], ensure_ascii=False)}' for h in sorted(found)) + '\n}}\n')
    return len(found), sorted(want)


if '--check' in sys.argv:
    old = json.load(open(OUT, encoding='utf-8')) if os.path.exists(OUT) else {'items': []}
    have = {e['path'] for e in old['items'] if not e['path'].startswith(('code:', 'voice/'))}
    disk = files_on_disk()
    new, gone = sorted(disk - have), sorted(have - disk)
    if new or gone:
        print(f'자료 목록이 낡았어요 — 목록에 없는 파일 {len(new)} · 없어진 파일 {len(gone)}. python3 tools/media-index.py 를 돌려 주세요.')
        for p in (new + gone)[:15]: print('  ', p)
        sys.exit(1)
    print('자료 목록 최신(목록에 없는 파일 0)')
    sys.exit()

write()
vt, vmiss = voice_texts()
print(f'media/voice/texts.json — 소리 {vt}개의 글 (글을 못 찾은 소리 {len(vmiss)})')
noname = [e['path'] for e in items if e['group'] not in ('voice', 'code') and e['kind'] != '소리' and not any(re.search('[가-힣]', n) for n in e['names'])]
print(f'media/catalog.json — {len(items)}줄 (한글 이름 없는 파일 {len(noname)})')
if noname and '-v' in sys.argv:
    for p in noname: print('  ', p)
