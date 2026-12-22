급식 그림 (media/meal/, 2026-12-22) — 016 오늘 뭐먹?
- on/     식판에 담은 것(앱이 쓰는 그림). 칸 크기의 두 배, 닿은 그늘까지 들어 있어 칸 자리(016/sketch/tray.json)에 그대로 겹치면 됨. 국은 국그릇째.
- dish/   반찬을 특별반찬 그릇에 담은 것(둥근 그릇, 모양이 뚜렷한 음식은 네모 접시). 그릇째.
- food/   오린 음식(바탕 투명, 바로 위에서 본 모습). 식판 밖에서 쓸 때와 다시 담을 때.
- tray/   식판 tray · 국그릇 bowl · 특별반찬 둥근 그릇 dish · 간식 네모 접시 plate
- sheets/ 받은 원본(여러 조각 한 장, list.json의 until까지 보관)
- match.json 급식표의 요리 이름 → 그림(앱 016이 읽음). 위에서부터 먼저 맞는 규칙을 씀. 그림이 새로 들어오거나 엉뚱한 그림이 보이면 여기에 한 줄.
- index.json 이름(name·names)·칸(slot: side 반찬 · rice 밥·한 그릇 · soup 국 · snack 과일·빵, 네모 접시째 · drink 음료, 그릇 없음)·크기. 자료 목록(tools/media-index.py)이 읽음.
- 음식 더하기: python3 tools/meal-food.py 원본.png --cells 2x2 --kind side --names 영어이름=한글이름,... → 오리기·담기·적기·원본 보관까지. 이어서 --look으로 봄. 여러 장이면 장마다 --later 뒤에 --refit new 한 번.
- 프롬프트 media/prompts/PROMPTS-016-*.txt
