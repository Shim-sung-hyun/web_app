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
    npm i esbuild @tiptap/core @tiptap/pm @tiptap/starter-kit @tiptap/extension-image @tiptap/extension-text-align @tiptap/extension-table @tiptap/extension-text-style @tiptap/extension-placeholder
    editor-src.js를 그 폴더에 복사한 뒤
    npx esbuild editor-src.js --bundle --minify --format=iife --global-name=CharumEditor --target=es2020,safari15 --legal-comments=none --outfile=editor.js

■ 정한 것 (2026-12-25 선생님)
  - 홈에서 바로 글을 쓸 수 있어야 한다(가장 중요). Claude나 GitHub를 거치게 하지 않는다.
  - 넣을 것: 글쓰기, 게시판(목록형·그림형), 댓글(로그인 없이), 찾기, 책, 관리 화면, 옛 글(주소 그대로), 백업
  - 뺄 것: 등급·포인트·쪽지, 스킨 고르기, 애드온, 여러 언어
  - 회원 가입은 빼는 쪽을 권했고 아직 확정 아님(선생님은 새 회원이 있으면 받고 싶다고 하심)
  - 지금 홈의 모양과 말투를 살린다: "○가 쓰다" 표기, 글자 크기 단추, 웹앱 카드의 '앱 실행'

■ 지금 되는 것
  글쓰기(제목 크기·굵게·색·맞춤·목록·인용·링크·사진·파일·유튜브·표·소스), 사진 저절로 줄이기(긴 쪽 1600), 임시 저장과 이어 쓰기,
  미리 보기, 고치기·지우기, 비공개 표시, 분류, 댓글, 본문까지 찾기, 게시판 이름·순서·숨기기·더하기, 전체 백업과 되돌리기.
  설명서처럼 소스로 쓴 글은 꾸밈을 지키려고 고칠 때도 소스로 열린다.

■ 아직 안 된 것
  - 서버 저장, 선생님 로그인, 조회 수, 앱 실행 횟수
  - 책 소개·미리보기 넘겨 보기·사는 곳. 지금 홈의 책 주문은 받은 것이 아직 없음(2026-12-25 선생님) → 옮길 주문 기록 없음.
    새 홈은 서점 링크로 시작하는 쪽을 권함(확정 아님). 직접 주문을 넣으면 이름·연락처·주소를 잠가 보관하는 장치가 먼저 필요
  - 옛 글 1,911개 옮기기(2026-12-25 sitemap 기준 공개 글), 옛 글 주소 잇기
  - charum-api(PHP)를 Cloudflare로 옮기기. 사진·파일 보내기, 두 기기 잇기는 1.5초마다 묻는 방식이라 무료 한도(하루 10만 번) 시험이 필요

■ 다음 할 일
  1. 선생님이 글 두세 개를 직접 써 보고 불편한 점 고치기
  2. 책 자리(표지·소개·서점 링크) 채우기, 회원을 받을지 정하기
  3. 지금 홈에서 글 내보내기 화면(관리자만, 이메일·IP·비밀번호·비밀글·주문은 빼고)
  4. Cloudflare에 올리고 로그인과 저장 붙이기
  5. charum-api 옮기기 → 도메인 돌리기 → 한두 달 지켜본 뒤 호스팅 정리(만기 2027-12)

■ 1·2학년 자료 검토: 홈페이지라 해당 없음
