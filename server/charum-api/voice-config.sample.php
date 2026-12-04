<?php
/* voice-config.php — 학생 목소리 부탁(voice-admin.php)이 Google 음성으로 소리를 만들 때 쓰는 열쇠.
   이 파일을 "voice-config.php"라는 이름으로 서버의 charum-api/ 폴더(voice-admin.php 옆)에 두고,
   아래 따옴표 안에 Google Cloud TTS API 키를 넣으세요. 저장소·채팅에는 절대 넣지 않습니다.
   키 받는 법: https://www.charum.org/study/doc.html?google-tts_guide
   (목소리 만들기 화면에서 쓰는 키와 같은 것이어도 됩니다. Google Cloud 콘솔에서 이 키의 'API 제한'을 Text-to-Speech 하나로 두면 더 안전합니다.) */
$GOOGLE_TTS_KEY = '';
