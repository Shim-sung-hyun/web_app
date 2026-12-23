002 · [차름 놀이] 내 그림 퍼즐 (예전 이름 그림 조각 맞추기 — 파일 이름·주소·저장 칸은 그대로)

[GitHub에 올리기]  web_app 저장소 → Add file → Upload files
  → 이 002 폴더를 통째로 끌어다 놓기 → Commit changes

  앱 주소:   https://www.charum.org/study/002/picture-puzzle.html  (학생·선생님 — 게시판 app_url도 이 주소)
  GitHub 원본: https://shim-sung-hyun.github.io/web_app/002/picture-puzzle.html
  그림 주소: https://shim-sung-hyun.github.io/web_app/002/picture-puzzle01.jpg (02~11 같은 방식)

[게시판 글]  차름 갤러리 · webapp 게시판
  - 웹앱주소(app_url): 위 앱 주소
  - 본문: picture-puzzle_manual.html 내용을 '소스' 모드에 붙여 넣기 (그림은 GitHub에서 불러옴)
  - 썸네일: picture-puzzle-promo.jpg 한 장만 첨부 (갤러리 카드용)

파일 (2026-10-22 정식판: 설정 ①누구와 ②어떤 그림 ③오늘 할 단계, 오늘 할 그림 10장, 학생 기록)
  picture-puzzle.html          웹앱
  (picture-puzzle-beta.html — 예전 베타 주소, 2026-11-25 지움)
  picture-puzzle01~11.jpg      화면 그림 (10 S+단계, 11 S·S+ 다 맞춤 · 초시계, 01 설정, 02 오늘 할 그림, 03 그림 고르기 창, 04 조각 맞추기, 05 다 맞춤,
                               06 선생님 메뉴·이번 수업, 07 교사용 기록(예시 홍길동), 08 다 했어요, 09 학생 혼자)
  picture-puzzle-promo.jpg     홍보 그림·썸네일
  picture-puzzle_manual.html   게시판 본문용 설명서
  picture-puzzle_guide.html    자세한 설명
  (예시 사진은 차름 사진 모음 ../media/photos/demo/puzzle-demo.jpg)
  server-loader.html           내 도메인용 불러오기 파일
  일상 그림은 차름 사진 모음 media/photos/photos.json 의 끝 그림(uses.puzzle)을 GitHub 절대 주소로 불러옴.
  휴대폰 사진은 photo-send.html + photo-relay.php(001과 같음). 002에서 열면 안내 문장이 퍼즐용으로 바뀜(#app=puzzle).
  앱 안 <script id="photoRelay">는 2026-11-11부터 공통 모듈(원본 common/) — 손으로 고치지 않고 원본을 고친 뒤 tools/sync-modules.py. 번호·단추 색은 :root의 --relay-accent.
  저장 칸: picturePuzzle.*(설정·list·log), webapp.students(명단), IndexedDB picturePuzzleMine(보관한 사진 60장).
  2026-11-11부터 학생 넣기·빼기는 공통 모듈 roster(common/roster.js, 앱 안 <script id="roster"> — 손으로 고치지 않음, tools/sync-modules.py).
  기록 화면 "학생 관리 · 내보내기"에서 넣고 뺌(설정 ①의 "+ 학생 넣기"는 그대로, Roster.add를 씀). 뺀 학생은 webapp.students.out, 이 앱 기록은 6개월 보관 뒤 Roster.purge로 지움.


[내 도메인에서 열기] (2026-10-21)
- 주소: https://www.charum.org/study/002/picture-puzzle.html (게시판 app_url도 이 주소로)
- 서버 study/002/ 폴더에는 server-loader.html(1KB)을 picture-puzzle.html 이름으로 한 번만 올린다. 열릴 때마다 GitHub의 최신 picture-puzzle.html을 받아 그 주소에서 펼친다 → 앱을 고쳐도 GitHub에만 올리면 된다.
- 앱이 읽는 자료(목소리·예시 사진·키 안내 *_guide.html 등)는 GitHub 절대 주소로 읽는다. 상대 주소를 새로 쓰지 말 것.
- 기록·키는 그 기기 브라우저에 주소(도메인)별로 저장된다. 학생 기록은 서버에 저장하지 않는다(서버에는 앱 사용 횟수 합계만 — usage 모듈).
- 휴대폰으로 키 받기(key-relay.php)·사진 보내기·AI 중계는 받는 주소 목록에 https://www.charum.org 가 있어야 한다.

2026-10-25  수퍼 단계 S(50조각)·S+(50조각, 조각이 돌아가 있고 몰려 있음, 살짝 누르면 90도). 초시계, S·S+ 기록 보기(이 기기 + 모든 학교 순위표 — 별명만, 서버 puzzle-rank.php).
2026-10-31  조각 끌기: 손을 뗄 때 pointercancel이 와도 놓은 것으로 처리(전자칠판이 그렇게 보냄 — 되돌리면 안 됨). 조각은 처음 흩어 놓을 때도, 놓은 뒤에도 화면 끝에서 EDGE=24px 띄움(태블릿에서 화면 끝 몸짓에 가로채여 안 눌리던 것 — 실제로 태블릿에서 생김).
            놓았을 때 힌트(drop의 wrong): 1~5단계는 판 위 아무 데나 잘못 놓으면, S·S+는 정답 자리에서 한 조각 이내일 때만(선생님 요청 — 너무 쉬우면 지루해함).
            '바로 자리 보여 주기'는 HINT_P 확률로만 보여 줌(1단계 100, 2단계 90, 3단계 80, 4단계 70, 5단계 55%, 궁금증을 더하려고). 안 보여 준 조각은 다음 틀림에 꼭 보여 줌(p.hintSkip). 틀린 횟수(miss)는 늘 셈. '한 번 더 기회'·'성공할 때까지'는 확률 없음.
            다음 할 일: 태블릿에서 화면 끝 조각이 잘 눌리는지 확인.

관리 버튼(2026-11-11)
  누르는 동작은 공통 모듈 adminHold(원본 common/adminHold.js, 앱 안 <script id="adminHold"> — 손으로 고치지 않음, tools/sync-modules.py).
  눌리는 자리가 버튼에서 화면 오른쪽 아래 구석까지 넓어짐(전자칠판에서 잘 안 눌리던 것 때문). 버튼 모양·색·자리도 이제 공통 모듈 adminButton(2026-11-25).
  공통 모듈로 옮김(2026-11-25 총괄): adminButton·reportLink·endLesson·printFit·recordKit·progBar. 앱 안 그 칸들은 손으로 고치지 않음(common/ 원본 → tools/sync-modules.py). 이 앱만 다른 것은 endLesson 칸 바로 뒤 한 줄 ReportLink.set·EndLesson.set(게시판 글 주소·영역 색·보일 때).

- 사용 횟수(2026-11-23): 공통 모듈 usage. 열 때 Usage.open('002'), 다 함 = complete()(퍼즐 완성)에서 Usage.done(). 보기: charum.org/charum-api/usage-admin.php
- 앱으로 설치(2026-12-23): 공통 모듈 installApp — 첫 화면 차름 로고 줄 오른쪽 '설치하기', 수업을 마친 화면에서도 권함(www.charum.org 주소에서만). 아이콘 media/brand/icons/002.png·webmanifest·머리 줄은 tools/app-install.js가 만듦(손으로 고치지 않음).
