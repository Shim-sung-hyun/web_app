#!/usr/bin/env python3
"""목록 당번의 이름 짓기 — 자료 목록(media/catalog.json)에서 한글 이름이 없는 그림에 한글 이름을 붙인다(2026-12-16 선생님).

  python3 tools/name-fill.py          # Cloudflare AI(비밀 CF_ACCOUNT_ID·CF_API_TOKEN)로 이름을 지어 media/synonyms.json "auto"에 적음
  python3 tools/name-fill.py --list   # 이름 없는 것만 보기

media-index.py가 사진 모음 제목·010 물체 이름으로 먼저 붙이고, 그래도 없는 것만 여기서 짓는다.
지은 이름이 틀리면 synonyms.json "en"에 바른 이름을 적는다(en이 auto보다 먼저).
GitHub Actions media-index.yml이 media/ 가 바뀔 때마다 이것과 media-index.py를 저절로 돌린다.
"""
import json, os, re, sys, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAT = os.path.join(ROOT, 'media/catalog.json'); SYN = os.path.join(ROOT, 'media/synonyms.json')
IMG = re.compile(r'\.(webp|png|jpe?g|svg|gif)$', re.I); HAN = re.compile('[가-힣]')
MODEL = '@cf/meta/llama-3.3-70b-instruct-fp8-fast'

items = json.load(open(CAT, encoding='utf-8'))['items']
syn = json.load(open(SYN, encoding='utf-8')); auto = syn.setdefault('auto', {})
need = {}
for e in items:
    if not IMG.search(e['path']) or any(HAN.search(n) for n in e['names']): continue
    key = (e['names'] or [os.path.splitext(os.path.basename(e['path']))[0]])[0].lower()
    if key not in auto: need.setdefault(key, e['path'])
if '--list' in sys.argv or not need:
    for k, p in need.items(): print(k, '—', p)
    print(f'이름 없는 것 {len(need)}개'); sys.exit()
acc, tok = os.environ.get('CF_ACCOUNT_ID'), os.environ.get('CF_API_TOKEN')
if not (acc and tok): print('Cloudflare 비밀이 없어 이름을 짓지 않음 — 이름 없는 것', len(need)); sys.exit()

ASK = ('아래는 한국 특수학교 학습 자료(그림·사진) 파일 이름입니다. 각 파일 이름을 학생이 찾을 한국어 낱말(짧게, 명사나 동사 기본형)로 바꿔 주세요. '
       '영어 낱말이면 뜻으로 옮기고(dress-shoes → 구두), 한국어를 로마자로 적은 것이면 한글로 되돌립니다(ttakpul → 딱풀, gunggwol → 궁궐). '
       '숫자·-art·-old 같은 꼬리는 무시합니다. JSON 객체 하나로만 답하세요: {"파일 이름": "한국어"}.\n\n')
keys = list(need)
for i in range(0, len(keys), 40):
    part = keys[i:i + 40]
    body = json.dumps({'messages': [{'role': 'user', 'content': ASK + '\n'.join(f'{k}  ({need[k]})' for k in part)}], 'max_tokens': 2048}).encode()
    req = urllib.request.Request(f'https://api.cloudflare.com/client/v4/accounts/{acc}/ai/run/{MODEL}', body,
                                 {'Authorization': 'Bearer ' + tok, 'Content-Type': 'application/json'})
    try:
        r = json.load(urllib.request.urlopen(req, timeout=120))['result']['response']
        if isinstance(r, str): r = json.loads(re.search(r'\{.*\}', r, re.S).group(0))
    except Exception as ex:
        print('이름 짓기 실패(다음 차례에 다시):', ex); break
    for k in part:
        v = str(r.get(k, '')).strip()
        if HAN.search(v) and len(v) <= 20: auto[k] = [v]; print(k, '→', v)
syn['auto'] = dict(sorted(auto.items()))
open(SYN, 'w', encoding='utf-8').write(json.dumps(syn, ensure_ascii=False, indent=1) + '\n')
