import json,os,shutil,hashlib,glob
D='/tmp/claude-0/s/522333209701/scratchpad/pron/'; H=lambda t:hashlib.sha1(t.encode()).hexdigest()[:16]
T=json.load(open('media/voice/texts.json',encoding='utf-8'))['texts']; J=[]
for h,t in T.items():
    if '비스듬히' in t and '문 하단' not in t and os.path.exists(f'media/voice/leda-0.92/{h}.mp3'): J.append(('leda-0.92',t,D+f'r4/{h}.mp3','ㅎ이 빠져 "비스드미"로 들리던 것'))
for t in ('참외를 바구니에 담았어요.','참외를 찾아 눌러요.','참외를 터뜨려요.','열쐬를 찾아 눌러요.','열쐬를 터뜨려요.'): J.append(('leda-0.90',t,D+f'r4/{H(t)}.mp3','"차메"로 들리던 것' if '참외' in t else '"열쎄"로 들리던 것'))
for t,n in (('참외를 찾아요.',2),('참외예요.',2),('열쐬를 찾아요.',1)): J.append(('leda-0.90',t,D+f'round3/{H(t)}_{n}.mp3','"차메"로 들리던 것' if '참외' in t else '"열쎄"로 들리던 것'))
t='열쐬를 바구니에 담았어요.'; J.append(('leda-0.90',t,f'/home/user/web_app/media/voice/_pending/leda-roger-2026-12-24/leda-0.90/{H(t)}.mp3','"열쎄"로 들리던 것'))
L=json.load(open('media/archive/list.json')); have={x['file'] for x in L}
for pk,t,s,why in J: assert os.path.getsize(s)>4000 and os.path.exists(f'media/voice/{pk}/{H(t)}.mp3'),t
for pk,t,s,why in J:
    h=H(t); d=f'media/voice/{pk}/{h}.mp3'; f=f'replaced/voice/{pk}/{h}.mp3'; k=2
    while f in have or os.path.exists('media/archive/'+f): f=f'replaced/voice/{pk}/{h}-{k}.mp3'; k+=1
    os.makedirs(os.path.dirname('media/archive/'+f),exist_ok=True); shutil.copy2(d,'media/archive/'+f); have.add(f); L.append({'file':f,'from':d,'kind':'replaced','date':'2026-12-24','why':f'발음 점검: {why} ({t.replace("열쐬","열쇠")})'}); shutil.copyfile(s,d)
open('media/archive/list.json','w',encoding='utf-8').write('[\n'+',\n'.join(json.dumps(x,ensure_ascii=False) for x in L)+'\n]\n'); print('바꿈',len(J))
