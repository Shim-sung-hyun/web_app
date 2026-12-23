003 · [차름 미술] 무지개 찾기 (예전 이름 무지개 색 찾기 — 파일 이름·주소·저장 칸은 그대로)

주소
  앱:      https://www.charum.org/study/003/rainbow-finder.html  (서버 study/003/에는 server-loader.html을 이 이름으로 한 번만)
  GitHub:  https://shim-sung-hyun.github.io/web_app/003/rainbow-finder.html
  게시판:  차름 webapp 59262 · app_url은 내 도메인 주소 · 본문은 rainbow-finder_manual.html(소스 모드) · 썸네일 rainbow-finder-promo.jpg

파일
  rainbow-finder.html          웹앱
  rainbow-finder01~11.jpg      화면(1366×768): 01 설정 · 02 ③ 오늘 할 단계(기록 보고 권하기) · 03 같은 색 찾기 · 04 터지는 순간 · 05 도와주기
                               · 06 물건 모양 · 07 이름 듣고 찾기 · 08 학생 혼자 고르기 · 09 끝 · 10 선생님 메뉴 · 11 교사용 기록(예시 홍길동)
  rainbow-finder-promo.jpg     홍보 그림·썸네일
  rainbow-finder_manual.html   게시판 본문
  rainbow-finder_guide.html    자세한 설명
  (내장 목소리는 차름 소리 모음 ../media/voice/leda-0.92/ — Leda 0.92, 001·005·006과 함께)
  voice-lines.json             앱이 하는 말 전체(앱 콘솔 __voiceLines()와 같음, 24마디)

목소리 (2026-10-22)
  키 없이 내장 목소리 24마디(2026-10-22 모두 넣음, 만들기 화면은 지움. 새 말이 생기면 001처럼 만들기 화면을 다시 만들어 쓰고 지움).
  말 24마디 가운데 하나라도 없으면 그 수업 전체를 기기 목소리로(섞지 않음).
  Cloud 키·휴대폰으로 키 받기·목소리 세 가지는 앱에서 뺐다.
  cloud-key.html은 옛 주소 — google-tts_guide.html로 넘겨 줌(게시판 옛 링크 때문에 지우지 않음).

저장 칸
  localStorage colorFind.* (설정, rec = 기록 중 학생, log = 기록), 명단 webapp.students(다른 앱과 함께)
  2026-11-11부터 학생 넣기·빼기는 공통 모듈 roster(common/roster.js, 앱 안 <script id="roster"> — 손으로 고치지 않음, tools/sync-modules.py).
  기록 화면 "학생 관리 · 내보내기"에서 넣고 뺌(설정 ①의 "+ 학생 넣기"는 그대로, Roster.add를 씀). 뺀 학생은 webapp.students.out, 이 앱 기록은 6개월 보관 뒤 Roster.purge로 지움.
  기록 한 줄 = 문제 하나 {s,t,g(판),c,res(first/retry/help),wrong,way,look,n,k,sp,hp,mode}

관리 버튼(2026-11-11)
  누르는 동작은 공통 모듈 adminHold(원본 common/adminHold.js, 앱 안 <script id="adminHold"> — 손으로 고치지 않음, tools/sync-modules.py).
  눌리는 자리가 버튼에서 화면 오른쪽 아래 구석까지 넓어짐(전자칠판에서 잘 안 눌리던 것 때문). 버튼 모양·색·자리도 이제 공통 모듈 adminButton(2026-11-25).
  공통 모듈로 옮김(2026-11-25 총괄): adminButton·reportLink·endLesson·printFit·recordKit·voiceKit. 앱 안 그 칸들은 손으로 고치지 않음(common/ 원본 → tools/sync-modules.py). 이 앱만 다른 것은 endLesson 칸 바로 뒤 한 줄 ReportLink.set·EndLesson.set(게시판 글 주소·영역 색·보일 때).

- 사용 횟수(2026-11-23): 공통 모듈 usage. 열 때 Usage.open('003'), 다 함 = endGame()(한 판 끝)에서 Usage.done(). 보기: charum.org/charum-api/usage-admin.php
- 앱으로 설치(2026-12-23): 공통 모듈 installApp — 첫 화면 차름 로고 줄 오른쪽 '설치하기', 수업을 마친 화면에서도 권함(www.charum.org 주소에서만). 아이콘 media/brand/icons/003.png·webmanifest·머리 줄은 tools/app-install.js가 만듦(손으로 고치지 않음).
