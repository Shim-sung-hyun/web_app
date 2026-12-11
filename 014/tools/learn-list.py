# 014 학습 앱 다섯 편 모을 것 목록 만들기: python3 014/tools/learn-list.py → 014/학습-모을-목록.md · 014/학습-목소리-목록.txt (낱말 데이터 P를 고친 뒤 다시 돌림)
import os, itertools
R='/home/user/web_app/'; A=R+'media/actions/'; W=R+'media/words/'
def has(p): return os.path.exists(p)
def B(w): c=ord(w[-1])-0xAC00; return 0<=c<=11171 and c%28!=0
subj=lambda w:'나는' if w=='나' else w+('이' if B(w) else '가')
obj=lambda w:w+('을' if B(w) else '를')
# (id, 기본형, 해요, 했어요, 할래요, kind, 그림이름 or '', [무엇을], 꾸밈말, me, 메모)
T={'son':'손','eolgul':'얼굴','bal':'발','chaeksang':'책상','geoul':'거울','ot':'옷','sinbal':'신발','yangmal':'양말','moja':'모자','bap':'밥','sagwa':'사과','ppang':'빵','banana':'바나나','mul':'물','uyu':'우유','juseu':'주스','telrebijeon':'텔레비전','chaek':'책','mun':'문','changmun':'창문',
 'hoengdanbodo':'횡단보도','sonjabi':'손잡이','anjeonddi':'안전띠','jadongcha':'자동차','chingu':'친구','seonsaengnim':'선생님',
 'pyeonji':'편지','gyogwaseo':'교과서','kkot':'꽃','namu':'나무','jongi':'종이','saekjongi':'색종이','teipeu':'테이프','chilpan':'칠판','gabang':'가방','gong':'공','jul':'줄',
 'gwaja':'과자','beoseu':'버스','jihacheol':'지하철','taeksi':'택시','sseuregibongtu':'쓰레기','don':'돈','kadeu':'카드',
 'jongisangja':'상자','gyosil':'교실','gimbap':'김밥','keikeu':'케이크','sugeon':'수건','geureut':'그릇'}
NOIMG_T={'sonjabi','anjeonddi','jul'}
P={1:[('ireonada','일어나다','일어나요','일어났어요','일어날래요','act','',[],'번쩍',0,''),
('ssitda','씻다','씻어요','씻었어요','씻을래요','act','ssitda',['son','eolgul','bal'],'뽀득뽀득',0,''),
('dakda','닦다','닦아요','닦았어요','닦을래요','act','dakda',['chaeksang','geoul'],'쓱쓱',0,''),
('ipda','입다','입어요','입었어요','입을래요','act','otipgi',['ot'],'',0,'지금 그림은 말길의 "옷 입기(도와주세요)" 장면 — 혼자 입는 장면으로 새로'),
('sinda','신다','신어요','신었어요','신을래요','act','sinda',['sinbal','yangmal'],'',0,''),
('meokda','먹다','먹어요','먹었어요','먹을래요','act','meokda',['bap','sagwa','ppang','banana'],'냠냠',0,''),
('masida','마시다','마셔요','마셨어요','마실래요','act','masida',['mul','uyu','juseu'],'꿀꺽꿀꺽',0,''),
('boda','보다','봐요','봤어요','볼래요','act','boda',['telrebijeon','chaek'],'',0,'지금 그림은 눈을 가리킴 — 텔레비전을 보는 장면으로'),
('deutda','듣다','들어요','들었어요','들을래요','act','deutda',[],'',0,''),
('yeolda','열다','열어요','열었어요','열래요','act','yeolda',['mun','changmun'],'활짝',0,''),
('datda','닫다','닫아요','닫았어요','닫을래요','act','datda',['mun','changmun'],'꽉',0,''),
('beotda','벗다','벗어요','벗었어요','벗을래요','act','beotda',['sinbal','yangmal','moja'],'',0,''),
('jada','자다','자요','잤어요','잘래요','act','jada',[],'쿨쿨',0,''),
('utda','웃다','웃어요','웃었어요','웃을래요','act','',[],'하하',0,''),
('ulda','울다','울어요','울었어요','','act','',[],'엉엉',0,''),
('jota','좋다','좋아요','좋았어요','','state','jota',[],'',1,''),('silta','싫다','싫어요','싫었어요','','state','silta',[],'',1,''),
('gippeuda','기쁘다','기뻐요','기뻤어요','','state','gippeuda',[],'',0,''),('seulpeuda','슬프다','슬퍼요','슬펐어요','','state','seulpeuda',[],'',0,''),
('hwanada','화나다','화나요','화났어요','','state','hwanada',[],'',0,''),('museopda','무섭다','무서워요','무서웠어요','','state','museopda',[],'',1,''),
('apeuda','아프다','아파요','아팠어요','','state','apeuda',[],'',0,''),('baegopeuda','배고프다','배고파요','배고팠어요','','state','baegopeuda',[],'',0,''),
('mongmareuda','목마르다','목말라요','목말랐어요','','state','mongmareuda',[],'',0,''),('jollida','졸리다','졸려요','졸렸어요','','state','jollida',[],'',0,''),
('deopda','덥다','더워요','더웠어요','','state','deopda',[],'',0,''),('chupda','춥다','추워요','추웠어요','','state','chupda',[],'',0,'')],
2:[('meomchuda','멈추다','멈춰요','멈췄어요','멈출래요','act','',[],'딱',0,'걷다가 멈춤(빨간불 앞)'),
('gidarida','기다리다','기다려요','기다렸어요','기다릴래요','act','gidarida',[],'가만히',0,'4편에서도 씀(버스를 기다려요)'),
('geonneoda','건너다','건너요','건넜어요','건널래요','act','',['hoengdanbodo'],'천천히',0,''),
('japda','잡다','잡아요','잡았어요','잡을래요','act','',['son','sonjabi'],'꼭',0,'친구 손을 잡음 / 버스 손잡이'),
('maeda','매다','매요','맸어요','맬래요','act','',['anjeonddi'],'딸깍',0,'자동차 뒷자리에서 안전띠'),
('josimhada','조심하다','조심해요','조심했어요','조심할래요','act','',['jadongcha'],'',0,'길가에서 좌우를 살핌'),
('dowajuda','도와주다','도와줘요','도와줬어요','도와줄래요','act','dowajuda',['chingu'],'',0,'지금 그림은 "도와주세요"(부탁) — 친구를 도와주는 장면으로 새로'),
('ttwida','뛰다','뛰어요','뛰었어요','뛸래요','act','',[],'쿵쿵',0,'복도에서 뜀 — "뛰지 않아요"(안 하기)도 이 그림 + 앱이 금지 표시'),
('bureuda','부르다','불러요','불렀어요','부를래요','act','',['seonsaengnim'],'',0,'손을 모아 소리쳐 부름'),
('nollada','놀라다','놀라요','놀랐어요','','state','',[],'',0,'공통 1-2 기분 말'),
('wiheomhada','위험하다','위험해요','위험했어요','','state','',[],'',1,'차도 가까이 — 몸을 움츠림'),
('gwaenchanta','괜찮다','괜찮아요','괜찮았어요','','state','',[],'',0,'엄지 + 끄덕')],
3:[('oda','오다','와요','왔어요','올래요','act','',[],'',0,'교실 문으로 들어옴(가다와 반대 방향)'),
('gada','가다','가요','갔어요','갈래요','act','gada',[],'',0,''),
('geotda','걷다','걸어요','걸었어요','걸을래요','act','',[],'뚜벅뚜벅',0,''),
('dallida','달리다','달려요','달렸어요','달릴래요','act','',[],'쌩쌩',0,'운동장'),
('anda','앉다','앉아요','앉았어요','앉을래요','act','anda',[],'',0,''),
('ireoseoda','일어서다','일어서요','일어섰어요','일어설래요','act','ireoseoda',[],'',0,''),
('insahada','인사하다','인사해요','인사했어요','인사할래요','act','',[],'꾸벅',0,'고개 숙여 인사'),
('gongbuhada','공부하다','공부해요','공부했어요','공부할래요','act','',[],'',0,'책상에서 책·공책'),
('sseuda','쓰다','써요','썼어요','쓸래요','act','',['pyeonji'],'',0,'연필로 씀'),
('ilkda','읽다','읽어요','읽었어요','읽을래요','act','',['chaek','gyogwaseo'],'',0,''),
('geurida','그리다','그려요','그렸어요','그릴래요','act','geurida',['kkot','namu'],'쓱쓱',0,''),
('jareuda','자르다','잘라요','잘랐어요','자를래요','act','',['jongi','saekjongi'],'싹둑싹둑',0,'가위'),
('buchida','붙이다','붙여요','붙였어요','붙일래요','act','',['saekjongi','teipeu'],'',0,''),
('jiuda','지우다','지워요','지웠어요','지울래요','act','',['chilpan'],'',0,'칠판지우개'),
('jeongrihada','정리하다','정리해요','정리했어요','정리할래요','act','',['chaeksang','gabang'],'',0,''),
('nolda','놀다','놀아요','놀았어요','놀래요','act','nolda',[],'',0,''),
('deonjida','던지다','던져요','던졌어요','던질래요','act','',['gong'],'휙',0,''),
('chada','차다','차요','찼어요','찰래요','act','',['gong'],'뻥',0,''),
('danggida','당기다','당겨요','당겼어요','당길래요','act','',['jul'],'영차',0,'줄다리기 줄'),
('chumchuda','춤추다','춤춰요','춤췄어요','춤출래요','act','',[],'신나게',0,''),
('noraehada','노래하다','노래해요','노래했어요','노래할래요','act','',[],'랄랄라',0,''),
('sondeulda','손을 들다','손을 들어요','손을 들었어요','손을 들래요','act','',[],'번쩍',0,'한 덩어리 말(손을 칸에 따로 넣지 않음)'),
('bukkeureopda','부끄럽다','부끄러워요','부끄러웠어요','','state','',[],'',0,'공통 1-2 기분 말'),
('sogsanghada','속상하다','속상해요','속상했어요','','state','',[],'',0,'공통 1-2 기분 말'),
('geokjeongdoeda','걱정되다','걱정돼요','걱정됐어요','','state','',[],'',0,'공통 1-2 기분 말')],
4:[('sada','사다','사요','샀어요','살래요','act','',['ppang','gwaja','uyu'],'',0,'계산대에서 돈을 내고 받음'),
('goreuda','고르다','골라요','골랐어요','고를래요','act','',['ot','gwaja'],'',0,'둘 중 하나를 집음'),
('tada','타다','타요','탔어요','탈래요','act','tada',['beoseu','jihacheol','taeksi'],'',0,''),
('naerida','내리다','내려요','내렸어요','내릴래요','act','naerida',[],'',0,''),
('billida','빌리다','빌려요','빌렸어요','빌릴래요','act','',['chaek'],'',0,'도서관 대출대'),
('beorida','버리다','버려요','버렸어요','버릴래요','act','',['sseuregibongtu'],'',0,'쓰레기통에'),
('juda','주다','줘요','줬어요','줄래요','act','juda',['don','kadeu'],'',0,'지금 그림은 받는 장면 — 건네주는 장면으로 새로'),
('keuda','크다','커요','컸어요','','state','',[],'',0,'무엇이 어떠하다 — 사과가 커요(큰 것을 두 팔로 듦)'),
('jakda','작다','작아요','작았어요','','state','',[],'',0,'작은 것을 손가락으로 집음'),
('tteugeopda','뜨겁다','뜨거워요','뜨거웠어요','','state','tteugeopda',[],'',0,''),('chagapda','차갑다','차가워요','차가웠어요','','state','chagapda',[],'',0,''),
('masitda','맛있다','맛있어요','맛있었어요','','state','masitda',[],'',0,''),('mateopda','맛없다','맛없어요','맛없었어요','','state','mateopda',[],'',0,''),
('sikkeureopda','시끄럽다','시끄러워요','시끄러웠어요','','state','sikkeureopda',[],'',0,'')],
5:[('ilhada','일하다','일해요','일했어요','일할래요','act','',[],'열심히',0,'작업복·작업대'),
('nareuda','나르다','날라요','날랐어요','나를래요','act','',['jongisangja'],'영차영차',0,''),
('cheongsohada','청소하다','청소해요','청소했어요','청소할래요','act','',['gyosil'],'싹싹',0,'빗자루'),
('mandeulda','만들다','만들어요','만들었어요','만들래요','act','',['gimbap','keikeu'],'뚝딱',0,''),
('yorihada','요리하다','요리해요','요리했어요','요리할래요','act','',[],'보글보글',0,'냄비·국자'),
('jeopda','접다','접어요','접었어요','접을래요','act','',['sugeon','jongi'],'반듯하게',0,''),
('seoljeogihada','설거지하다','설거지해요','설거지했어요','설거지할래요','act','',[],'뽀득뽀득',0,''),
('swida','쉬다','쉬어요','쉬었어요','쉴래요','act','swida',[],'',0,''),
('sinnada','신나다','신나요','신났어요','','state','',[],'',0,''),('jeulgeopda','즐겁다','즐거워요','즐거웠어요','','state','',[],'',0,''),
('himdeulda','힘들다','힘들어요','힘들었어요','','state','',[],'',0,''),('pigonhada','피곤하다','피곤해요','피곤했어요','','state','pigonhada',[],'',0,'')]}
BOOK={1:'나와 우리 집',2:'안전하게',3:'학교에서',4:'마을에서',5:'일터에서'}
WHO=['나','친구','엄마','아빠','선생님']
def scene(img): return img and all(has(A+img+f'-{i}.webp') for i in (1,2,3))
def still(img): return img and has(A+img+'.webp')
out=[]; voice={}; newpics=[]; cnt={'s3':0,'s1':0,'n':0}
def V(b,line,kind): voice.setdefault(b,{}).setdefault(kind,[]); 
for b in P:
  VV={'낱말':[],'문장':[]}
  out.append(f'\n## {b}편 {BOOK[b]}\n')
  out.append('| 말 | 꼴 | 그림 지금 | 받을 것 | 무엇을 | 꾸밈말 | 메모 |\n|---|---|---|---|---|---|---|')
  rot=itertools.cycle(WHO[1:])
  for (i,w,hae,past,will,kind,img,objs,mim,me,memo) in P[b]:
    if kind=='act':
      if scene(img) and not memo.startswith('지금 그림은'): now='장면 3장 있음'; need='—'
      elif still(img): now='멈춘 그림만'; need='장면 3장'; cnt['s3']+=3; newpics.append((b,w,'장면 3장',i,img))
      else: now='없음'; need='장면 3장'; cnt['s3']+=3; newpics.append((b,w,'장면 3장',i,img))
    else:
      if still(img): now='있음'+(' (장면)' if scene(img) else ''); need='—'
      else: now='없음'; need='멈춘 그림 1장'; cnt['s1']+=1; newpics.append((b,w,'멈춘 그림 1장',i,img))
    forms=' · '.join(x for x in (hae,past,will) if x)
    out.append(f'| {w} | {forms} | {now} | {need} | {", ".join(T[o] for o in objs)} | {mim} | {memo} |')
    for x in (hae,past,will,mim):
      if x and x not in VV['낱말']: VV['낱말'].append(x)
    # 문장
    S=[]
    if b==4 and kind=='state':
      th={'keuda':'사과','jakda':'사과','tteugeopda':'국','chagapda':'우유','masitda':'김밥','mateopda':'김밥','sikkeureopda':'버스'}.get(i)
      S.append(subj(th)+' '+hae)
    subs=['나'] if me else ['나',next(rot),next(rot)]
    S+=[subj(s)+' '+hae for s in subs]
    for o in objs: S.append(subj(next(rot))+' '+obj(T[o])+' '+hae); S.append('나는 '+obj(T[o])+' '+hae)
    head='나는 '+(obj(T[objs[0]])+' ' if objs else '')
    S.append('어제 '+head+past); S.append('오늘 '+head+hae)
    if will: S.append('이따가 '+head+will)
    if mim: S.append(head+mim+' '+hae)
    for s in S:
      if s not in VV['문장']: VV['문장'].append(s)
  voice[b]=VV
# 사람·물건
out.append('\n## 사람·물건 그림(무엇을·누가)\n')
miss=[T[k] for k in T if k in NOIMG_T]
out.append('- 있는 그림을 씀(media/words, 007): '+', '.join(T[k] for k in T if k not in NOIMG_T and k not in ('chingu',))+' · 친구는 media/actions/chingu')
out.append('- **새로 받을 물건 그림 '+str(len(miss))+'장**: '+', '.join(miss))
out.append('- 누가: 나·친구·엄마·아빠·선생님(있음). **"나" 그림 1장 새로 권함** — 지금은 "예" 그림을 빌려 씀(자기를 가리키는 손짓).')
cnt['n']=len(miss)+1
# 목소리
common=['보고 들어요.','그림을 찾아요.','무엇을 해요?','어때요?','듣고 만들어요.','같이 해 봐요.','알맞은 말을 골라요.','모아 봐요.','다 했어요.','그림처럼 해 봐요.','어떻게 할까요?','친구가 기뻐요.','뽑기를 눌러 봐요.','어디에 넣을까요?','어제.','오늘.','이따가.','이름을 나타내는 말.','움직임을 나타내는 말.','성질이나 상태를 나타내는 말.']
names=WHO+[subj(x) for x in WHO]+sorted(set(T.values()))+sorted(set(obj(x) for x in T.values()))
care=['친구가 배고파요','친구가 목말라요','친구가 졸려요','친구가 추워요','친구가 더워요']
tot=len(common)+len(names)+len(care)+sum(len(v['낱말'])+len(v['문장']) for v in voice.values())
with open(R+'014/학습-목소리-목록.txt','w') as f:
  f.write('014 다음 말 그림판(학습) — 녹음할 말 전체 (014/학습-모을-목록.md와 함께, 2026-12-11)\n문장은 통째로 녹음(이어 붙이지 않음). 낱말은 카드를 누를 때 나는 소리.\n\n[안내 말]\n'+'\n'.join(common)+'\n\n[누가·무엇을 — 카드 소리]\n'+'\n'.join(names)+'\n\n[돌봐 주기]\n'+'\n'.join(care)+'\n')
  for b,v in voice.items():
    f.write(f'\n[{b}편 {BOOK[b]} — 낱말 {len(v["낱말"])}]\n'+'\n'.join(v['낱말'])+f'\n\n[{b}편 {BOOK[b]} — 문장 {len(v["문장"])}]\n'+'\n'.join(v['문장'])+'\n')
head=f'''# 014 다음 말 그림판(학습) — 다섯 편 모두 모을 것 (2026-12-11)
다섯 편을 다 만들고 공개만 차례로(OPEN_BOOKS). 움직임 말(동사)은 **모두 장면 3장**(-1·-2·-3, 처음→중간→끝, 앱이 넘겨 보임). 마음·몸·모습 말(형용사·기분)은 멈춘 그림 1장.
그림풍은 기준 인물(media/prompts/style-ref-014-figure.webp, 청소년 한 명, 흰 바탕). 물건은 007 낱말 그림.

## 모두 합쳐
| 무엇 | 개수 |
|---|---|
| 장면 그림(움직임 말 {cnt["s3"]//3}개 × 3장) | **{cnt["s3"]}장** |
| 멈춘 그림(마음·몸·모습 말) | **{cnt["s1"]}장** |
| 물건·"나" 그림 | **{cnt["n"]}장** |
| 그림 합계 | **{cnt["s3"]+cnt["s1"]+cnt["n"]}장** |
| 녹음할 말 | **{tot}줄** (014/학습-목소리-목록.txt) |

편마다 받을 그림:
'''
per={}
for b,w,k,i,img in newpics: per.setdefault(b,[0,[]]); per[b][0]+=3 if k=='장면 3장' else 1; per[b][1].append(w)
head+='\n'.join(f'- {b}편 {BOOK[b]}: {per[b][0]}장 — {", ".join(per[b][1])}' for b in per)+'\n'
head+='''
그림 "지금"이 '멈춘 그림만'인 말도 장면 3장을 새로 받습니다(지금 그림을 붙여 같은 사람·자리로). '지금 그림은 …' 메모가 있는 말은 말길용 장면이라 뜻이 달라 새로 받습니다(말길 그림은 그대로 둠).
'''
open(R+'014/학습-모을-목록.md','w').write(head+'\n'.join(out)+'''

## 목소리
- 녹음할 말은 014/학습-목소리-목록.txt — 안내 말, 카드 소리(낱말), 편마다 문장. 문장은 통째로(이어 붙이지 않음 — 007의 교훈).
- 앱도 이에 맞춰 고침: 문제 문장을 아무렇게나 섞지 않고 이 목록의 문장에서만 냄(뜻이 맞는 문장만, 녹음할 줄이 정해짐).
''')
print(cnt, tot, {b:(len(v['낱말']),len(v['문장'])) for b,v in voice.items()})
