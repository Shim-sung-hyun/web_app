#!/usr/bin/env python3
"""목소리 묶음 고르게 — 앞뒤 빈 시간을 같게 자르고, 빠르기가 크게 벗어난 소리만 가운데 쪽으로 맞춤 (2026-12-04, 014)

  python3 tools/voice-even.py kore-0.92 orus-0.92 --lines 014/voice-lines.json [--dry]
  python3 tools/voice-even.py kore-0.92 --undo          # 보관함 원본으로 되돌리기
  python3 tools/voice-even.py elevenlabs-hope --check [--review 폴더]   # 고르게 한 뒤 점검(파일은 안 바꿈, 2026-12-05) — 걸린 줄을 이은 mp3
  python3 tools/voice-even.py elevenlabs-roger --loud --lines 새줄.json --like 008/voice-lines.json [--dry]   # 나중에 받은 소리의 크기만 앞선 소리에 맞춤(2026-12-23)

 까닭(2026-12-04 선생님: "소리들 템포가 차이 나게 다름"): 만든 소리마다 말 앞에 0~1초 빈 시간이 제각각이고,
   몇몇 줄은 말 자체가 많이 빠르거나 느림.
 하는 일
   1. 말소리 자리 찾기: 10ms마다 크기를 재어 가장 큰 곳보다 32dB 아래보다 큰 첫·끝 자리
   2. 앞 0.05초 · 뒤 0.15초만 남기고 자름(끝에 짧은 페이드)
   3. 빠르기 = 한글 글자 수 ÷ 말소리 길이(3글자 이상만). 묶음의 가운데 값 md에 대해
      0.85·md 보다 느리면 0.85·md까지(네 글자 이상만 — 짧은 낱말을 빠르게 하면 첫소리가 묻힘), 1.18·md 보다 빠르면 1.18·md까지 atempo(높낮이 그대로), 바꾸는 폭은 20% 안
   4. 원래 꼴(mp3, 같은 표본율·한 채널·같은 비트)로 저장
 원본: 처음 돌릴 때만 media/archive/replaced/voice/<묶음>/<이름>.mp3 로 복사하고 media/archive/list.json 에 한 줄씩(이미 있으면 그대로 둠
   — 다시 돌려도 늘 원본에서 새로 만듦). --undo 는 그 원본을 제자리로.
 손으로 고친 줄: <묶음>/fix.json {"해시": "까닭"} 에 적은 소리는 건드리지 않음(2026-12-05 Hope '아파요'처럼 따로 고친 것)
 --check: ① 앞뒤를 자르며 말소리가 잘렸는지(원본에서 잘린 곳 바로 옆 0.25초에 -35dB 넘는 소리가 0.05초 넘게 있으면 알림 — 바람·잡음도 걸리니 귀로)
   ② 첫 글자가 짧게 떨어져 있는지('아 … 파요'처럼 첫 덩어리가 0.2초 아래이고 뒤에 틈 — '파요'로 들릴 수 있음. 받침 닫힘(식|당·밥|주)도 걸리니 귀로)
 --loud(2026-12-23, 008): 나중에 따로 받은 소리가 더 크거나 작을 때 크기만 맞춤(자르기·빠르기는 그대로). --lines 맞출 줄, --like 본이 될 줄(여섯 글자 이상만 잼,
   --lines에 든 줄은 뺌). 본의 가운데 크기(LUFS)와 1dB 넘게 다른 소리만 바꿈. 새로 받은 소리를 넣은 뒤 한 번 돌려 볼 것(--dry로 차이부터)
 결과 표: <묶음>/even.json (줄마다 앞 빈 시간·빠르기 전후·바꾼 배율)
"""
import argparse, datetime, hashlib, json, os, re, subprocess, sys
import numpy as np
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VOICE = os.path.join(ROOT, 'media', 'voice'); ARCH = os.path.join(ROOT, 'media', 'archive'); ALIST = os.path.join(ARCH, 'list.json')
LEAD, TAIL, DB = 0.05, 0.15, -32
SLOW, FAST, MAXF = 0.85, 1.18, 0.20
h16 = lambda t: hashlib.sha1(t.encode()).hexdigest()[:16]

def probe(f):
    o = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=sample_rate,bit_rate', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.strip().split(',')
    return int(o[0]), int(o[1]) if len(o) > 1 and o[1].isdigit() else 64000

def bounds(f, sr):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', str(sr), '-f', 's16le', '-'], capture_output=True).stdout
    x = np.frombuffer(b, np.int16).astype(float) / 32768; fr = sr // 100
    e = np.array([np.sqrt(np.mean(x[i:i + fr] ** 2)) + 1e-9 for i in range(0, len(x) - fr, fr)])
    on = np.where(20 * np.log10(e / e.max()) > DB)[0]
    runs = np.split(on, np.where(np.diff(on) > 15)[0] + 1)   # 0.15초 넘게 떨어진 덩어리로 나눔
    runs = [r for r in runs if len(r) >= 8] or runs           # 0.08초보다 짧은 덩어리(톡·숨 잡음)는 말이 아님
    return len(x) / sr, runs[0][0] / 100, (runs[-1][-1] + 1) / 100

def dbs(f):   # 10ms마다 크기(가장 큰 곳 = 0dB)
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
    x = np.frombuffer(b, np.int16).astype(float) / 32768
    e = np.array([np.sqrt(np.mean(x[i:i + 160] ** 2)) + 1e-9 for i in range(0, len(x) - 160, 160)]); return 20 * np.log10(e / e.max())

def check(pk, src, arc, review=None):
    ev = os.path.join(src, 'even.json'); rows = json.load(open(ev, encoding='utf-8'))['rows'] if os.path.exists(ev) else []
    fx = os.path.join(src, 'fix.json'); fix = json.load(open(fx, encoding='utf-8')) if os.path.exists(fx) else {}
    tx = {r['h']: r['t'] for r in rows}; nm = dict(tx, **{h: v.split(' —')[0] for h, v in fix.items()}); flag = []; files = json.load(open(os.path.join(src, 'index.json'), encoding='utf-8'))['files']; n1 = n2 = 0
    for h in files:
        t = nm.get(h, h); o = os.path.join(arc, h + '.mp3')
        if h in tx and os.path.exists(o):   # ① 잘린 말소리
            sr, _ = probe(o); dur, on, off = bounds(o, sr); d = dbs(o); s0 = int(max(0, on - LEAD) * 100); s1 = int(min(dur, off + TAIL) * 100)
            for side, w in (('앞', d[max(0, s0 - 25):s0]), ('뒤', d[s1 + 1:s1 + 26])):
                if (w > -35).sum() >= 5: n1 += 1; print(f'  {pk} {t} — {side}에서 잘린 소리 {w.max():.0f}dB (말인지 들어 볼 것)'); flag.append((t, o))
        d = dbs(os.path.join(src, h + '.mp3')); on = np.flatnonzero(d > -35)   # ② 짧게 떨어진 첫 글자
        runs = [r for r in np.split(on, np.flatnonzero(np.diff(on) > 6) + 1) if len(r) >= 3]
        if len(runs) > 1 and len(runs[0]) < 20 and runs[1][0] - runs[0][-1] > 7:
            n2 += 1; print(f'  {pk} {t} — 첫 덩어리 {len(runs[0]) / 100:.2f}초 뒤 틈 {(runs[1][0] - runs[0][-1]) / 100:.2f}초 (첫 글자가 들리는지)'); flag.append((t, os.path.join(src, h + '.mp3')))
    print(f'{pk}: {len(files)}줄 점검 · 잘린 소리 {n1} · 짧은 첫 덩어리 {n2}')
    if review and flag:   # 걸린 줄을 0.7초 쉼으로 이어 한 파일로(귀로 확인)
        os.makedirs(review, exist_ok=True); out = os.path.join(review, f'확인_{pk}.mp3'); lst = out + '.txt'
        gap = os.path.join(review, '_gap.mp3'); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=mono', '-t', '0.7', gap])
        open(lst, 'w').write(''.join(f"file '{os.path.abspath(f)}'\nfile '{gap}'\n" for _, f in flag))
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-ar', '44100', '-ac', '1', '-b:a', '96k', out])
        open(out[:-4] + '_차례.txt', 'w', encoding='utf-8').write('\n'.join(f'{i + 1}. {t}' for i, (t, _) in enumerate(flag)) + '\n'); os.remove(lst); os.remove(gap)
        print('  귀로 확인:', out)

def lufs(f):   # 말소리 크기(LUFS, 앞뒤 빈 곳은 빼고). 너무 짧아 못 재면 None
    e = subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', 'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,ebur128=framelog=quiet', '-f', 'null', '-'], capture_output=True, text=True).stderr
    m = re.findall(r'I:\s+(-?[\d.]+) LUFS', e); v = float(m[-1]) if m else -70
    return v if v > -60 else None

def loud(pk, src, arc, lines, like, alist, have, dry):
    files = set(json.load(open(os.path.join(src, 'index.json'), encoding='utf-8'))['files']); fx = os.path.join(src, 'fix.json'); fix = json.load(open(fx, encoding='utf-8')) if os.path.exists(fx) else {}
    todo = [(t, h16(t)) for t in dict.fromkeys(lines) if h16(t) in files and h16(t) not in fix]; mine = {h for _, h in todo}; at = lambda h: os.path.join(src, h + '.mp3')
    ref = [h16(t) for t in dict.fromkeys(like) if h16(t) in files and h16(t) not in mine and len(re.findall('[가-힣]', t)) >= 6]
    with ThreadPoolExecutor(8) as ex: R = [v for v in ex.map(lambda h: lufs(at(h)), ref) if v is not None]; V = list(ex.map(lambda th: lufs(at(th[1])), todo))
    if not R: sys.exit('본이 될 소리(--like)가 이 묶음에 없음')
    md = float(np.median(R)); ok = [v for v in V if v is not None]; print(f'{pk}: 본 {len(R)}줄 가운데 {md:.1f} LUFS ({min(R):.1f}~{max(R):.1f}) · 맞출 {len(todo)}줄 가운데 {np.median(ok):.1f} ({min(ok):.1f}~{max(ok):.1f})')
    jobs = [(t, h, md - v) for (t, h), v in zip(todo, V) if v is not None and abs(md - v) > 1]
    if dry: print(f'  1dB 넘게 다른 {len(jobs)}줄을 바꿀 것 (--dry라 그대로 둠)'); return
    os.makedirs(arc, exist_ok=True); today = datetime.date.today().isoformat()
    def run(j):
        t, h, g = j; f = at(h); o = os.path.join(arc, h + '.mp3'); tmp = f + '.tmp.mp3'; sr, br = probe(f)
        if not os.path.exists(o): subprocess.run(['cp', f, o], check=True)   # 처음 바꾸는 소리만 원본을 보관함으로
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-af', f'volume={g:.2f}dB' + (',alimiter=limit=0.95:level=0' if g > 0 else ''), '-ar', str(sr), '-ac', '1', '-b:a', str(br), tmp], check=True); os.replace(tmp, f)
    with ThreadPoolExecutor(8) as ex: list(ex.map(run, jobs)); A = [v for v in ex.map(lambda th: lufs(at(th[1])), todo) if v is not None]
    for t, h, _ in jobs:
        fr = f'media/voice/{pk}/{h}.mp3'
        if fr not in have: alist.append({'file': f'replaced/voice/{pk}/{h}.mp3', 'from': fr, 'kind': 'replaced', 'date': today, 'why': f'voice-even --loud: 크기를 앞선 소리에 맞추기 전 원본 ({t})'}); have.add(fr)
    print(f'  {len(jobs)}줄을 맞춤 → 가운데 {np.median(A):.1f} ({min(A):.1f}~{max(A):.1f})')

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('packs', nargs='+'); ap.add_argument('--lines'); ap.add_argument('--dry', action='store_true'); ap.add_argument('--undo', action='store_true'); ap.add_argument('--check', action='store_true'); ap.add_argument('--review', help='--check에서 걸린 줄을 이어 붙인 mp3를 둘 폴더'); ap.add_argument('--loud', action='store_true', help='크기만 맞춤'); ap.add_argument('--like', help='--loud의 본이 될 줄 목록(json)')
    a = ap.parse_args()
    alist = json.load(open(ALIST, encoding='utf-8')) if os.path.exists(ALIST) else []
    have = {x['from'] for x in alist}
    for pk in a.packs:
        src = os.path.join(VOICE, pk); arc = os.path.join(ARCH, 'replaced', 'voice', pk)
        if a.check: check(pk, src, arc, a.review); continue
        if a.loud: loud(pk, src, arc, json.load(open(a.lines, encoding='utf-8')), json.load(open(a.like, encoding='utf-8')), alist, have, a.dry); continue
        if a.undo:
            n = 0
            for fn in sorted(os.listdir(arc)) if os.path.isdir(arc) else []:
                subprocess.run(['cp', os.path.join(arc, fn), os.path.join(src, fn)]); n += 1
            print(f'{pk}: 원본 {n}개를 되돌림'); continue
        lines = json.load(open(a.lines, encoding='utf-8'))
        files = set(json.load(open(os.path.join(src, 'index.json'), encoding='utf-8'))['files'])
        fx = os.path.join(src, 'fix.json'); fix = json.load(open(fx, encoding='utf-8')) if os.path.exists(fx) else {}
        todo = [(t, h16(t)) for t in lines if h16(t) in files and h16(t) not in fix]
        os.makedirs(arc, exist_ok=True)
        def orig(h):   # 늘 원본에서
            p = os.path.join(arc, h + '.mp3'); return p if os.path.exists(p) else os.path.join(src, h + '.mp3')
        sr, br = probe(os.path.join(src, todo[0][1] + '.mp3'))
        with ThreadPoolExecutor(8) as ex: B = list(ex.map(lambda th: bounds(orig(th[1]), sr), todo))
        syl = [len(re.findall('[가-힣]', t)) for t, _ in todo]
        rate = [s / (b[2] - b[1]) if s >= 3 else None for s, b in zip(syl, B)]
        md = float(np.median([r for r in rate if r]))
        rep = []; jobs = []
        for (t, h), (dur, on, off), r, s in zip(todo, B, rate, syl):
            f = 1.0
            if r and r < SLOW * md and s >= 4: f = min(SLOW * md / r, 1 + MAXF)   # 세 글자 이하 낱말은 끝을 늘여 말하는 게 자연스러워 빠르게 하지 않음(2026-12-05 '아파요'→'파요')
            elif r and r > FAST * md: f = max(FAST * md / r, 1 - MAXF)
            s0 = max(0.0, on - LEAD); s1 = min(dur, off + TAIL)
            rep.append({'t': t, 'h': h, 'lead': round(on, 2), 'rate': round(r, 1) if r else None, 'tempo': round(f, 3), 'len': round((s1 - s0) / f, 2)})
            jobs.append((h, s0, s1, f))
        def run(j):
            h, s0, s1, f = j; inp = orig(h); out = os.path.join(src, h + '.mp3')
            if inp == out:   # 처음: 원본을 보관함으로 복사
                subprocess.run(['cp', out, os.path.join(arc, h + '.mp3')]); inp = os.path.join(arc, h + '.mp3')
            fl = f'atrim={s0:.3f}:{s1:.3f},asetpts=PTS-STARTPTS' + (f',atempo={f:.4f}' if abs(f - 1) > .005 else '') + f',afade=t=in:d=0.01,areverse,afade=t=in:d=0.04,areverse'
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', inp, '-af', fl, '-ar', str(sr), '-ac', '1', '-b:a', str(br), out], check=True)
        nt = sum(1 for r in rep if r['tempo'] != 1.0)
        print(f'{pk}: {len(rep)}줄 · 가운데 빠르기 {md:.1f}글자/초 · 앞 빈 시간 {min(r["lead"] for r in rep):.2f}~{max(r["lead"] for r in rep):.2f}초 → {LEAD}초 · 빠르기 맞춤 {nt}줄')
        if a.dry: continue
        with ThreadPoolExecutor(8) as ex: list(ex.map(run, jobs))
        today = datetime.date.today().isoformat()
        for t, h in todo:
            fr = f'media/voice/{pk}/{h}.mp3'
            if fr not in have:
                alist.append({'file': f'replaced/voice/{pk}/{h}.mp3', 'from': fr, 'kind': 'replaced', 'date': today, 'why': f'voice-even: 앞뒤 빈 시간·빠르기 고르게 하기 전 원본 ({t})'}); have.add(fr)
        json.dump({'made': today, 'median_rate': round(md, 2), 'lead': LEAD, 'tail': TAIL, 'band': [SLOW, FAST], 'rows': rep}, open(os.path.join(src, 'even.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    if not a.dry and not a.undo and not a.check:
        open(ALIST, 'w', encoding='utf-8').write('[\n' + ',\n'.join(json.dumps(x, ensure_ascii=False) for x in alist) + '\n]\n')   # 보관함 목록 꼴(한 줄에 하나)

if __name__ == '__main__':
    main()
