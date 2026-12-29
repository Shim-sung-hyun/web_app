★ 이 폴더의 파일은 이제 서버에 올리지 않습니다(2026-12-29). 옛 서버(가비아, 라이믹스)는 해지했고, 여기 php가 하던 일은 모두 새 홈
  (비공개 저장소 charum-home-data의 home/apps/, Cloudflare)이 같은 주소 www.charum.org/charum-api/이름.php, 같은 말로 합니다.
  고칠 일이 있으면 새 홈의 도구를 고칩니다. 여기 것은 주고받는 말을 적어 둔 기록이자, 새 홈의 도구와 견주는 시험(charum-home-data/tools/try-apps.mjs)에 씁니다.
  새 앱을 올려도 server-loader.html을 서버에 올릴 일이 없습니다. www.charum.org/study/NNN/앱.html은 새 홈(home/apps/study.js)이 이 저장소에서 바로 불러옵니다.
  아래 글은 옛 서버 때의 것입니다. 관리 화면은 모두 새 홈의 관리 → 웹앱에 있습니다.

(옛 글) charum.org 서버에 올리던 파일의 원본입니다. GitHub Pages에서는 돌지 않습니다.
(2026-10-25부터 웹앱 서버 파일은 서버 맨 위의 charum-api/ 폴더 하나에 모읍니다. 라이믹스 파일과 섞이지 않게.)

■ 서버의 자리
  /charum-api/          웹앱 서버 파일과 그 기록 폴더(아래). 폴더 이름은 게시판 이름(mid)과 겹치면 안 됨(라이믹스 403).
  /study/               앱 불러오기 파일(NNN/server-loader.html)과 설명 페이지 불러오기 doc.html — 게시판 주소가 걸려 있어 그대로.
  /addons/charum_donate/  애드온(라이믹스는 애드온을 addons 폴더에서만 찾음).
  / (맨 위)             웹앱 파일을 두지 않음(2026-10-25에 다리 파일까지 지움 — 예전 주소 /donate.php 등은 404가 정상).

■ charum-api/ (이 저장소 server/charum-api/)
  donate.php        사진 기증함(2026-10-23 판). 맨 위 $REVIEW_TOKEN 에 제작자만 아는 20자 이상 글자를 서버에서만 넣음(저장소에는 넣지 않음).
                    기록: charum-api/donate-data/ (스스로 만들고 웹에서 막음). 점검: /charum-api/donate.php → "ok": true
  photo-flow-lib.php 기증 사진 흐름 공통 함수(2026-12-10) — donate.php·donate-admin.php·share-review.php·애드온이 불러 씀. donate-config.php 열쇠는 charum-inbox와 web_app 둘 다 Contents 쓰기.
  donate-admin.php  기증 사진 관리자 화면(관리자 로그인으로 열림). 주소: https://www.charum.org/charum-api/donate-admin.php
                    라이믹스를 한 칸 위(맨 위 폴더)의 common/autoload.php 로 불러옴.
                    "고른 것 보내기" → 비공개 저장소 charum-inbox. 절차는 media/photos/REVIEW.md.
  donate-config.php (저장소에는 donate-config.sample.php만) GitHub 토큰(charum-inbox 하나만, Contents 읽기·쓰기). 채팅·저장소에 넣지 않음.
  puzzle-rank.php   내 그림 퍼즐(002) S·S+ 모든 학교 순위표. 기록: charum-api/puzzle-rank-data/. 점검: ?ping → "ok": true
                    잘못된 별명을 지우려면 맨 위 $ADMIN_TOKEN 에 20자 이상 글자를 서버에서만 넣고 act:"del".
  seek-rank.php     동물이 사는 곳(008) 스페셜 '숨은 동물 많이 찾기' 모든 학교 순위표(2026-11-02, puzzle-rank.php와 같은 꼴). 판 = 곳-마릿수(예: forest-8), 10위까지.
                    기록: charum-api/seek-rank-data/. 점검: ?ping → "ok": true, "version": "2026-11-02". 별명 지우기는 $ADMIN_TOKEN(서버에서만) + act:"del".
  usage.php         웹앱 사용 횟수(2026-11-23). 공통 모듈 usage가 앱 번호와 '열림 1'·'다 함 N'만 보냄(학생 정보 없음, IP는 하루 보낸 수만 sha1로).
                    기록: charum-api/usage-data/ (달마다 YYYY-MM.json, 날짜×앱 합계). 점검: ?ping → "ok": true, "version": "2026-11-23", "writable": true
  usage-admin.php   사용 횟수 보기(관리자 로그인). 앱별 열림·다 함(오늘·7일·이번 달·지난 달·모두)과 최근 30일 막대.
                    주소: https://www.charum.org/charum-api/usage-admin.php  — 새 앱은 이 파일의 APPS에 한 줄.
  home-count.php    홈 세어 보기와 내보내기, 게시판 모양 받기, 작업실과 비밀글 받기, 웹앱 기록 받기(관리자 로그인, 2026-12-26 여섯째 판). 새 홈(home/)으로 옮길 글·댓글·파일을 세고, 누구나 보는 것만 zip 묶음(20MB씩)으로 내려받음. 모양 받기는 게시판·메뉴의 꾸밈 설정만 charum-look.zip 하나로. 읽기만 하고 기록 폴더 없음.
                    '작업실과 비밀글 받기'만 관리자만 보는 게시판 work의 글과, 열린 게시판에 관리자가 비밀글로 둔 글을 charum-room-N.zip으로 내려받음. 다른 받기에는 섞이지 않음.
                    웹앱 기록 받기는 이 폴더의 *-data에서 사용 횟수·순위표·연수 코드·끝나지 않은 부탁만 charum-apps.txt 하나로(열쇠·IP 횟수는 안 넣음) → 새 홈 관리 → 웹앱에 넣음.
                    주소: https://www.charum.org/charum-api/home-count.php (새 홈으로 다 옮겨 더 쓰지 않음)
  meal.php          오늘 뭐먹?(016)의 급식표(2026-12-22). 나이스에서 대신 받아 잠깐 보관(급식 4시간, 학교 이름 14일). 기록: charum-api/meal-data/ (사람 정보 없음).
                    점검: /charum-api/meal.php?ping → "ok": true, "key": true, "writable": true. 키가 없어도 앱은 나이스에서 바로 받아 돌아감(학교 찾기 다섯 곳까지).
  neis-config.php (저장소에는 neis-config.sample.php만) 나이스 인증키. 채팅·저장소에 넣지 않음.
  pair-relay.php    014 관문 두 대 잇기(2026-12-08): 학생 태블릿이 번호 4자리를 만들고 선생님 휴대폰(014/gate-remote.html)이 QR로 붙음.
                    태블릿은 판정 상태(물건 이름·차례만, 학생 이름·사진 없음)를 올리고, 휴대폰 단추는 태블릿이 가져가는 순간 지움.
                    기록: charum-api/pair-relay-data/ (스스로 만들고 웹에서 막음, 쓰지 않으면 30분·처음부터 3시간이면 지움). 점검: 그냥 열기 → "ok": true, "version": "2026-12-08"
  photo-relay.php   차름 앱(001·002) 휴대폰에서 사진 받기 — 2026-10-26 판(새로 씀): QR 한 번에 여러 장(max 12), 받는 순간 지움.
                    기록: charum-api/photo-relay-data/. 점검: ?ping → "version": "2026-10-26", "multi": 12
  key-relay.php     휴대폰에서 키 받기(잠가서 3분, 받는 순간 지움). 기록: charum-api/key-relay-data/. 원본은 아직 서버에만 있음.
  relay.php · relay-lib.php  차름 사진 다리(2026-10-25). 선생님들이 연수에서 만든 앱이 휴대폰 사진을 받게 중계.
                    photo-relay.php와 따로(차름 앱에 영향 없게). 연수 코드가 켜져 있어야 번호를 만듦. 한 번 찍고 여러 장(30장).
                    한도: 한 달 전송량 안전판 60GB · 한 장 4MB · IP 하루 번호 300·사진 600. 기록: charum-api/relay-data/.
                    점검: /charum-api/relay.php?ping → "ok": true
  relay-admin.php   사진 다리 관리자 화면(관리자 로그인). 연수 코드 만들기·켜고 끄기·끝나는 날·하루 한도, 이달 사용량, 부른 주소.
                    주소: https://www.charum.org/charum-api/relay-admin.php
  voice-lib.php     학생 목소리 부탁 공통 부분(기록 폴더 voice-req-data/ 웹에서 막음, ElevenLabs v3로 Hope·MyungIn 부르기 — 2026-12-06 Google에서 바꿈). 2026-12-04
  voice-req.php     014 내 말판이 등록한 말의 문장을 보내고(ask)·받아 가고(get)·받았다고 알림(ack → 지움). 점검 ?ping
  voice-admin.php   말길 소리 첨가(옛 이름 학생 목소리 부탁) 관리자 화면(관리자 로그인) — 읽는 법 고치기·빼기·만들기·거절.
                    주소: https://www.charum.org/charum-api/voice-admin.php
  photo-tidy-lib.php · photo-tidy.php  014 차름 말길 음식·곳 사진 다듬기(2026-12-09). 기기가 사진을 보내고(ask)·받아 가고(get)·받았다고 알림(ack → 지움)·지움(drop).
                    기록 photo-tidy-data/(웹에서 막음). 한도: IP 하루 30장 · 한 장 2MB · 쌓이는 부탁 300 · 30일. 점검 ?ping → "version": "2026-12-09"
  photo-tidy-admin.php  사진 다듬기 관리자 화면(관리자 로그인). 배경 지우기는 관리자 PC 브라우저가 함(모델 처음 한 번 약 100~190MB).
                    주소: https://www.charum.org/charum-api/photo-tidy-admin.php — 애드온의 '사진 다듬기 N' 탭으로도 감.
  voice-config.sample.php → 서버에서 voice-config.php로 이름 바꾸고 ElevenLabs 키·Hope·MyungIn 목소리 ID를 넣음(elevenlabs_guide '앱에 넣기'). 저장소에는 넣지 않음.

■ charum-api/file-relay.php  파일 보내기(누구나, 2026-10-29). 기록 charum-api/file-relay-data/. 점검 ?ping → "version": "2026-10-29", 이달 사용량.
  study/file.html 불러오기(본문 relay/file.html).

■ addons/charum_donate/  애드온 "차름 기증 사진 탭". 관리자로 로그인하면 회원 메뉴 끝에 "기증 사진 N" · "사진 다리"(이달 전송량이 안전판 80%를 넘으면 빨간 %) · "사진 나눔"(2026-12-07, share-review.php로 감, 지난 승인 뒤 새 사진 수) · "사진 다듬기"(2026-12-09, photo-tidy-admin.php, 기다리는 사진 수).
  charum-api/donate-data/ 와 charum-api/donate-config.php 를 읽음. 관리자 > 고급 > 애드온에서 PC·모바일 사용.

■ study/doc.html  설명 페이지 불러오기(2026-10-23). 서버 study 폴더에 한 번만.
  https://www.charum.org/study/doc.html?001/shape-finder_guide 처럼 열면 GitHub의 설명 페이지를 내 도메인 주소로 보여 줌.
  여는 것: 이름이 _guide · record-guide · cloud-key · gemini-key 로 끝나는 페이지.

■ study/send.html · study/get.html  사진 다리의 휴대폰 보내기·큰 화면 받기 불러오기(본문은 GitHub relay/). 서버 study 폴더에 한 번만.
  doc.html은 relay/relay_guide 도 열도록 고침(2026-10-25) — 다시 올려야 함.

■ 받는 주소(CORS): https://shim-sung-hyun.github.io · https://www.charum.org · https://charum.org (relay.php만 누구나 — 연수 코드로 막음). 오류도 200 + {"error":…}.
