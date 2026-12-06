014 다음 말 그림판 — 움직임·상태 그림 (기준 인물 그림풍, 2026-12-03~)
기준 그림: media/prompts/style-ref-014-figure.webp (제미나이 '그림'풍, 성별 두드러지지 않는 청소년 한 명)
받는 법: media/prompts/PROMPTS-014-figure-test-gemini.txt (제미나이에 기준 그림을 붙이고 같은 대화에서 이어 받음)
꼴: 512×512 webp, 흰 바탕 그대로(칸 바탕도 흰색), 인물에 맞춰 정사각 자름. 손·입 동작은 윗몸, 몸 전체 동작은 온몸.
이름 = 낱말 기본형 로마자. 장면은 이름-1·-2·-3(같은 자리로 자름, 앱이 차례로 넘김 — 누를 때만 두 번).

masida 마시다 · meokda 먹다 · yeolda 열다(다시 받을 후보: 문이 열린 틈이 안 보임) · apeuda 아프다 · jollida 졸리다 · anda 앉다
2026-12-04 장면 묶음(-1·-2·-3, 멈춤 장 = 이름.webp): juda ye aniyo eopseojida sikkeureopda deomeokda geumanmeokda hwajangsil(화장실 가고 싶어요 — words/hwajangsil은 화장실 방) dowajuda gada bakk gongnori jajeongeotada kikbodeutada swida jada gidarida(시계 바늘은 손으로 다시 그림) jollida chupda deopda baegopeuda
masida-1/-2/-3 마시다 장면(컵 들기 → 입에 대기 → 마시기)
gidarida 기다리다 · jada 자다(침대에 누움 — 쉬다와 구별) · sinda 신다(가운데 장면, 전후 장면은 다시 받는 중) · chingu 친구(기준 인물 + 또래 한 명, 사람 낱말이지만 같은 그림풍이라 여기 둠) (2026-12-03)
tada·naerida·sinda·beotda(+ -1·-2·-3) 타다·내리다·신다·벗다 장면(2026-12-03 빙 '바탕 + 자세 고치기', 장마다 크기가 달라 버스·의자 기준으로 맞춤 — 버스는 앞부분, 의자는 앉는 판~다리 끝).
  정지 그림: tada·naerida·sinda = 2번, beotda = 3번(벗은 신발을 듦 — 신다 2번과 덜 닮게). sinda-1은 벗다 3번(신발을 들고 양말 발)을 씀 — 빙의 신다 1번은 보는 각도가 달라서. 버스 행선지 판 번호 100(2026-12-03 선생님) — 6장 모두 같은 자리에 주황 전광판 글자로 넣음(Inter Display Bold, 맞춘 원본 위에 쓰고 자름).
juda 주다 · dakda 닦다 · ssitda 씻다 · geurida 그리다 · gada 가다 · nolda 놀다 · swida 쉬다 · boda 보다 · deutda 듣다 · jota 좋다 · silta 싫다 · gippeuda 기쁘다 · seulpeuda 슬프다 · tteugeopda 뜨겁다 · masitda 맛있다 · baegopeuda 배고프다 (2026-12-03 빙, 기준 그림 붙임)
hwanada 화나다 · museopda 무섭다 · chagapda 차갑다 (2026-12-03 다시 받음, 딱풀은 media/words/ttakpul). mongmareuda 목마르다(다: 땀·숨참·손 닿지 않는 물에 손을 뻗음 — '빈 컵'은 그림 도구가 못 그려서 거꾸로).
yeolda·datda(+1~3) 문 3장(닫힘→반→활짝), 닫다 = 거꾸로. 정지: 열다 3번·닫다 1번. ireoseoda·anda(+1~3) 의자 3장(앉음→반→섬), 앉다 = 거꾸로. 정지: 일어서다 2번·앉다 1번. 문틀·의자 기준으로 맞춤(2026-12-03 빙). 옛 yeolda·anda는 보관함. 하다는 그림 없이 글자.
<이름>-c.webp 판 칸에 쓰는 그림(2026-12-03 선생님 "행동이 안 보임" → 014/tools/mkcell.py). 윗몸 낱말은 얼굴·손·물건만 남겨 키우고 옷은 옅은 회색, 온몸 낱말(가다·타다·내리다·앉다·문 등)은 빈 곳만 잘라냄. 움직이는 장면·원본은 그대로.
<이름>-k.webp(·<이름>-1-k…) 윗몸 낱말의 같은 자리 원래 색 판 512(2026-12-05 선생님: 회색 옷은 네모 묶음에만) — 앱은 네모 묶음에서만 -c, 다른 칸은 -k. mkcell·mkscene이 함께 만듦.
<이름>-g.webp(·-1-g…) 온몸 그림인데 네모 묶음에 들어가는 것(지금 dowajuda)의 회색 옷 판 — -c에 mkcell의 pop()을 씌움(-3은 작은 조각까지 pop(c,40)), 2026-12-05.
2026-12-04 빙(PROMPTS-014-body-rest-bing.txt B까지): chupda 춥다 · deopda 덥다 · pigonhada 피곤하다 · sikkeureopda 시끄럽다 · mateopda 맛없다 · geumanmeokda 그만 먹다(12-04 배부른 그림으로 바꿈, 손사래 더한 판을 받는 중) · dowajuda 도와주다(선생님 "애매함" → 다시 받을 후보). 온도계는 media/words/ondo.
몸 지도 mom-face·mom-teeth·mom-front·mom-back(옷 입은 채) → 014/tools/mkbody.py가 빨간 표시를 그려 mom-<부위>-c.webp 15장(머리·눈·귀·코·입·이·목·배·팔·손·다리·발·성기·등·엉덩이). 성기·엉덩이는 옷 위 자리만 표시.
