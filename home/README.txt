차름 홈 베타 (2026-12-25 시작)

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
  - 정식판: 글쓰기·관리는 Cloudflare Access(이메일 번호)로 막고 서버에서도 다시 확인. 댓글은 Turnstile + 횟수 제한 + 글자만. 옛 글은 넣을 때 한 번, 보여 줄 때 한 번 거른다.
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
     다. 비공개 저장소에 올려 바꾸어 넣고, 글·댓글·사진 수를 맞춰 본다. 글 번호와 files/attach 주소는 그대로 쓴다(옛 링크가 살게).
     통째 백업(DB·files)은 선생님 컴퓨터에만. 회원 정보가 있어 저장소나 대화에 올리지 않는다.
  4. Cloudflare에 올리고 로그인과 저장 붙이기
  5. charum-api 옮기기 → 도메인 돌리기 → 한두 달 지켜본 뒤 호스팅 정리(만기 2027-12)

■ 1·2학년 자료 검토: 홈페이지라 해당 없음
