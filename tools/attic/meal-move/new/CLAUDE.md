# 오늘 뭐먹?(차름 016) — Claude가 먼저 읽는 글

2026-12-27에 `Shim-sung-hyun/web_app`에서 나온 저장소다. 급식 앱과 급식 그림만 여기 둔다. 폴더 짜임은 `web_app`과 같다.

- **세션을 시작할 때 `web_app`도 함께 고른다.** 규칙은 `web_app/CLAUDE.md`와 `web_app/docs/guidelines.md`를 그대로 따른다(한국어, 쉬운 말, 짧은 보고, 비밀 넣지 않기).
- 앱 일은 `016/README.txt`, 음식 그림 일은 `016/그림일.txt` 맨 위부터 읽는다.
- 여기 있는 것: `016/` 앱, `media/meal/` 음식 그림과 목록, `media/prompts/` 급식 프롬프트와 복사 화면, `media/archive/` 옛 그림, `tools/meal-*` 도구, `common/mealTable.js`.
- `web_app`에서 불러 쓰는 것: 로고, 앱 아이콘, 글꼴, 공통 모듈(`web_app/common/`이 원본). 모듈은 `web_app`을 옆 폴더에 받아 두고 `python3 tools/sync-modules.py`로 맞춘다.
- `media/meal/sheets/`(받은 원본)와 `media/archive/`는 `_config.yml`로 앱 주소에서 뺐다. 화면에서 부르지 않는다.
- 올리기 전: `python3 tools/check-files.py`, `python3 tools/sync-modules.py --check`, 규칙이나 그림을 고쳤으면 `node --max-old-space-size=1200 tools/meal-missing.js --changed`.
- 프롬프트 복사 화면: `https://shim-sung-hyun.github.io/charum-meal/media/prompts/copy.html?f=파일이름`
- 서버의 급식 다리(`meal.php`, 나이스 인증키)는 `web_app/server/`에 있다.
