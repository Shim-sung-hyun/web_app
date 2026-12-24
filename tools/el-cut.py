#!/usr/bin/env python3
"""ElevenLabs로 받은 목소리(한 장에 여러 줄)를 줄마다 잘라 media/voice/elevenlabs-roger/에 넣기 (2026-12-03, 007에서 씀)

  python3 tools/el-cut.py 받은.zip [더.zip …] --list media/prompts/VOICE-007-elevenlabs.txt --app 007
      [--plan media/voice/elevenlabs-roger/007-plan.json] [--pack elevenlabs-roger] [--only 03,07] [--dry] [--review 폴더] [--no-hear]

 받는 쪽(선생님): 복사 화면의 장(■ 07장 …)을 붙여 만들고, mp3를 장 번호 폴더(07/ 또는 07장/)에 넣어 zip으로.
   한 장을 두 번 만들어 넣어도 됨(둘 중 줄마다 더 잘 들리는 쪽을 고름). 폴더 이름이 숫자가 아니면 ■ 이름에 그 글이 든 장(예: 잠자리).
 하는 일
   1. 쉼으로 조각을 나눔(조각 수가 줄 수와 맞을 때까지 쉼 길이를 바꿔 봄)
   2. 음성 인식(faster-whisper small)으로 조각마다 들은 글을 얻음 — 없으면 pip install faster-whisper(처음에 모델을 받음)
   3. 줄 맞추기: 조각 수가 맞으면 순서대로, 순서대로가 아주 안 맞을 때만 글로 맞춤(숨·흥얼 조각 버림, 붙어 나온 두 줄은 가운데 조용한 곳에서 나눔)
      한 글자 장은 인식이 못 하므로 조각 수가 맞으면 늘 순서대로
   4. 앞 0.08초·뒤 0.15초 여유를 두고 44.1kHz 한 채널 mp3로 저장(이름 = 앱 말 SHA-1 앞 16자리), index.json files·used_by 고침
      다른 앱이 먼저 넣은 같은 이름 파일은 덮어쓰지 않고 used_by에 앱만 더함
   5. --plan의 map: 요청 글 → keys(같은 소리로 저장할 앱 말들). splice가 있으면(먹이 주기) "잘" 녹음의 "○○가 ○○을"에 "맛있게"·"냠냠" 끝말을 이어 만듦
      (voice_splice.py, 2026-12-23 — 발음 기호로 자리를 찾아 자르고, 이은 뒤 스스로 재서 깨끗하지 않으면 넣지 않고 '살펴볼 줄'에)
   6. --review 폴더에 귀로 확인할 것: 의심되는 줄 모음 · 이어 만든 문장 모음 · 한 글자를 낱말 속에서(낱말 → 글자 차례로) mp3
 --no-hear: 음성 인식 없이(faster-whisper를 못 깔 때, 2026-12-05 014) 조각 수가 줄 수와 맞으면 순서대로. 조각이 많으면 0.25초보다
   짧은 조각을 버리지 않고 바로 뒤 조각에 붙임('아빠·아파요'의 '아'처럼 첫 글자가 쉼으로 떨어져 나온 것일 수 있음 — 014 '아파요'→'파요').
   맞지 않는 장은 넣지 않고 알림. 한 장을 두 번 받았으면 첫 녹음을 씀.
 빠진 소리 점검(늘, 2026-12-05): 쓴 녹음마다 크기 -40dB 넘는 말소리가 어느 줄에도 들지 않으면 '살펴볼 줄'에 '빠진 소리 ○초'로 알림.
 다 넣은 뒤 python3 tools/media-index.py. 자세한 사정은 007 README '목소리를 ElevenLabs Roger로'.
"""
import argparse, difflib, hashlib, json, os, re, subprocess, sys, tempfile, unicodedata, wave, zipfile
import numpy as np

SR = 44100
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'media/voice/elevenlabs-roger')
h16 = lambda t: hashlib.sha1(t.encode()).hexdigest()[:16]
norm = lambda s: re.sub(r'[^가-힣0-9]', '', (s or '').replace('-', ''))
sim = lambda a, b: difflib.SequenceMatcher(None, norm(a), norm(b)).ratio()

def read_list(path):
    """복사 화면 글 → {장 번호(두 자리) 또는 이름: [줄…]} (맨 앞 [말투] 태그는 뺌)"""
    cards, name, body, inside = {}, None, [], False
    for ln in open(path, encoding='utf-8').read().split('\n'):
        if ln.startswith('■'): name = ln[1:].strip(); continue
        if ln.strip().startswith('▼'): inside, body = True, []; continue
        if ln.strip().startswith('▲') and inside:
            inside = False; lines = [re.sub(r'^\[[^\]]*\]\s*', '', x).strip() for x in body if x.strip()]
            m = re.match(r'(\d+)', name or ''); cards[('%02d' % int(m.group(1))) if m else (name or '?')] = lines
            continue
        if inside: body.append(ln)
    return cards

def env(a, ms=10):
    h = max(1, int(SR * ms / 1000)); return np.sqrt(np.convolve(a * a, np.ones(h) / h, 'same'))

def segments(a, N):
    db = 20 * np.log10(env(a) + 1e-9); thr = db.max() - 42; quiet = db < thr; n = len(a)
    idx = np.flatnonzero(np.diff(quiet.astype(np.int8))); edges = [0] + list(idx + 1) + [n]
    runs = [(s, t) for s, t in zip(edges[:-1], edges[1:]) if quiet[s]]
    best = None
    for ms in np.arange(.10, .90, .01):
        segs, prev = [], 0
        for s, t in runs:
            if (t - s) / SR >= ms and s > 0 and t < n: segs.append((prev, s)); prev = t
        segs.append((prev, n))
        segs = [(s, t) for s, t in segs if np.any(db[s:t] > thr + 6) and (t - s) / SR > .12]
        if len(segs) == N: return segs
        if best is None or abs(len(segs) - N) < abs(len(best) - N): best = segs
    return best

def merge_short(segs, N, short=.25):
    """조각이 줄보다 많으면 가장 짧은 조각(0.25초 아래)을 바로 뒤 조각에 붙임 — 버리지 않음(첫 글자가 떨어져 나온 것일 수 있음)"""
    segs = list(segs)
    while len(segs) > N:
        i = min(range(len(segs)), key=lambda k: segs[k][1] - segs[k][0])
        if (segs[i][1] - segs[i][0]) / SR >= short: break
        j = i + 1 if i + 1 < len(segs) else i - 1; a, b = sorted((i, j))
        segs[a:b + 1] = [(segs[a][0], segs[b][1])]
    return segs

def uncovered(a, use, db_min=-40, pre=.08, post=.15):
    """고른 줄(앞 0.08초·뒤 0.15초 여유 포함) 밖에 남은 말소리 덩어리 [(시작초, 끝초)] — 처음 고른 줄과 마지막 줄 사이만 봄"""
    if not use: return []
    fr = SR // 100; e = env(a)[::fr]; db = 20 * np.log10(e / e.max() + 1e-12); cov = np.zeros(len(db), bool)
    for s, t in use: cov[max(0, (s - int(pre * SR)) // fr):(t + int(post * SR)) // fr + 1] = True
    lo, hi = use[0][0] // fr, use[-1][1] // fr; v = np.flatnonzero((db > db_min) & ~cov); v = v[(v > lo) & (v < hi)]
    if not len(v): return []
    return [(r[0] / 100, (r[-1] + 1) / 100) for r in np.split(v, np.flatnonzero(np.diff(v) > 3) + 1) if len(r) >= 3]

def align(rows, lines):
    """글로 맞춤(DP): 조각=줄 / 조각 버림 / 조각=두 줄. 돌려줌 {줄 번호: (how, 조각 번호)}, 비용"""
    n, m, INF = len(rows), len(lines), 1e9
    D = [[INF] * (m + 1) for _ in range(n + 1)]; B = {}; D[0][0] = 0
    for i in range(n + 1):
        for j in range(m + 1):
            c = D[i][j]
            if c >= INF: continue
            if i < n and c + .7 < D[i + 1][j]: D[i + 1][j] = c + .7; B[(i + 1, j)] = ('skip', i, j)
            if j < m and c + 1 < D[i][j + 1]: D[i][j + 1] = c + 1; B[(i, j + 1)] = ('miss', i, j)
            if i < n and j < m:
                v = c + 1 - sim(rows[i]['heard'], lines[j])
                if v < D[i + 1][j + 1]: D[i + 1][j + 1] = v; B[(i + 1, j + 1)] = ('one', i, j)
            if i < n and j + 1 < m:
                v = c + 1.3 - sim(rows[i]['heard'], lines[j] + lines[j + 1])
                if v < D[i + 1][j + 2]: D[i + 1][j + 2] = v; B[(i + 1, j + 2)] = ('two', i, j)
    out, i, j = {}, n, m
    while (i, j) != (0, 0):
        k, pi, pj = B[(i, j)]
        if k == 'one': out[pj] = ('one', pi)
        elif k == 'two': out[pj] = ('two0', pi); out[pj + 1] = ('two1', pi)
        i, j = pi, pj
    return out, D[n][m]

def quiet_split(a, s, e):
    x = a[s:e]; en = env(x); i0, i1 = int(len(x) * .25), int(len(x) * .75); k = i0 + int(np.argmin(en[i0:i1]))
    return (s, s + k), (s + k, e)

def to_f32(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()

def save_mp3(x, path):
    pk = np.max(np.abs(x)); x = x / pk * .89 if pk > 0 else x
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-b:a', '128k', path], input=x.astype(np.float32).tobytes(), check=True)

def clip(a, s, e):
    s = max(0, s - int(.08 * SR)); e = min(len(a), e + int(.15 * SR)); x = a[s:e].copy(); f = int(.01 * SR)
    x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f); return x

def main():
    ap = argparse.ArgumentParser(description='ElevenLabs 목소리 장을 줄마다 잘라 넣기')
    ap.add_argument('zips', nargs='+'); ap.add_argument('--list', required=True); ap.add_argument('--app', required=True)
    ap.add_argument('--plan'); ap.add_argument('--only'); ap.add_argument('--dry', action='store_true'); ap.add_argument('--review')
    ap.add_argument('--no-hear', action='store_true', help='음성 인식 없이 순서대로(짧은 조각은 뒤 조각에 붙임)')
    ap.add_argument('--pack', default='elevenlabs-roger', help='넣을 묶음 폴더(media/voice/아래). 014 학생 목소리는 elevenlabs-014-f / elevenlabs-014-m')
    o = ap.parse_args()
    global OUT; OUT = os.path.join(ROOT, 'media/voice', o.pack); os.makedirs(OUT, exist_ok=True)
    if not os.path.exists(os.path.join(OUT, 'index.json')): json.dump({'files': [], 'used_by': {}}, open(os.path.join(OUT, 'index.json'), 'w', encoding='utf-8'))
    cards = read_list(o.list)
    plan = json.load(open(o.plan, encoding='utf-8')) if o.plan else {'map': {}}
    MAP = plan.get('map', {})
    work = tempfile.mkdtemp(prefix='el-cut-')
    takes = {}   # 장 → [mp3 경로…]
    for z in o.zips:
        d = os.path.join(work, 'z%d' % len(os.listdir(work))); os.makedirs(d)
        with zipfile.ZipFile(z) as zf:   # 맥에서 만든 zip은 한글 이름이 cp437로 읽힘 → utf-8로 되돌림
            for info in zf.infolist():
                nm = info.filename
                if not info.flag_bits & 0x800:
                    try: nm = nm.encode('cp437').decode('utf-8')
                    except (UnicodeEncodeError, UnicodeDecodeError): pass
                if info.is_dir() or '..' in nm.split('/'): continue
                dst = os.path.join(d, nm); os.makedirs(os.path.dirname(dst), exist_ok=True)
                with zf.open(info) as src, open(dst, 'wb') as fo: fo.write(src.read())
        for r, _, fs in os.walk(d):
            if '__MACOSX' in r: continue
            folder = unicodedata.normalize('NFC', os.path.basename(r))
            for f in sorted(fs):
                if not f.lower().endswith('.mp3'): continue
                m = re.match(r'(\d+)', folder)
                key = ('%02d' % int(m.group(1))) if m else next((k for k in cards if folder and folder in k), None)
                if key is None or key not in cards: print('  장을 모름(건너뜀):', folder, f); continue
                takes.setdefault(key, []).append(os.path.join(r, f))
    if o.only: takes = {k: v for k, v in takes.items() if k in o.only.split(',')}
    print('장', len(takes), ':', ' '.join(sorted(takes)))
    if any(MAP.get(q, {}).get('splice') for k in takes for q in cards[k]):   # 이어 만들 문장이 있으면 쓰는 것을 먼저 확인(넣다가 멈추지 않게)
        try: import torch, transformers
        except ImportError: sys.exit('이어 만들 문장(맛있게·냠냠)이 있어 발음 기호 모델이 필요합니다: pip install torch transformers')
    if o.no_hear: model = None
    else:
      try:
        from faster_whisper import WhisperModel
      except ImportError:
        sys.exit('faster-whisper가 없습니다: pip install faster-whisper (못 깔면 --no-hear)')
      model = WhisperModel('small', device='cpu', compute_type='int8')
    def hear(x):
        to16 = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-ar', '16000', '-f', 'f32le', '-'], input=x.tobytes(), capture_output=True).stdout
        y = np.concatenate([np.zeros(4000, np.float32), np.frombuffer(to16, np.float32), np.zeros(4000, np.float32)])
        return ''.join(s.text for s in model.transcribe(y, language='ko', beam_size=5, condition_on_previous_text=False)[0]).strip()
    picked, doubt, audio = {}, [], {}
    for card in sorted(takes):
        lines = cards[card]; char = all(len(norm(q)) == 1 for q in lines); cand = {j: [] for j in range(len(lines))}
        for ti, path in enumerate(takes[card]):
            a = to_f32(path); audio[(card, ti)] = a; segs = segments(a, len(lines))
            if o.no_hear:
                segs = merge_short(segs, len(lines))
                if len(segs) != len(lines): print(f'  {card} 녹음{ti + 1}: 조각 {len(segs)}/{len(lines)} — 맞지 않아 안 씀', flush=True); continue
                for j, (s0, e0) in enumerate(segs): cand[j].append((1.0, ti, s0, e0, 'one', ''))
                print(f'  {card} 녹음{ti + 1}: 조각 {len(segs)}/{len(lines)} (순서대로)', flush=True); continue
            rows = [{'s': s, 'e': e, 'heard': hear(a[s:e])} for s, e in segs]
            pos_cost = sum(1 - sim(r['heard'], q) for r, q in zip(rows, lines)) if len(rows) == len(lines) else 1e9
            al, cost = align(rows, lines)
            if len(rows) == len(lines) and (char or cost > pos_cost - 1.5): al = {j: ('one', j) for j in range(len(lines))}
            for j, (how, i) in al.items():
                r = rows[i]
                if how == 'one': cand[j].append((sim(r['heard'], lines[j]), ti, r['s'], r['e'], how, r['heard']))
                else:
                    p0, p1 = quiet_split(a, r['s'], r['e']); s, e = p0 if how == 'two0' else p1
                    cand[j].append((.5 * sim(r['heard'], lines[j]), ti, s, e, 'split', r['heard']))
            print(f'  {card} 녹음{ti + 1}: 조각 {len(rows)}/{len(lines)}', flush=True)
        for j, q in enumerate(lines):
            c = sorted(cand[j], key=lambda x: (x[4] != 'one', -x[0], x[1]))
            if not c: doubt.append((card, q, '못 찾음')); continue
            best = c[0]; picked[q] = (card,) + best[1:4]
            if best[4] != 'one' or (best[0] < .75 and not char): doubt.append((card, q, f'{best[4]} · 들림 "{best[5]}" ({best[0]:.2f})'))
    for (card, ti), a in audio.items():   # 빠진 소리 점검: 이 녹음에서 고른 줄들 사이에 어느 줄에도 들지 않은 말소리
        use = sorted((s, e) for q, (c, t, s, e) in picked.items() if c == card and t == ti)
        for t0, t1 in uncovered(a, use): doubt.append((card, f'녹음{ti + 1} {t0:.2f}~{t1:.2f}초', '빠진 소리(어느 줄에도 안 듦) — 앞뒤 줄 첫소리·끝소리인지 들어 볼 것'))
    ix = json.load(open(os.path.join(OUT, 'index.json'), encoding='utf-8')); files = set(ix['files']); ub = ix.setdefault('used_by', {})
    wrote, shared = [], []
    def put(x, key):
        h = h16(key); users = ub.get(h, [])
        if h in files and users and users[0] != o.app: shared.append(key)   # 다른 앱이 먼저 넣은 소리(used_by 맨 앞이 다른 앱): 덮어쓰지 않음
        elif not o.dry: save_mp3(x, os.path.join(OUT, h + '.mp3')); wrote.append(h)
        else: wrote.append(h)
        files.add(h); v = ub.setdefault(h, [])
        if o.app not in v: v.append(o.app)
    splicer, joined = None, []
    for q, (card, ti, s, e) in picked.items():
        x = clip(audio[(card, ti)], s, e); ent = MAP.get(q, {})
        for k in ent.get('keys', [q.replace('-', '')]): put(x, k)
        if ent.get('splice'):   # "○○가 ○○을 잘 먹어요." → "○○가 ○○을" + 끝말 덩어리
            if splicer is None:
                from voice_splice import Splicer   # 발음 기호 모델을 씀: pip install torch transformers (처음에 모델을 받음)
                E = to_f32(os.path.join(OUT, f'{o.app}-feed-ends.mp3')); s2, e2 = segments(E, 3)[2]; splicer = Splicer(OUT, o.app, E[s2:e2])
            for k in ent['splice']:
                y, note = splicer.make(x, ent['keys'][0], k)   # 받을 글이 '달기 모이를…'처럼 읽는 법이어도 앱 말로 이음
                if y is None: doubt.append((card, k, '이어 만들지 못함(안 넣음): ' + note))
                else: put(y, k); joined.append(y)
    if not o.dry:
        ix['files'] = sorted(files); json.dump(ix, open(os.path.join(OUT, 'index.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'{"(보기만) " if o.dry else ""}넣은 소리 {len(set(wrote))} · 다른 앱 소리를 같이 씀 {len(shared)} · 살펴볼 줄 {len(doubt)}')
    for d in doubt: print('  ', *d)
    if o.review:
        os.makedirs(o.review, exist_ok=True); gap = lambda t: np.zeros(int(t * SR), np.float32)
        def seq(items): return np.concatenate([y for it in items for y in (it, gap(.7))]) if items else None
        dq = [clip(audio[(picked[q][0], picked[q][1])], picked[q][2], picked[q][3]) for _, q, _ in doubt if q in picked]
        if dq: save_mp3(seq(dq), os.path.join(o.review, '확인_의심되는말.mp3'))
        if joined: save_mp3(seq(joined), os.path.join(o.review, '확인_이어만든문장.mp3'))
        words = [q for q in picked if len(norm(q)) > 1 and q.endswith('.') and ' ' not in q]
        parts = []
        for w in words:
            cs = [c + '.' for c in norm(w)]
            if all(c in picked for c in cs):
                parts += [clip(audio[(picked[w][0], picked[w][1])], *picked[w][2:]), gap(.6)]
                for c in cs: parts += [clip(audio[(picked[c][0], picked[c][1])], *picked[c][2:]), gap(.35)]
                parts.append(gap(.9))
        if parts: save_mp3(np.concatenate(parts), os.path.join(o.review, '확인_한글자_낱말속에서.mp3'))
        print('귀로 확인할 것:', o.review)

if __name__ == '__main__':
    main()
