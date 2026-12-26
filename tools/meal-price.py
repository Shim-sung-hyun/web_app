#!/usr/bin/env python3
"""급식 식재료 가격 당번 (016 오늘 뭐먹? 영양사용, 2026-12-26 선생님)
한국농수산식품유통공사 "최근일자 도·소매가격"(공공데이터포털 15156063, 무료·이용허락 제한 없음)에서 모든 품목의
조사일·1주 전·1달 전·1년 전 값(1kg으로 바꾼 값)을 받아 media/meal/price.json에 적음. GitHub Actions meal-price.yml이 날마다 부름.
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
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'charum-meal'}), timeout=40) as r: t = r.read().decode('utf-8', 'replace')
            if t.lstrip()[:1] == '{': return json.loads(t)
            e = t[:300]
        except urllib.error.HTTPError as x: e = f'{x.code} ' + x.read()[:300].decode('utf-8', 'replace')
        except Exception as x: e = str(x)
        time.sleep(3 * (i + 1))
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

price()
