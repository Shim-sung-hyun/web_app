007 · [차름 국어] 낱말 익히기 (word-learn, 예전 이름 "글자 익히기"·"차름 한글", 제목 2026-10-25) · 버전 1 · 지금 1·2·3편 (3편 공개 2026-12-12)
   편 판: [차름 국어] 낱말 익히기 1편 · 나와 우리 집 (2편부터 "낱말 익히기 2편 · 편 이름") · 통합본은 편 없이
   파일 이름·주소·저장 칸(wl007b_*)은 그대로
   차름은 '처음'이라는 뜻으로 백기완 선생이 즐겨 쓰던 우리말입니다. 글자를 처음 배우는 학생들의 첫걸음이 되기를 바라며 지었습니다.

[파일]
- word-learn.html          웹앱 (버전 1)
- word-learn-1.html        편마다 나눈 판: 1편 나와 우리 집만 보임(2026-10-23).
- word-learn-2.html        2편 안전하게만 보임(2026-11-25). 나눈 판은 열면 늘 그 편으로 시작(2026-11-26, 전에는 공개한 첫 편=1편으로 열렸음).
                           "편" 줄에 공개한 다른 편은 점선 단추 "N편 … 열기 →"(같은 폴더의 word-learn-N.html로 감, 기록은 이어짐). 4편부터는 공개할 때 word-learn-4.html …
                           통합본(word-learn.html)과 저장 칸이 같아(wl007b_*) 기록·멈춘 곳·마친 묶음이 이어짐.
                           묶음은 통합본과 똑같음(채우는 낱말은 같은 편·앞 편에서만). 어려운 낱말 다시 넣기는 앞 편 낱말도 섞음.
                           만들기: word-learn.html(통합본)을 고친 뒤 python3 007/tools/split.py (OPEN_BOOKS 편마다 만듦)
- server-loader-1.html     내 도메인 study/007/word-learn-1.html 로 올릴 불러오기 파일(편마다 하나)
- server-loader-2.html     내 도메인 study/007/word-learn-2.html 로 올릴 것(선생님이 서버에 한 번 올림)
- word-learn-3.html        3편 학교에서만 보임(2026-12-12). server-loader-3.html → study/007/word-learn-3.html
- word-learn-2_manual.html 2편 게시판 본문, word-learn-2-promo.jpg 2편 홍보 그림, word-learn-2-01·05·17.jpg 2편 캡처(안전과 표지 묶음)
- word-learn-3_manual.html 3편 게시판 본문, word-learn-3-promo.jpg 3편 홍보 그림, word-learn-3-01·05·17.jpg 3편 캡처
                           1편 본문(word-learn_manual.html)·캡처 01~20은 그대로. 선생님 메뉴(18)·기록 그림은 두 편이 같이 씀
- (word-learn-beta.html — 베타 주소에서 넘겨 주던 것, 2026-11-25 지움)
- word-learn01~22.jpg      화면 캡처 1366×768 (설명서 그림, 21 실제 사진 · 22 간판 찾기 2026-12-12)
- word-learn_manual.html   게시판 본문용 짧은 설명서 (에디터 소스 모드에 붙여 넣기)
                           앞쪽 두 문단(차름 뜻 · 노란 안내)은 선생님이 쓴 문장(2026-10-25). 고칠 때도 이 문장을 그대로 두고, 편이 바뀌면 편 이름·낱말 수만 바꿈
- word-learn_guide.html    자세한 설명 페이지 (짧은 설명서의 "자세한 설명 보기"에서 열림)
- word-learn-promo.jpg     게시판 맨 위 홍보 그림 (1366×768)
- record-guide.html        기록 활용법(가상의 학생 홍길동의 한 달 기록 예시, 설정 화면·교사용 기록에서 연결)
- word-learn-rec1~2.jpg   기록 활용법 그림(한 장 요약 · 수준 알림과 다시 넣은 낱말)
- cloud-key.html           옛 주소 — google-tts_guide.html로 넘겨 줌. 앱의 키 안내는 세 줄을 한 줄로 줄이고 google-tts_guide에 링크(2026-11-23)
- (그림은 media/로 옮김, 2026-11-04) media/words/  낱말 그림 349장 (webp) + pics.json
                           몸 부위(손·발·눈·코·입·귀·머리·이·다리, 2편 얼굴·배·팔·무릎·손톱·발톱)는 같은 틀로 다시 그림(Gemini, 2026-10-20).
                           보기에서 그 부위만 비춤(스포트라이트, 한 번), 고르기·놀이에서는 비추지 않음.
- media/play/              놀이 그림(feed/food 먹이 · feed/animal 입 벌린 동물 · body 스티커)
- media/fonts/             학교안심 바른바탕 B (woff2)
- 기본 목소리(Google Leda, 빠르기 0.90, 3,339개)는 차름 소리 모음 ../media/voice/leda-0.90/ 에서 읽음(2026-10-22부터)
  (mp3 + index.json, 고쳐 만든 소리 기록 fixes.json 도 거기에)
- 옛 voice/leda/ · voice/fixes.json 은 2026-10-23 지움(fixes.json 은 media/voice/leda-0.90/ 에)
- (2026-11-11 _trash로) words-*.txt, words-frequency.csv, word-learn-beta-promo.jpg — 예전 판 자료, 어디서도 부르지 않음
  (예전 판 word-learn-v0.html·word-games.html은 2026-10-22에 지움 — 미리 만든 소리를 쓰지 않던 판)

[주소]
앱:   https://www.charum.org/study/007/word-learn.html (2026-10-21부터, 자료는 GitHub) · GitHub 주소 https://shim-sung-hyun.github.io/web_app/007/word-learn.html 도 그대로 열림
그림: https://shim-sung-hyun.github.io/web_app/007/word-learn01.jpg ~ word-learn20.jpg

[게시판]
- 확장 변수 app_url: 1편 글 https://www.charum.org/study/007/word-learn-1.html · 2편 글 https://www.charum.org/study/007/word-learn-2.html (통합본은 word-learn.html)
- 2편 글: 본문 word-learn-2_manual.html, 썸네일 word-learn-2-promo.jpg. 글 번호가 정해지면 오류 알리기 주소를 편마다 나눌 것(지금은 두 편 모두 1편 글 59806)
- 본문: word-learn_manual.html 내용을 소스 모드에 붙여 넣기
- 썸네일: word-learn-promo.jpg 한 장

[저장 칸]
- 학생 명단: webapp.students (다른 앱과 함께 씀, 학생 칸 wl = 수준)
  2026-11-04부터 넣기·빼기는 공통 모듈 roster(common/roster.js, 앱 안 <script id="roster"> — 손으로 고치지 않음, tools/sync-modules.py).
  휴대폰으로 키 받기 <script id="keyRelay">도 2026-11-11부터 공통 모듈(원본 common/keyRelay.js).
  설정 ①의 "학생 넣기·빼기"로 엶. 뺀 학생은 webapp.students.out, 이 앱 기록(wl007b_log)은 6개월 보관 뒤 Roster.purge로 지움.
  교사용 기록에서 "(뺀 학생)"으로 볼 수 있음. 그동안 다시 넣으면 기록이 이어짐(수준 wl은 1로 돌아감).
  앱은 명단을 들고 있지 않고 그때그때 Roster.list()로 읽음(Rec.students), 수준은 Rec.setWl로 그 학생 칸만 바꿈.
- 기록·설정: wl007b_* (log, prog, resume=학생마다 멈춘 곳, mine, level …) / 사진·목소리: IndexedDB wordlearn007beta
  (이름은 베타 때 그대로 둠 — 베타로 쓴 기록이 그대로 이어짐)
- 예전 판(wl007_log, wl007_words, IndexedDB wordlearn007)은 처음 열 때 한 번 옮김(migV0)
- 키: wordLearn.cloudKey (+ webapp.cloudKey)

[편 차례 공개]
- 앱 파일은 하나. word-learn.html 안 OPEN_BOOKS = [1, 2, 3](2026-12-12) → 1_2_3편판. 다음 판은 [1, 2, 3, 4] …
- 준비 중인 편은 설정 화면에 흐리게 "준비 중"(누를 수 없음), 그 편 낱말은 보기·채우기에도 안 나옴
- 제작자 미리 보기: word-learn.html?all=1 (모든 편)
- 공개된 편을 다 마치면 "다음 편은 준비 중이에요"만 알리고, 복습할 묶음은 선생님이 고름
- 준비 중인 편의 기록·학생 수준·마친 묶음은 지우지 않음(다시 열리면 이어짐)

[낱말]
- 1편 나와 우리 집 98 · 2편 안전하게 70 · 3편 학교에서 41 · 4편 마을에서 112 · 5편 일터에서 35 (모두 356, 2026-12-12 3·4편에 6개)
- 수준 1·2·3 = 묶음 4·6·10낱말, 모자란 묶음은 비슷한 주제 낱말로 채움(TOPUP)
- 헷갈리는 짝(PAIRS)은 서로 보기로 나오지 않음
- 정답 자리(2026-11-04): 고르기(같은 글자·낱말·그림)와 정리하기(먹이·바구니·스티커)는 answerSlot으로 정답이 덜 나온 자리에서 고르고
  바로 앞과 같은 자리는 피함(보기 둘이면 두 번까지) — 그냥 섞으면 같은 자리가 이어져 자리로 맞힘
- 정리하기 다시 부르기(2026-11-04): 이름은 한 번 부르고, 잘못 세 번 누르거나 12초가 지나면 한 번 더(누르며 찾는 중이면 멈출 때까지 기다림).
  수준 3 바구니는 3초 뒤 처음 부름(글자를 읽는 단계). 보상 놀이(비눗방울)는 빨리 움직이는 놀이라 3초 그대로

[기본 목소리를 다시 만들 때]
- 미리 만든 소리는 한 번 만든 것을 계속 씀. 다시 만들거나 고칠 땐 Claude에게 요청
  (만들기 화면을 그때 다시 만듦. 고친 내용은 media/voice/leda-0.90/fixes.json 참고)

[기록으로 학습 돕기] (2026-10-20)
- 기록 한 줄: 학생·시각·낱말·단계(2 같은 글자 3 낱말 고르기 4 그림 고르기 5 쓰기 7 묶음 끝 정리)·결과(바로/도움)·수준·쓰기 방식·헷갈린 보기(x, 정답 대신 누른 보기).
  묶음 끝 정리에서 다른 것을 먼저 누르고 맞히면 도움 받아 맞힘으로 봄.
- 교사용 기록 맨 위 한 장 요약: 단계별(처음 절반 ↔ 최근 절반) · 주별 흐름 · 도움이 더 필요한 낱말(최근 10번 중 도움 2번 이상, 최근 3번 모두 바로면 뺌) · 자주 헷갈린 짝 · 다음에 해 볼 것.
- 어려운 낱말 다시 넣기(기본 하기): 묶음대로 고를 때 1개(수준 1·2)·2개(수준 3)를 더 넣음, 점선 "다시" 표시. 짝·같은 그림은 넣지 않음.
- 수준 알림: 그 수준 5번 이상 + 최근 3번 80% 이상 → 올려 보기 / 45% 이하 → 낮추어 보기. 단추를 눌러야 바뀜.
- 예시 기록: 교사용 기록 → 예시 보기(홍길동). 2026-09-21~10-20, 월~목, 날짜 고정(활용법 글의 숫자와 같음), 이 기기 기록에는 넣지 않음.

[내 도메인에서 열기] (2026-10-21)
- word-learn.html 하나만 내 서버(예: https://charum.org/<폴더>/word-learn.html)에 올리면 된다. 그림·목소리·놀이 그림·글꼴·안내 페이지는 GitHub Pages(https://shim-sung-hyun.github.io/web_app/007/)에서 읽는다(DBASE).
- GitHub Pages나 제작자 시험 서버(localhost의 /web_app/007/)에서 열릴 때만 같은 폴더에서 읽는다.
- 서버 폴더 이름은 게시판 이름(mid, 예: webapp)과 같게 하지 않는다(라이믹스 403).
- 기록·학생 명단은 주소(도메인)마다 따로 저장된다: 옮길 때 교사용 기록 → 내보내기(CSV) → 새 주소에서 불러오기.
- 앱을 고치면 GitHub의 word-learn.html과 내 서버의 word-learn.html을 함께 바꾼다.
- 지금 내 도메인: https://www.charum.org/study/007/word-learn.html (https). 혹시 http 주소에서 열려도 SHA-1을 직접 계산해 미리 만든 목소리를 찾는다(sha1Bytes). 휴대폰으로 키 받기(ECDH)는 https에서만 된다.
- 내 서버에는 server-loader.html(약 1KB)을 word-learn.html 이름으로 한 번만 올려 둔다(2026-10-21). 열릴 때마다 GitHub의 최신 word-learn.html을 받아 그 주소에서 펼치므로, 앞으로 앱을 고쳐도 서버에 다시 올릴 필요가 없다(GitHub에 올리면 몇 분 안에 반영). 주소창은 내 도메인, 기록은 이 기기 브라우저(내 도메인 주소)에, 학생 기록은 서버에 저장하지 않는다(서버에는 앱 사용 횟수 합계만 — usage 모듈).
- 2026-10-31(009 세션): 먹이 주기 그림 (지금 media/play/feed/food) 80장 모두 tools/clean-edges.py → edge-specks.py로 테두리 정리. 블랙베리·블루베리·당근 잎·셀러리·클로버·포도·단풍잎·사탕수수·채소 통·물풀·귀뚜라미는 그림 안에 갇힌 흰 바탕도 투명하게. 동물 그림 (지금 media/play/feed/animal) 62장(입 벌림·먹음)도 같은 방법으로 정리, 갇힌 흰 바탕은 없었음.

- 사용 횟수(2026-11-23): 공통 모듈 usage. 열 때 Usage.open('007'), 다 함 = endScreen(수업 끝, 시연 빼고) — 통합본에 넣고 split.py에서 Usage.done(). 보기: charum.org/charum-api/usage-admin.php

[교육과정 맞춤] (2026-12-12, 기본교육과정 국어 초3~6·중 성취기준과 비공개 저장소 기본 초3~6 단원 정리를 보고 고침)
- 1·2학년 자료 검토: 공통 1·2학년 한글 해득(자모→받침)은 통글자인 007과 짜임이 달라 그대로 쓰지 않음. 기본 초3~4 '낱말을 배워요' 카드 낱말과 견주어 빈 낱말을 채움(아래 6).
- ① 우리 반 이름([4국어03-03]): "내가 넣은 낱말"에 "우리 반 이름 넣기" 단추(명단 이름을 mine에 넣음, 사진은 선생님이 낱말마다). 수업을 열 때 기록하는 학생의 이름이 그 묶음에 있으면 맨 앞(startLesson, 이어 하기 때는 그대로).
- ② 실제 사진([4국어02-02], 일반화): 그림 고르기(단계 4) 수준 2·3에서 사진 있는 낱말은 세 번에 한 번(R.phN) 보기를 모두 사진으로 — 그림과 섞지 않음. PHOTO 12개(가위·지우개·치약·칫솔·숟가락·색연필·의자·안경·수건·휴지·버스·문), 사진은 media/photos/<id>/square.jpg(정사각 640, 같은 모양이라 단서가 안 됨). 다른 보기도 사진 있는 공개 낱말에서만, 짝·사진에 함께 보이는 낱말(버스↔자동차, 문↔창문) 뺌. 기록 칸 ph:1. 설정 "수업 방식 → 실제 사진"(photoMix, 기본 섞기). 고양이(작게 찍힘)·우유갑(글자) 사진은 뺌.
- ③ 소리와 글자가 다른 낱말([9국어03-01]): SPELL_HARD = SAY_FIX 16개 + 연음·비음화·유음화 18개. 새 수업에서 묶음 뒤로(spellOrder), 수준 3 보고 쓰기에서는 흐린 글자 위에 따라 쓰기(기록 m은 trace).
- ④ 한 장 요약에 "관련 성취기준" 표(그 학생이 한 활동만, 바로 맞힌 비율·횟수). 사진에서만 많이 틀리면 "다음에 해 볼 것"에 실물로 읽기 권함.
- ⑤ 간판 찾기(정리하기, [4국어02-02] 환경 글자): 수준 2·3은 바구니와 번갈아(2026-12-18 선생님: 수준 2에도, 수준 2는 가게 창에 바구니처럼 아주 흐린 그림. 묶음 번호 홀수 = 간판, 직접 고르기는 할 때마다 바꿈). 가게마다 다른 글꼴·빛깔(SHOP_LOOK, 자리마다 섞음), 고르는 동안 창은 비어 있고 맞히면 그림이 창에 들어감. 새 문장 없이 "그림에 맞는 글자를 찾아 눌러요."·"○○. 잘했어요." 등 있는 소리만 씀.
- ⑥ 3·4편 새 낱말 6개(모두 356): 3편 교실 + 키보드·마우스·쓰레기통, 체육 + 축구·운동회, 4편 음식점과 간식 + 빙수. 짝 PAIRS(컴퓨터↔키보드·마우스, 쓰레기통↔쓰레기봉투·분리수거, 축구·운동회↔운동장, 빙수↔아이스크림). 가게(마트·문구점과 정답 둘)·간판(그림 속 글자)은 넣지 않음.
  그림 넣음(2026-12-12, 제미나이 — 프롬프트 media/prompts/PROMPTS-007-more-gemini.txt): media/words/kibodeu·mauseu·sseuregitong·bingsu·chukgu·undonghoe.webp, pics.json·앱 PICS. 받은 그림은 3:2라 512 정사각 안에 맞추고 clean-edges --cut. 운동회 두 장 중 하나는 보관함(media/archive/unused/words/undonghoe_b.webp).
  소리: ElevenLabs 받을 글 70장(33마디)을 2·3달째와 함께 받음. Leda 소리는 없음 — 3편은 ElevenLabs로 다 채워 공개함(아래 줄).

[다음 할 일] (2026-11-04)
- (2026-12-03 선생님) 수준 1 그림 찾기 첫 안내는 낱말 없이 "글자에 맞는 그림을 찾아 눌러요."(바로 앞 "바나나."와 겹쳐 두 번 들리던 것), 8초 뒤 다시 말할 때만 "바나나, …". 맞힌 낱말 뒤 쉼 0.5→0.9초.
  수준 2 낱말 고르기("바나나." 뒤 "바나나를 찾아 눌러요.")는 문장 속이라 자연스러워 그대로 둠(2026-12-03 선생님).
- (2026-12-02) 목소리를 ElevenLabs Roger로 바꾸는 중 — 1편·공통 다 넣음(914개, 1편 수업은 이제 ElevenLabs, 2026-12-02 선생님이 한 글자·의심되는 말까지 들어 보고 확인 끝). 남은 것 2·5편(2달째)·4편(3달째).
  3편(2026-12-12): 35~40장 + 70장(새 낱말) 받아 넣음(314마디, 줄 수 모두 맞음, 70장은 plan에 낱말 꼴 keys 더함). 3편 묶음 23개 중 6개만 ElevenLabs — 나머지는 다른 편 장에 든 한 글자 13개·묶음을 채우는 2편 낱말 5개(젓가락·약·밴드·마스크·수건)가 없어 Leda(섞지 않음). 72장·71장 넣음(2026-12-12) → 3편 묶음 23개 모두 ElevenLabs(앱 pickLesson으로 확인). 71장(한 글자만 13줄)은 v3가 붙여 읽거나(3초) 앞 9글자를 두 번 읽어서, 세 번째 녹음에서 두 번째로 읽은 상~건 + 금·회·젓·밴을 골라 1초씩 띄워 이은 뒤 자름. 한 글자만 모은 짧은 장은 줄 사이를 띄우고 [slow, deliberate, one syllable at a time, long pause after each] 태그로 받을 것. 받을 글 media/prompts/VOICE-007-3pyeon.txt.
  확인 방법: 앱 ?all=1에서 묶음마다 Speech.pickLesson(lessonVoiceTexts(묶음))(Playwright).
  앱: 수업을 열 때 Speech.pickLesson(lessonVoiceTexts(words)) — 기본 목소리이고 그 수업 말(보기·고르기·쓰기·그 낱말 놀이)이 elevenlabs-roger에 다 있으면 ElevenLabs, 아니면 Leda(섞지 않음). 설정 목소리 칸·1편 설명서에 "목소리: elevenlabs.io (ElevenLabs)".
  1편은 바뀌기 전 목록(커밋 65bf012, 24장·먹이 주기 세 끝말 통째)으로 받음 — 그 판 그대로 잘라 넣음. 잠자리 6마디는 다시 받은 장(잠-자리). 맛있게·냠냠 잠자리 둘만 이어 붙임.
  자르기 도구: python3 tools/el-cut.py 받은.zip --list media/prompts/VOICE-007-elevenlabs.txt --app 007 --plan media/voice/elevenlabs-roger/007-plan.json --review 폴더 (tools/README 7)
  자르기: 쉼으로 나눈 뒤 음성 인식(faster-whisper small)으로 들은 글과 줄을 맞춤(숨·흥얼 조각 버림, 붙은 두 줄은 가운데 조용한 곳에서 나눔), 한 글자 장은 조각 수가 맞으면 순서대로. 9장은 인식이 '해예요'를 '헤엘'로 들어 줄이 한 칸 밀렸었음 → 조각 수가 맞으면 순서대로 맞춘 것과 견줘 볼 것(달이에요·해예요 바로잡음, 선생님 확인). 008이 먼저 넣은 이름 10개(고양이. 등)는 008 소리를 그대로 같이 씀.
  받을 글: 받을 글 media/prompts/VOICE-007-elevenlabs.txt(복사 화면 ?f=VOICE-007-elevenlabs.txt), 1~5편 2,153마디·약 21,000자
  → 무료 한 달 10,000자라 석 달(1달째 공통+1편 약 6,500 · 2달째 2·3·5편 약 7,900 · 3달째 4편 약 6,600).
  먹이 주기(2026-12-02 시험해 정함): "○○가 ○○을 잘 먹어요."만 받고, 맛있게·냠냠은 '을/를' 뒤(잘의 ㅈ 앞 멎는 곳)에서 잘라 끝말 덩어리를 이어 붙여 파일로 만듦(앱은 그대로).
    끝말 덩어리 = media/voice/elevenlabs-roger/007-feed-ends.mp3(시험 2 녹음: 개가 뼈다귀를 잘 먹어요. 맛있게 먹어요. 냠냠 먹어요. — 맛있게 약 2.06~3.54초, 냠냠 3.54초~), 이을 때 쉼 없이 0.012초 겹침·소리 크기 맞춤.
    주어(○○가)를 따로 떼어 잇는 것은 어떻게 해도 '호랑이각'처럼 잘려 들려 버림(ㅅ 앞엔 멎는 곳이 없고, 쉼을 넣으면 억양이 안 맞음). 동물·먹이 짝이 거의 겹치지 않아 떼도 글자가 줄지 않음. 요청 글↔앱 말 짝은 media/voice/elevenlabs-roger/007-plan.json
  (낱말 한 번으로 "우유"·"우유,"·"우유." 셋, sayFix 발음 고침은 요청 글에서 원래 글자로). 받은 mp3를 자르고 넣은 뒤 앱이 elevenlabs-roger를 읽게 바꾸기(008처럼 그 수업 말이 다 있으면 ElevenLabs, 아니면 Leda — 섞지 않음)·출처 elevenlabs.io 표시
- (끝남 2026-11-25) 2편 공개. 남은 일: 선생님이 서버에 server-loader-2.html 올리기·게시판 2편 글 쓰기 → 글 번호를 받아 오류 알리기 주소 나누기
- (끝남 2026-12-12) 3편 공개 — 3편 묶음 23개 모두 ElevenLabs. 사진 문제는 다른 보기를 복습 낱말(REVIEW_WORDS)에서도 골라 3편 판에서도 나옴. 남은 일: 선생님이 서버에 server-loader-3.html 올리기·게시판 3편 글 60013(2026-12-18, split.py BOARD로 3편 판만 이 글로 — 1·2편은 59806). 2편 글 번호를 받으면 BOARD에 더함. 귀로 확인할 소리: 축구./축., 실내화., 젓가락.
- 다음: 4편 마을에서(112낱말) 공개 준비 — 소리·그림 확인(2026-12-19): 소리는 4·5편 묶음 모두 ElevenLabs 41~64장을 아직 안 받음 → 받을 글 media/prompts/VOICE-007-4-5pyeon.txt(73장 + 41~64장, 한 글자 장 42·50·51은 줄 띄우고 천천히 태그). 그림은 3~5편 188낱말 모두 있음 — 흐리거나 알아보기 어려운 하늘·바위·흙·꼬리만 다시 받기(PROMPTS-007-redo-gemini.txt, 008~014도 같이 씀).
- 3편에서 다른 목소리: 쓰기 안내 "보고 써요."(따라 쓰기 대신 보고 쓰기일 때)가 ElevenLabs에 없고 수업 말 목록(prepTexts)에도 없어 그 말만 Leda로 나옴. 73장을 받아 넣은 뒤 prepTexts에 '보고 써요.'를 더할 것(먼저 더하면 ElevenLabs에 없어 3편 수업 전체가 Leda로 바뀌는데, 3편 새 낱말은 Leda가 없어 기기 목소리가 됨). 73장에 축구·실내화·젓가락도 다시 받음.
- (끝남 2026-11-04) 공용 그림 옮기기: 007/pics → media/words, 007/game → media/play, 007/fonts → media/fonts.
  007·008·009·010 주소 바꿈, check-files "없는 파일 0". 그림 주소는 이제 늘 GitHub 절대 주소(MEDIA)

관리 버튼(2026-11-11)
  누르는 동작은 공통 모듈 adminHold(원본 common/adminHold.js, 앱 안 <script id="adminHold"> — 손으로 고치지 않음, tools/sync-modules.py).
  눌리는 자리가 버튼에서 화면 오른쪽 아래 구석까지 넓어짐(전자칠판에서 잘 안 눌리던 것 때문). 버튼 모양·색·자리도 이제 공통 모듈 adminButton(2026-11-25).
  공통 모듈로 옮김(2026-11-25 총괄): adminButton(옛 #aqua 버튼을 바꿈)·reportLink·endLesson·printFit·recordKit·spot(멈춘 곳, 저장 칸 wl007b_resume 그대로)·voiceKit·progBar. 앱 안 그 칸들은 손으로 고치지 않음(common/ 원본 → tools/sync-modules.py). 이 앱만 다른 것은 endLesson 칸 바로 뒤 한 줄 ReportLink.set·EndLesson.set(게시판 글 주소·영역 색·보일 때).
  AI 키 칸은 공통 모듈 aiKey(2026-11-25): Google 음성(설정 → 목소리). 옛 휴대폰 받기·키 받는 법 접기·키 지우기 단추는 모듈 안으로. 키는 webapp.* 칸이라 다른 차름 앱과 함께 씀(옛 앱 칸에만 있던 키는 열 때 옮김).
  관리 메뉴 동안은 왼쪽 아래 '다시 듣기'(.replay)를 숨김 — 수업 끝내기·오류 알리기와 겹치던 것(2026-11-25). 캡처 04~19의 관리 버튼은 새 모양으로 바꿔 넣음.
