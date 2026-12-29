차름 홈 베타 (2026-12-25 시작, 마침)

★ 진짜 홈은 비공개 저장소 charum-home-data의 home/입니다(2026-12-28부터 www.charum.org). 이 폴더는 첫 베타라 더 고치지 않습니다.
  가비아 웹호스팅은 2026-12-29에 해지를 신청함. 도메인은 가비아에 남아 있음(charum.org 2029-12-18까지). 다음 할 일은 charum-home-data README '다음에 할 일'.
  img.charum.org는 급식 그림(016 오늘 뭐먹?)의 주소. 2026-12-29에 Cloudflare R2 칸 charum-meal-img에 이음(비공개 칸은 잇지 않음). 확인함: meal/tray/tray.webp가 해외에서도 바로 열리고, CORS는 www.charum.org와 shim-sung-hyun.github.io에서 됨(charum.org도 넣어 둠). "사람인지 확인"은 Cloudflare Security rules의 "해외 봇 확인" 규칙이 한국 밖에서 온 요청에 거는 것이라, 이 주소만 건너뛰는 규칙 "meal pictures"를 맨 앞(1번)에 둠 — 순서를 바꾸거나 지우면 해외에서 그림이 막힘. 홈의 규칙은 그대로. json(say.json, line/list.json)은 이때 아직 칸에 없었음(404), 옮길지는 charum-meal 쪽에서 정함. 홈의 일꾼은 www.charum.org/*와 charum.org/*에만 걸려 급식 그림은 하루 10만 번에 들지 않음 — 이 라우트를 *.charum.org처럼 넓히지 않음.

■ 무엇
  라이믹스 + 가비아 호스팅 대신, 차름에 필요한 기능만 담은 작은 홈("나만의 미니 라이믹스", 선생님 말씀)을
  GitHub + Cloudflare 무료로 돌릴 수 있는지 보는 베타. 도메인은 www.charum.org 그대로 쓴다.
  지금은 화면과 글쓰기를 써 보는 단계 — 쓴 글은 그 브라우저(IndexedDB)에만 저장되고 서버에는 아무것도 가지 않는다.
  주소: https://shim-sung-hyun.github.io/web_app/home/ (검색에 안 잡히게 noindex)

■ 파일
  index.html   뼈대
  home.css     모양. 색·글꼴·여백은 지금 홈 레이아웃(charum)과 웹앱 카드(charum_gallery)에서 가져옴
  app.js       화면과 저장. 저장은 맨 위 store 한 곳만 거침 → 정식판에서는 store만 서버로 바꾼다
  data.js      처음 들어 있는 게시판·글 제목(지금 홈에 공개된 것만). 본문은 아직 안 옮김
  editor-src.js 에디터 원본(속은 Tiptap, MIT) → 묶은 것이 editor.js. editor.js는 손으로 고치지 않는다
  묶기: 빈 폴더에서
    npm i esbuild @tiptap/core @tiptap/pm @tiptap/starter-kit @tiptap/extension-image @tiptap/extension-text-align @tiptap/extension-table @tiptap/extension-text-style @tiptap/extension-placeholder dompurify
    editor-src.js를 그 폴더에 복사한 뒤
    npx esbuild editor-src.js --bundle --minify --format=iife --global-name=CharumEditor --target=es2020,safari15 --legal-comments=none --outfile=editor.js

■ 정한 것 (2026-12-25 선생님)
  - 홈에서 바로 글을 쓸 수 있어야 한다(가장 중요). Claude나 GitHub를 거치게 하지 않는다.
  - 넣을 것: 글쓰기, 게시판(목록형·그림형), 댓글(로그인 없이), 찾기, 책, 관리 화면, 옛 글(주소 그대로), 백업
  - 뺄 것: 등급·포인트·쪽지, 스킨 고르기, 애드온, 여러 언어
  - 회원 가입은 빼는 쪽을 권했고 아직 확정 아님(선생님은 새 회원이 있으면 받고 싶다고 하심)
  - 책은 표지·소개·미리보기·서점 링크로 시작한다. 직접 주문은 넣지 않음 — 받은 주문이 아직 없어 옮길 기록도 없다.
    나중에 넣으려면 이름·연락처·주소를 잠가 보관하는 장치가 먼저 필요
  - 웹앱 글 아래에 "이 앱을 만든 사람의 책" 한 줄을 조용히 넣는다(webapp 게시판 글에만)
  - 지금 홈의 모양과 말투를 살린다: "○가 쓰다" 표기, 글자 크기 단추, 웹앱 카드의 '앱 실행'

■ 보안에서 지킬 것 (2026-12-25)
  - 글을 화면에 내보낼 때는 꼭 clean()(editor-src.js cleanHtml, DOMPurify)을 거친다. 손으로 만든 거르기는 링크·svg로 뚫려서 바꿈.
    끼워 넣는 창은 FRAMES에 적힌 사이트만, 나머지는 링크로. 사이트를 더하면 index.html의 frame-src도 함께.
  - index.html의 CSP(두 번째 울타리)는 풀지 않는다. 그래서 html 안에 script나 onclick을 직접 쓰지 않는다.
  - 댓글·이름·제목은 글자로만(esc), 바깥 주소는 web()으로.
  - 정식판: 글쓰기·관리는 긴 열쇠(ADMIN_KEY)와 횟수 제한으로 막고 저장소에서도 다시 확인. 댓글은 횟수 제한 + 보류 + 글자만. 옛 글은 넣을 때 한 번, 보여 줄 때 한 번 거른다.
    열쇠는 Cloudflare 비밀 칸에만. 로그인·개인정보가 필요한 자료는 새 홈에 두지 않는다.

■ 지금 되는 것
  글쓰기(제목 크기·굵게·색·맞춤·목록·인용·링크·사진·파일·유튜브·표·소스), 사진 저절로 줄이기(긴 쪽 1600), 임시 저장과 이어 쓰기,
  미리 보기, 고치기·지우기, 비공개 표시, 분류, 댓글, 본문까지 찾기, 게시판 이름·순서·숨기기·더하기, 전체 백업과 되돌리기.
  책(#/books): 목록, 책 화면, 책장 넘겨 보기(표지 한 면·안쪽 두 면, 폰은 한 면씩), 서점 단추, 책 더하기·고치기·순서. 첫 화면에는 맨 앞 두 권.
  설명서처럼 소스로 쓴 글은 꾸밈을 지키려고 고칠 때도 소스로 열린다.

■ 아직 안 된 것
  - 서버 저장, 선생님 로그인, 조회 수, 앱 실행 횟수
  - 책 표지·소개·미리보기 쪽 그림·서점 주소의 내용(자리는 만들었고 선생님이 넣으실 것. 서점 주소는 검색으로 못 찾음)
  - 옛 글 1,911개 옮기기(2026-12-25 sitemap 기준 공개 글), 옛 글 주소 잇기
  - charum-api(PHP)를 Cloudflare로 옮기기. 사진·파일 보내기, 두 기기 잇기는 1.5초마다 묻는 방식이라 무료 한도(하루 10만 번) 시험이 필요

■ 다음 할 일
  1. 선생님이 글 두세 개를 직접 써 보고 불편한 점 고치기
  2. 책 내용(표지·소개·미리보기·서점 주소) 채우기, 회원을 받을지 정하기
  3. 옛 글 옮기기
     가. 세어 보기: 마침(2026-12-25, server/charum-api/home-count.php). 옮길 글 1,928 · 댓글 612 · 파일 1,513개 205.2MB · 글 크기 11.2MB · 가장 긴 글 695KB · 25MB 넘는 파일 0
         → Cloudflare 무료 한도(파일 2만 개·하나 25MB, D1 500MB·글 하나 2MB)에 넉넉함. 게시판 12곳의 1,911개는 sitemap과 같고, 나머지 17개는 소개·프롤로그·출판사 같은 페이지의 글.
         살펴볼 것: 이미 깨진 그림 133장(글 48개), 다른 사이트 그림 1,542장(cdn.jsdelivr.net을 쓰는 글 242개 — 어느 저장소인지 글을 받으면 확인), 옛 도메인(truespedu.org) 주소를 쓰는 글 76개,
         첨부 내려받기 링크가 있는 글 253개(files.json의 번호로 바꿈), 홈 안 링크 112개, 구글 드라이브 28·유튜브 12, 스크립트 든 글 3, image_gallery 부품 1. image_link는 보통 그림이라 그대로 됨.
         서버: 라이믹스 2.1.43 · PHP 7.4 · MySQL 8.0. DB 218.8MB는 대부분 방문 기록·로그라 옮기지 않음.
     나. 내보내기: 같은 화면에 만듦(둘째 판). 선생님이 다시 올리고 '모두 받기'. 흉내 낸 DB로만 시험함.
         묶음: charum-posts.zip(posts/NNN.json, boards.json, files.json, info.json) + charum-files-NN.zip(files/attach/… 그대로, 20MB씩). 이메일·IP·비밀번호·아이디·실명·비밀글·닫힌 게시판은 없음.
         화면 아래 '한 번 보실 글'(전화번호·이메일이 보이는 글)은 올리기 전에 선생님이 정함. json의 check 칸에도 있음.
     다. 바꾸기: 마침(2026-12-25). 비공개 저장소 Shim-sung-hyun/charum-home-data에 원본(raw/, files/)과 새 홈에 넣을 글(new/)이 있음. 만드는 법, 새 주소, 결과는 그 저장소 README.md.
         글 1,926(선생님이 2개 지움) · 댓글 612 · 파일 1,518. 원본과 따로 대조해 이상 없음. 깨진 그림 66곳 되살림, 85곳은 파일이 없음.
         글 주소 /게시판/번호, 그림 /files/attach/…는 옛 홈과 같게. 첨부는 /down/번호/이름. 옛 내려받기 주소도 넘겨 줘야 함.
         공개 저장소 charum에 있던 홈 그림도 모두 charum-home-data로 가져옴(2026-12-25 선생님: 홈은 charum-home-data, 웹앱은 web_app에서 관리). 새 홈의 글은 charum을 쓰지 않음.
         charum의 web_app/shape-finder.html은 001의 옛 사본이라 옮기지 않음. **지금 홈(가비아)은 아직 charum의 그림을 쓰니, 도메인을 돌리고 확인하기 전에는 charum을 지우거나 비공개로 바꾸지 않는다.**
         책 두 권 미리보기 쪽 그림(32장, 30장) 목록은 new/books.json.
         가비아 홈에 새로 쓴 글은 도메인을 돌리기 전에 한 번 더 내보내 같은 도구로 바꾼다.
     통째 백업(DB·files)은 선생님 컴퓨터에만. 회원 정보가 있어 저장소나 대화에 올리지 않는다.
  4. 미리보기 홈: 만듦(2026-12-25). 코드는 비공개 저장소 charum-home-data의 home/(이 폴더의 베타에서 화면만 가져감. 앞으로 새 홈은 그쪽을 고친다).
     글마다 진짜 주소, 열쇠(PREVIEW_KEY, Cloudflare 비밀 칸)로 잠금, 옛 주소 넘기기, 전체 글자 찾기, 책 미리보기. 흉내 낸 Cloudflare에서 글·그림·첨부를 모두 열어 이상 없음.
     2026-12-25 실제 Cloudflare에 올라가 열림(일꾼 이름 charum-home, https://charum-home.simdoly.workers.dev). 저장소 main에 올리면 저절로 새로 만들어짐.
  4-1. 진짜 글쓰기: 만듦(2026-12-25). 로그인(ADMIN_KEY), 글쓰기와 고치기(꾸밈 많은 옛 글은 모양 그대로), 사진·파일 올리기, 댓글, 상담실과 출판 의뢰, 관리 화면, 책 소개와 서점 주소, 날마다 GitHub 백업.
     D1 대신 Durable Object를 씀(선생님이 권한을 더 주실 일이 없음). Access 대신 긴 열쇠 + 횟수 제한. 댓글은 Turnstile 대신 표·덫·횟수 제한·보류로 시작하고, 광고가 많으면 Turnstile을 더함.
     게시판 모양(2026-12-26): 선생님이 주신 charum-look.zip(home-count.php 셋째 판 '모양 받기')대로 게시판마다의 위쪽 제목과 그림, 목록과 갤러리, 메뉴, 묶음 화면, 첫 화면을 옛 홈과 같게 맞춤. 관리 화면에 '꾸미기'가 있음.
     나만 보는 '작업실' 게시판을 만듦. 옛 작업실의 글과 선생님이 비밀글로 두신 글 93개를 넣음(2026-12-26). 마지막 내보내기 때 home-count.php의 '작업실과 비밀글 받기'도 한 번 더 받음(차례는 charum-home-data의 README '작업실').
     웹앱 기능(2026-12-26): 옛 서버의 charum-api와 study를 새 홈에 모두 옮김(관리 화면은 관리 → 웹앱). 앱은 고치지 않음. 진짜 앱으로 기기 두 대 시험까지 마침.
     정식으로 열 준비를 마침(2026-12-28). 바깥 열쇠(급식, GitHub)가 통함을 확인. ElevenLabs는 무료 요금제에서 라이브러리 목소리를 API로 쓸 수 없어 '소리 첨가'만 안 됨(옛 서버도 같은 열쇠라 같음).
     charum.org는 이미 Cloudflare를 거치므로 네임서버를 바꾸지 않고, Cloudflare 화면에서 라우트 두 줄(www.charum.org/*, charum.org/*)을 더하면 열리고 지우면 옛 홈으로 돌아감. 차례는 charum-home-data README '도메인 옮기기'.
     남은 것: 옛 서버의 웹앱 기록 가져오기(home-count.php 여섯째 판) → 라우트 더하기 → 한두 달 뒤 가비아 정리. 앱을 다른 저장소로 옮기면 새 홈의 home/apps/study.js MOVED에도 한 줄.
     짜임과 시험하는 법은 charum-home-data의 README.md. 에디터 원본도 그쪽 home/editor-src.js(이 폴더의 것은 베타용).
  4-1-1. 도메인을 돌림(2026-12-28): www.charum.org와 charum.org가 새 홈으로 열림. 둘러보시며 찾으신 것을 고침 — 소개 글의 끊긴 링크, 들어올 때 뜨는 팝업, 책 판매(주문서, 주문 확인, 카카오 알림톡), 처리방침, 옛 홈 들어가 보기(관리 → 설정과 백업).
     책은 이제 홈에서 직접 팜(위 '책은 서점 링크로 시작'을 바꿈, 2026-12-28 선생님). 주문 정보는 책을 받으신 것이 확인되면 지움. 자세한 것은 charum-home-data README '책 판매와 카카오 알림톡'.
  4-2. (마침) 선생님이 며칠 써 보고 불편한 점 고치기 → 옮길지 정하기. 정식으로 열기 전에: 개인정보 처리방침 고치기(문의로 받는 이름과 연락처, 보관 1년, 맡긴 곳이 가비아에서 Cloudflare·GitHub로 바뀜, 회원·주문 부분), sitemap과 RSS, 조회 수를 둘지, 새 문의 알림 메일.
  5. charum-api 옮기기, 도메인 돌리기, 호스팅 해지까지 마침(2026-12-29). 남은 것은 charum 저장소 정리(선생님: 비면 지우거나 남겨 둠 — 먼저 보관(archive)으로 두었다가 지우기를 권함)

■ 1·2학년 자료 검토: 홈페이지라 해당 없음
