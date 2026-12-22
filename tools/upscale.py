#!/usr/bin/env python3
"""그림을 선명하게 키우기(2026-12-22) — 작은 그림이 큰 화면(전자칠판)에서 흐리게 늘어나 보일 때.

    python3 tools/upscale.py 그림 [그림…] --why "까닭"      # 키워서 그 자리에 넣고, 원래 그림은 보관함(replaced)으로
    python3 tools/upscale.py 그림… --dry                    # 몇 배로 키울지만 보기
    --max 1400   긴 변을 이만큼까지(기본 1400점) · --x 3  최대 배수(기본 3) · --from 폴더  미리 키워 둔 png 다시 쓰기

- AI 키우기(Real-ESRGAN, 그림·만화풍에 맞는 realesr-animevideov3)로 2배·3배 키운 뒤 목표 크기로 맞춤. 가로세로 비율·투명 바탕은 그대로.
- 긴 변이 이미 max/1.35보다 크면 건너뜀(키울 까닭이 없음).
- 010 물질 묶음 그림(media/materials/parts/)은 index.json의 w·h를 키우기 전 크기 그대로 둠 — 앱이 그 크기와 견주어 물질 부분을 고를 때 키우기 전 크기로 셈(material-sort.html pvUp).
- 처음 한 번 준비(이 저장소 밖 /tmp/charum-esr 에): 실행 파일을 GitHub에서 받고, 그래픽 카드가 없는 곳은
  apt-get install -y mesa-vulkan-drivers (CPU로 도는 Vulkan). 300점 그림 한 장에 10초쯤.
- 글자가 작은 그림은 글자가 조금 뭉개질 수 있음 — 키운 뒤 눈으로 확인.
"""
import argparse, os, subprocess, sys, tempfile, zipfile, urllib.request
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ESR = '/tmp/charum-esr'
URL = 'https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesrgan-ncnn-vulkan-20220424-ubuntu.zip'
LVP = '/usr/share/vulkan/icd.d/lvp_icd.json'


def ready():
    exe = os.path.join(ESR, 'realesrgan-ncnn-vulkan')
    if not os.path.exists(exe):
        os.makedirs(ESR, exist_ok=True); z = os.path.join(ESR, 'r.zip')
        print('실행 파일 받는 중…'); urllib.request.urlretrieve(URL, z)
        zipfile.ZipFile(z).extractall(ESR); os.chmod(exe, 0o755); os.remove(z)
    env = dict(os.environ)
    if os.path.exists(LVP) and 'VK_ICD_FILENAMES' not in env: env['VK_ICD_FILENAMES'] = LVP
    return exe, env


def factor(im, mx, xmax):
    return min(xmax, mx / max(im.size))


def run(exe, env, src, s):
    with tempfile.TemporaryDirectory() as t:
        im = Image.open(src); im = im.convert('RGBA') if im.mode in ('RGBA', 'LA', 'P') else im.convert('RGB')
        a, b = os.path.join(t, 'a.png'), os.path.join(t, 'b.png'); im.save(a)
        subprocess.run([exe, '-i', a, '-o', b, '-n', f'realesr-animevideov3-x{s}', '-s', str(s), '-m', os.path.join(ESR, 'models')],
                       env=env, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return Image.open(b).copy()


def save(im, path):
    ext = os.path.splitext(path)[1].lower()
    if ext == '.webp': im.save(path, quality=90, method=6)
    elif ext in ('.jpg', '.jpeg'): im.convert('RGB').save(path, quality=92, optimize=True)
    else: im.save(path, optimize=True)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('files', nargs='+'); ap.add_argument('--why', default='')
    ap.add_argument('--max', type=int, default=1400); ap.add_argument('--x', type=float, default=3)
    ap.add_argument('--dry', action='store_true'); ap.add_argument('--from', dest='src')
    o = ap.parse_args()
    if not o.dry and not o.why: sys.exit('--why "까닭" 을 꼭 적어 주세요.')
    jobs = []
    for f in o.files:
        rel = os.path.relpath(os.path.abspath(f), ROOT); im = Image.open(os.path.join(ROOT, rel)); F = factor(im, o.max, o.x)
        if F < 1.35: print('건너뜀(이미 큼):', rel, im.size); continue
        jobs.append((rel, im.size, F)); print(f'{rel} {im.size[0]}x{im.size[1]} → ×{F:.2f}')
    if o.dry or not jobs: return
    exe = env = None
    for rel, (w, h), F in jobs:
        s = 3 if F > 2 else 2; pre = o.src and os.path.join(o.src, os.path.splitext(rel[len('media/'):])[0] + '.png')
        if pre and os.path.exists(pre): big = Image.open(pre).copy()
        else:
            if not exe: exe, env = ready()
            big = run(exe, env, os.path.join(ROOT, rel), s)
        big = big.resize((round(w * F), round(h * F)), Image.LANCZOS)
        subprocess.run([sys.executable, os.path.join(ROOT, 'tools/trash.py'), rel, '--kind', 'replaced', '--why', o.why], cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
        save(big, os.path.join(ROOT, rel)); subprocess.run(['git', 'add', rel], cwd=ROOT, check=True)
        print('키움:', rel, '→', big.size)


if __name__ == '__main__':
    main()
