import glob,json,os,re
A='/home/user/web_app/';B='/home/user/charum-meal/';H='https://shim-sung-hyun.github.io/'
rd=lambda p:open(p,encoding='utf-8').read()
def wr(p,t): open(p,'w',encoding='utf-8').write(t)
fs=[f for f in glob.glob(B+'**/*',recursive=True) if re.search(r'\.(html|js|py|txt|webmanifest|yml|json)$',f) and '/archive/' not in f and os.path.basename(f) not in('names.json',)]
for f in fs:
    t=o=rd(f)
    t=re.sub(r'web_app/(media/meal/|016/|media/prompts/(copy\.html|color-sheets/|PROMPTS-016|ref-016)|tools/meal)',r'charum-meal/\1',t)
    if f.endswith(('today-meal.html','meal-plan.html')):
        a="const BASE = '"+H+"web_app/'"; assert t.count(a)==1,f; t=t.replace(a,"const BASE = '"+H+"charum-meal/'")
    if t!=o: wr(f,t)
# 보관함 목록은 급식 것만
L=[x for x in json.load(open(A+'media/archive/list.json',encoding='utf-8')) if x['file'].startswith('replaced/meal/')]
wr(B+'media/archive/list.json','[\n'+',\n'.join(json.dumps(x,ensure_ascii=False) for x in L)+'\n]\n')
# 복사 화면: 급식 글만
p=B+'media/prompts/copy.html';t=rd(p);i=t.index('const FILES=[')+13;j=t.index(']];',i)+1
t=t[:i]+'\n'+',\n'.join(re.findall(r"(?m)^\s*(\['PROMPTS-016[^\n]*?\])(?:,.*|\];.*)?$",t[i:j]))+'\n'+t[j:];assert t.count('PROMPTS-016-food')>25;wr(p,t)
# 당번: 전체 자료 목록(web_app)은 여기 없음
for f in glob.glob(B+'.github/workflows/*.yml'):
    t=rd(f).replace("      - name: catalog\n        run: python tools/media-index.py\n",'').replace(' media/catalog.json','');wr(f,t)
# 공통 모듈: 여기 원본은 mealTable뿐, 나머지는 옆에 받아 둔 web_app에서
p=B+'tools/sync-modules.py';t=rd(p)
t=t.replace("mods = {}\nfor f in sorted(os.listdir(SRC)):\n    if f.endswith('.js'):\n        mods[f[:-3]] = open(os.path.join(SRC, f), encoding='utf-8').read().strip('\\n')\n","""# 이 저장소의 원본은 common/mealTable.js 하나. 여러 앱이 함께 쓰는 나머지는 web_app/common이 원본이라, 옆 폴더에 web_app을 함께 받아 두어야 맞춰짐.
NEAR = os.path.join(ROOT, '..', 'web_app', 'common')
if not os.path.isdir(NEAR): print('※ 옆에 web_app이 없어 mealTable만 봄 — 세션에 web_app도 함께 고를 것')
mods = {}
for d in (NEAR, SRC):
    for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if f.endswith('.js'):
            mods[f[:-3]] = open(os.path.join(d, f), encoding='utf-8').read().strip('\\n')
""");assert 'NEAR' in t
t=t.replace("    if not c and not s:\n        print(f'{name}: 넣은 앱 없음')\n        continue","    if not c and not s:\n        continue");wr(p,t)
for n in('_config.yml','index.html','README.md','CLAUDE.md'): wr(B+n,rd('/home/user/web_app/tools/attic/meal-move/new/'+n))
wr(B+'tools/check-files.py',rd('/home/user/web_app/tools/attic/meal-move/new/check-files.py'))

# 저절로 도는 시각은 앱 주소가 열리고 열쇠를 넣은 뒤에 켬(SW=1)
import sys
for f in glob.glob(B+'.github/workflows/*.yml'):
    t=rd(f)
    if not os.environ.get('SW'): t=re.sub(r"  schedule:\n    - cron: [^\n]*\n",'',t)
    wr(f,t)
