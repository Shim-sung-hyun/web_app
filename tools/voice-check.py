#!/usr/bin/env python3
"""목소리 발음 점검(2026-12-23) — 녹음이 표준 발음대로 읽혔는지 잰다. 소리는 바꾸지 않고 목록만 냄.

  python3 tools/voice-check.py --since 커밋        그 커밋 뒤에 들어오거나 바뀐 소리만(새 소리 넣은 뒤 늘 이것)
  python3 tools/voice-check.py elevenlabs-roger    묶음 하나 전부(1초에 두세 개쯤)
  python3 tools/voice-check.py 받은.mp3 --text "문장"   넣기 전에 파일 하나
  python3 tools/voice-check.py --say "문장"        표준 발음만 보기

하는 일: 소리를 발음 기호로 옮기는 모델 둘(HF, Apache-2.0)에게 '표준 꼴'과 '규칙 하나를 어긴 꼴' 가운데 어느 쪽이 더 맞는지 묻고,
 둘 다 어긴 꼴이라 하면 [틀림], 하나만 뚜렷하면 [귀로]. 빠진 음절과 글에 없는데 붙은 소리도 봄(잘라 붙인 소리는 둘 다 볼 것). 된소리는 막힌 시간(ms)도 잼 — 예사소리 15~35ms, 된소리 55~80ms.
모델 하나만 믿지 말 것: 1번은 '물질·물병'처럼 글자가 예사소리인 낱말을 늘 예사소리로 듣는 버릇이 있음.
말 가운데 ㅎ은 살려 읽는 것이 원칙. ㅇ처럼 약해진 것(비스드미·가마니)은 [귀로]에 냄 — 다시 받아 ㅎ이 자연스럽게 나는 것을 먼저 찾고, 영 안 될 때만 허용(2026-12-24 선생님).
못 재는 것: 억양, 긴소리, 빠르기, 말투. 마지막은 선생님 귀로(media/voice/listen.html).
준비: pip install torch transformers soundfile (모델 1.2GB 둘은 처음에 저절로 받음, huggingface.co)"""
import argparse, hashlib, json, os, re, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from voice_pron import *
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); VOICE = os.path.join(ROOT, 'media/voice')
MODELS = ['slplab/wav2vec2-xls-r-300m_phone-mfa_korean', 'mouthfool/wav2vec2-large-lv60-korean-phone']
SW = {'GG': 'G', 'DD': 'D', 'BB': 'B', 'JJ': 'J', 'SS': 'S'}; US = {v: k for k, v in SW.items()}
BLANK = 42; _M = {}; VOWEL = set(VO.values()); SOUND = VOWEL | set(ON.values()) | set(CD.values())

def wav(p):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout
    return np.concatenate([np.zeros(3200, np.float32), np.frombuffer(b, np.float32), np.zeros(3200, np.float32)])

def emit(x, name):
    """소리 → 20ms마다 기호별 로그 확률"""
    import torch
    if name not in _M:
        from huggingface_hub import hf_hub_download
        from transformers import Wav2Vec2ForCTC
        torch.set_num_threads(1)
        _M[name] = Wav2Vec2ForCTC.from_pretrained(name).eval(), json.load(open(hf_hub_download(name, 'vocab.json')))
    m, v = _M[name]; y = (x - x.mean()) / np.sqrt(x.var() + 1e-7)
    with torch.inference_mode(), torch.autocast('cpu', torch.bfloat16):
        return m(torch.from_numpy(y)[None]).logits[0].float().log_softmax(-1).numpy(), v

def score(lp, v, seqs):
    import torch
    L = torch.tensor([len(s) for s in seqs]); y = torch.tensor([v[a] for s in seqs for a in s]); x = torch.from_numpy(lp)[:, None].expand(-1, len(seqs), -1)
    return (-torch.nn.functional.ctc_loss(x, y, torch.full((len(seqs),), len(lp)), L, blank=BLANK, reduction='none')).tolist()

def align(lp, ids):
    """기호마다 (첫 칸, 끝 칸)"""
    T, N = len(lp), len(ids); S = 2 * N + 1; lab = np.full(S, BLANK); lab[1::2] = ids
    skip = np.zeros(S, bool); skip[3::2] = lab[3::2] != lab[1:-2:2]
    e = lp[:, lab].astype(np.float64); d = np.full(S, -1e9); d[0], d[1] = e[0, 0], e[0, 1]; bp = np.zeros((T, S), np.int8)
    for t in range(1, T):
        a = np.full((3, S), -1e18); a[0] = d; a[1, 1:] = d[:-1]; a[2, 2:] = np.where(skip[2:], d[:-2], -1e18)
        k = a.argmax(0); bp[t] = k; d = a[k, np.arange(S)] + e[t]
    s = S - 1 if d[-1] > d[-2] else S - 2; path = np.zeros(T, int)
    for t in range(T - 1, -1, -1): path[t] = s; s -= bp[t, s]
    return [(int(k[0]), int(k[-1])) for k in (np.nonzero(path == 2 * i + 1)[0] for i in range(N))]

def closure(x, t0, t1):
    """t0~t1초 사이에서 소리가 막힌 시간(ms)"""
    f = np.fft.rfftfreq(512, 1 / 16000); fr = np.lib.stride_tricks.sliding_window_view(x, 320)[::80] * np.hanning(320)
    hi = 10 * np.log10((np.abs(np.fft.rfft(fr, 512)) ** 2)[:, (f > 400) & (f < 5000)].sum(1) + 1e-9)
    seg = hi[int(t0 * 200):int(t1 * 200)]
    if not len(seg): return 0
    th = max(seg.min() + 6, np.percentile(hi, 90) - 32); best = n = 0
    for q in seg < th: n = n + 1 if q else 0; best = max(best, n)
    return best * 5

def norm(p):
    """소리로 구별되지 않는 것 합치기"""
    V = set(VO.values()); o = []
    for x in p:
        if x == 'iE': x = 'E'
        if x == 'euI' and o and o[-1] not in V: x = 'I'
        if x == 'R' and o and o[-1] == 'L': x = 'L'
        o.append(x)
    ok = {'k': ('GG', 'Kh'), 't': ('DD', 'Th', 'JJ', 'CHh', 'SS', 'GG', 'BB'), 'p': ('BB', 'Ph')}
    return [x for x, n in zip(o, o[1:] + ['']) if not (x in ok and n in ok[x])]

def extra(lp, v, s):
    """표준 꼴에 없는데 들린 소리: {표준 기호 자리: (음절 번호 어림, 들린 기호들)}. 말끝 숨소리(ㅎ+홀소리)는 뺌"""
    import difflib
    I = {n: a for a, n in v.items()}; a = lp.argmax(1); h = norm([I.get(int(x), '|') for i, x in enumerate(a) if x != BLANK and (not i or a[i - 1] != x) and I.get(int(x), '|') in SOUND]); s = norm(s); o = {}
    for _, i1, i2, j1, j2 in difflib.SequenceMatcher(None, s, h, autojunk=False).get_opcodes():
        z = h[j1:j2]
        if len(z) - (i2 - i1) >= 2 and not (z[0] == 'H' and len(z) == 2): o[i1] = (sum(x in VOWEL for x in s[:i1]), z)
    return o

def wrongs(text, std):
    """표준 꼴에서 규칙 하나를 어긴 꼴들: [(음절 번호, 무엇, 기호 열, 기호 자리)]"""
    O = [dec(c) for c in text]; S = [dec(c) for c in std]; ph = phones(S); s = [a for a, _ in ph]; o = []
    def syl(i, kind, c=None, on=None, cut=False):
        T = [x[:] for x in S]
        if c is not None: T[i][2] = c
        if on is not None: T[i + 1][0] = on
        o.append((i, kind, [a for a, _ in phones(T[:i] + T[i + 1:] if cut else T)], None))
    nas = {'ㄱ': 'ㅇ', 'ㄷ': 'ㄴ', 'ㅂ': 'ㅁ'}
    for i in range(len(S)):
        c, a = O[i][2], S[i][2]; N = NEUT.get(c, '')
        if len(S) > 4 and i: syl(i, '음절이 통째로 빠짐', cut=True)
        if i == len(S) - 1: continue
        b, on = S[i + 1][0], O[i + 1][0]
        if on == 'ㅇ' and c in SPLIT and b != 'ㅇ':
            for x in {'ㄺ': 'ㄱ', 'ㄼ': 'ㅂ', 'ㄻ': 'ㅁ', 'ㄾ': 'ㄹㅌ', 'ㅄ': 'ㅂ'}.get(c, ''): syl(i, '겹받침이 하나만 들림', '', x)
        elif on == 'ㅇ' and c and c in 'ㅅㅈㅊㅌㅍㅋ' and b == c:
            for x in {'ㅍ': 'ㅂ', 'ㅋ': 'ㄱ', 'ㅅ': 'ㄷ'}.get(c, 'ㅅㄷ'): syl(i, '받침을 바르게 이어 읽지 않음', '', x)
        if on == 'ㅇ' and b in 'ㄴㄹ' and c and N in nas:
            for x in {N, c if c in 'ㅅㅈㅊㅌㅍ' else N}: syl(i, 'ㄴ이 덧나지 않음', '', x)
        if on in 'ㄴㅁ' and N in nas and a == nas[N]: syl(i, '콧소리로 바뀌지 않음', N)
        if c and b == 'ㅍ' and on == 'ㅇ' and a == '': syl(i, '받침을 바르게 이어 읽지 않음', '', 'ㅂ')
        if on == 'ㄹ' and N in ('ㅁ', 'ㅇ') and b == 'ㄴ': syl(i, 'ㄹ이 ㄴ으로 바뀌지 않음', None, 'ㄹ')
        if on == 'ㅎ' and b in 'ㅋㅌㅍㅊ': syl(i, '거센소리로 바뀌지 않음', '', {'ㅋ': 'ㄱ', 'ㅌ': 'ㄷ', 'ㅍ': 'ㅂ', 'ㅊ': 'ㅈ'}[b])
        if a == 'ㄹ': syl(i, 'ㄹ 받침이 빠짐', '')
    round_ = {'oA': ['A'], 'uEO': ['EO'], 'oE': ['E'], 'uI': ['I', 'U']}
    for j, (x, i) in enumerate(ph):
        put = lambda kind, z, at=None: o.append((i, kind, s[:j] + z + s[j + 1:], at))
        pc = dec(text[i - 1])[2] if i else ''; plain = pc in ('', 'ㄴ', 'ㅁ', 'ㅇ', 'ㄹ')
        if x in SW and i and plain: put('된소리가 안 됨', [SW[x]], j)
        if x in US and i and plain: put('예사소리를 된소리로', [US[x]], j)
        if x == 'H' and i: o.append((i, 'ㅎ이 빠짐', (s[:j - 1] + ['R'] if s[j - 1] == 'L' else s[:j]) + s[j + 1:], None))
        for v in round_.get(x, []): put('ㅘ·ㅝ·ㅚ·ㅟ가 풀림', [v])
    return [w for w in o if norm(w[2]) != norm(s)]

def check(job):
    path, text = job; x = wav(path); t = re.sub('[^가-힣]', '', unfix(text))
    if len(x) < 8000 or not t: return dict(path=path, text=text, bad=[])
    lp, v = emit(x, MODELS[0]); more = []; vs = {h: [a for a, _ in p] for h, p in variants(text)[0].items()}; L = score(lp, v, list(vs.values()))
    std = list(vs)[int(np.argmax(L))]; s = vs[std]
    if len(std) != len(t): return dict(path=path, text=text, std=std, bad=[])
    g = extra(lp, v, s)   # 글에 없는 소리(앞뒤 말이 딸려 온 것) — 짧아서 한 모델만 들어도 [귀로], 둘 다 들으면 [틀림]
    if g:
        lp2, v2 = emit(x, MODELS[1]); g2 = extra(lp2, v2, s)
        for k, (i, z) in g.items():
            more.append(dict(at=t[max(0, i - 2):i] or '첫머리', std=' '.join(z), kind='글에 없는 소리가 붙음', a=len(z), b=len(g2[k][1]) if k in g2 else 0, ms=None, sure=k in g2))
    W = wrongs(t, std)
    if not W: return dict(path=path, text=text, std=std, bad=more)
    q = [s] + [w[2] for w in W]; A = score(lp, v, q); lp2, v2 = emit(x, MODELS[1]) if max(A[1:]) - A[0] > 0 else (None, None)
    if lp2 is None: return dict(path=path, text=text, std=std, bad=more)
    B = score(lp2, v2, q); al = None; bad = {}
    for (i, kind, _, at), a, b in zip(W, A[1:], B[1:]):
        a, b = a - A[0], b - B[0]
        if a <= 0 or b <= 1.5: continue
        if kind == 'ㅎ이 빠짐': weak_h = True   # 표준은 ㅎ을 살리는 것. 다시 받아도 안 될 때만 허용이라 [틀림]이 아니라 [귀로]에(2026-12-24 선생님)
        else: weak_h = False
        ms = None
        if at is not None and at + 1 < len(s) and not s[at].startswith('S'):
            al = al or align(lp, [v[k] for k in s]); ms = closure(x, al[at - 1][0] * .02, (al[at + 1][0] + 1) * .02)
        sure = not weak_h and (a > 2 and b > 3.5 or (ms is not None and kind == '된소리가 안 됨' and ms <= 35 and a > 2 and b > 2))
        if kind == '예사소리를 된소리로' and ms is not None and ms > 120: continue   # 쉼을 막힘으로 잘못 본 것
        r = dict(at=t[max(0, i - 1):i + 2], std=std[max(0, i - 1):i + 2], kind=kind, a=round(a, 1), b=round(b, 1), ms=ms, sure=sure)
        if i not in bad or min(a, b) > min(bad[i]['a'], bad[i]['b']): bad[i] = r
    return dict(path=path, text=text, std=std, bad=more + list(bad.values()))

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('what', nargs='*', help='묶음 이름 또는 mp3'); ap.add_argument('--since'); ap.add_argument('--text'); ap.add_argument('--say')
    ap.add_argument('--match', help='글에 이 말이 든 것만'); ap.add_argument('--jobs', type=int, default=min(4, os.cpu_count() or 1)); ap.add_argument('--json', help='결과를 이 파일에도')
    o = ap.parse_args()
    if o.say: print('\n'.join(list(variants(o.say)[0])[:6])); return
    T = json.load(open(os.path.join(VOICE, 'texts.json'), encoding='utf-8'))['texts']; files = []
    if o.since:
        r = subprocess.run(['git', '-C', ROOT, 'diff', '--name-only', '--diff-filter=d', o.since, '--', 'media/voice/*.mp3'], capture_output=True, text=True, check=True).stdout.split()
        files += [os.path.join(ROOT, f) for f in r]
    for w in o.what:
        d = os.path.join(VOICE, w); files += [os.path.join(d, f) for f in sorted(os.listdir(d)) if f.endswith('.mp3')] if os.path.isdir(d) else [w]
    jobs = [(f, o.text or T.get(os.path.basename(f)[:16], '')) for f in files]; none = [f for f, t in jobs if not re.search('[가-힣]', t)]
    jobs = [j for j in jobs if re.search('[가-힣]', j[1]) and (not o.match or o.match in j[1])]
    if not jobs: print('잴 소리가 없습니다', none[:5]); return
    if len(jobs) < 6: R = [check(j) for j in jobs]
    else:
        with ProcessPoolExecutor(o.jobs) as ex: R = list(ex.map(check, jobs, chunksize=4))
    for name, sure in (('틀림', True), ('귀로', False)):
        z = [(r, b) for r in R for b in r['bad'] if b['sure'] == sure]; print(f'\n[{name}] {len(z)}곳')
        for r, b in sorted(z, key=lambda y: (y[1]['at'], y[0]['text'])):
            print(f"  {os.path.relpath(r['path'], VOICE)}  {r['text']}  → {b['at']}[{b['std']}] {b['kind']} ({b['a']}, {b['b']}" + (f", 막힘 {b['ms']}ms)" if b['ms'] is not None else ')'))
    print(f'\n잰 소리 {len(jobs)}' + (f' · 글을 몰라 못 잰 소리 {len(none)}: {none[:5]}' if none else ''))
    if o.json: json.dump(R, open(o.json, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

if __name__ == '__main__': main()
