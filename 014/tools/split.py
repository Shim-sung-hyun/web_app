"""014 말판 원본(board-src.html)에서 사용용 '차름 말길'(옛 이름 내 말판)(my-board.html)을 만든다. 2026-12-03
2026-12-11: 학습 앱 next-word.html은 서술어 익히기로 새로 지어 따로 섬. board-src.html은 말길만의 원본(학습 모드 칸이 남아 있으나 쓰지 않음). 원본을 고친 뒤 이것을 돌린다:
    python3 014/tools/split.py
"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent.parent
s = (D / 'board-src.html').read_text(encoding='utf-8')
R = [
    ("<title>[차름 국어] 다음 말 그림판 (가칭)</title>", "<title>차름 말·길 — 처음 말길을 트다</title>"),
    ('<link rel="manifest" href="next-word.webmanifest">', '<link rel="manifest" href="my-board.webmanifest">'),
    ('<meta name="theme-color" content="#3D6FB6">', '<meta name="theme-color" content="#1F5C4E">'),
    ('<meta name="apple-mobile-web-app-title" content="다음 말">', '<meta name="apple-mobile-web-app-title" content="말길">'),
    ('<link rel="apple-touch-icon" href="icon-192.png">', '<link rel="apple-touch-icon" href="my-icon-192.png">'),
    ("<h1>다음 말 그림판 <small>가칭 · 시험판</small>", "<h1>차름 말·길 <small>시험판</small><span class=\"ksub\">처음 말길을 트다</span>"),
    ("const APP='learn';", "const APP='use';"),
    ('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Jua&family=Gowun+Dodum&display=swap">', '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Jua&family=Gowun+Dodum&display=swap">\n<link rel="stylesheet" href="https://shim-sung-hyun.github.io/web_app/media/fonts/my-board.css">'),   # 내 말판 선생님 화면 글꼴 — 저장소에 둔 것(인터넷 없이도, 2026-12-06)
]
for a, b in R:
    if s.count(a) != 1: sys.exit(f'찾지 못함(원본이 바뀜): {a}')
    s = s.replace(a, b)
i = s.index('<p class="lead">'); j = s.index('</p>', i)
s = s[:i] + '<p class="lead">학생이 쓰는 말판이에요. 그림을 누르면 학생의 목소리로 말합니다. 켤 때 "지금 어디예요?"를 한 번 묻는 것 말고는 앱이 먼저 말하거나 맞다·틀렸다 소리를 내지 않습니다.' + s[j:]
s = s.replace('<!DOCTYPE html>', '<!DOCTYPE html>\n<!-- 014/tools/split.py가 board-src.html에서 만든 파일 — 손으로 고치지 않음 -->', 1)
(D / 'my-board.html').write_text(s, encoding='utf-8')
print('my-board.html 만듦')
