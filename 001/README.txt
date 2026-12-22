001 · [차름 수학] 도형 찾기 (2026-10-22 정식판, 이름 2026-10-23 — 파일 이름·주소·저장 칸은 그대로)

앱 주소(학생·선생님):  https://www.charum.org/study/001/shape-finder.html
GitHub 원본:           https://shim-sung-hyun.github.io/web_app/001/shape-finder.html
  서버 study/001/ 에는 server-loader.html 을 shape-finder.html 이름으로 한 번만 올려 둔다.
  (shape-finder-beta.html — 정식판으로 넘겨 주던 옛 베타 주소, 2026-11-25 지움)

[게시판 글]  차름 갤러리
  - app_url: 위 앱 주소
  - 본문: shape-finder_manual.html 을 '소스' 모드에 붙여 넣기
  - 썸네일: shape-finder-promo.jpg

파일
  shape-finder.html          웹앱
  shape-finder_manual.html   게시판 본문 / shape-finder_guide.html  자세한 설명
  shape-finder-promo.jpg     홍보 그림(1366×768)
  shape-finder01~14.jpg      화면(설정, 오늘 할 사진, 붓, 사진을 보아요, 배우기, 칠하기, 찾기, 끝 그림, 색칠, 선생님 메뉴, 모아 보기, 학생 혼자, 무엇일까요?, 모양 바구니)
  (예시 사진·끝 그림·색칠 도안은 차름 사진 모음 ../media/photos/ — photos.json 의 uses.shape, 키 없을 때 예시는 media/photos/demo/shape-demo.jpg)
  voice-lines.json           만든 말 목록(내장 목소리는 차름 소리 모음 ../media/voice/leda-0.92/)
  sample-maker.html          (제작자) 예시 사진 도형 확인(제작자의 Gemini 키, 이름 없는 도형은 확인되지 않음)
  art-maker.html             (제작자) 예시 끝 그림 한꺼번에 그리기(결제 Gemini 키)
  line-maker.html            (제작자) 색칠 도안 한꺼번에 그리기(결제 Gemini 키, 신발장 도안이 본보기)
  donate-review.html         (제작자) 기증 사진 확인(donate.php 맨 위 확인 글자)
  cloud-key.html             옛 주소 — google-tts_guide.html(맨 위)로 넘겨 줌. 키 안내는 gemini_guide·google-tts_guide에 링크

서버(charum.org 의 charum-api/ 폴더 — 원본은 저장소 server/charum-api/): key-relay.php · photo-relay.php · donate.php
  받는 주소: https://shim-sung-hyun.github.io, https://www.charum.org, https://charum.org
  앱 안 <script id="keyRelay">·<script id="photoRelay">는 2026-11-11부터 공통 모듈(원본 common/) — 손으로 고치지 않고 원본을 고친 뒤 tools/sync-modules.py.

예시 사진을 늘릴 때
  sample-maker → photos.json → 새 말 목소리(만들기 화면, 쓰고 지움, media/voice/leda-0.92 에 넣음) → 끝 그림(art-maker) → 색칠 도안(line-maker) — 모두 차름 사진 모음 꼴

■ 사진·소리 자리 (2026-10-22)
  예시 사진·끝 그림·색칠 도안 → 차름 사진 모음 media/photos/ (photos.json 의 uses.shape)
  내장 목소리 → 차름 소리 모음 media/voice/leda-0.92/
  옛 001/samples/ · 001/voice/leda/ 는 2026-10-23 지움
  만들기 화면 sample-maker·art-maker·line-maker 도 사진 모음(photos.json)을 읽고 그 꼴로 내보냄(2026-10-23)

관리 버튼(2026-11-11)
  누르는 동작은 공통 모듈 adminHold(원본 common/adminHold.js, 앱 안 <script id="adminHold"> — 손으로 고치지 않음, tools/sync-modules.py).
  눌리는 자리가 버튼에서 화면 오른쪽 아래 구석까지 넓어짐(전자칠판에서 잘 안 눌리던 것 때문). 버튼 모양·색·자리도 이제 공통 모듈 adminButton(2026-11-25).
  공통 모듈로 옮김(2026-11-25 총괄): adminButton·reportLink·endLesson·printFit·voiceKit·progBar. 앱 안 그 칸들은 손으로 고치지 않음(common/ 원본 → tools/sync-modules.py). 이 앱만 다른 것은 endLesson 칸 바로 뒤 한 줄 ReportLink.set·EndLesson.set(게시판 글 주소·영역 색·보일 때).
  AI 키 칸은 공통 모듈 aiKey(2026-11-25): Gemini·Google 음성. 내 사진 분석·개인 정보 검사 모델도 AiKey.gemini가 고름(checkKey는 키 확인과 그림 모델만). 키는 webapp.* 칸이라 다른 차름 앱과 함께 씀(옛 앱 칸에만 있던 키는 열 때 옮김).

■ 확인 (2026-11-11)
  끝까지 돌려 봄(Playwright, 예시 사진): 함께 1·2·3단계, 혼자 3단계, 사진 1·2·5장(6번째는 안 들어감),
  1366·1024·820세로·휴대폰, 틀리기(도움 표시)·칠하기·변/꼭짓점/각·찾기·끝 그림·모아 보기·색칠 보상(7~10번째 터치에 열림)·
  관리 3초·교사용 기록·수업 끝내기. 멈춤·앱 오류·없는 파일 없음.
  고친 것: 휴대폰 세로에서 색칠 팔레트가 화면 밖으로 잘림 → 6칸(46px). 캡처 01 새로 찍음(예시 사진 "바로 쓰기").
  다음 할 일: 없음(내 사진·Gemini 키 길은 진짜 키로 선생님이 한 번 확인).

- 사용 횟수(2026-11-23): 공통 모듈 usage. 열 때 Usage.open('001'), 다 함 = showEnd(도형 한 장 마침)에서 Usage.done(). 보기: charum.org/charum-api/usage-admin.php

■ 교육과정 연결 (2026-12-12)
  수학 기본 [6수학02-01~04](평면 모양 찾기·탐색·분류·그리기) · 공통 [2수03-03~05](삼각형·사각형·원), [4수03-02](각·직각, 3단계).
  과학 기본 초3 '물체의 관찰'[4과학02-01]·'물체의 종류'[4과학02-02]와 활동 짜임이 겹침(물체 모양을 ○□△로 나누기, 일부만 보고 맞히기, 모양 틀로 찾기) → 과학 시간에도 쓸 수 있다고 설명서에 적음.
  1·2학년 자료 검토: 수학 공통 1학년 '여러 가지 모양'(생활 속 모양 찾기 → 같은 모양끼리 모으기 → 가려진 물건 알아보기)과 같은 흐름 → 아래 세 가지에 반영.

■ 과학과 참고해 더한 것 (2026-12-12)
  - 무엇일까요?(관찰·추리): 사진마다 처음에. 사진을 흐리게·당겨서 도형 하나의 둘레만 → 사진 조각 3개 가운데 고름(조각에는 둘레를 그리지 않음 — 틀렸을 때만 도움으로).
    다른 모양(동그라미↔타원은 같은 편으로 봄) 물건 2개는 이 사진 → 오늘 앞서 한 사진 → 다른 예시 사진 차례로 채움. 정답 자리·모양은 앞 사진과 다르게. 4초 안에 안 오면 건너뜀.
    더 정하기 '무엇일까요?' 켬(기본)/끔(저장 칸 shapeFinder.guessOn). 기록 '무엇일까요'.
  - 모양 바구니(분류): 함께·사진 2장 이상, 마지막 사진 뒤 모아 보기 전에. 여러 사진의 물건 6개까지(모양마다 3개까지, 사진마다 돌아가며, 2·3단계는 타원 뺌), 바구니 2~3개(그림은 무채색 — 붓 색이 단서가 되지 않게).
    더 정하기 '모양 바구니' 켬(기본)/끔(shapeFinder.sortOn). 기록 '모양 바구니'(logAll).
  - 모양 창 출력: 동그라미·네모·세모 구멍 틀 A4 한 장(printWindow). 끝 화면 '모양 창 출력'·관리 메뉴 출력.
  - 말은 수업에 이미 있는 내장 목소리 문장만 씀("동그라미." · "○○은 동그라미 모양이에요." · "여기 있어요. 눌러요." · "다시 찾아요." · "다 했어요.") — 모두 leda-0.92에 있음을 확인.
  확인: Playwright 1366·820세로, 예시(자동차 바퀴·시간표) — 틀리기·도움·맞히기·바구니 끝 → 모아 보기, 오류 없음. 모양 창 PDF 1쪽.
  놀이 첫마디 소리(2026-12-12): "무엇일까요?"·"같은 모양끼리 모아요."를 voice-lines.json·PLAY_LINES에 넣음.
    내장 목소리(leda-0.92)에 그 문장이 있을 때만 말함(voiceHas — 없으면 건너뜀, 기기 목소리 안 섞임). 받는 글: media/prompts/VOICE-001-play.txt,
    만들기 화면 voice-maker.html?app=001(묶음 leda-0.92 · 001 말 목록 자동).
    2026-12-12 두 문장 받아 넣음(leda-0.92) — 이제 앱이 말함.

■ 검토하고 고친 것 (2026-12-22)
  - 멈춤: 칭찬하는 말이 나올 때 제목·다시 듣기·소리 단추를 누르면 다음 화면으로 안 가던 것 → sayAgain()(하던 말을 다시 하고 이어 감).
    제목에 speak()를 바로 걸지 않음. 느린 인터넷에서 무엇일까요?가 끝없이 기다리던 것 → 4초 뒤 사진 보기로.
  - 1단계 타원 → 동그라미(선생님): 비스듬히 보이는 동그라미도 동그라미 한 묶음. 그리는 모양은 s.type, 이름·묶음은 kindOf(s)·typesOf(). 2·3단계는 그대로 타원.
  - 틀렸을 때 비춘 것의 이름을 붙임("전자칠판은 네모 모양이에요. 동그라미. 여기 있어요. 눌러요."), 직각 찾기에서는 모양 이름을 말하지 않음.
  - "사진을 보아요. 눌러요." / 도움 표시는 깜빡이지 않고 가만히 빛남 / 설정 3번 카드 차례에 두 놀이도 보임 / 사진 조각은 사진 밖 흰 띠 없이 정사각형.
  - 예시 사진 자료: 휴지 윗면·천장 환풍기가 정원으로 잘못 적혀 둘레가 물건과 어긋나던 것 → 타원으로.
  - 새 말 15문장을 voice-lines.json에 넣음(아직 소리 없음 — 1단계 11, 2·3단계 4). 받기 전에는 "동그라미."처럼 모양 이름만 말해 기기 목소리가 섞이지 않음.
  확인: Playwright, 예시 23장 모두 × 1·2·3단계 끝까지, 멈춤 다섯 군데·느린 인터넷·소리 끄기·수업 중 단계 바꾸기·휴대폰 세로. 내 사진(진짜 키) 길은 안 해 봄.
  - 세모 사진 5장(선생님이 고름): 트라이앵글·샌드위치·도시락(삼각김밥)·기차 표지판·벽돌집 창문 → 예시 28장. 구글 Open Images의 무료 사진(CC BY 2.0).
    찍은 사람·원본 주소·고친 점은 photos.json 그 사진의 rights.license, 화면에 보이는 출처는 설명서 맨 아래 '사진 출처' — 사진을 바꾸면 둘 다 고침.
    우리 사진(CC BY-NC)과 조건이 달라 자료실(library.html)에 안 나오고 그림 당번도 건너뜀. 이용 조건은 구글 목록으로만 확인(Flickr 쪽은 못 열어 봄).
    끝 그림이 없어 끝에 사진 그대로·사진의 선으로 색칠. 도시락통은 모서리가 둥글어 '직각'이라고 하지 않게 realRight false.
    세모 다섯 가운데 모서리가 뾰족한 것은 샌드위치·창문(2·3단계는 이것을 권함 — 설명서에 적음).
  - 변·꼭짓점·각 세는 말은 실제 개수(삼각형 세 개·사각형 네 개)만 목록에 — "사각형은 변이 다섯 개" 같은 안 나오는 말을 뺌.
  다음 할 일
    1. 목소리 39줄 받기(media/prompts/VOICE-001-triangle.txt, voice-maker.html?app=001, Google Leda 0.92). 세모 말은 "세모."·"삼각형." 소리도 아직 없어,
       받기 전에는 세모 사진에서만 기기 목소리가 섞임.
    2. 세모 사진 끝 그림: 원하시면 art-maker.html(결제한 Gemini 키)로 그려 files.art·line에 — CC BY라 고쳐 그려도 되고 출처에 '그림으로 바꿈'을 적음.
    3. 게시판 글(shape-finder_manual.html)을 차름 갤러리 001 글 본문에 다시 붙여 넣기(12-12에 바뀐 것).
    무엇일까요?가 사진마다 길게 느껴지면 기본을 끔으로.
