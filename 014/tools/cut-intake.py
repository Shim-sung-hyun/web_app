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
          'boda': (3, 3), 'deutda': (3, 3), 'yeolda': (3, 3), 'datda': (3, 3), 'beotda': (4, 4), 'utda': (3, 3), 'ulda': (3, 3), 'jada': (3, 3),
          'gidarida': (3, 2), 'geonneoda': (4, 2), 'japda': (3, 3), 'maeda': (4, 3), 'dowajuda': (4, 3),
          'meomchuda': (3, 2), 'josimhada': (3, 2)}
# 한 말에 여러 그림(2026-12-21) — 장면 두 개를 한 장에: 그림판 → [(윗줄 장면 이름, 카드 칸), (아랫줄 장면 이름, 카드 칸)]
#   셋째 값 1 = 카드 칸만 씀(장면 안 만듦), None = 안 씀: 젖은 바닥 2칸은 물을 밟음 · 가위 1·2칸은 날이 벌어져 있음(2026-12-22)
PAIRS = {'var-scene-a': [('meomchuda-s2', 2), ('meomchuda-s3', 2)], 'var-scene-b': [('meomchuda-s4', 2), ('dowajuda-s2', 3)],
         'var-scene-c': [('josimhada-s2', 2), None], 'var-scene-d': [None, ('gidarida-s2', 2)],
         'var-scene-e': [('gidarida-s3', 2), ('dowajuda-s3', 3)],
         'var-scene-f': [('josimhada-s3', 2), ('josimhada-s4', 2)], 'var-scene-g': [('beotda-l', 2), ('bureuda-l', 2)],
         # 3~5편(2026-12-22) — PROMPTS-014-learn-3·4·5-gemini.txt
         'p3-scene-a': [('oda-l', 2), ('gada-l', 2)], 'p3-scene-b': [('geotda-l', 1), ('dallida-l', 2)], 'p3-scene-c': [('anda-s2', 3), ('ireoseoda-s2', 3)],
         'p3-scene-d': [('insahada-l', 2), ('sondeulda-l', 3)], 'p3-scene-e': [('gongbuhada-l', 3), ('ilkda-l', 2)], 'p3-scene-f': [('sseuda-l', 2), ('geurida-l', 3)],
         'p3-scene-g': [('jareuda-l', 2), ('buchida-l', 2)], 'p3-scene-h': [('jiuda-l', 2), ('jeongrihada-l', 2)], 'p3-scene-i': [('nolda-l', 2), ('danggida-l', 2)],
         'p3-scene-j': [('deonjida-l', 2), ('chada-l', 2)], 'p3-scene-k': [('chumchuda-l', 1), ('noraehada-l', 2)], 'p3-scene-l': [('nolda-s2', 1), ('insahada-s2', 2)],
         'p4-scene-a': [('sada-l', 3), ('goreuda-l', 2)], 'p4-scene-b': [('juda-l', 2), ('billida-l', 3)], 'p4-scene-c': [('tada-l', 2), ('naerida-l', 2)],
         'p4-scene-d': [('beorida-l', 2), ('naerida-s2', 2)],
         'p5-scene-a': [('ilhada-l', 2), ('nareuda-l', 2)], 'p5-scene-b': [('cheongsohada-l', 2), ('jeopda-l', 2)], 'p5-scene-c': [('swida-l', 3), ('ilhada-s2', 2)],
         'p5-scene-d': [('mandeulda-l', 2), ('yorihada-l', 2)], 'p5-scene-e': [('seoljeogihada-l', 1), ('swida-s2', 3)]}
# 말길(my-board) 움직이는 그림(2026-12-22, PROMPTS-014-board-redo-gemini.txt): 이름이 말길 그대로(-l 없음). 자른 뒤 014/tools/mkscene.py <이름…>으로 칸 그림(-c)까지
PAIRS.update({'board-a': [('bakk', 3), ('otipgi', 2)], 'board-b': [('gongnori', 3), ('kikbodeutada', 3)], 'board-c': [('dowajuda', 2), ('eopseojida', 3)],
              'board-d': [('mateopda', 3), ('geumanmeokda-b', 3)], 'board-e': [('geumanmeokda', 3), ('baegopeuda', 3)],
              'board-f': [('aniyo', 3), ('deopda', 3)], 'board-g': [('hwajangsil', 2), ('jajeongeotada', 3)]})
# 바탕이 있는 곳 그림: 칸 테두리 안쪽만 꽉 차게 잘라 모서리를 둥글게(words/ 다른 곳 그림과 같은 꼴)
PICS = {'board-place': {1: 'words/hwajangsil-l', 2: 'words/geupsiksil-l', 3: 'words/undongjang-l', 4: 'words/bogeonsil-l', 5: 'words/gil-l', 6: 'words/jipe-l'},
        'board-thing': {1: 'words/masitneungeo', 2: 'words/gongwon-l'},
        'board-place2': {1: 'words/gyosil-l', 2: 'words/jip-l', 3: 'words/beoseu-l', 4: 'words/deuraibeu-l'}}
QUAD = {'board-place2'}   # 2칸×2칸 그림판(흰 틈 있음)
# 말길에도 쓰는 버스 장(2026-12-22): 사람이 작으니 문·창문 둘레만 크게, 여섯 칸 같은 자리로 잘라 둥근 네모로 → (말길 이름, 멈춘 그림 칸), 상자는 칸 크기에 견준 (왼쪽, 위, 변)
BOARD = {'p4-scene-c': ([('tada', 2), ('naerida', 2)], (.17, .21, .75))}
NOLOGO = {'p4-scene-b', 'board-place2'}   # 제미나이 표시를 이미 지우고 고친 그림판
# 넣는 이름이 <id>-l이 아닌 장면: 벗어요 기본은 모자(신발은 신어요와 똑같아 보임)라서 신발 장면은 '무엇을' 그림으로
BASE = {'beotda': 'beotda-o-sinbal'}
# 한 벌: 그림판 → {칸 번호: 넣을 곳}
SETS = {'who-set': {2: 'actions/chingu-l', 3: 'actions/eomma-l', 4: 'actions/appa-l', 5: 'actions/seonsaengnim-l'},
        'na-cut': {3: 'actions/na-l'},
        'things-set': {1: 'words/son-l', 2: 'words/eolgul-l', 3: 'words/bal-l', 4: 'words/sugeon-l', 5: 'words/kkot-l'},
        'moods-a': {1: 'actions/jota-l', 2: 'actions/silta-l', 3: 'actions/gippeuda-l', 4: 'actions/seulpeuda-l', 5: 'actions/hwanada-l'},
        'moods-b': {1: 'actions/museopda-l', 2: 'actions/apeuda-l', 3: 'actions/baegopeuda-l', 4: 'actions/mongmareuda-l'},
        'moods-c': {1: 'actions/nollada-l', 2: 'actions/wiheomhada-l', 3: 'actions/gwaenchanta-l', 4: 'words/sonjabi'},
        'var-obj-a': {1: 'actions/ssitda-o-eolgul', 2: 'actions/ssitda-o-bal', 3: 'actions/dakda-o-geoul', 4: 'actions/sinda-o-yangmal'},
        'var-obj-b': {1: 'actions/meokda-o-ppang', 2: 'actions/meokda-o-sagwa', 3: 'actions/masida-o-uyu', 4: 'actions/masida-o-juseu', 5: 'actions/boda-o-chaek'},
        'var-obj-c': {3: 'actions/japda-o-son'},
        'p3-obj': {1: 'actions/ilkda-o-gyogwaseo', 2: 'actions/geurida-o-namu', 3: 'actions/jareuda-o-saekjongi', 4: 'actions/buchida-o-teipeu', 5: 'actions/jeongrihada-o-gabang', 6: 'actions/gongbuhada-s2'},
        'p3-mood': {1: 'actions/bukkeureopda-l', 2: 'actions/bukkeureopda-s2', 3: 'actions/sogsanghada-l', 4: 'actions/sogsanghada-s2', 5: 'actions/geokjeongdoeda-l', 6: 'actions/geokjeongdoeda-s2'},
        'p4-obj': {1: 'actions/sada-o-gwaja', 2: 'actions/sada-o-uyu', 3: 'actions/goreuda-o-gwaja', 4: 'actions/juda-o-don', 5: 'actions/juda-o-kadeu', 6: 'actions/tada-o-jihacheol'},
        'p4-look-a': {1: 'actions/tada-o-taeksi', 2: 'actions/tteugeopda-l', 3: 'actions/chagapda-l', 4: 'actions/masitda-l', 5: 'actions/mateopda-l', 6: 'actions/sikkeureopda-l'},
        'p4-look-b': {1: 'actions/keuda-l', 2: 'actions/jakda-l', 3: 'actions/sikkeureopda-s2'},
        'p5-mood-a': {1: 'actions/mandeulda-o-keikeu', 2: 'actions/jeopda-o-jongi', 3: 'actions/sinnada-l', 4: 'actions/jeulgeopda-l', 5: 'actions/himdeulda-l', 6: 'actions/pigonhada-l'},
        'p5-mood-b': {1: 'actions/sinnada-s2', 2: 'actions/jeulgeopda-s2', 3: 'actions/himdeulda-s2', 4: 'actions/pigonhada-s2', 5: 'actions/ilhada-s3', 6: 'actions/yorihada-s2'},
        'p345-things': {1: 'words/jul-l', 2: 'words/gong-l', 4: 'words/jihacheol-l', 5: 'words/gwaja-l'},
        'var-obj-d': {1: 'actions/yeolda-o-changmun', 2: 'actions/datda-o-changmun', 3: 'actions/meokda-o-banana', 4: 'actions/deopda-s2', 5: 'actions/chupda-s2'},
        'things-b': {1: 'words/hoengdanbodo-l', 2: 'words/chaek-l', 3: 'words/sinbal-l', 4: 'words/uyu-l', 5: 'words/chaeksang-l'},
        'things-c': {1: 'words/mun-l', 2: 'words/eumak-l', 3: 'words/anjeonddi'},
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


def pic(im, k, size=512, R0=44, quad=False):
    from PIL import ImageDraw
    r, c = CELLS[k - 1]; W, H = im.size; cw, ch = W / 3, H / 2
    if quad:                                                # 흰 틈(한 줄이 거의 다 흰색)을 뺀 칸 안쪽만 다시 3×2 첫 칸 자리로
        r, c = divmod(k - 1, 2); q = im.convert('RGB').crop((c * W // 2, r * H // 2, (c + 1) * W // 2, (r + 1) * H // 2)); g = np.array(q).min(2) > 244
        ys, xs = np.where(g.mean(1) < .97)[0], np.where(g.mean(0) < .97)[0]; q = q.crop((xs[0] + 1, ys[0] + 1, xs[-1], ys[-1]))
        im = Image.new('RGB', (q.width * 3, q.height * 2), 'white'); im.paste(q, (0, 0)); r = c = 0; cw, ch = q.size
    x0, y0, x1, y1 = int(c * cw), int(r * ch), int((c + 1) * cw), int((r + 1) * ch)
    a = np.array(im.convert('RGB'))[y0:y1, x0:x1].max(2) < 90; n = 34   # 테두리선은 세 색이 모두 어두움(짙은 풀·나무와 가림)
    def inner(L):                                           # 가장자리 34점 안의 테두리선(60%↑ 어두움) 가운데 가장 안쪽 다음 줄
        h = [i for i in range(n) if L[i] > .6]; return (max(h) + 2) if h else 1
    t, b, l, rr = inner(a.mean(1)), inner(a.mean(1)[::-1]), inner(a.mean(0)), inner(a.mean(0)[::-1])
    p = im.convert('RGB').crop((x0 + l, y0 + t, x1 - rr, y1 - b)); w, h = p.size; s = min(w, h)
    p = p.crop(((w - s) // 2, (h - s) // 2, (w - s) // 2 + s, (h - s) // 2 + s)).resize((size, size), Image.LANCZOS)
    m = Image.new('L', (size * 2, size * 2)); ImageDraw.Draw(m).rounded_rectangle((0, 0, size * 2 - 1, size * 2 - 1), R0 * 2, fill=255)
    p.putalpha(m.resize((size, size), Image.LANCZOS)); return p


def save(img, rel):
    p = R + 'media/' + rel + '.webp'; img.save(p, quality=90, method=6); return p


names = sys.argv[1:] or list(SCENES) + list(SETS) + list(PAIRS) + list(PICS)
out, prev = [], []
for n in names:
    src = SH + n + ('-cut' if n in SCENES else '') + '.webp'
    if not os.path.exists(src): print('그림판 없음:', n); continue
    im = Image.open(src)
    if n not in NOLOGO and (n in PAIRS or 6 in SETS.get(n, {}) or 6 in PICS.get(n, {})):                   # 아랫줄 오른쪽 칸까지 쓰므로 제미나이 표시를 먼저 지움
        tmp = '/tmp/cut-intake-' + n + '.png'; im.convert('RGB').save(tmp)
        subprocess.run([sys.executable, R + 'tools/gemini-logo.py', tmp, '--inplace', '--force'], stdout=subprocess.DEVNULL)
        im = Image.open(tmp)
    if n in BOARD:
        from PIL import ImageDraw
        its, (bx, by, bs) = BOARD[n]; W, H = im.size; cw = W / 3; rm = Image.new('L', (1024, 1024)); ImageDraw.Draw(rm).rounded_rectangle((0, 0, 1023, 1023), 72, fill=255); rm = rm.resize((512, 512), Image.LANCZOS)
        for r0, (b, card) in enumerate(its):
            row = []
            for i in range(3):
                x, y = (i + bx) * cw, r0 * H / 2 + by * cw; q = im.convert('RGB').resize((512, 512), Image.LANCZOS, box=(x, y, x + bs * cw, y + bs * cw)); row.append(q.copy()); q.putalpha(rm); save(q, f'actions/{b}-{i + 1}')
                q.resize((384, 384), Image.LANCZOS).save(R + f'media/actions/{b}-{i + 1}-c.webp', quality=86)
                if card == i + 1: save(q, f'actions/{b}'); q.resize((384, 384), Image.LANCZOS).save(R + f'media/actions/{b}-c.webp', quality=86)
            prev.append((b, row, card))
    if n in PICS:
        row = [pic(im, i, quad=n in QUAD) for i in PICS[n]]
        for q, rel in zip(row, PICS[n].values()): save(q, rel)
        prev.append((n, [q.convert('RGB') for q in row], 0))
    elif n in PAIRS:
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
        k, card = SCENES[n]; row = []; base = BASE.get(n, n + '-l')
        for i in range(1, k + 1):
            c, w = cell(im, i); out.append(save(c, f'actions/{base}-{i}')); row.append(c)
            if w: print('주의(칸 끝에 닿음):', n, i)
        out.append(save(row[card - 1], f'actions/{base}')); prev.append((n, row, card))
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
T = 150; pv = Image.new('RGB', (6 * T, len(prev) * T), (60, 60, 60))
for y, (n, row, card) in enumerate(prev):
    for x, c in enumerate(row):
        t = c.resize((T - 6, T - 6)); pv.paste(t, (x * T + 3, y * T + 3))
        if card == x + 1: pv.paste((255, 200, 0), (x * T, y * T, x * T + T, y * T + 3))
pv.save('/tmp/cut-intake.jpg', quality=80)
print(len(out), '장 넣음 · 미리보기 /tmp/cut-intake.jpg (노란 줄 = 카드)')
