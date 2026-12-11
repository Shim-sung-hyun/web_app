글꼴(여러 앱이 함께 씀)

- bareonbatang-b.woff2 : 바른바탕 굵게.
- my-board.css + malgil/ : 014 차름 말·길 선생님 화면 글꼴(2026-12-06 선생님이 고름, 옛 Hahmlet·IBM Plex는 _trash/2026-12-06). 인터넷 없이도 나오게 저장소에 둠.
  · 학교안심 소우주 Bold(OFL, 교육부·KERIS): 제목 — 014/board-src.html(말길 원본)에 나오는 글자만(malgil/title-glyphs.txt). 앱 글이 바뀌어 새 글자가 생기면 다시 줄임:
    pip install fonttools brotli → pyftsubset HakgyoansimSowooju-Bold.otf --text-file=title-glyphs.txt --flavor=woff2 --output-file=sowooju-700.woff2 (원본 글꼴은 선생님이 준 폰트.zip, 저장소에 없음).
  · 소우주 Light: 카드 번호 숫자만. 학교안심 운동장 L: 부제 '처음 말길을 트다' 글자만.
  · 나눔휴먼 Regular·Bold(OFL, 네이버): 본문 — 자주 쓰는 한글 2,350자 + 앱 글자(각 160KB). 차름 말·길의 '이 기기에 저장'이 모두 캐시에 넣음.
  · 두 글꼴 모두 OFL이라 앱에 넣어 나눠 줘도 됨(글꼴만 따로 팔지 않기).
