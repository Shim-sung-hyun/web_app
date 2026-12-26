#!/usr/bin/env python3
"""급식 그림 프롬프트 만들기 (016, 2026-12-25 선생님: 날마다 50가지쯤, 식단표가 다 찰 때까지) — 제미나이용
  python3 tools/meal-prompt.py 목록.txt [--again] [--cand 폴더/cand.json …]
     --bing   빙에 붙일 짧은 글로(2026-12-26 선생님: 빙이 그리고, 이상한 것만 걸러 제미나이로). 장마다 카드 하나, 500자 안(길면 막힘). 막힐 말은 BAN이 잡음. '이것만 다시' 카드가 없는 대신 글을 next.json의 "txt"에 두어 --list로 꺼냄. 그 장에는 "by": "빙" — meal-missing.js --plan에서 빠짐
     --again  이미 부탁한 것(next.json)이나 앱에 있는 그림(index.json)을 새 글로 다시 부탁할 때. 옛 장에서는 빠지고, 앱에 있는 그림은 "again": 1로 적힘(규칙은 비워 둠)
목록.txt 한 줄에 한 가지, 네 줄이 그림 한 장(빈 줄·# 줄은 건너뜀):
  id ¦ 이름 ¦ 갈래(side·rice·soup·snack·drink) ¦ 참고(찾은 이름:번호 또는 사진 주소, 없으면 -) ¦ 규칙(정규식, 제 이름과 다른 끝말에도 쓰려면 뒤에 ' @끝말 이름 …' — match.json ends의 이름) ¦ 생김새 ¦ 모양(없으면 갈래 기본)
  python3 tools/meal-prompt.py --list id id …   부탁해 두고 안 받은 음식을 위의 목록 글 꼴로 다시 꺼냄(글은 그대로) → 새로 쓴 줄과 섞어 날짜 차례로 놓고 --again으로 새 묶음을 만듦. 옛 글에서는 그 음식이 빠짐
  python3 tools/meal-prompt.py --day 262 195 263 …   맨 끝 글(없으면 새 글)을 오늘 그릴 차례대로 다시 엮음: 다른 글에 있던 안 받은 장은 그 글에서 이리로 옮김(글은 그대로). 하루에 그릴 수 있는 장수가 정해져 있어(2026-12-25 선생님) 한 번에 26장만 — 오늘에서 가까운 날 메뉴부터, 바꾸기와 없는 음식을 번갈아
먼저 node tools/meal-missing.js --try '정규식'으로 무엇이 걸리는지 보고, 만든 뒤 --blocked로 끝말에 막힌 것이 없는지 봄.
설명 쓰는 법(2026-12-25 선생님: 채가 우동사리처럼 길고, 너무 네모나고, 꽉 차고, 가지런함): **반찬은 빈약해 보이면 안 됨**(2026-12-26 밤 선생님, 피클: "꽉 차면 안 된다는 거지 빈약하게 보이란 건 아냐") — 전·두부 네댓 장, 김치·피클·작은 조각은 여덟에서 열두 조각을 두세 겹으로 포개 도톰한 한 무더기로 적음(펼쳐 놓지 않음). 조각을 늘리면 X자·꽃잎이 되기 쉬우니 얹힌 것·깔려 끝만 보이는 것·흘러내린 것을 나눠 적고, '가지런히·나란히·가득·수북·길게·왼쪽 반은'을 쓰지 않음(걸리면 알려 줌).
  '네모지게·네모나게·반달 모양으로·고리 모양 여섯 조각'처럼 한 가지 모양만 적으면 똑같은 조각이 타일처럼 깔림(2026-12-26 선생님, 양배추피클·곱창전골) → 큰 것·작은 것·부스러기, 접힌 것·옆으로 누운 것을 함께 적음. 국 건더기는 '대부분 잠겨, 둘은 붙어 있고 하나는 끝만 보이는'처럼 저마다 다르게 적음.
  고기·튀김·전은 다섯 조각이면 X자, 여섯·일곱 조각이면 꽃잎처럼 둥글게 놓이기 쉬움(2026-12-26 선생님, 돼지갈비후라이드·파닭) → 큰 것·중간 것·작은 것을 섞어 네댓에서 일고여덟 조각을 두 겹으로 포개고, 어느 것이 위에 얹히고 어느 것이 밑에 깔리는지 다르게 적음. --list로 꺼낸 옛 글이 '세 조각'이면 늘려 고침.
  초록 잎·국물·볶음 위의 큰 조각(오이·사과·햄·순대·국거리 고기)은 네 귀퉁이와 가운데에 하나씩, 주사위 다섯처럼 놓이기 쉬움(2026-12-27, 419~451번) → "놓지 마"만으로는 안 됨. 자리를 콕 집어 적음: "세 조각은 한 군데에 붙어 겹쳐 있고, 두 조각은 밑에 깔려 가장자리만 보이고, 다른 쪽에는 채소만 있어".
  간식(snack)은 대부분 한 개만(2026-12-26 선생님, 국화빵·망고바). 팝콘·젤리처럼 한 개로는 안 되는 것만 7째 칸에 모양을 적음(예: 작게 한 줌 쥐었다 놓은 모양). 몇 개일지 모르면 media/meal/count.json(선생님이 tools/meal-count.html에서 고르신 것)을 봄.
  채·나물·줄기는 '손가락 마디 두 개 길이'나 '새끼손가락 길이로 짧게 자른'이라고 적음(길어도 가운뎃손가락). 덮밥은 '밥 위에 한 국자 얹은, 한쪽으로 치우쳐 하얀 밥이 보이는'.
하는 일: media/prompts/PROMPTS-016-food-N.txt, copy.html FILES 한 줄, media/meal/next.json의 sheets(받을 그림, 규칙까지).
받으면: 하나하나 보고 tools/meal-food.py로 넣기 → next.json의 rule을 match.json 맨 위에 → say.json 한 줄 → next.json에서 그 장을 지움."""
import datetime, glob, json, os, re, sys, urllib.parse as U
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P = lambda *a: os.path.join(R, *a); A = sys.argv[1:]; C = {}; AG = '--again' in A; BI = '--bing' in A; A = [a for a in A if a not in ('--again', '--bing')]
def asked():   # 안 받은 음식 → 목록 글 한 줄(그 장의 '이것만 다시' 카드에서)
    N = json.load(open(P('media/meal/next.json'), encoding='utf-8')); T = {}; D = {}
    for s in N['sheets']:
        if s.get('by'):
            for p in s['pieces']: D[p['id']] = [p['id'], p['name'], p['kind'], p['txt'][0], p.get('rule', '') + (' @' + p['ends'] if p.get('ends') else ''), p['txt'][1]] + p['txt'][2:]
            continue
        t = T.setdefault(s['note'], open(P('media/prompts', s['note']), encoding='utf-8').read()); b = next(x for x in re.split(r'(?m)^(?=━+ \d+ ·)', t) if re.match(rf"━+ {s['n']} ·", x))
        for p in s['pieces']:
            c = b.split(f"■ {p['name']} — 이것만 다시\n")[1].split('\n▲')[0]; u = re.search(r'^그림 붙이기: (\S+)', c, re.M); w = c.split('▼\n')[1]; w = re.split(r'(?<=[.!]) ', re.sub(r'^.*?[을를] 그려 줘\. ', '', w, count=1)); i = next(i for i, x in enumerate(w) if re.search(r'로 그려 줘\.$', x))
            sh = re.sub(r'(으로|로) 그려 줘\.$', '', w[i]); d = ' '.join(x for x in w[:i] if not x.startswith('올린 사진은'))
            D[p['id']] = [p['id'], p['name'], p['kind'], u[1] if u else '-', p.get('rule', '') + (' @' + p['ends'] if p.get('ends') else ''), d] + ([sh] if sh != SH[p['kind']] else [])
    return D
if '--day' in A:
    W = [int(x) for x in A[A.index('--day') + 1:]]; assert len(set(W)) == len(W); cut = lambda t: re.split(r'(?m)^(?=━+ \d+ ·)', t); num = lambda b: int(re.match(r'━+ (\d+)', b)[1]); FL = lambda f: open(P('media/prompts', f), encoding='utf-8').read()
    N = json.load(open(P('media/meal/next.json'), encoding='utf-8')); S = {s['n']: s for s in N['sheets']}; bad = [n for n in W if n not in S]; assert not bad, ('안 받은 장이 아님', bad)
    day = str((datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=9)).date()); mx = max(int(re.search(r'food-(\d+)', q)[1]) for q in glob.glob(P('media/prompts/PROMPTS-016-food-*.txt')) if re.search(r'food-(\d+)', q))
    name = f'PROMPTS-016-food-{mx}.txt'; H0 = cut(FL(name)); left = [num(b) for b in H0[1:] if num(b) in S and num(b) not in W]; assert not left or all(S[n]['note'] == name for n in left)
    if left: name = f'PROMPTS-016-food-{mx + 1}.txt'   # 맨 끝 글에 빠지는 장이 있으면 그 글은 두고 새 글로
    B = {}; c = P('media/prompts/copy.html'); T = open(c, encoding='utf-8').read(); g = sum(len(S[n]['pieces']) for n in W); title = f'016 — 오늘 뭐먹?, 급식 음식 {g}가지, {len(W)}장(제미나이, {day}) — 하루에 그릴 만큼, 위에서부터'
    for f in {S[n]['note'] for n in W}:
        q = cut(FL(f)); B.update({num(b): b for b in q[1:] if num(b) in W}); rest = [b for b in q[1:] if num(b) not in W]
        if f != name:   # 남은 장 수로 제목도 맞춤
            z = f'급식 음식 {sum(b.count(" — 이것만 다시") for b in rest)}가지'; q[0] = re.sub(r'급식 음식 \d+가지, \d+장', f'{z}, {len(rest)}장', q[0], count=1)
            T = re.sub(rf"(?m)^( \['{re.escape(f)}','[^']*?)급식 음식 \d+가지, [^']*?\d+장", lambda m: m[1] + f'{z}, 남은 {len(rest)}장', T)
            open(P('media/prompts', f), 'w', encoding='utf-8').write(''.join([q[0].split('※')[0].rstrip('\n') + f'\n※ {len(q) - 1 - len(rest)}장은 {name}로 옮겼습니다. 여기 있는 것만 남은 것입니다.\n\n'] + rest))
    assert set(B) == set(W), set(W) - set(B); o = [f'016 오늘 뭐먹? — 급식 음식 {g}가지, {len(W)}장, 제미나이용 ({day})', '오늘에서 가까운 날의 급식 메뉴부터 놓았습니다. 위에서부터 그리시고, 못 그린 장은 다음 묶음에 다시 넣어 드립니다.'] + [l for l in H0[0].split('\n')[1:] if l.strip() and not l.startswith(('※', '많이 나오는', '오늘에서 가까운'))]
    for n in W: B[n] = re.sub(r'(━+ \d+ · .*?)(?: · (?:옛 그림 바꾸기|없는 음식))?\n', lambda m: m[1] + (' · 옛 그림 바꾸기' if any(p.get('again') for p in S[n]['pieces']) else ' · 없는 음식') + '\n', B[n], count=1).rstrip('\n') + '\n\n'; S[n]['note'] = name
    open(P('media/prompts', name), 'w', encoding='utf-8').write('\n'.join(o) + '\n\n' + ''.join(B[n] for n in W)); json.dump(N, open(P('media/meal/next.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    T = re.sub(rf"\n \['{re.escape(name)}'.*", '', T); k = 'const FILES=[\n'; assert T.count(k) == 1; T = T.replace(k, k + f" ['{name}','{title}'],\n"); open(c, 'w', encoding='utf-8').write(T)
    print(f'{name}: {len(W)}장 {g}가지\nhttps://shim-sung-hyun.github.io/web_app/media/prompts/copy.html?f={name}'); sys.exit()
if '--cand' in A:
    i = A.index('--cand'); [C.update(json.load(open(f, encoding='utf-8'))) for f in A[i + 1:]]; A = A[:i]
SH = {'side': '학교 급식에서 집게나 국자로 한 번 떠 담은 한 사람 몫', 'rice': '학교 급식에서 주걱으로 떠 담은 한 사람 몫', 'soup': '둥근 하얀 그릇에 담은 모양', 'snack': '접시 없이 딱 한 개만 놓은 모양', 'drink': '탁자 위에 세워 놓은 것을 바로 앞에서 본 모양', 'myeon': '학교 급식에서 집게로 한 번 집어 담은 한 사람 몫', 'juk': '둥근 하얀 그릇에 담은 모양'}
if '--list' in A:
    D = asked(); W = A[A.index('--list') + 1:] or list(D); bad = [k for k in W if k not in D]; assert not bad, ('안 받은 음식이 아님', bad); print('\n'.join(' ¦ '.join(D[k]) for k in W)); sys.exit()
NAT = {'juk': '작은 건더기는 죽 속에 고르지 않게 섞여 있어. 윗면은 숟가락 자국이 조금 남아 매끈하지 않고, 고명을 한가운데에 동그랗게 모아 놓지 마.', 'side': '양은 빈약하지도 넘치지도 않게, 도톰하게 쌓인 한 무더기를 집게로 집어 툭 떨어뜨린 모양이야. 조각들은 한쪽으로 몰려 두세 겹으로 포개지고, 한두 조각만 옆으로 굴러 나와 있어서 왼쪽과 오른쪽, 위와 아래의 모양이 서로 달라. 조각은 크기와 놓인 방향이 제각각이고, 밑에 깔린 조각은 일부만 보여. 가운데 하나를 두고 둘레에 꽃잎처럼 돌려 놓거나, X자로 벌려 놓거나, 줄을 맞추거나, 같은 간격으로 늘어놓지 마. 전체를 네모나 동그라미로 다듬지 마.', 'rice': '밥은 한 공기만큼 도톰하게, 가로로 조금 퍼진 소복한 덩어리이고 가장자리에 밥알이 들쭉날쭉해. 위를 고르게 펴거나 전체를 네모나 동그라미로 다듬지 마.', 'soup': '국자로 떠서 막 부은 것처럼, 건더기는 빈약하지 않을 만큼 들어 있고 저마다 다른 깊이로 잠겨 있어. 거의 다 잠겨 국물 밑으로 비치는 것도 있고, 비스듬히 끝만 내민 것도 있어. 건더기는 한쪽에 몰려 서로 겹치고 다른 쪽은 국물만 보여. 같은 재료라도 크기와 모양, 보이는 면이 모두 달라. 같은 간격으로 띄우거나 가운데를 중심으로 둥글게 돌려 놓지 마.', 'snack': '저마다 딱 한 개씩만 그려 줘. 같은 것을 두 개 이상 그리지 말고, 옆에 반쪽이나 조각을 덧붙이지 마.', 'myeon': '면은 한 그릇만큼 도톰하게, 집게로 한 번 집어 놓은 타래가 느슨하게 풀려 있고 면 끝이 여기저기 보여. 전체를 네모나 동그라미로 다듬지 마.'}
MY = lambda f: 'side' if f[1].endswith('초밥') else 'juk' if f[2] == 'soup' and f[1].endswith('죽') else 'myeon' if f[2] == 'rice' and re.search('(국수|면|우동|스파게티|파스타|짜계치)$', f[1]) else f[2]   # 밥 칸에 놓는 면은 밥알 이야기 대신 면 이야기
THIN = re.compile('채 ?[썬썰]|가늘고 짧|짧고 가[는늘]|(?![야잎부]채)[가-힣]채[가-힣 ]|나물|줄기|가닥'); STIFF = re.compile('(?:다섯|여섯|일곱|여덟) ?(?:개|조각|쪽|장|토막)|가지런|나란|가득|수북|넉넉|줄줄|길게|[왼오][^ ]*쪽 반|줄로 놓')
def nat(L):   # 자연스럽게 담는 말: 갈래마다 한 번씩
    k = list(dict.fromkeys(MY(f) for f in L if NAT.get(MY(f)) and not (len(f) > 6 and f[6] and (f[2] == 'snack' or '한 개' in f[6]))))   # 모양을 따로 적은 간식(팝콘 한 줌처럼)에는 '한 개만'을 쓰지 않음
    W = {'side': '반찬', 'rice': '밥', 'soup': '국', 'snack': '간식', 'myeon': '면', 'juk': '죽'}
    one = [f[1] for f in L if f[2] == 'snack' and not (len(f) > 6 and f[6])]; who = '·'.join(one) + ': ' if one and len(one) < sum(f[2] == 'snack' for f in L) else ''
    s = ''.join(' ' + (who if x == 'snack' and who else f'{W[x]}: ' if len(k) > 1 else '') + NAT[x] for x in k)
    if any(f[2] == 'snack' and len(f) > 6 and f[6] for f in L): s += ' 여러 개를 놓은 간식은 한쪽으로 몰아 놓고, 줄을 맞추거나 X자로 벌리거나 가운데 하나를 두고 꽃잎처럼 돌려 놓지 마. 크기와 놓인 방향은 제각각이야.'
    return s + (' 채 썬 재료와 나물 줄기는 모두 새끼손가락보다 짧게 잘려 있어서 잘린 끝이 여기저기 보여.' if any(THIN.search(f[5]) for f in L if f[2] in ('side', 'rice')) else '')
J = lambda w, a, b: w + (a if (ord(w[-1]) - 0xAC00) % 28 else b) if '가' <= w[-1] <= '힣' else w + b
RO = lambda w: w + ('으로' if w[-1] == ')' or (ord(w[-1]) - 0xAC00) % 28 not in (0, 8) else '로')
F = [[x.strip() for x in l.split(' ¦ ')] for l in open(A[0], encoding='utf-8') if l.strip() and l[0] != '#']; assert len(F) % 4 == 0, len(F)
for f in F: f[5] = re.sub(rf'^{re.escape(f[1])}[은는] ', '', f[5])   # 생김새 앞에 이름을 또 적으면 뺌("피클은 피클은")
X = json.load(open(P('media/meal/index.json'), encoding='utf-8')); N = json.load(open(P('media/meal/next.json'), encoding='utf-8'))
ask = {p['id']: p for s in N['sheets'] for p in s['pieces']}; have = set(X) | set(ask); dup = [f[0] for f in F if f[0] in have]; assert AG or not dup, dup
for f in F:
    if f[2] in ('side', 'rice', 'soup') and STIFF.search(f[5]): print('가지런해지기 쉬운 말:', f[1], STIFF.findall(f[5]))
GONE = {p['id']: s['note'] for s in N['sheets'] for p in s['pieces'] if p['id'] in {f[0] for f in F}} if AG else {}
if AG:
    for s in N['sheets']: s['pieces'] = [p for p in s['pieces'] if p['id'] not in {f[0] for f in F}]
    N['sheets'] = [s for s in N['sheets'] if s['pieces']]
def drop(gone):   # 새 묶음으로 옮긴 음식의 장을 옛 글에서 뺌(네 가지가 다 옮겨 간 장만. 남은 것이 있으면 카드만 뺌)
    c = P('media/prompts/copy.html'); T = open(c, encoding='utf-8').read(); left = {p['id']: s['n'] for s in N['sheets'] for p in s['pieces']}
    for f in {s for s in gone.values()}:
        q = re.split(r'(?m)^(?=━+ \d+ ·)', open(P('media/prompts', f), encoding='utf-8').read()); nm = {s['n']: [p['name'] for p in s['pieces']] for s in N['sheets'] if s['note'] == f}; out = []
        for b in q[1:]:
            k = int(re.match(r'━+ (\d+)', b)[1]);
            if k not in nm: continue
            h = re.split(r'(?m)^(?=■ )', b); one = [x for x in h[1:] if ' — 이것만 다시' in x.split('\n')[0]]; keep = [x for x in one if x[2:].split(' — ')[0] in nm[k]]
            out.append(h[0] + ''.join(([h[1]] if h[1] not in one and len(keep) == len(one) else []) + keep))   # 네 칸 글이 이미 빠진 장은 카드만
        g = sum(len(nm[int(re.match(r'━+ (\d+)', b)[1])]) for b in out); z = f'급식 음식 {g}가지'; q[0] = re.sub(r'급식 음식 \d+가지, (?:남은 )?\d+장', f'{z}, 남은 {len(out)}장', q[0], count=1)
        open(P('media/prompts', f), 'w', encoding='utf-8').write(''.join([q[0].split('※')[0].rstrip('\n') + ('\n\n' if out else '\n※ 모두 받았거나 새 묶음으로 옮겼습니다.\n')] + out))
        T = re.sub(rf"(?m)^( \['{re.escape(f)}','[^']*?)급식 음식 \d+가지, [^']*?\d+장", lambda m: m[1] + f'{z}, 남은 {len(out)}장', T) if out else re.sub(rf"(?m)^ \['{re.escape(f)}'.*\n", '', T)
    open(c, 'w', encoding='utf-8').write(T)
ED = {}
for f in F: f[4], _, e = f[4].partition(' @'); ED[f[0]] = {'ends': e.strip()} if e else {}; re.compile(f[4]); assert f[2] in SH, f
no = max([int(x) for q in glob.glob(P('media/prompts/PROMPTS-016-food-*.txt')) for x in re.findall(r'^━+ (\d+) ·', open(q, encoding='utf-8').read(), re.M)] + [N.get('last', 0)]) + 1   # last: 받은 장이 글에서 빠져도 번호를 다시 쓰지 않게
fn = max(int(m[1]) for q in glob.glob(P('media/prompts/PROMPTS-016-food-*.txt')) + glob.glob(P('_trash/*/media/prompts/PROMPTS-016-food-*.txt')) if (m := re.search(r'food-(\d+)', q))) + 1; name = f'PROMPTS-016-food-{fn}.txt'   # 다 받아서 버린 글의 번호도 다시 쓰지 않음
day = str((datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=9)).date())
KO = {'side': '반찬', 'rice': '밥', 'soup': '국·찌개', 'snack': '간식', 'drink': '음료'}
def bowl(L):
    s = [f[1] for f in L if f[2] == 'soup']; return '' if len(s) == len(L) else f" {'·'.join(s)} 말고는 접시나 그릇을 그리지 마." if s else ' 접시나 그릇은 그리지 마.' if any(f[2] != 'drink' for f in L) else ''
def tail(L):
    d = [f[1] for f in L if f[2] == 'drink']; t = ' 바탕은 새하얗게, 그림자 없이. '
    w = [f[1] for f in L if '글자만' in f[5]]; no_ = '설명이나 음식 이름 등의 글자도 없어. ' if not w else f"{'·'.join(w)}에 말한 글자 말고는 글자가 없어. "
    if not d: return t + no_ + '위에서 똑바로 내려다본 실제 사진처럼.'
    return t + no_ + ('실제 사진처럼.' if len(d) == len(L) else f"{J('·'.join(d), '은', '는')} 앞에서 보고, 나머지는 위에서 똑바로 내려다본 실제 사진처럼.")
o = [f'016 오늘 뭐먹? — 급식 음식 {len(F)}가지, {len(F) // 4}장, 제미나이용 ({day})', '오늘에서 가까운 날의 급식 메뉴부터 놓았습니다. 위에서부터 그리시고, 못 그린 장은 다음 묶음에 다시 넣어 드립니다.', '① 번호마다 맨 위 카드의 글만 붙여 한꺼번에 그립니다.', '② 이상하게 나온 것만 그 아래 카드로 다시 그립니다. "① 그림 복사"를 눌러 제미나이에 붙이고, 같은 단추를 다시 눌러("② 글 복사") 글을 붙이면 됩니다.', '받을 때는 그림 위의 내려받기 단추로 받아 주세요.', '사진은 다른 분들이 찍은 요리 사진이라 참고로만 씁니다.', '']
if BI: o = [f'016 오늘 뭐먹? — 급식 음식 {len(F)}가지, {len(F) // 4}장, 빙용 ({day})', '번호마다 복사해서 빙에 붙이면 됩니다. 한 장에 음식이 네 가지씩 들어 있습니다.', '규칙적으로 나오거나 이상한 것이 섞여도 그대로 받아 올려 주세요. 걸러서 제미나이 글로 다시 드립니다.', '']
BAN = re.compile('(?<!맛)살(?=[ ,을은이])|살데|뼈|찢|토막|껍질|속살|손가락|가득|나란|가지런|수북|길게')   # 빙이 막거나 가지런해지는 말
def bing(L):   # 빙 글은 500자 안 — 2026-12-26: 1200자짜리 두 장이 막혔고, 같은 것을 줄이니 한 번에 나옴
    K = ['snack' if ' 한 개.' in f[5] else 'side' if f[1].endswith('초밥') else MY(f) for f in L]; dr = all(k == 'drink' for k in K); s = [f[1] for f in L if f[2] == 'soup']; one = [f[1] for f in L if ' 한 개' in f[5] and (f[2] == 'snack' or ' 한 개.' in f[5])]
    o = [f"새하얀 바탕의 정사각형 {'음료' if dr else '음식'} 사진. 네 귀퉁이에 {'음료를 한 컵씩' if dr else '음식을 하나씩'}, 서로 닿지 않게 그려 줘."] + [f'{w}: {f[1]}. {f[5]}' for w, f in zip(('왼쪽 위', '오른쪽 위', '왼쪽 아래', '오른쪽 아래'), L)]
    if s: o.append(('모두' if len(s) == 4 else J('·'.join(s), '은', '는')) + ' 둥근 하얀 그릇에 담겨 있어. 건더기는 저마다 다른 깊이로 잠겨 한쪽에 몰려 있어.')
    if 'side' in K: o.append('집게로 툭 담은 한 사람 몫이라 두세 겹으로 포개져 도톰하고, 크기와 방향이 제각각이고 한쪽이 더 높아. 줄 맞추거나 X자, 꽃잎처럼 둥글게 놓지 마.' + (' 채 썬 것과 나물은 성냥개비처럼 짧아.' if any(THIN.search(f[5]) for f in L if f[2] == 'side') else ''))
    if 'rice' in K: o.append('밥은 주걱으로 툭 떠 놓은 것처럼 높이와 둘레가 고르지 않아.')
    if 'myeon' in K: o.append('면은 집게로 놓은 것처럼 느슨하고 높낮이가 달라.')
    if one: o.append(('모두' if len(one) == 4 else J('·'.join(one), '은', '는')) + ' 딱 한 개만, 조금 비스듬히 놓여 있어.')
    o.append('앞에서 본 실제 사진처럼. 글자와 그림자는 없이.' if dr else ('' if len(s) == 4 else f"{'나머지는 ' if s else ''}그릇과 접시 없이. ") + '글자와 그림자도 없이. 바로 위에서 내려다본 실제 사진처럼.')
    x = '\n'.join(o); assert len(x) <= 560, (len(x), x); assert not BAN.search(x), (BAN.findall(x), x); return x
for n in range(0, len(F), 4):
    L = F[n:n + 4]; q = [f[1] for f in L]; k = no + n // 4; shape = lambda f: f[6] if len(f) > 6 and f[6] else SH[MY(f)]; com = max({shape(f) for f in L}, key=lambda s: sum(shape(f) == s for f in L)); many = sum(shape(f) == com for f in L) > 1
    o += [f"━━━━━━━━ {k} · {'·'.join(dict.fromkeys(KO[f[2]] for f in L))} · {'옛 그림 바꾸기' if any(f[0] in X for f in L) else '없는 음식'}", '■ ' + ' · '.join(q) + ' (네 칸)', '▼', f"정사각형 그림 한 장을 4등분하여 {J(', '.join(q), '을', '를')} 그려 줘. 왼쪽 위, 오른쪽 위, 왼쪽 아래, 오른쪽 아래 차례야. 칸을 나누는 선은 그리지 말고, 음식끼리 닿지 않게. " + ' '.join(f"{J(f[1], '은', '는')} {f[5]}" + ('' if many and shape(f) == com else f' {RO(shape(f))} 그려 줘.') for f in L) + ('' if not many else f" {'모두' if all(shape(f) == com for f in L) else '따로 말하지 않은 것은'} {RO(com)} 그려 줘.") + nat(L) + bowl(L) + tail(L), '▲', '']
    if BI: o[-3] = bing(L); print(k, len(o[-3]), end=' ')
    for f in [] if BI else L:
        r = '' if f[3] == '-' else f[3] if f[3].startswith('http') else C[f[3].rsplit(':', 1)[0]][int(f[3].rsplit(':', 1)[1])]; s = 'https://search.naver.com/search.naver?where=image&query=' + U.quote(f[1])
        o += [f'■ {f[1]} — 이것만 다시'] + (['그림 붙이기: ' + r, '사진이 마음에 안 들면 ' + s] if r else ['맞는 사진을 못 찾았습니다. 필요하면 ' + s]) + ['▼', f"{J(f[1], '을', '를')} 그려 줘. {f[5]} " + ('올린 사진은 어떤 음식인지 알려 주는 것이니 생김새와 색만 참고하고, 똑같이 베끼지는 마. ' if r else '') + f'{RO(shape(f))} 그려 줘.' + nat([f]) + bowl([f]) + tail([f]), '▲', '']
    N['sheets'].append({'n': k, 'cells': '2x2', 'kind': 'side', 'note': name, **({'by': '빙'} if BI else {}), 'pieces': [{'id': f[0], 'name': f[1], 'kind': f[2], 'rule': f[4], **ED[f[0]], **({'again': 1} if f[0] in X else {}), **({'txt': [f[3], f[5]] + f[6:]} if BI else {})} for f in L]})
GONE and drop(GONE); open(P('media/prompts', name), 'w', encoding='utf-8').write('\n'.join(o)); N['last'] = max(x['n'] for x in N['sheets']); json.dump(N, open(P('media/meal/next.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
c = P('media/prompts/copy.html'); t = open(c, encoding='utf-8').read(); k = 'const FILES=[\n'; assert t.count(k) == 1; last = no + len(F) // 4 - 1
open(c, 'w', encoding='utf-8').write(t.replace(k, k + f" ['{name}','016 — 오늘 뭐먹?, 급식 음식 {len(F)}가지, {no}~{last}번 {len(F) // 4}장({"빙" if BI else "제미나이"}, {day})'],\n")); print(f'{name}: {no}~{last}번, {len(F)}가지\nhttps://shim-sung-hyun.github.io/web_app/media/prompts/copy.html?f={name}')
