#!/usr/bin/env python3
"""급식 음식의 참고 사진 찾기(016, 2026-12-25) — 제미나이 프롬프트의 "그림 붙이기"에 넣을 요리 사진 주소를 고르려고, 만개의레시피에서 음식마다 6장씩 찾아 한 장에 모음
  python3 tools/meal-ref.py /빈/폴더 음식이름 음식이름 …   → 폴더/ref-0.jpg … (한 장에 12가지, 앞 숫자가 고를 번호), 폴더/cand.json {이름: [주소…]}
사진은 남의 것이라 저장소에 넣지 않고 주소만 씀(제미나이에 생김새 참고로만)."""
import html, json, os, re, subprocess, sys, urllib.parse as U
from concurrent.futures import ThreadPoolExecutor as T
from PIL import Image, ImageDraw, ImageFont
def c(u, o=None): return subprocess.run(['curl', '-sL', '-m', '20', u] + (['-o', o] if o else []), capture_output=True).stdout.decode('utf8', 'ignore')
D, F = sys.argv[1], sys.argv[2:]; os.makedirs(D, exist_ok=True); p = os.path.join(D, 'cand.json'); R = json.load(open(p)) if os.path.exists(p) else {}
def find(f):
    h = c('https://www.10000recipe.com/recipe/list.html?order=reco&q=' + U.quote(f))
    return [(s, html.unescape(re.sub('<.*?>', '', t)).strip()) for _, s, t in re.findall(r'href="/recipe/(\d+)"[^>]*class="common_sp_link".*?<img[^>]*src="(https://recipe1[^"]+)"(?![^>]*icon_vod).*?common_sp_caption_tit[^>]*>(.*?)</div>', h, re.S)][:6]
with T(4) as q:
    L = dict(zip(F, q.map(find, F))); list(q.map(lambda a: c(a[0], a[1]), [(s, f'{D}/{F.index(f)}-{k}.jpg') for f in F for k, (s, t) in enumerate(L[f])]))
def big(s):   # 큰 사진이 있으면 큰 것, 없으면 찾기 화면의 작은 것
    b = s.replace('_m.jpg', '.jpg'); return b if subprocess.run(['curl', '-sIL', '-m', '15', '-o', '/dev/null', '-w', '%{http_code}', b], capture_output=True, text=True).stdout == '200' else s
with T(8) as q: B = dict(zip([s for f in F for s, t in L[f]], q.map(big, [s for f in F for s, t in L[f]])))
R.update({f: [B[s] for s, t in L[f]] for f in F}); json.dump(R, open(p, 'w'), ensure_ascii=False, indent=1)
try: ft = ImageFont.truetype('/usr/share/fonts/opentype/unifont/unifont.otf', 16)
except OSError: ft = ImageFont.load_default()
for n in range(0, len(F), 12):
    S = Image.new('RGB', (1360, 6 * 180), 'white'); d = ImageDraw.Draw(S)
    for y, f in enumerate(F[n:n + 12]):
        X, Y = y % 2 * 690, y // 2 * 180; d.text((X, Y), f, fill='red', font=ft)
        for k in range(len(L[f])):
            try: m = Image.open(f'{D}/{F.index(f)}-{k}.jpg').convert('RGB')
            except Exception: continue
            m.thumbnail((109, 155)); S.paste(m, (X + k * 112, Y + 20)); d.text((X + k * 112 + 2, Y + 20), str(k), fill='yellow', stroke_fill='black', stroke_width=2, font=ft)
    S.save(f'{D}/ref-{n // 12}.jpg', quality=88); print(f'{D}/ref-{n // 12}.jpg')
