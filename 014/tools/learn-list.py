# 014 학습 앱 다섯 편 모을 것 목록 만들기: python3 014/tools/learn-list.py → 014/학습-모을-목록.md · 014/학습-목소리-목록.txt (낱말 데이터 P를 고친 뒤 다시 돌림)
import os, itertools, json
import pathlib; R=str(pathlib.Path(__file__).resolve().parents[2])+'/'; A=R+'media/actions/'; W=R+'media/words/'
def has(p): return os.path.exists(p)
def B(w): c=ord(w[-1])-0xAC00; return 0<=c<=11171 and c%28!=0
subj=lambda w:'나는' if w=='나' else w+('이' if B(w) else '가')
obj=lambda w:w+('을' if B(w) else '를')
# (id, 기본형, 해요, 했어요, 할래요, kind, 그림이름 or '', [무엇을], 꾸밈말, me, 메모)
T={'son':'손','eolgul':'얼굴','bal':'발','chaeksang':'책상','geoul':'거울','ot':'옷','sinbal':'신발','yangmal':'양말','moja':'모자','bap':'밥','sagwa':'사과','ppang':'빵','banana':'바나나','mul':'물','uyu':'우유','juseu':'주스','telrebijeon':'텔레비전','chaek':'책','mun':'문','changmun':'창문',
 'hoengdanbodo':'횡단보도','sonjabi':'손잡이','anjeonddi':'안전띠','jadongcha':'자동차','chingu':'친구','eomma':'엄마','seonsaengnim':'선생님',
 'pyeonji':'편지','gyogwaseo':'교과서','kkot':'꽃','namu':'나무','jongi':'종이','saekjongi':'색종이','teipeu':'테이프','chilpan':'칠판','gabang':'가방','gong':'공','jul':'줄',
 'gwaja':'과자','beoseu':'버스','jihacheol':'지하철','taeksi':'택시','sseuregibongtu':'쓰레기','don':'돈','kadeu':'카드',
 'jongisangja':'상자','gyosil':'교실','gimbap':'김밥','keikeu':'케이크','sugeon':'수건','geureut':'그릇','eumak':'음악','tteokguk':'떡국'}
NOIMG_T=set()
# 교육과정 다시 훑어보기(2026-12-18): 서술어 자릿수(공통 1학년 부록 — 한 자리 주어+서술어, 두 자리 주어+목적어+서술어)와 주어-서술어 호응(기본 [9국어03-03], 공통 3학년 문장의 짜임)
# - 무엇을이 있는 말(두 자리)은 '누가 + 서술어'만으로 문장을 만들지 않음('엄마가 닦아요' X)
# - THING_SUBJ: '무엇이 어떠하다'로만 쓰는 말(사람이 주어면 뜻이 달라짐 — '아빠가 맛있어요' X)
# - LONE: 한 낱말로만 쓰는 말('나는 위험해요'는 '내가 위험한 사람'이 됨)
THING_SUBJ={'keuda':'sagwa','jakda':'sagwa','tteugeopda':'tteokguk','chagapda':'uyu','masitda':'gimbap','mateopda':'gimbap','sikkeureopda':'beoseu'}
LONE={'wiheomhada'}
NO_WHEN={'keuda','jakda'}
# 한 말에 여러 그림(2026-12-21 선생님: 서술어 하나를 그림 하나로 다 못 보여 줌). 1·2단계는 기본 그림만, 3단계부터 앱이 골라 씀.
#  BO: 기본 그림 속 '무엇을' · OV: 무엇을마다 다른 카드 그림 actions/<id>-o-<무엇>.webp(멈춘 그림) — 앱은 그림이 있는 무엇을을 골라 문장과 그림을 맞춤
#  SV: 상황이 다른 그림 actions/<id>-s2…(장면이면 -s2-1…도) — 무엇을이 없는 문장에서 기본 그림과 섞어 무작위
BO={'ssitda':'son','dakda':'chaeksang','ipda':'ot','sinda':'sinbal','meokda':'bap','masida':'mul','boda':'telrebijeon','yeolda':'mun','datda':'mun','beotda':'moja','deutda':'eumak',
 'sseuda':'pyeonji','ilkda':'chaek','geurida':'kkot','jareuda':'jongi','buchida':'saekjongi','jiuda':'chilpan','jeongrihada':'chaeksang','deonjida':'gong','chada':'gong','danggida':'jul',
 'sada':'ppang','goreuda':'ot','juda':'ppang','billida':'chaek','beorida':'sseuregibongtu','tada':'beoseu','nareuda':'jongisangja','cheongsohada':'gyosil','mandeulda':'gimbap','jeopda':'sugeon','japda':'sonjabi','dowajuda':'chingu'}
OV={'ssitda':['eolgul','bal'],'dakda':['geoul'],'sinda':['yangmal'],'meokda':['ppang','sagwa','banana'],'masida':['uyu','juseu'],'boda':['chaek'],'beotda':['sinbal'],'yeolda':['changmun'],'datda':['changmun'],'japda':['son'],
 'ilkda':['gyogwaseo'],'geurida':['namu'],'jareuda':['saekjongi'],'buchida':['teipeu'],'jeongrihada':['gabang'],'sada':['gwaja','uyu'],'goreuda':['gwaja'],'juda':['don','kadeu'],'tada':['jihacheol','taeksi'],'mandeulda':['keikeu'],'jeopda':['jongi']}
# APART: 그림 하나에 둘 다 맞을 수 있는 말 — 한 문제의 보기로 함께 내지 않음(앱 distract)
APART=[('meomchuda','gidarida'),('jota','gippeuda'),('gada','geotda'),('gongbuhada','ilkda'),('gongbuhada','sseuda'),('nolda','deonjida'),('nolda','chada'),('sinnada','jeulgeopda'),('himdeulda','pigonhada'),('mandeulda','yorihada'),('ilhada','nareuda'),('ilhada','cheongsohada'),
 # 2026-12-23 다섯 편을 다시 보며 더함: 와요 그림도 걷고 있음 · 사요 그림에서도 빵·돈을 건넴 · 줄다리기도 노는 것 · 손을 든 그림이 인사처럼 보임 · 손을 잡아 일으킴 · 손을 닦아요(=씻어요)
 ('oda','geotda'),('sada','juda'),('nolda','danggida'),('insahada','sondeulda'),('japda','dowajuda'),('ssitda','dakda'),('sogsanghada','geokjeongdoeda'),
 # 섞어서: 움직임과 마음·몸이 한 그림에 함께 보이는 짝
 ('utda','gippeuda'),('utda','jota'),('ulda','seulpeuda'),('jada','jollida'),('meokda','baegopeuda'),('masida','mongmareuda'),('wiheomhada','josimhada'),('wiheomhada','meomchuda'),('swida','pigonhada'),
 # 5편 그림을 받고(2026-12-23): 수레를 미는 그림·부엌 그림이 일하는 것으로도 보임
 ('himdeulda','nareuda'),('himdeulda','ilhada'),('yorihada','ilhada')]   # 셋째 값을 주면 그 '무엇을'일 때만
# OPP: 뜻이 맞서거나 '무엇을'이 같은 짝 — 1·2단계와 처음 세 문제에서는 떼어 놓고, 3단계부터 셋 중에 고를 때 맞대어 냄(서술어를 알아야 고를 수 있게, 2026-12-23)
OPP=[('yeolda','datda'),('ipda','beotda'),('sinda','beotda'),('ireonada','jada'),('utda','ulda'),('meokda','masida'),('boda','deutda'),('jota','silta'),('gippeuda','seulpeuda'),('deopda','chupda'),
 ('meomchuda','geonneoda'),('oda','gada'),('anda','ireoseoda'),('geotda','dallida'),('sseuda','jiuda'),('sseuda','geurida'),('jareuda','buchida'),('deonjida','chada'),
 ('tada','naerida'),('keuda','jakda'),('tteugeopda','chagapda'),('masitda','mateopda'),('ilhada','swida')]
# 5단계 꾸미는 말: 어느 움직임에나 붙는 말(MIM_ANY)은 다른 말의 틀린 카드로 안 냄(천천히 먹어요도 맞는 말) · MIM_FIT = 그 움직임에 이것도 맞아서 틀린 카드로 안 내는 것(활짝 웃어요)
MIM_ANY=['천천히','열심히','신나게','가만히','반듯하게','꼭','꽉']
MIM_FIT={'utda':['활짝'],'dakda':['뽀득뽀득','싹싹'],'ssitda':['쓱쓱','싹싹'],'meokda':['꿀꺽꿀꺽','뚝딱'],'masida':['냠냠'],'ireonada':['번쩍'],'yeolda':['휙','딸깍'],'datda':['딸깍','딱','휙'],'japda':['딱'],'maeda':['딱'],
 'geonneoda':['뚜벅뚜벅'],'dallida':['휙'],'jareuda':['쓱쓱'],'chada':['휙'],'deonjida':['영차'],'danggida':['영차영차'],'chumchuda':['랄랄라'],
 'nareuda':['영차'],'ilhada':['뚝딱','영차','영차영차','쓱쓱','싹싹'],'cheongsohada':['쓱쓱','뽀득뽀득'],'seoljeogihada':['쓱쓱','싹싹'],'yorihada':['뚝딱'],'jeopda':['뚝딱']}
SO={'dowajuda-s2':'eomma'}   # 상황 그림에 '무엇을'이 정해진 것(엄마의 상자를 함께 듦)
SV={'meomchuda':3,'josimhada':3,'gidarida':2,'dowajuda':2,'wiheomhada':2,'gwaenchanta':1,'apeuda':2,'gippeuda':1,'seulpeuda':1,'hwanada':1,'museopda':1,'nollada':1,'deopda':1,'chupda':1}   # 더 받을 장 수(목록 쓸 때)   # 크기는 날마다 바뀌지 않음('어제 사과가 컸어요' X)
P={1:[('ireonada','일어나다','일어나요','일어났어요','일어날래요','act','ireonada-l',[],'벌떡',0,''),
('ssitda','씻다','씻어요','씻었어요','씻을래요','act','ssitda-l',['son','eolgul','bal'],'뽀득뽀득',0,''),
('dakda','닦다','닦아요','닦았어요','닦을래요','act','dakda-l',['chaeksang','geoul'],'쓱쓱',0,''),
('ipda','입다','입어요','입었어요','입을래요','act','ipda-l',['ot'],'',0,'지금 그림은 말길의 "옷 입기(도와주세요)" 장면 — 혼자 입는 장면으로 새로'),
('sinda','신다','신어요','신었어요','신을래요','act','sinda-l',['sinbal','yangmal'],'',0,''),
('meokda','먹다','먹어요','먹었어요','먹을래요','act','meokda-l',['bap','sagwa','ppang','banana'],'냠냠',0,''),
('masida','마시다','마셔요','마셨어요','마실래요','act','masida-l',['mul','uyu','juseu'],'꿀꺽꿀꺽',0,''),
('boda','보다','봐요','봤어요','볼래요','act','boda-l',['telrebijeon','chaek'],'',0,'지금 그림은 눈을 가리킴 — 텔레비전을 보는 장면으로'),
('deutda','듣다','들어요','들었어요','들을래요','act','deutda-l',['eumak'],'',0,''),
('yeolda','열다','열어요','열었어요','열래요','act','yeolda-l',['mun','changmun'],'활짝',0,''),
('datda','닫다','닫아요','닫았어요','닫을래요','act','datda-l',['mun','changmun'],'꽉',0,''),
('beotda','벗다','벗어요','벗었어요','벗을래요','act','beotda-l',['sinbal','yangmal','moja'],'',0,''),
('jada','자다','자요','잤어요','잘래요','act','jada-l',[],'쿨쿨',0,''),
('utda','웃다','웃어요','웃었어요','웃을래요','act','utda-l',[],'하하',0,''),
('ulda','울다','울어요','울었어요','','act','ulda-l',[],'엉엉',0,''),
('jota','좋다','좋아요','좋았어요','','state','jota-l',[],'',1,''),('silta','싫다','싫어요','싫었어요','','state','silta-l',[],'',1,''),
('gippeuda','기쁘다','기뻐요','기뻤어요','','state','gippeuda-l',[],'',0,''),('seulpeuda','슬프다','슬퍼요','슬펐어요','','state','seulpeuda-l',[],'',0,''),
('hwanada','화나다','화나요','화났어요','','state','hwanada-l',[],'',0,''),('museopda','무섭다','무서워요','무서웠어요','','state','museopda-l',[],'',1,''),
('apeuda','아프다','아파요','아팠어요','','state','apeuda-l',[],'',0,''),('baegopeuda','배고프다','배고파요','배고팠어요','','state','baegopeuda-l',[],'',0,''),
('mongmareuda','목마르다','목말라요','목말랐어요','','state','mongmareuda-l',[],'',0,''),('jollida','졸리다','졸려요','졸렸어요','','state','jollida',[],'',0,''),
('deopda','덥다','더워요','더웠어요','','state','deopda',[],'',0,''),('chupda','춥다','추워요','추웠어요','','state','chupda-l',[],'',0,'기본은 눈밭 그림(chupda-l), -s2는 말길 chupda-1 그대로 — 말길 장면의 2칸은 화난 얼굴처럼 보여 여기서는 안 씀')],
2:[('meomchuda','멈추다','멈춰요','멈췄어요','멈출래요','act','meomchuda-l',[],'딱',0,'걷다가 멈춤(빨간불 앞)'),
('gidarida','기다리다','기다려요','기다렸어요','기다릴래요','act','gidarida-l',[],'가만히',0,'4편에서도 씀(버스를 기다려요)'),
('geonneoda','건너다','건너요','건넜어요','건널래요','act','geonneoda-l',['hoengdanbodo'],'천천히',0,''),
('japda','잡다','잡아요','잡았어요','잡을래요','act','japda-l',['son','sonjabi'],'꼭',0,'친구 손을 잡음 / 버스 손잡이'),
('maeda','매다','매요','맸어요','맬래요','act','maeda-l',['anjeonddi'],'딸깍',0,'자동차 뒷자리에서 안전띠'),
('josimhada','조심하다','조심해요','조심했어요','조심할래요','act','josimhada-l',[],'',0,'계단 손잡이를 잡고 천천히(2026-12-21 — 좌우 보기는 그림으로 안 보임)'),
('dowajuda','도와주다','도와줘요','도와줬어요','도와줄래요','act','dowajuda-l',['chingu','eomma'],'',0,'지금 그림은 "도와주세요"(부탁) — 친구를 도와주는 장면으로 새로'),
('bureuda','부르다','불러요','불렀어요','부를래요','act','bureuda-l',['seonsaengnim'],'',0,'손을 모아 소리쳐 부름'),
('nollada','놀라다','놀라요','놀랐어요','','state','nollada-l',[],'',0,'공통 1-2 기분 말'),
('wiheomhada','위험하다','위험해요','위험했어요','','state','wiheomhada-l',[],'',1,'차도 가까이 — 몸을 움츠림 · 한 낱말로만(위험해요! — 문장 칸에는 넣지 않음)'),
('gwaenchanta','괜찮다','괜찮아요','괜찮았어요','','state','gwaenchanta-l',[],'',0,'엄지 + 끄덕')],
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
('juda','주다','줘요','줬어요','줄래요','act','juda',['ppang','don','kadeu'],'',0,'지금 그림은 받는 장면 — 건네주는 장면으로 새로'),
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
# 움직임 말마다 장면 장수(2026-12-11 선생님: 동작이 뜻을 전할 만큼, 말마다 다르게) — (장수, 꼴, 장면 차례, 같이 쓰는 그림)
# 꼴: 한번 = 처음→끝 한 번 보이고 멈춤 · 되풀이 = 한 바퀴를 두 번 돌고 멈춤 · 거꾸로 = 짝 말의 장면을 거꾸로(새로 안 받음)
F={
'ireonada':(4,'한번','누워 잠 → 눈 뜸 → 윗몸 일으킴 → 앉아 기지개'),
'ssitda':(4,'한번','수도꼭지 틂 → 손에 물 → 거품 내어 비빔 → 헹굼'),
'dakda':(4,'되풀이','걸레를 책상에 댐 → 왼쪽으로 문지름 → 오른쪽으로 문지름 → 닦인 자리'),
'ipda':(5,'한번','옷을 두 손으로 듦 → 머리를 넣음 → 한 팔 → 다른 팔 → 끌어내려 다 입음'),
'sinda':(4,'한번','의자에 앉아 신발 듦 → 발을 넣음 → 뒤꿈치를 당김 → 다 신고 발을 내려놓음'),
'meokda':(5,'한번','밥그릇 앞 숟가락 듦 → 밥을 뜸 → 입으로 가져감 → 입에 넣음 → 씹음'),
'masida':(4,'한번','컵을 듦 → 입에 댐 → 기울여 마심 → 컵을 내림'),
'boda':(3,'한번','텔레비전 앞에 앉음 → 리모컨으로 켬 → 화면을 바라봄(텔레비전이 그림 안에)'),
'deutda':(3,'한번','소리 나는 쪽으로 고개 → 귀에 손을 댐 → 들으며 끄덕임'),
'yeolda':(3,'한번','문 닫힘 → 반쯤 열림 → 활짝 열림'),
'datda':(0,'거꾸로','열다 장면을 거꾸로'),
'beotda':(4,'한번','신발 신은 발 → 뒤꿈치를 잡음 → 발이 빠짐 → 벗은 신발을 듦'),
'jada':(3,'한번','침대에 앉음 → 누워 이불 덮음 → 눈 감고 잠'),
'utda':(3,'되풀이','보통 얼굴 → 미소 → 소리 내어 웃음'),
'ulda':(3,'되풀이','슬픈 얼굴 → 눈물이 고임 → 눈물 흘리며 욺'),
'meomchuda':(3,'한번','걸어감 → 앞을 지나는 자전거에 갑자기 멈춤 → 가만히 섬'),
'gidarida':(3,'한번','지금 장면 그대로(시계 바늘이 감)'),
'geonneoda':(4,'한번','횡단보도 앞에 섬 → 좌우를 봄 → 건너는 중 → 건너편에 닿음'),
'japda':(3,'한번','손잡이 아래 섬 → 손을 뻗음 → 꼭 잡음'),
'maeda':(4,'한번','차 뒷자리에 앉음 → 안전띠를 당김 → 몸을 가로질러 → 딸깍 끼움'),
'josimhada':(3,'한번','계단 위에서 손잡이를 잡음 → 첫 계단을 천천히 → 가운데에서 한 칸씩'),
'dowajuda':(4,'한번','친구가 넘어져 있음 → 다가감 → 손을 내밂 → 일으켜 세움'),
'bureuda':(3,'한번','멀리 있는 선생님을 봄 → 손을 입가에 모음 → 소리쳐 부르며 손을 흔듦'),
'oda':(3,'한번','멀리 문가에 보임 → 걸어옴 → 앞에 와서 섬(가다와 반대로 다가옴)'),
'gada':(3,'한번','지금 장면 그대로'),
'geotda':(4,'되풀이','걷기 한 바퀴: 오른발 앞 → 두 발 모임 → 왼발 앞 → 두 발 모임(옆모습)'),
'dallida':(4,'되풀이','달리기 한 바퀴: 오른발 차고 → 떠 있음 → 왼발 차고 → 떠 있음(옆모습, 팔 크게)'),
'anda':(3,'한번','지금 장면 그대로'),
'ireoseoda':(0,'거꾸로','앉다 장면을 거꾸로(지금 파일 그대로)'),
'insahada':(3,'한번','바로 섬 → 허리 숙임 → 다시 섬'),
'gongbuhada':(3,'한번','책상에서 책을 폄 → 책을 읽음 → 공책에 씀'),
'sseuda':(4,'한번','연필을 듦 → 종이에 댐 → 쓰는 중(글씨 반) → 다 씀'),
'ilkda':(3,'한번','책을 폄 → 손가락으로 짚으며 읽음 → 책장을 넘김'),
'geurida':(4,'한번','도화지 앞 크레파스 듦 → 줄기 → 꽃잎 → 다 그린 꽃'),
'jareuda':(4,'한번','종이와 가위를 듦 → 가위를 벌림 → 싹둑 닫음 → 잘린 조각이 떨어짐'),
'buchida':(4,'한번','색종이 뒤에 풀칠 → 들어 올림 → 종이에 댐 → 손으로 꾹 누름'),
'jiuda':(3,'한번','칠판에 글씨 → 지우개로 반쯤 지움 → 깨끗한 칠판'),
'jeongrihada':(4,'한번','책상 위가 흩어짐 → 책을 모음 → 가방에 넣음 → 깨끗한 책상'),
'nolda':(4,'되풀이','친구와 공 주고받기: 굴림 → 공이 감 → 친구가 받음 → 함께 웃음'),
'deonjida':(4,'한번','공을 듦 → 팔을 뒤로 → 앞으로 던짐 → 공이 날아감'),
'chada':(4,'한번','공 앞에 섬 → 다리를 뒤로 → 뻥 참 → 공이 날아감'),
'danggida':(3,'한번','줄을 잡음 → 몸을 뒤로 기울임 → 발을 버티고 끌어옴'),
'chumchuda':(5,'되풀이','팔 위로 → 몸 왼쪽 → 팔 옆으로 → 몸 오른쪽 → 제자리 뛰기'),
'noraehada':(3,'되풀이','숨을 들이쉼 → 입을 크게 벌려 노래 → 입 모양이 바뀜(음표 없이)'),
'sondeulda':(3,'한번','앉아 있음 → 팔이 올라감 → 손을 번쩍'),
'sada':(5,'한번','진열대에서 빵을 집음 → 계산대에 놓음 → 돈을 냄 → 봉투를 받음 → 들고 감'),
'goreuda':(3,'한번','두 물건 앞 → 번갈아 봄(손가락) → 하나를 집음'),
'tada':(3,'한번','지금 장면 그대로'),
'naerida':(3,'한번','지금 장면 그대로'),
'billida':(4,'한번','대출대에 책을 내밂 → 사서가 확인 → 책을 받음 → 품에 안음'),
'beorida':(3,'한번','쓰레기봉투를 듦 → 쓰레기통 위로 → 넣고 손을 텀'),
'juda':(3,'한번','돈을 듦 → 점원에게 내밂 → 점원이 받음'),
'ilhada':(4,'되풀이','작업대에서 부품을 집음 → 맞춤 → 상자에 넣음 → 다음 부품을 집음(작업복)'),
'nareuda':(4,'한번','상자를 무릎 굽혀 듦 → 들고 걸음 → 선반 앞 → 내려놓음'),
'cheongsohada':(4,'되풀이','빗자루로 왼쪽 쓸기 → 오른쪽 쓸기 → 쓰레받기에 모음 → 깨끗한 바닥'),
'mandeulda':(5,'한번','김밥 재료를 펼침 → 김 위에 밥 → 재료를 올림 → 둘둘 맒 → 썬 김밥'),
'yorihada':(4,'한번','냄비에 재료를 넣음 → 국자로 저음 → 맛을 봄 → 그릇에 담음'),
'jeopda':(3,'한번','펼친 수건 → 반으로 접음 → 한 번 더 접어 반듯'),
'seoljeogihada':(4,'한번','그릇에 거품 → 수세미로 닦음 → 물에 헹굼 → 건조대에 놓음'),
'swida':(3,'한번','지금 장면 그대로'),
}
BOOK={1:'나와 우리 집',2:'안전하게',3:'학교에서',4:'마을에서',5:'일터에서'}
WHO=['나','친구','엄마','아빠','선생님']
# 새 판 그림(<id>-l)이 들어오면 저절로 그것을 씀(2026-12-22)
P={b:[t[:6]+((t[0]+'-l') if has(A+t[0]+'-l.webp') else t[6],)+t[7:] for t in L] for b,L in P.items()}
def nsc(img):
  n=0
  while img and has(A+img+f'-{n+1}.webp'): n+=1
  return n
def scene(img): return nsc(img)>=2   # 공부해요는 두 칸(책 넘김 → 공책에 씀)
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
      n,mode,seq=F[i]
      have=3 if (scene(img) and not memo.startswith('지금 그림은')) else 0
      add=max(0,n-have) if mode!='거꾸로' and not (i=='ttwida') else 0
      now='장면 3장 있음' if have else ('멈춘 그림만' if still(img) else '없음')
      need=('—' if add==0 else (f'{add}장 더' if have else f'장면 {add}장'))+f' ({mode}, {n}장)'
      if add: cnt['s3']+=add; cnt['v']=cnt.get('v',0)+1; newpics.append((b,w,add,i,img))
      memo=(memo+' · ' if memo else '')+'장면: '+seq
    else:
      if still(img): now='있음'+(' (장면)' if scene(img) else ''); need='—'
      else: now='없음'; need='멈춘 그림 1장'; cnt['s1']+=1; newpics.append((b,w,1,i,img))
    forms=' · '.join(x for x in (hae,past,will) if x)
    out.append(f'| {w} | {forms} | {now} | {need} | {", ".join(T[o] for o in objs)} | {mim} | {memo} |')
    for x in (hae,past,will,mim):
      if x and x not in VV['낱말']: VV['낱말'].append(x)
    # 문장
    S=[]
    def who_not(o):   # '선생님이 선생님을 불러요'처럼 누가와 무엇을이 같은 사람이 되지 않게
      s_=next(rot)
      return next(rot) if s_==T[o] else s_
    if i in LONE: S=[]
    elif i in THING_SUBJ:
      th=T[THING_SUBJ[i]]; S.append(subj(th)+' '+hae)
    else:
      if not objs:   # 한 자리 말만 '누가 + 서술어'
        subs=['나'] if me else ['나',next(rot),next(rot)]
        S+=[subj(s)+' '+hae for s in subs]
      for o in objs: S.append(subj(who_not(o))+' '+obj(T[o])+' '+hae); S.append('나는 '+obj(T[o])+' '+hae)
    head=(subj(T[THING_SUBJ[i]]) if i in THING_SUBJ else '나는')+' '+(obj(T[objs[0]])+' ' if objs else '')
    if i in LONE or i in NO_WHEN: head=None
    if head:
      S.append('어제 '+head+past); S.append('오늘 '+head+hae)
      if will: S.append('이따가 '+head+will)
      if mim: S.append(head+mim+' '+hae)
    for s in S:
      if s not in VV['문장']: VV['문장'].append(s)
  voice[b]=VV
# 사람·물건
out.append('\n## 사람·물건 그림(무엇을·누가)\n')
miss=[T[k] for k in T if k in NOIMG_T]
out.append('- 있는 그림을 씀(media/words, 007): '+', '.join(T[k] for k in T if k not in NOIMG_T and k not in ('chingu','eomma'))+' · 친구는 media/actions/chingu')
out.append('- **새로 받을 물건 그림 '+str(len(miss))+'장**: '+', '.join(miss))
out.append('- 누가: 나·친구·엄마·아빠·선생님(있음). **"나" 그림 1장 새로 권함** — 지금은 "예" 그림을 빌려 씀(자기를 가리키는 손짓).')
cnt['n']=len(miss)+1
# 목소리
common=['보고 들어요.','그림을 찾아요.','무엇을 해요?','어때요?','듣고 만들어요.','그림을 보고 만들어요.','한 번 더 해 봐요.','같이 해 봐요.','알맞은 말을 골라요.','모아 봐요.','다 했어요.','그림처럼 해 봐요.','어떻게 할까요?','친구가 기뻐요.','뽑기를 눌러 봐요.','어디에 넣을까요?','어제.','오늘.','이따가.','이름을 나타내는 말.','움직임을 나타내는 말.','성질이나 상태를 나타내는 말.']
names=WHO+[subj(x) for x in WHO]+sorted(set(T.values()))+sorted(set(obj(x) for x in T.values()))
care=['친구가 배고파요','친구가 목말라요','친구가 졸려요','친구가 추워요','친구가 더워요']
tot=len(common)+len(names)+len(care)+sum(len(v['낱말'])+len(v['문장']) for v in voice.values())
with open(R+'014/학습-목소리-목록.txt','w') as f:
  f.write('014 다음 말 그림판(학습) — 녹음할 말 전체 (014/학습-모을-목록.md와 함께, 2026-12-11)\n문장은 통째로 녹음(이어 붙이지 않음). 낱말은 카드를 누를 때 나는 소리.\n\n[안내 말]\n'+'\n'.join(common)+'\n\n[누가·무엇을 — 카드 소리]\n'+'\n'.join(names)+'\n\n[돌봐 주기]\n'+'\n'.join(care)+'\n')
  for b,v in voice.items():
    f.write(f'\n[{b}편 {BOOK[b]} — 낱말 {len(v["낱말"])}]\n'+'\n'.join(v['낱말'])+f'\n\n[{b}편 {BOOK[b]} — 문장 {len(v["문장"])}]\n'+'\n'.join(v['문장'])+'\n')
head=f'''# 014 다음 말 그림판(학습) — 다섯 편 모두 모을 것 (2026-12-11)
다섯 편을 다 만들고 공개만 차례로(OPEN_BOOKS). 움직임 말(동사)은 **모두 장면**(-1·-2·…) — 장수는 말마다 동작이 뜻을 전하는 데 필요한 만큼(3~5장).
장수를 정한 기준: ① 한 번 바뀌는 동작(문 열기·앉기·인사)은 처음·중간·끝 3장 ② 손에 든 물건이 여러 단계를 거치는 동작(먹기·사기·옷 입기·김밥 만들기)은 단계마다 한 장씩 4~5장 ③ 되풀이 동작(걷기·달리기·닦기·춤)은 한 바퀴 4장(춤은 5장)을 두 번 돌림 ④ 짝 말(닫다·일어서다)은 짝의 장면을 거꾸로, 새로 받지 않음.
너무 많으면 한 장 한 장이 짧아져 오히려 못 따라감 — 한 동작은 2~3초 안에 끝나게(3장 0.75초, 4장 0.6초, 5장 0.5초씩). 마음·몸·모습 말은 멈춘 그림 1장(지금 장면이 있는 춥다·덥다 등은 그대로).
그림풍은 기준 인물(media/prompts/style-ref-014-figure.webp, 청소년 한 명, 흰 바탕). 물건은 007 낱말 그림.

## 모두 합쳐
| 무엇 | 개수 |
|---|---|
| 장면 그림(움직임 말 {cnt["v"]}개, 말마다 3~5장 — 아래 표) | **{cnt["s3"]}장** |
| 멈춘 그림(마음·몸·모습 말) | **{cnt["s1"]}장** |
| 물건·"나" 그림 | **{cnt["n"]}장** |
| 그림 합계 | **{cnt["s3"]+cnt["s1"]+cnt["n"]}장** |
| 녹음할 말 | **{tot}줄** (014/학습-목소리-목록.txt) |

편마다 받을 그림:
'''
per={}
for b,w,k,i,img in newpics: per.setdefault(b,[0,[]]); per[b][0]+=k; per[b][1].append(w)
head+='\n'.join(f'- {b}편 {BOOK[b]}: {per[b][0]}장 — {", ".join(per[b][1])}' for b in per)+'\n'
head+='''
'멈춘 그림만'인 말도 장면을 새로 받습니다(지금 그림을 붙여 같은 사람·자리로). 지금 장면 3장이 있는 말이 4장 이상이면 모자란 장만 더 받습니다(지금 3장 사이·끝에 끼움). '지금 그림은 …' 메모가 있는 말은 말길용 장면이라 뜻이 달라 새로 받습니다(말길 그림은 그대로 둠).
받는 법: 3장은 지금처럼 빙에서 앞 장을 붙여 이어 받기. 4~5장은 이어 받을수록 사람·옷이 조금씩 달라지기 쉬워, 동영상(제미나이·클링)에 첫 장면을 넣어 짧은 영상으로 받고 Claude가 장면을 뽑는 쪽이 더 고름 — 먼저 먹다 하나로 두 방법을 견주어 정함.
'''
open(R+'014/학습-모을-목록.md','w').write(head+'\n'.join(out)+'''

## 목소리
- 녹음할 말은 014/학습-목소리-목록.txt — 안내 말, 카드 소리(낱말), 편마다 문장. 문장은 통째로(이어 붙이지 않음 — 007의 교훈).
- 앱도 이에 맞춰 고침: 문제 문장을 아무렇게나 섞지 않고 이 목록의 문장에서만 냄(뜻이 맞는 문장만, 녹음할 줄이 정해짐).
''')
print(cnt, tot, {b:(len(v['낱말']),len(v['문장'])) for b,v in voice.items()})

# ── 앱 낱말 만들기(2026-12-18 선생님: 다섯 편을 다 만든 뒤 하나씩 공개 — 시험판 설정에 다섯 편이 다 나오게) ──
# next-word.html의 '▼ 낱말' ~ '▲ 낱말 끝' 사이를 위 P·T와 그림 파일로 다시 씀. 그림이 새로 오면 이것만 다시 돌리면 앱에 저절로 들어감.
# 2026-12-20 선생님: 닦아요는 걸레질이라 '집에서'로, 2편 뛰어요는 뺌(달려요와 같은 그림 — 그림 하나에 이름 하나, '안 하기' 꼴을 만들 때 다시)
# 묶음: (열쇠, 이름, 설명, [낱말]) — 편마다 '섞어서'는 앱이 붙임(움직임 4 + 마음·몸·모습 4)
G={1:[('am','아침에','씻어요·먹어요·입어요',['ireonada','ssitda','ipda','sinda','meokda','masida']),
      ('home','집에서','봐요·열어요·닦아요',['dakda','boda','deutda','yeolda','datda','beotda','jada','utda','ulda']),
      ('heart','마음','좋아요·기뻐요·슬퍼요',['jota','silta','gippeuda','seulpeuda','hwanada','museopda']),
      ('body','몸','아파요·배고파요·추워요',['apeuda','baegopeuda','mongmareuda','jollida','deopda','chupda'])],
   2:[('road','길에서','멈춰요·건너요·조심해요',['meomchuda','gidarida','geonneoda','josimhada']),
      ('help','함께','잡아요·매요·도와줘요',['japda','maeda','dowajuda','bureuda']),
      ('heart','마음','놀라요·괜찮아요',['nollada','wiheomhada','gwaenchanta'])],
   3:[('move','움직여요','걸어요·앉아요·인사해요',['oda','gada','geotda','dallida','anda','ireoseoda','insahada','sondeulda']),
      ('study','공부해요','읽어요·그려요·잘라요',['gongbuhada','sseuda','ilkda','geurida','jareuda','buchida','jiuda','jeongrihada']),
      ('play','놀아요','던져요·차요·춤춰요',['nolda','deonjida','chada','danggida','chumchuda','noraehada']),
      ('heart','마음','부끄러워요·속상해요',['bukkeureopda','sogsanghada','geokjeongdoeda'])],
   4:[('do','마을에서','사요·골라요·타요',['sada','goreuda','juda','billida','beorida','tada','naerida']),
      ('look','어때요','커요·뜨거워요·맛있어요',['keuda','jakda','tteugeopda','chagapda','masitda','mateopda','sikkeureopda'])],
   5:[('work','일해요','날라요·청소해요·접어요',['ilhada','nareuda','cheongsohada','jeopda','swida']),
      ('cook','부엌에서','만들어요·요리해요',['mandeulda','yorihada','seoljeogihada']),
      ('heart','마음·몸','신나요·힘들어요·피곤해요',['sinnada','jeulgeopda','himdeulda','pigonhada'])]}
BAD_IMG={'juda'}   # 새 그림(juda-l)이 오면 저절로 풀림 —   # 지금 그림의 뜻이 반대(도와주세요·받는 장면) — 새 그림이 올 때까지 수업에 안 냄
THING_IMG={'hoengdanbodo':'words/hoengdanbodo-l.webp','chaek':'words/chaek-l.webp','sinbal':'words/sinbal-l.webp','uyu':'words/uyu-l.webp','chaeksang':'words/chaeksang-l.webp','mun':'words/mun-l.webp','eumak':'words/eumak-l.webp','moja':'words/moja-l.webp','chingu':'actions/chingu-l.webp','eomma':'actions/eomma-l.webp','ppang':'play/feed/food/bread_slice.webp','seonsaengnim':'actions/seonsaengnim-l.webp','son':'words/son-l.webp','eolgul':'words/eolgul-l.webp','bal':'words/bal-l.webp','sugeon':'words/sugeon-l.webp','kkot':'words/kkot-l.webp'}   # 2026-12-21 학습 앱 판(제미나이 한 벌) — 말길 그림은 그대로
for k in ['jul','gong','gyosil','jihacheol','gwaja']:
  if has(R+f'media/words/{k}-l.webp'): THING_IMG[k]=f'words/{k}-l.webp'
def js_s(x): return "'"+x.replace("'","\\'")+"'"
def emit_js():
  grp={i:(b,k) for b in G for (k,_,_,ids) in G[b] for i in ids}
  lines=[]
  for b in P:
    for (i,w,hae,past,will,kind,img,objs,mim,me,memo) in P[b]:
      if i not in grp: raise SystemExit('묶음이 없는 낱말: '+i)
      ok=img and still(img) and (i not in BAD_IMG or img.endswith('-l'))
      f=[f"w:{js_s(w)}",f"hae:{js_s(hae)}",f"past:{js_s(past)}"]+([f"will:{js_s(will)}"] if will else [])+[f"kind:'{kind}'",f"b:{b}",f"grp:'{grp[i][1]}'",f"img:{js_s(img) if ok else 'null'}"]
      if ok:
        if has(A+img+'-k.webp'): f.append('k:1')
        if scene(img): f.append(f'sc:{nsc(img)}')
        if has(A+img+'-1-k.webp'): f.append('sk:1')
      ob=[o for o in objs if has(R+'media/'+THING_IMG.get(o,'words/'+o+'.webp'))]
      if ob: f.append('obj:['+','.join(js_s(o) for o in ob)+']')
      if objs and not ob: f.append('tr:1')
      if mim: f.append(f"mim:{js_s(mim)}")
      if me: f.append('me:1')
      if i in THING_SUBJ: f.append(f"ts:{js_s(THING_SUBJ[i])}")
      if i in LONE: f.append('lone:1')
      if i in NO_WHEN: f.append('nowhen:1')
      if ok:
        alt=[f"{{img:{js_s(f'{i}-o-{o}')}"+(f",sc:{nsc(f'{i}-o-{o}')}" if scene(f'{i}-o-{o}') else '')+f",o:{js_s(o)}}}" for o in OV.get(i,[]) if o in ob and has(A+f'{i}-o-{o}.webp')]
        for n in range(2,10):
          v=f'{i}-s{n}'
          if has(A+v+'.webp'): alt.append(f"{{img:{js_s(v)}"+(f",sc:{nsc(v)}" if scene(v) else '')+(f",o:{js_s(SO[v])}" if v in SO else '')+'}')
        if i in BO and BO[i] in ob: f.append(f"bo:{js_s(BO[i])}")   # 그림이 없는 무엇을은 앱이 내지 않음(문장과 그림이 어긋나지 않게)
        if alt: f.append('alt:['+','.join(alt)+']')
      lines.append(f"  {i}: {{ "+', '.join(f)+' }')
  th=[f"{k}:{js_s(v)}" for k,v in T.items() if has(R+'media/'+THING_IMG.get(k,'words/'+k+'.webp'))]
  gb=[f"  {b}: {{ "+', '.join(f"{k}:[{js_s(n)},{js_s(d)}]" for (k,n,d,_) in G[b])+", mix:['섞어서','움직임과 마음·몸을 함께'] }" for b in G]
  return ('/* ▼ 낱말 — 014/tools/learn-list.py가 만듦(손으로 고치지 말고 그 파일의 P·G를 고친 뒤 python3 014/tools/learn-list.py). 그림이 새로 오면 다시 돌리면 됨\n'
    '   img: media/actions 이름(null이면 그림을 기다리는 말 — 수업에 안 나옴) · k: 원래 색 판(-k) · sc: 장면(-1·-2·-3) · sk: 장면도 -k · b: 편 · grp: 묶음\n'
    '   hae 해요 · past 했어요 · will 할래요(마음·몸 상태는 없음) · obj 무엇을(그림 있는 것만) · mim 꾸미는 말·흉내 내는 말 · me: \'나\'하고만(엄마가 좋아요는 뜻이 달라짐)\n'
    '   서술어 자릿수(공통 1학년 부록·3학년 문장의 짜임, 기본 중 9·14단원): obj가 있는 말은 무엇을이 꼭 있어야 하는 두 자리 말 — 3단계(두 칸)에서는 앱이 무엇을을 채워 두고 4단계에서 학생이 고름\n'
    '   tr: 두 자리 말인데 무엇을 그림이 아직 없음 → 1·2단계에만 · ts: 무엇이 어떠하다(사람 주어 X, 물건이 주어) · lone: 한 낱말로만 · nowhen: 어제·오늘로 바꾸지 않음 */\n'
    'const PRED = {\n'+',\n'.join(lines)+'\n};\n'
    'const APART = ['+', '.join("'"+' '.join(x[:2])+(':'+x[2] if len(x)>2 else '')+"'" for x in APART)+'];   /* 한 문제의 보기로 함께 내지 않는 짝(:무엇 = 그 무엇을일 때만) */\n'
    'const OPP = ['+', '.join(f"'{a} {b}'" for a,b in OPP)+'];   /* 뜻이 맞서는 짝 — 처음에는 떼어 놓고 3단계부터 맞대어 냄 */\n'
    'const MIM_ANY = '+json.dumps(MIM_ANY,ensure_ascii=False)+', MIM_FIT = '+json.dumps(MIM_FIT,ensure_ascii=False)+';   /* 5단계 꾸미는 말: 틀린 카드로 내지 않는 것(그 말도 맞을 수 있어서) */\n'
    'const THING = { '+', '.join(th)+' };\n'
    'const THING_IMG = { '+', '.join(f"{k}:{js_s(v)}" for k,v in THING_IMG.items())+' };\n'
    'const GROUPS_B = {\n'+',\n'.join(gb)+'\n};\n'
    '/* ▲ 낱말 끝 */')
app=R+'014/next-word.html'
h=open(app,encoding='utf-8').read()
a=h.index('/* ▼ 낱말'); z=h.index('/* ▲ 낱말 끝 */')+len('/* ▲ 낱말 끝 */')
open(app,'w',encoding='utf-8').write(h[:a]+emit_js()+h[z:])
