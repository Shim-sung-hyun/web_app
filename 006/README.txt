006 · [차름 수학] 자리 이름 익히기 (예전 이름 수의 자리 익히기·자리 세기 — 파일 이름·주소·저장 칸은 그대로) — 큰 수 읽기(005) 전 학습: 자리 이름 순서 외우기, 숫자 없음

앱 주소(학생·선생님): https://www.charum.org/study/006/place-count.html
GitHub 주소:          https://shim-sung-hyun.github.io/web_app/006/place-count.html
게시판 글:            https://www.charum.org/webapp/59200

파일
  place-count.html          웹앱 (교사 전용, 관리 버튼 한 번)
  place-count01~06.jpg      화면 그림 1366×768 (06 첫 화면, 01 만 단위 진행, 02 조 단위 끝까지, 03 이름 가리기·기록 중, 04 사용법 말풍선, 05 학생 기록)
  place-count-promo.jpg     홍보 그림·게시판 썸네일
  place-count_manual.html   게시판 본문 (소스 모드로 붙여 넣기)
  place-count_guide.html    자세한 설명
  server-loader.html        내 도메인 불러오기 파일 (서버 study/006/에 place-count.html 이름으로 한 번만)

목소리 (2026-10-23)
  차름 소리 모음 media/voice/leda-0.92/ (Leda 0.92, 001·003·005와 함께)에서 읽음. 키 없음.
  필요한 말 16개: 일 십 백 천 만 십만 백만 천만 억 십억 백억 천억 조 십조 백조 천조
  단위를 고를 때 그 단위의 말을 모두 미리 받고, 하나라도 없으면 그 단위 수업 전체를 기기 목소리로 + 아래 한 줄 알림.
  16개 모두 소리 모음에 있음(억·조·십조·백조·천조 5개는 2026-10-23 voice-maker로 만들어 넣고 페이지는 지움).

저장 칸: placeCount.unit · target · snd · log, 학생 명단 webapp.students (다른 앱과 함께)
  2026-11-11부터 학생 넣기·빼기는 공통 모듈 roster(common/roster.js, 앱 안 <script id="roster"> — 손으로 고치지 않음, tools/sync-modules.py).
  뺀 학생은 webapp.students.out, 이 앱 기록(placeCount.log)은 6개월 보관 뒤 Roster.purge로 지움. 캡처 05가 기록 창.
기록은 그 기기 브라우저에만. 학생 기록은 서버에 저장하지 않음(서버에는 앱 사용 횟수 합계만 — usage 모듈). 앱 안의 자료는 GitHub 절대 주소로.

관리 버튼(2026-11-11)
  누르는 동작은 공통 모듈 adminHold(원본 common/adminHold.js, 앱 안 <script id="adminHold"> — 손으로 고치지 않음, tools/sync-modules.py).
  눌리는 자리가 버튼에서 화면 오른쪽 아래 구석까지 넓어짐(전자칠판에서 잘 안 눌리던 것 때문). 버튼 모양·색·자리도 이제 공통 모듈 adminButton(2026-11-25).
  공통 모듈로 옮김(2026-11-25 총괄): adminButton(누르기는 앱의 onTap 그대로)·reportLink·endLesson·recordKit·voiceKit·progBar. 앱 안 그 칸들은 손으로 고치지 않음(common/ 원본 → tools/sync-modules.py). 이 앱만 다른 것은 endLesson 칸 바로 뒤 한 줄 ReportLink.set·EndLesson.set(게시판 글 주소·영역 색·보일 때).

- 사용 횟수(2026-11-23): 공통 모듈 usage. 열 때 Usage.open('006'), 다 함 = 통과 단추(logPass 옆)에서 Usage.done(). 보기: charum.org/charum-api/usage-admin.php
- 앱으로 설치(2026-12-23): 공통 모듈 installApp — 첫 화면 차름 로고 줄 오른쪽 '설치하기', 수업을 마친 화면에서도 권함(www.charum.org 주소에서만). 아이콘 media/brand/icons/006.png·webmanifest·머리 줄은 tools/app-install.js가 만듦(손으로 고치지 않음).
