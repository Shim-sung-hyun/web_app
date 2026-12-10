<?php
/* donate-config.php — 기증 사진 흐름(donate.php · donate-admin.php · share-review.php · 회원 메뉴 숫자)이 GitHub에 쓸 때 쓰는 열쇠.
   이 파일을 "donate-config.php"라는 이름으로 서버의 charum-api/ 폴더(donate-admin.php 옆)에 두고,
   아래 따옴표 안에 GitHub 토큰을 넣으세요. 저장소·채팅에는 절대 넣지 않습니다.
   토큰: GitHub > Settings > Developer settings > Fine-grained tokens > Generate new token(또는 쓰던 토큰 Edit)
         Repository access = Only select repositories → charum-inbox 와 web_app 두 개 (2026-12-10부터 web_app도 —
         사진 나눔 승인에서 "승인하기"를 누르면 서버가 바로 공개 사진 모음·자료실에 넣음)
         Permissions > Repository permissions > Contents = Read and write (그 밖은 그대로) */
$GITHUB_TOKEN = '';
$INBOX_REPO   = 'Shim-sung-hyun/charum-inbox';
$PUBLIC_REPO  = 'Shim-sung-hyun/web_app';
