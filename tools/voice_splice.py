"""먹이 주기 문장 잇기 — tools/el-cut.py가 씀(2026-12-23). "○○가 ○○을 잘 먹어요." 녹음 하나로 "맛있게"·"냠냠" 문장을 만든다.

  python3 tools/voice_splice.py --app 007 --out 폴더 ["개가 사료를 맛있게 먹어요." …]   묶음에 있는 "잘" 녹음으로 다시 만들어 폴더에(묶음은 안 바꿈, 문장을 안 적으면 이은 것 모두)

앞말  "○○가 ○○을" — 발음 기호 정렬(voice-check.py)로 "을/를"의 ㄹ과 "잘"의 ㅈ 자리를 찾아 자름. 가장 조용한 곳을 고르면 ㅊ·ㅋ·ㅍ 앞에서 잘려 말끝이 없어짐.
맛있게  한 번에 말한 문장(<앱>-feed-donors.json) 가운데 앞말 높이가 비슷한 것에서 ㄹ부터 끝까지 빌려 ㄹ끼리 겹쳐 이음. 앞말과 끝말의 크기 차이도 그대로.
       따로 말한 끝말 하나를 모든 문장에 붙이면 급하고 격하게 들림(선생님).
냠냠   <앱>-feed-ends.mp3의 끝말을 그대로 붙임(선생님: 잘 들림).
이은 뒤 모델 둘로 빠진 소리·남은 소리를, 파형으로 이은 자리의 꺼짐·튐을 재고, 못 넘으면 소리 대신 까닭을 돌려줌."""
import argparse, hashlib, importlib.util, json, os, re, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from voice_pron import dec, phones, unfix, variants
_s = importlib.util.spec_from_file_location('voice_check', os.path.join(HERE, 'voice-check.py')); vc = importlib.util.module_from_spec(_s); _s.loader.exec_module(vc)
SR = 44100; PAD = .2   # vc.wav처럼 모델에 넣을 때 앞에 붙이는 빈 시간(초) — 소리에서 자리를 셀 때 꼭 뺌
W = int(.005 * SR); db = lambda z: 20 * np.log10(np.sqrt(np.mean(z ** 2)) + 1e-6); level = lambda z: np.sqrt(np.mean(z[np.abs(z) > .02] ** 2))
env = lambda y, a, b: np.array([db(y[i:i + W]) for i in range(max(0, int(a * SR)), int(b * SR), W)])
h16 = lambda t: hashlib.sha1(t.encode()).hexdigest()[:16]

def load(p): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).copy()
def to16(x): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-ar', '16000', '-f', 'f32le', '-'], input=x.astype(np.float32).tobytes(), capture_output=True, check=True).stdout, np.float32)
def hear(x, k): z = np.zeros(int(PAD * 16000), np.float32); return vc.emit(np.concatenate([z, to16(x), z]), vc.MODELS[k])

def pitch(x, a, b):
    """a~b초의 가운데 높이(Hz, 못 재면 0)"""
    y = to16(x); o = []
    for i in range(max(0, int(a * 100)) * 160, min(int(b * 100) * 160, len(y) - 640), 160):
        w = y[i:i + 640] - y[i:i + 640].mean()
        if np.sqrt((w ** 2).mean()) < .008: continue
        c = np.correlate(w, w, 'full')[639:]; k = 61 + int(np.argmax(c[61:266]))
        if c[k] > .45 * c[0]: o.append(16000 / k)
    return float(np.median(o)) if o else 0.

def marks(x, text, word):
    """소리에서 '을/를'의 ㄹ(L)과 그다음 낱말 첫소리(N)의 자리(초)"""
    lp, v = hear(x, 0); vs = {h: [a for a, _ in p] for h, p in variants(text)[0].items()}; std = list(vs)[int(np.argmax(vc.score(lp, v, list(vs.values()))))]
    k = len(re.sub('[^가-힣]', '', text[:text.rindex(word)])) - 1; S = [dec(c) for c in std]
    if S[k][2] != 'ㄹ' or not text[:text.rindex(word)].rstrip().endswith(('을', '를')): raise ValueError('"을/를" 뒤가 아님')
    ph = phones(S); al = vc.align(lp, [v[a] for a, _ in ph]); j = [n for n, (_, i) in enumerate(ph) if i == k + 1][0]; t = lambda n: n * .02 - PAD
    return dict(L=t(al[j - 1][0]), Le=t(al[j - 1][1]), N=t(al[j][0]), f=pitch(x, t(al[j - 1][0]) - .16, t(al[j - 1][0]) + .02))

def seam(y, t):
    """이은 자리 둘레 0.14초: (소리가 꺼진 깊이 dB, 높은 소리가 튄 크기 dB). 한 번에 말한 문장은 -17~-9, 2~17"""
    e = env(y, t - .07, t + .07); h = env(np.diff(y, 2), t - .07, t + .07); return float(e.min() - e.max()), float(h.max() - np.median(h))

def judge(x, text, word):
    """두 모델이 듣기에 이은 자리에서 소리가 빠지거나 남았나: 가장 나쁜 점수(0보다 작을수록 깨끗)"""
    worst = -99
    for m in (0, 1):
        lp, v = hear(x, m); vs = {h: [a for a, _ in p] for h, p in variants(text)[0].items()}; std = list(vs)[int(np.argmax(vc.score(lp, v, list(vs.values()))))]
        S = [dec(c) for c in std]; k = len(re.sub('[^가-힣]', '', text[:text.rindex(word)])) - 1; f = lambda T: [a for a, _ in phones(T)]; s = f(S); n = len(f(S[:k + 1])); T = [c[:] for c in S]; T[k][2] = ''
        miss = [f(S[:k] + S[k + 1:]), f(S[:k - 1] + S[k + 1:]), f(T)] + ([s[:n] + s[n + 1:]] if word != '냠냠' else [])   # '를 냠냠'은 [를럄냠]으로도 이어져 ㄴ은 따로 못 가림
        more = [s[:n] + z + s[n:] for z in (['J'], ['J', 'A'], ['J', 'I'], ['J', 'A', 'L'], ['I', 'L'], ['EU', 'L'], ['EU'], ['A'], ['R', 'EU', 'L'])] + [s[:n - 1] + z + s[n - 1:] for z in (['I'], ['L', 'I'], ['EU'])]
        q = vc.score(lp, v, [s] + miss + more); worst = max(worst, max(q[1:]) - q[0])
    return worst

class Splicer:
    def __init__(self, out, app, ends):
        """out 묶음 폴더 · ends '냠냠 먹어요' 끝말 소리"""
        self.out, self.ends = out, ends; p = os.path.join(out, f'{app}-feed-donors.json'); self.don = []
        for d in json.load(open(p, encoding='utf-8'))['맛있게'] if os.path.exists(p) else []:
            f = os.path.join(out, h16(d['t']) + '.mp3')   # 그 뒤 바뀐 소리는 자리가 달라 안 씀
            if os.path.exists(f) and hashlib.sha1(open(f, 'rb').read()).hexdigest()[:10] == d['sha']: self.don.append(dict(d, y=load(f)))

    def nyam(self, y, m):
        a, b = int(m['Le'] * SR), int((m['N'] + .02) * SR); e = np.array([np.sqrt(np.mean(y[i:i + W] ** 2)) for i in range(max(0, a), b, W // 2)])
        cut = max(0, a) + W // 2 * int(np.argmax(e <= e.min() * 1.5 + 1e-4)) + W // 2; head, tail = y[:cut].copy(), self.ends; r = lambda z: np.sqrt(np.mean(z[np.abs(z) > .01] ** 2)); tail = tail * r(head) / r(tail)
        f = int(.012 * SR); q = np.linspace(0, 1, f); head[-f:] = head[-f:] * (1 - q) + tail[:f] * q; return np.concatenate([head, tail[f:], np.zeros(int(.15 * SR), np.float32)])

    def join(self, y, m, d, back):
        """앞말의 ㄹ이 꺼지기 전에서, 빌린 문장의 ㄹ과 물결이 맞는 자리로 겹침"""
        e = env(y, m['L'] - .1, m['L'] + .04); i = int(np.argmax(e))
        while i < len(e) - 1 and e[i + 1] > e.max() - 9: i += 1
        he = m['L'] - .1 + (i + 1) * .005; c = int(he * SR); g = level(y[:c]) / level(d['y'][:int(d['L'] * SR)]); n = int(.025 * SR); a = y[c - n:c]; r = .5 - .5 * np.cos(np.linspace(0, np.pi, n)); o = []
        for b0 in np.arange(max(d['L'] - back, 0), d['N'] - .03, .01):
            b = int(b0 * SR); s, q = max((float(np.dot(a, z) / (np.linalg.norm(a) * np.linalg.norm(z) + 1e-9)), q) for q in range(-int(.004 * SR), int(.004 * SR), 6) for z in [d['y'][b + q:b + q + n]])
            t = d['y'][b + q:] * g; x = np.concatenate([y[:c - n], a * (1 - r) + t[:n] * r, t[n:]]); k = seam(x, he - .012); o.append((-k[0] * .6 + k[1] * .5 - 6 * s, k, x))
        return min(o, key=lambda u: u[0])

    def make(self, y, src, want):
        """y '잘' 문장 소리(앞뒤 여유째) · src 그 글 · want 만들 글 → (소리 또는 None, 한 줄 설명)"""
        word = '맛있게' if '맛있게' in want else '냠냠'
        if ' 잘 ' not in src or src.replace(' 잘 ', f' {word} ') != want: return None, '"잘" 문장에서 만들 수 없는 글'
        try: m = marks(y, src, '잘')
        except ValueError as e: return None, str(e)
        if word == '냠냠':
            x = self.nyam(y, m); j = judge(x, want, word); return (x, f'점수 {j:.1f}') if j < 0 else (None, f'이은 자리가 깨끗하지 않음({j:.1f}) — 이 문장만 따로 받을 것')
        semi = lambda d: abs(12 * np.log2(d['f'] / m['f'])) if m['f'] and d['f'] else 3; near = [d for d in sorted(self.don, key=semi)[:12] if semi(d) <= 3]; best = None
        for back in (.015, .05):   # 겹칠 범위를 좁게 먼저, 안 되면 조금 넓게
            for s, k, x, d in sorted(((*self.join(y, m, d, back), d) for d in near), key=lambda u: u[0] + 2.5 * semi(u[3]))[:3]:
                j = judge(x, want, word); c = max(j, -2.5) * 2 + max(0, -k[0] - 13) * .25 + max(0, k[1] - 6) * .2 + semi(d) * .6
                if best is None or c < best[0]: best = (c, j, k, x, d)
            if best and best[1] < -1: break
        if best is None: return None, '높이가 맞는 "맛있게" 문장이 없음 — 이 문장만 따로 받을 것'
        _, j, k, x, d = best; note = f'점수 {j:.1f} · 이은 자리 {k[0]:.0f}/{k[1]:.0f}dB · 빌린 문장 "{d["t"]}"'
        return (x, note) if j < 0 and k[0] > -22 and k[1] < 18 else (None, f'이은 자리가 깨끗하지 않음({note}) — 이 문장만 따로 받을 것')

def _one(a):
    out, app, ends, dst, t = a; global _S
    try: _S
    except NameError: _S = Splicer(out, app, ends)
    src = re.sub('맛있게|냠냠', '잘', t); x, note = _S.make(load(os.path.join(out, h16(src) + '.mp3')), src, t)
    if x is not None: save(x, os.path.join(dst, h16(t) + '.mp3'))
    return t, x is not None, note
def save(x, p): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-b:a', '128k', p], input=(x / np.abs(x).max() * .89).astype(np.float32).tobytes(), check=True)

if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('texts', nargs='*'); ap.add_argument('--app', required=True); ap.add_argument('--out', required=True); ap.add_argument('--pack', default='elevenlabs-roger'); o = ap.parse_args()
    s = importlib.util.spec_from_file_location('el_cut', os.path.join(HERE, 'el-cut.py')); el = importlib.util.module_from_spec(s); s.loader.exec_module(el); P = os.path.join(vc.VOICE, o.pack); os.makedirs(o.out, exist_ok=True)
    E = load(os.path.join(P, f'{o.app}-feed-ends.mp3')); a, b = el.segments(E, 3)[2]; D = {d['t'] for d in json.load(open(os.path.join(P, f'{o.app}-feed-donors.json'), encoding='utf-8'))['맛있게']}
    if not o.texts: o.texts = [k for v in json.load(open(os.path.join(P, f'{o.app}-plan.json'), encoding='utf-8'))['map'].values() for k in v.get('splice', []) if k not in D]
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(min(4, os.cpu_count() or 1)) as ex:
        R = list(ex.map(_one, [(P, o.app, E[a:b], o.out, t) for t in o.texts]))
    for t, ok, note in R: print('만듦 ' if ok else '못 만듦', t, '—', note)
    print(f'{sum(r[1] for r in R)}/{len(R)}')
