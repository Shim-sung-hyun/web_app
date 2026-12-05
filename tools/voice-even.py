#!/usr/bin/env python3
"""목소리 묶음 고르게 — 앞뒤 빈 시간을 같게 자르고, 빠르기가 크게 벗어난 소리만 가운데 쪽으로 맞춤 (2026-12-04, 014)

  python3 tools/voice-even.py kore-0.92 orus-0.92 --lines 014/voice-lines.json [--dry]
  python3 tools/voice-even.py kore-0.92 --undo          # 보관함 원본으로 되돌리기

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

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('packs', nargs='+'); ap.add_argument('--lines'); ap.add_argument('--dry', action='store_true'); ap.add_argument('--undo', action='store_true')
    a = ap.parse_args()
    alist = json.load(open(ALIST, encoding='utf-8')) if os.path.exists(ALIST) else []
    have = {x['from'] for x in alist}
    for pk in a.packs:
        src = os.path.join(VOICE, pk); arc = os.path.join(ARCH, 'replaced', 'voice', pk)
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
    if not a.dry and not a.undo:
        open(ALIST, 'w', encoding='utf-8').write('[\n' + ',\n'.join(json.dumps(x, ensure_ascii=False) for x in alist) + '\n]\n')   # 보관함 목록 꼴(한 줄에 하나)

if __name__ == '__main__':
    main()
