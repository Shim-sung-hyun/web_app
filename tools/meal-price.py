#!/usr/bin/env python3
"""급식 식재료 가격 당번 (016 오늘 뭐먹? 영양사용, 2026-12-26 선생님)
한국농수산식품유통공사 "최근일자 도·소매가격"(공공데이터포털 15156063, 무료·이용허락 제한 없음)에서 모든 품목의
조사일·1주 전·1달 전·1년 전 값(1kg으로 바꾼 값)을 받아 media/meal/price.json에 적음. GitHub Actions meal-price.yml이 날마다 부름.
이 자료에는 돼지고기·닭고기·달걀이 없어 축산물품질평가원 "축산물유통정보"의 일자별 소비자가격(공공데이터포털 15000577, 무료)을 함께 받아 media/meal/price-meat.json에 적음.
  DATA_GO_KR_KEY=… python3 tools/meal-price.py            가격 받기
인증키는 저장소 Settings > Secrets and variables > Actions의 DATA_GO_KR_KEY에만(코드·대화에 적지 않음). 오류가 나도 키는 찍지 않음."""
import json, os, re, sys, time, urllib.parse, urllib.request, urllib.error
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); M = os.path.join(R, 'media/meal')
KEY = os.environ.get('DATA_GO_KR_KEY', '').strip()
if not KEY: print('DATA_GO_KR_KEY가 비어 있음 — 저장소 Secrets에 넣으면 그때부터 받음'); sys.exit(0)          # 넣기 전에는 실패 메일이 가지 않게 조용히 끝냄
SK = KEY if '%' in KEY else urllib.parse.quote(KEY, safe='')          # 포털의 "Encoding" 키와 "Decoding" 키 모두 됨
hide = lambda s: s.replace(KEY, '(키)').replace(SK, '(키)')
def get(base, q):
    u = f'https://apis.data.go.kr/{base}?serviceKey={SK}&' + urllib.parse.urlencode(q); e = ''
    for i in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'charum-meal'}), timeout=40) as r: t = r.read().decode('utf-8', 'replace')
            if t.lstrip()[:1] == '{': return json.loads(t)
            e = t[:300]
        except urllib.error.HTTPError as x: e = f'{x.code} ' + x.read()[:300].decode('utf-8', 'replace')
        except Exception as x: e = str(x)
        time.sleep(4 * (i + 1))
    sys.exit('받지 못함: ' + hide(re.sub(r'\s+', ' ', e)))
def body(j):
    j = j.get('response', j); h = j.get('header', {}); b = j.get('body', {})
    if str(h.get('resultCode', '0')) not in ('0', '00', '000', 'INFO-000'): sys.exit('응답 오류: ' + hide(json.dumps(h, ensure_ascii=False)))
    it = b.get('items') or []; it = it.get('item', []) if isinstance(it, dict) else it
    return [x.get('item', x) if isinstance(x, dict) and set(x) == {'item'} else x for x in ([it] if isinstance(it, dict) else it)], int(b.get('totalCount') or 0)
num = lambda v: round(float(re.sub(r'[^\d.]', '', str(v)) or 0)) or None

def price():
    L, n, p = [], 1, 1
    while len(L) < n:
        a, n = body(get('B552845/recent/price', {'pageNo': p, 'numOfRows': 1000, 'returnType': 'JSON'}))
        if not a: break
        L += a; p += 1
    out = [{'s': x['se_cd'], 'c': x['ctgry_cd'], 'i': x['item_cd'], 'n': x['item_nm'], 'v': x.get('vrty_nm') or '', 'g': x.get('grd_nm') or '', 'u': f"{x.get('unit_sz') or ''}{x.get('unit') or ''}", 'd': x.get('exmn_ymd'),
            'p': num(x.get('exmn_dd_prc')), 'kg': num(x.get('exmn_dd_cnvs_prc')), 'w': num(x.get('ww1_bfr_cnvs_prc')), 'm': num(x.get('mm1_bfr_cnvs_prc')), 'y': num(x.get('yy1_bfr_cnvs_prc'))} for x in L]
    out = [x for x in out if x['p'] or x['w'] or x['m']]
    if len(out) < 50: sys.exit(f'품목이 너무 적음({len(out)}) — 앞의 것을 그대로 둠')
    f = os.path.join(M, 'price.json'); json.dump({'출처': '한국농수산식품유통공사 농산물유통정보(공공데이터포털)', '받은날': time.strftime('%Y%m%d', time.gmtime(time.time() + 9 * 3600)), '값': out}, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('받은 줄', len(L), '적은 줄', len(out), '날짜', sorted({x['d'] for x in out if x['d']})[-3:], '크기', os.path.getsize(f))
    for x in out[:3]: print(x)

# 고기·달걀: 하루 한 품목씩 물어야 함. 주말·쉬는 날은 값이 없어 며칠 앞까지 찾음
MEAT = [('4304', '25'), ('4304', '27'), ('4304', '28'), ('4304', '68'), ('4402', '27'), ('4301', '36'), ('4301', '40'), ('4301', '50'), ('4301', '22'), ('4401', '31'), ('4401', '37'), ('9901', ''), ('9903', ''), ('9908', '01')]
def meat():
    import xml.etree.ElementTree as E, datetime as D
    def ask(day, k, i, base):
        q = {'standYmd': day, 'judgeKind': k, **({'itemCd': i} if i else {})}
        u = f'{base}/openapi-data/service/user/grade/consumerPriceDaily?serviceKey={SK}&' + urllib.parse.urlencode(q)
        with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'charum-meal'}), timeout=25) as r: t = r.read().decode('utf-8', 'replace')
        x = E.fromstring(t); c = x.findtext('.//resultCode') or x.findtext('.//returnReasonCode') or '?'
        if c not in ('00', '0'): raise RuntimeError(f"{c} {x.findtext('.//resultMsg') or x.findtext('.//returnAuthMsg') or ''} {x.findtext('.//errMsg') or ''}")
        return [{e.tag: (e.text or '').strip() for e in it} for it in x.iter('item')]
    today = D.datetime.utcnow() + D.timedelta(hours=9); base = None; e = ''
    for b in ('https://data.ekape.or.kr', 'http://data.ekape.or.kr'):          # 설명서의 주소는 http. https가 되면 그쪽으로
        try: ask((today - D.timedelta(days=1)).strftime('%Y%m%d'), '4304', '27', b); base = b; break
        except Exception as x: e += f' [{b.split(":")[0]}] {type(x).__name__} {x}'
    if not base: return print('고기·달걀은 받지 못함(활용신청을 했는지 볼 것, 앞의 것을 그대로 둠):', hide(re.sub(r'\s+', ' ', e))[:500])
    from concurrent.futures import ThreadPoolExecutor
    def find(j):                                  # 한 품목의 한 때 값: 쉬는 날이면 하루씩 앞으로
        (tag, ago), (k, i) = j
        for back in range(6):
            day = (today - D.timedelta(days=ago + back)).strftime('%Y%m%d')
            try: L = [x for x in ask(day, k, i, base) if num(x.get('ntslPrc')) and re.match(r'20\d{6}$', x.get('standYmd', ''))]
            except Exception as x: return tag, k, i, [], f'{k} {i} {day} ' + hide(str(x))[:120]
            if L: return tag, k, i, L, ''
        return tag, k, i, [], f'{k} {i} {tag} 값 없음'
    O = {}
    with ThreadPoolExecutor(4) as T: R4 = list(T.map(find, [(t, m) for t in (('kg', 0), ('w', 7), ('m', 30), ('y', 364)) for m in MEAT]))
    for tag, k, i, L, e in R4:
        if e: print(e)
        for x in L:
            o = O.setdefault('|'.join((k, x.get('itemCd') or i, x.get('grdNm', ''))), {'n': x.get('judgeKindNm', ''), 'v': x.get('itemNm', ''), 'g': x.get('grdNm', ''), 'u': x.get('unit', '')})
            o[tag] = num(x['ntslPrc'])
            if tag == 'kg': o['d'] = x['standYmd']
    out = [{'c': a, **b} for a, b in O.items()]
    for x in out: print(x)
    if len(out) < 5: return print('고기 품목이 너무 적음 — 앞의 것을 그대로 둠')
    json.dump({'출처': '축산물품질평가원 축산유통정보(공공데이터포털)', '받은날': today.strftime('%Y%m%d'), '값': out}, open(os.path.join(M, 'price-meat.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
# 공공데이터포털은 GitHub에서 연결이 끊기는 때가 있음 → 하나가 안 되어도 나머지는 받고, 앞의 값은 그대로 둠. 이레 넘게 못 받으면 그때 실패로 알림
for f in (price, meat):
    try: f()
    except SystemExit as x: print(f.__name__, x)
    except Exception as x: print(f.__name__, type(x).__name__, hide(str(x))[:300])
def old(f):
    try: return (time.time() + 9 * 3600 - time.mktime(time.strptime(json.load(open(os.path.join(M, f), encoding='utf-8'))['받은날'], '%Y%m%d'))) / 86400
    except Exception: return 0
if max(old('price.json'), old('price-meat.json')) > 8: sys.exit('이레 넘게 새 가격을 받지 못함')
