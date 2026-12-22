# 014 제미나이 칸 그림 넣기(2026-12-21): media/actions/sheets/의 3칸×2줄 그림판을 칸마다 잘라 014만 쓰는 이름으로 넣는다.
#   장면 말: <id>-cut.webp → actions/<id>-l-1…n.webp(장면) + actions/<id>-l.webp(카드 = 가장 뜻이 분명한 칸)
#   한 벌:   who-set·na-cut·things-set·moods-* → 칸마다 정한 이름
# 말길이 쓰는 그림(<id>.webp, <id>-1…)은 건드리지 않음. 칸 테두리선은 흰색으로 지우고, 흰 바탕은 tools/white-bg.py로 투명하게.
# 새 그림판이 오면 SCENES·SETS에 한 줄 더하고: python3 014/tools/cut-intake.py [이름 …]  → 미리보기 /tmp/cut-intake.jpg
# 그다음 014/tools/learn-list.py의 그림 이름을 -l로 바꾸고 돌림.
import sys, os, subprocess, json
import numpy as np
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) + '/'
SH = R + 'media/actions/sheets/'
CELLS = [(0, 0), (0, 1), (0, 2), (1, 0), (1, 1), (1, 2)]  # 칸 차례: 윗줄 셋 → 아랫줄 셋(오른쪽 아래는 보통 비움 — 쓸 때는 제미나이 표시를 지움)
# 장면 말: (칸 수, 카드로 쓸 칸 번호 1부터)
SCENES = {'ireonada': (4, 4), 'ssitda': (4, 3), 'dakda': (4, 2), 'ipda': (4, 2), 'sinda': (4, 3), 'meokda': (4, 2), 'masida': (4, 3),
          'boda': (3, 3), 'deutda': (3, 3), 'yeolda': (3, 3), 'datda': (3, 3), 'beotda': (4, 3), 'utda': (3, 3), 'ulda': (3, 3), 'jada': (3, 3),
          'gidarida': (3, 2), 'geonneoda': (4, 2), 'japda': (3, 3), 'maeda': (4, 3), 'dowajuda': (4, 3), 'bureuda': (3, 2),
          'meomchuda': (3, 2), 'josimhada': (3, 2)}
# 한 말에 여러 그림(2026-12-21) — 장면 두 개를 한 장에: 그림판 → [(윗줄 장면 이름, 카드 칸), (아랫줄 장면 이름, 카드 칸)]
#   셋째 값 1 = 카드 칸만 씀(장면 안 만듦), None = 안 씀: 젖은 바닥 2칸은 물을 밟음 · 가위 1·2칸은 날이 벌어져 있음(2026-12-22)
PAIRS = {'var-scene-a': [('meomchuda-s2', 2), ('meomchuda-s3', 2)], 'var-scene-b': [('meomchuda-s4', 2), ('dowajuda-s2', 3)],
         'var-scene-c': [('josimhada-s2', 2), ('josimhada-s3', 1, 1)], 'var-scene-d': [None, ('gidarida-s2', 2)],
         'var-scene-e': [('gidarida-s3', 2), ('dowajuda-s3', 3)]}
# 한 벌: 그림판 → {칸 번호: 넣을 곳}
SETS = {'who-set': {2: 'actions/chingu-l', 3: 'actions/eomma-l', 4: 'actions/appa-l', 5: 'actions/seonsaengnim-l'},
        'na-cut': {3: 'actions/na-l'},
        'things-set': {1: 'words/son-l', 2: 'words/eolgul-l', 3: 'words/bal-l', 4: 'words/sugeon-l', 5: 'words/kkot-l'},
        'moods-a': {1: 'actions/jota-l', 2: 'actions/silta-l', 3: 'actions/gippeuda-l', 4: 'actions/seulpeuda-l', 5: 'actions/hwanada-l'},
        'moods-b': {1: 'actions/museopda-l', 2: 'actions/apeuda-l', 3: 'actions/baegopeuda-l', 4: 'actions/mongmareuda-l'},
        'moods-c': {1: 'actions/nollada-l', 2: 'actions/wiheomhada-l', 3: 'actions/gwaenchanta-l', 4: 'words/sonjabi', 5: 'words/anjeonddi'},
        'var-obj-a': {1: 'actions/ssitda-o-eolgul', 2: 'actions/ssitda-o-bal', 3: 'actions/dakda-o-geoul', 4: 'actions/sinda-o-yangmal', 5: 'actions/beotda-o-moja'},
        'var-obj-b': {1: 'actions/meokda-o-ppang', 2: 'actions/meokda-o-sagwa', 3: 'actions/masida-o-uyu', 4: 'actions/masida-o-juseu', 5: 'actions/boda-o-chaek'},
        'var-obj-c': {3: 'actions/japda-o-son'},
        'var-mood-a': {1: 'actions/wiheomhada-s2', 2: 'actions/wiheomhada-s3', 3: 'actions/gwaenchanta-s2', 4: 'actions/apeuda-s2', 5: 'actions/apeuda-s3'},
        'var-mood-b': {1: 'actions/gippeuda-s2', 2: 'actions/seulpeuda-s2', 3: 'actions/hwanada-s2', 4: 'actions/museopda-s2', 5: 'actions/nollada-s2'}}


def cell(im, k, size=512):
    r, c = CELLS[k - 1]; W, H = im.size; cw, ch = W / 3, H / 2
    a = np.array(im.crop((int(c * cw) + 5, int(r * ch) + 5, int((c + 1) * cw) - 5, int((r + 1) * ch) - 5)).convert('RGB'))
    h, w = a.shape[:2]; dark = a.min(2) < 150
    for side in range(4):                                   # 가장자리 20점 안의 칸 테두리선(한 줄의 60%↑가 어두움)을 흰색으로
        for d in range(20):
            line = dark[d, :] if side == 0 else dark[h - 1 - d, :] if side == 1 else dark[:, d] if side == 2 else dark[:, w - 1 - d]
            if line.mean() > .6:
                if side == 0: a[:d + 3] = 255
                elif side == 1: a[h - d - 3:] = 255
                elif side == 2: a[:, :d + 3] = 255
                else: a[:, w - d - 3:] = 255
    edge = np.concatenate([a[:3].reshape(-1, 3), a[-3:].reshape(-1, 3), a[:, :3].reshape(-1, 3), a[:, -3:].reshape(-1, 3)])
    warn = (edge.min(1) < 200).mean() > .02 and (edge.min(1) < 200).mean() < .6   # 그림이 칸 끝에 닿음(잘렸을 수 있음) — 바탕 그림(길·침대)은 원래 닿음
    s = max(h, w); sq = Image.new('RGB', (s, s), 'white'); sq.paste(Image.fromarray(a), ((s - w) // 2, (s - h) // 2))
    return sq.resize((size, size), Image.LANCZOS), warn


def save(img, rel):
    p = R + 'media/' + rel + '.webp'; img.save(p, quality=90, method=6); return p


names = sys.argv[1:] or list(SCENES) + list(SETS) + list(PAIRS)
out, prev = [], []
for n in names:
    src = SH + n + ('-cut' if n in SCENES else '') + '.webp'
    if not os.path.exists(src): print('그림판 없음:', n); continue
    im = Image.open(src)
    if n in PAIRS:                                           # 아랫줄 오른쪽 칸까지 쓰므로 제미나이 표시를 먼저 지움
        tmp = '/tmp/cut-intake-' + n + '.png'; im.convert('RGB').save(tmp)
        subprocess.run([sys.executable, R + 'tools/gemini-logo.py', tmp, '--inplace', '--force'], stdout=subprocess.DEVNULL)
        im = Image.open(tmp)
        for r0, it in enumerate(PAIRS[n]):
            if not it: continue
            base, card = it[:2]; row = []
            if len(it) > 2:
                c, w = cell(im, r0 * 3 + card); out.append(save(c, f'actions/{base}')); prev.append((base, [c], 1)); continue
            for i in range(1, 4):
                c, w = cell(im, r0 * 3 + i); out.append(save(c, f'actions/{base}-{i}')); row.append(c)
                if w: print('주의(칸 끝에 닿음):', base, i)
            out.append(save(row[card - 1], f'actions/{base}')); prev.append((base, row, card))
    elif n in SCENES:
        k, card = SCENES[n]; row = []
        for i in range(1, k + 1):
            c, w = cell(im, i); out.append(save(c, f'actions/{n}-l-{i}')); row.append(c)
            if w: print('주의(칸 끝에 닿음):', n, i)
        out.append(save(row[card - 1], f'actions/{n}-l')); prev.append((n, row, card))
    else:
        row = []
        for i, rel in SETS[n].items():
            c, w = cell(im, i); out.append(save(c, rel)); row.append(c)
            if w: print('주의(칸 끝에 닿음):', n, i)
        prev.append((n, row, 0))
for k in range(1, 5):                                        # 옛 판이 4칸이었다가 3칸이 되면 남은 4번을 지움
    for n in names:
        if n in SCENES and SCENES[n][0] < k and os.path.exists(R + f'media/actions/{n}-l-{k}.webp'): os.remove(R + f'media/actions/{n}-l-{k}.webp')
N = os.cpu_count() or 2                                     # 흰 바탕 지우기는 한 장에 몇 초 — 나눠서 한꺼번에
ps = [subprocess.Popen([sys.executable, R + 'tools/white-bg.py'] + out[k::N], stdout=subprocess.DEVNULL) for k in range(N) if out[k::N]]
if any(q.wait() for q in ps): sys.exit('흰 바탕 지우기 실패')
T = 150; pv = Image.new('RGB', (5 * T, len(prev) * T), (60, 60, 60))
for y, (n, row, card) in enumerate(prev):
    for x, c in enumerate(row):
        t = c.resize((T - 6, T - 6)); pv.paste(t, (x * T + 3, y * T + 3))
        if card == x + 1: pv.paste((255, 200, 0), (x * T, y * T, x * T + T, y * T + 3))
pv.save('/tmp/cut-intake.jpg', quality=80)
print(len(out), '장 넣음 · 미리보기 /tmp/cut-intake.jpg (노란 줄 = 카드)')
