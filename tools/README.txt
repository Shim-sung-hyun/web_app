차름 도구 창고 — tools/ (2026-11-14 정리, 선생님)

■ 규칙 — 모든 세션(Claude·Copilot)이 같은 도구를 써야 품질이 같다
 1. 그림·소리·파일 일을 하기 전에 이 목록부터 본다. 맞는 도구가 있으면 그것을 쓴다.
 2. 조금 모자라면 새로 만들지 말고 그 도구에 선택지(--무엇)를 덧붙인다. 머리글 설명과 이 목록 줄도 함께 고친다.
 3. 정말 다른 일일 때만 새 도구를 만들고, 만들면 아래 목록의 알맞은 무리에 한 줄 올린다.
    선생님이 브라우저로 쓰는 화면(html)도 도구다(2026-11-22) — 새 화면을 만들기 전에 아래 [선생님 화면 도구]를 보고,
    있으면 주소(?app= 같은 선택지)만 드리거나 그 화면에 기능을 덧붙인다. 화면 하나 새로 만드는 데 드는 사용량이 커서
    (수백~천 줄 + 시험), 있는 것을 다시 쓰는 것이 훨씬 싸고 품질도 같다. 새로 만들면 이 무리에 한 줄.
    한 번 쓰고 말 셈은 도구로 남기지 않는다(스크래치에서 돌리고 끝).
 4. 안 쓰게 된 도구는 지우지 않고 보관함으로: python3 tools/trash.py --tool 이름.py --why "이유"
    → tools/attic/ 에 6개월. 목록 tools/attic/LIST.txt 에는 계속 남음. 다시 쓰려면 --revive 이름.py,
    6개월 지나면 --empty 로 지움(목록에 되살릴 커밋이 적혀 지운 뒤에도 살릴 수 있음).
 5. 합칠 때·고칠 때는 고치기 전 결과와 같은지(또는 나아졌는지) 견주어 본 뒤 올린다. 기준은 효율과 정확성.
 그림 도구는 numpy·Pillow·scipy가 필요(없으면 pip install scipy).

■ 목록 — 무엇을 할 때 무엇을
 [자료 찾기 — 그림·소리를 새로 구하기 전에 꼭(2026-11-22)]
  find-media.py    낱말로 찾기(비슷한 말·영어 이름·보관함까지) → 번호 붙인 그림 모음 한 장(/tmp/charum-find/) · --prompt 글(■ 항목마다 있는지)
                   · --say "문장"(목소리 있는지) · --style 연필 · --all(받은 원본까지)
  media-index.py   전체 목록 media/catalog.json 만들기(폴더마다의 목록·보관함·목소리 묶음·코드 그림을 모음) · --check 낡았는지만
                   · 목소리 글 목록 media/voice/texts.json(소리 이름 → 읽는 글)도 함께 만듦(앱 글·git 옛 기록에서 SHA-1이 맞는 문장, 1분쯤). voice-add.py는 넣을 때 바로 더함
                   비슷한 말·파일 이름 한글은 media/synonyms.json. 그림·소리를 넣거나 옮긴 뒤 돌림
  hooks/media-guard.py  Claude Code hook(.claude/settings.json) — 세션 시작·프롬프트 글 쓸 때 위 둘을 저절로 돌려 알려 줌(사람이 돌릴 일 없음)
 [그림 자르기 — 받은 jpg에서 투명 webp로]
  meal-food.py     016 급식 음식(2026-12-22): 여러 조각 한 장(--cells 2x2)을 오려 식판 칸에 꼭 맞게 담음(벽에 닿게 채우고 닿은 자리에만 그늘, 국물은 국그릇에, 과일은 접시에). 투명 바탕의 제미나이 로고도 저절로 지움. 음식이 칸 경계를 넘으면 --box 왼쪽,위,오른쪽,아래로 그 자리만
                   · 빙처럼 바둑판·흰 바탕·접시가 그려져 와도 사진 바탕 지우개로 음식만 떼어 냄 — pip install onnxruntime 한 번(모델은 저절로 받음, 없으면 예전 방법, 2026-12-23)
                   · --kind side|rice|soup · --film 국물 번짐 · --pale 흰 테 · --refit 식판이 바뀌면 모두 다시 · --look 식판에 올린 모습 한 장
  meal-sauce.py    016 소스 한 숟가락(2026-12-23): 투명 바탕 여섯 조각 한 장 → media/meal/sauce/(로고 지움·닿은 그늘·폭 240).
  media/materials/parts/originals.html  010 그림판 원본 목록 — 충분히 된 것 · 모자란 것 · 새로 분해할 것(제안) · 자료실 사진 전체(물체마다 그림판·물질별로 떼어 그린 그림판·앱 조각·앱 그림·자료실 사진, sheets/main.json·scenes-010.json — 앱 SCENES를 옮긴 것이라 자료실을 바꾸면 다시 만듦, 2026-12-17)
  media/materials/parts/small-pics.html  010 혼자 크게 나오는 그림 — 장면에서 잘라 크게 보이는 물체 중 깨질 염려 큼·조금 흐림·괜찮음(앱에서 보이는 모습 + 같은 자리 원 사진(잘라 낸 곳 저장) + 장면). 자료는 페이지 안에 넣어 둠 — 앱 장면을 바꾸면 다시 뽑음(앱에서 libScenes·lvObjs·partKey로)
  parts-extend.py  010 묶음 그림의 잘린 위·아래 끝을 sheets/ 원본에서 이어 붙임(2026-12-16, 우쿨렐레·주차 표지판·학교 버스·벽시계2)
  parts-split.py  010 물질별로 떼어 그린 그림판(sheets/, why에 '떼어')에서 물질 조각을 오려 split/<키>-<물질>.webp로(칸 자리 split/boxes.json, 흰 바탕·카드 선·그림자 지움) → index.json split(앱 정리하기·속 보기가 씀, 2026-12-17)
  parts-panels.py  010 물질 묶음 그림(2026-12-14): 제미나이 칸 그림 한 장 → 칸 나누기·글자 줄 자르기·흐림 6%(--zero 물질은 0%)로 맞춤. 점선 그림은 --dash, 둥근 카드 칸은 --card(--inset·--wipe), 원래 물체 칸이 없으면 물질 칸을 겹쳐 만듦, --gray 점선 회색 통일, 칸 이름 intro = 처음 보여 줄 색 그림, --pad N 자를 때 둘레 여백(기본 12), index.json의 hitadd(물질→상자·{p:다각형}, {soft:1}은 물체 윤곽 안 빈 칸 채우기)로 흰 부분·가는 줄처럼 칸 지도에 안 잡히는 자리를 손으로 정함(--hit 때 반영). --alpha: 원래 그림과 점선 그림을 겹쳐 어느 그림에서나 흰 바깥만 투명하게(흰 물체는 안 먹힘), holes 막힌 바탕·shadow/cut 점선 테두리 밖 그림자·erase 네모·keep 손대지 않음, 색은 src/ 원본에서·hand/<키>.png(손질 화면에서 저장)가 있으면 그것(넣을 때 저절로, --key로 몇 개만). 넣는 데 쓴 뭉치그림 원본은 sheets/에 저절로 보관(6개월, list.json until — 따로 넣기 --keep 그림 --key 이름 --why, 목록 --sheets), 칸 그림이 칸 가장자리에 닿으면 '주의'를 띄움(잘렸을 수 있음)
                   → media/materials/parts/<키>.jpg·-<물질>.jpg + index.json(칸 지도 hit 포함) · --hit 칸 지도만 다시
  photo-cartoon.py 그림 당번(2026-12-07): 사진 모음 → 만화풍 그림 media/photos/<id>/cartoon.webp(바탕 투명). 그림체 본보기 tools/photo-cartoon-style.jpg(데이지·달팽이·통나무·벌).
                   GitHub Actions .github/workflows/photo-cartoon.yml이 4시간마다·photos.json이 바뀔 때 저절로(Cloudflare FLUX.2 klein, 비밀 칸 CF_ACCOUNT_ID·CF_API_TOKEN).
                   사용량이 차면 다음 차례에 이어서, 세 번 실패하면 건너뜀(media/photos/cartoon-log.json) · 손으로: Actions → photo-cartoon → Run workflow(장 수·id·redo)
  cartoon-text.py  만화풍 그림(cartoon.webp)의 뭉개진 글자 고치기(2026-12-07) — 자리를 둘레 색으로 덮고 나눔휴먼 Bold로 바른 글자. --box 또는 --circle · --fill · --emboss(새긴 글자) · --check 미리보기 · --nofill 글자만(덮지 않음, 010 수영모)
  white-bg.py      흰 바탕을 투명하게, 그 자리에서(2026-12-16) — 가장자리에서 이어진 흰색만 지우고 크기·자리는 그대로(장면 1·2·3 안 어긋남). webp·png만. --check 어두운 바탕 미리보기
  meal-price.py    가격 당번(2026-12-26) — 급식 식재료의 소매가격(한국농수산식품유통공사, 공공데이터포털) → media/meal/price.json. GitHub Actions meal-price.yml이 날마다. 인증키는 저장소 Secrets의 DATA_GO_KR_KEY(없으면 아무 일도 안 함).
  meal-cost.js     한 끼 재료비 자료 만들기(2026-12-26, 016 영양사용) — 가격 당번이 받은 값 + 음식마다 재료·1인분 양 → media/meal/cost.json. --check 실제 급식 1만 끼로 한 끼 값 견주기
  meal-nutri.js    급식 음식 한 몫의 열량·영양소·흔한 알레르기 만들기(2026-12-26, 016 영양사용) → media/meal/nutri.json·names.json. --std 식약처 자료 받기, --neis 실제 급식 받기, 그냥 돌리면 셈하고 얼마나 맞는지 적음. 새 그림을 넣은 뒤 한 번
  meal-line.py     색칠 당번(2026-12-24) — 급식 그림을 색칠 도안으로(Cloudflare FLUX.2 klein) → media/meal/line/. GitHub Actions meal-line.yml이 날마다 남은 무료 사용량만큼. 선생님이 고른 글은 --mark ok=… redo=… no=…, 남은 수 --left
  meal-draw.py     급식 음식 사진 자동 그리기 시험(2026-12-24) — media/meal/next.json의 "en" 설명으로 → media/meal/draft/. GitHub Actions meal-draw.yml을 손으로 부를 때만
  meal-missing.js   식단표에 있는데 그림이 없는 급식 음식 찾기(2026-12-25) — 오늘에서 앞뒤로 가까운 급식날부터 보임(다음 묶음은 meal-day.js로 고름). 나이스에서 급식 더 모으기(--fetch), 학교 번호 목록(--schools), 규칙 시험(--try), 앞 판과 견주어 그림이 달라진 음식 모두 보기(--changed, 규칙·그림을 고치면 꼭), **다음 묶음 고르기(--plan 13: 없는 음식 13장·바꾸기 13장을 오늘에서 가까운 지난날·다가오는 날부터)**, 바꿀 옛 그림(--old), 안 받은 음식(--wait), 새로 받은 음식 이름에 어떤 그림이 붙는지(--who new, 급식을 받으면 꼭)·한 그림에 붙는 이름 모두(--who 그림id), 급식표를 앱이 어떻게 읽는지(--read '밥 | 국 | …'), 끝말에 막혀 글씨로 나오는 음식(--blocked). 모은 것 media/meal/menu-names.json
  meal-day.js      급식날 하루를 통째로 채우기(2026-12-26) — 그날 전국 급식(학교급마다 700곳)을 받아 앱처럼 읽고 찬 정도와 빈 음식 이름을 많이 나온 차례로 냄(한 학교에만 나온 것까지). node tools/meal-day.js 20261228 20261229 --dir 폴더. **다음 묶음은 이것으로 고름**(앞으로 하루씩). 이름만 다른 같은 음식은 match.json same에
  meal-ref.py      음식 참고 사진을 만개의레시피에서 6장씩 찾아 한 장에 모음(주소만 씀)
  meal_part.py     016 급식(2026-12-25): 꽉 차고 가지런한 음식 그림을 한 사람 몫만 자연스럽게 덜어 담기 — 가운데 덩이만 남기거나(pile) 온전한 조각만 골라 흩어 놓음(pick), 하나만 떼어 내거나(one:번호, 간식) 몇 조각만 뺌(less:번호+번호, X자로 놓인 고기). 번호는 --seg 뒤 --nums로 봄. 조각은 SAM 2.1이 알아봄(--seg), --set 이름=pile 이름=pick:4. 오린 그림을 크게 보기(--look)와 조각 사이 흰 자국 지우기(--wipe)
  meal-take.py     016 받은 급식 그림 한 묶음을 앱에 넣기(2026-12-27): open(zip 풀어 한눈에) → cut(오리기, 뒤에서) → look(오린 것 모아 봄) → put(그림·규칙·설명·재료값·영양까지 한 번에, 틀린 이름이 있으면 아무것도 안 바꾸고 멈춤). 차례는 016/그림일.txt 맨 위
  meal-prompt.py   음식 목록 글 → 제미나이 프롬프트 글 + copy.html + 받을 그림 next.json을 한꺼번에(--list id…: 안 받은 음식의 글을 그대로 다시 꺼내 새 묶음에 넣기, --day 번호…: 안 받은 장을 한 글로 엮음)
  name-fill.py     목록 당번의 이름 짓기(2026-12-16) — 한글 이름 없는 그림을 Cloudflare AI로 이름 지어 media/synonyms.json "auto"에(--list 보기만). GitHub Actions media-index.yml이 media/가 바뀌면 media-index.py와 함께 저절로 돌림
  cartoon-take.py  선생님이 그린 그림을 만화풍 그림으로 넣기(2026-12-07) — 흰 배경 빼고 512. --id 사진id 파일 · --inbox ../charum-inbox(share-review '그림 올리기'로 올린 것, 넣고 지움)
  gemini-logo.py   Gemini 그림 오른쪽 아래 흰 반짝이 로고 지우기(2026-11-22) — 덮어 그린 투명도를 거꾸로 셈해 원래 색으로(결·선이 그대로).
                   자리는 저절로 찾음(보통 오른쪽·아래 96점, 48 크기) · --inplace · --out 폴더 · --check · --force(흰 바탕이라 못 찾을 때 기본 자리). 투명도 지도 gemini-logo-alpha48.png
  bing-cut.py      빙 연필풍(흰 종이) 그림 자르기. 소품(기본, 회색 그림자 함께) · --animal 몸만 · --plant 가지 사이도 투명
                   · --holes 몸 안 큰 틈 · --white 흰색을 통째로 투명(가는 물풀)
  flat-shadow.py   그림자를 파랑(빨강)으로 받은 소품: 그림자 모양만 써서 검정 20%로 고르게. --key blue|red · --plant · --alpha
  bark-fill.py     flat-shadow --plant 로 자른 나무의 줄기에 뚫린 밝은 껍질을 되살림(초원 나무, flat-shadow 뒤에)
 [선명하게 — 큰 화면에서 흐린 그림(2026-12-22)]
  upscale.py       작은 그림을 AI(Real-ESRGAN)로 2~3배 선명하게 키워 그 자리에, 원래 그림은 보관함(replaced)으로 · --dry 배수만 보기
                   · --max 긴 변(기본 1400) · --from 미리 키운 폴더. 그림·만화풍에 맞음(사진풍은 결이 붓질처럼 변할 수 있어 눈으로 확인)
                   · 처음 한 번 실행 파일을 /tmp/charum-esr에 받고, 그래픽 카드 없는 곳은 apt-get install -y mesa-vulkan-drivers
 [가장자리 정리 — 자른 뒤 흰 테두리·흰 점]
  defringe.py      빙 연필풍 그림(지금 무대): 흰 테두리·잎 사이·갇힌 종이. --plant · --gaps · --pockets · --rim · --fill · --paper(뿌리처럼 촘촘한 틈의 회백색 종이까지, --below) · --tint --bg(흰 곳을 배경색으로 물들임 — 잔뿌리·풀·수풀) · --halo(빽빽한 풀·덤불 둘레 흰 조각, 옅은 풀잎엔 쓰지 말 것) · --edge .03(가장자리 띠 안의 두꺼운 흰 종이만 — 가운데 흰 잔가지는 그대로) · --zone x0,y0,x1,y1(정한 사각형 안 갈래 사이 흰 종이 — 나무마다 구역을 눈으로)
  clean-edges.py   옛 만화풍(흰 바탕 지운 동물·낱말·008 소품·010 성): 섞인 점을 선 색 + 투명도로, 좁은 틈 마무리까지 한 번에. --check · --specks · --keep-white · --cut(아직 흰 바탕 그대로인 그림에서 바깥 흰 바탕부터 지움, 크기 그대로 — 2026-12-06 014 고정 칸)(흰 몸이 많은 그림 — 흰 벽이 지워지지 않게)
                   (두 도구는 그림 종류가 달라 따로 둠 — 빙 연필풍은 defringe, 굵은 윤곽선 만화풍은 clean-edges)
 [무대 — media/stage/]
  stage-intake.py  받은 폴더를 무대에 한 번에(자르기·정리·stage.json·밑동·목록까지 위 도구들을 차례로 부름). 새 무대는 이것부터
  src-align.py     받은 원본에서 소품 자리를 찾아 src/이름.jpg로(소품 손질 touchup.html의 '원본 색 붓'이 지워진 색을 되살림) · --dir 받은폴더 장소폴더(이름째 한 번에) · --paper(북극처럼 미색 종이를 눈색으로 맞춰 자른 소품 — 원본도 같게 맞추고 얼음 푸른 기는 저절로 고름). stage-intake가 넣을 때 자동으로 부름 · 줄기를 늘인 뿌리(trunk-extend)도 저절로
  trunk-extend.py  매다는 줄기+뿌리 그림의 줄기를 세로로 늘이고 hangAt 적음(땅속) · --up 줄기 길이 배 · --green 풀 포기(풀잎 끝만 잼, 안 늘임)
  prop-room.py     소품실 — 모든 무대 소품 목록(media/stage/props.json, 보기 media/stage/prop-room.html) · --borrow 받을무대 소품 [--as 새이름] 다른 무대 소품을 그림 옮기지 않고 빌려 씀(밑동 땅 묶음이 다르면 멈춤). stage-intake가 끝에 부름
  stage-meta.py    그림마다 밑동 자리를 재어 stage.json에(지금 무대 + legacy) · stage-index.py 008 옛 길 가림 목록 media/stage/legacy/hide-index.json
  props-index.py   008 가림 소품 목록·동물 모양 표(masks.json)
 [검사·캡처]
  check-files.py   앱이 부르는 파일이 저장소에 다 있는지 + 전체 목록이 최신인지("목록에 없는 파일 0") · check-modules.py 앱마다 같아야 할 모듈 비교
  shot.js          앱을 네 크기로 캡처 · hide-check.js 008 숨은 동물이 너무 가려지는지
  learn-scene.js   학습용 장면 learn.jpg(무대 소품을 채운 한 장, 동물 서는 앞 땅은 비움 — 008 학습 장면) · 곳 이름과 --seed로 다시, 고른 seed는 media/stage/learn-scene.json
  webp-slim.py     다 만든 소품·동물 webp를 마지막에 가볍게 — 색 품질 80, 알파·가로세로 그대로(밑동·모양 지도·touchup 원본 붓이 그대로 맞음), 8% 넘게 줄 때만. stage-intake가 부름, touchup 손질 뒤에도
 [공통 모듈·자료]
  el-cut.py        ElevenLabs로 받은 목소리 장(한 장에 여러 줄, 장 번호 폴더의 mp3 zip)을 줄마다 잘라 elevenlabs-roger(--pack로 다른 묶음, 014 학생 목소리)에 넣기(2026-12-03, 007) — 음성 인식으로 줄 맞춤·한 글자는 순서대로·--plan의 keys·splice(먹이 주기 끝말 잇기)·--review 귀로 확인할 mp3 · --dry · --no-hear(음성 인식 없이 순서대로, 짧은 조각은 버리지 않고 뒤 조각에 붙임, 2026-12-05) · 늘 '빠진 소리' 점검(어느 줄에도 안 든 말소리를 살펴볼 줄로 — 014 '아파요'→'파요'를 잡음). 자세한 것은 아래 7
  voice_splice.py  먹이 주기 문장 잇기(2026-12-23) — "○○가 ○○을 잘 먹어요." 녹음으로 "맛있게"·"냠냠" 문장을 만들고 스스로 잼. el-cut이 저절로 부름. 있는 녹음으로 다시 만들어 볼 때만 따로: --app 007 --out 폴더 ["문장" …]. pip install torch transformers
  voice-check.py   발음 점검(2026-12-23) — 녹음이 표준 발음대로인지 잼(새 소리 넣은 뒤 --since 커밋 · 묶음 이름 · 파일 하나 --text "문장" · --say "문장"은 표준 발음만). 규칙·낱말 사전은 voice_pron.py. 소리는 안 바꾸고 [틀림]·[귀로] 목록만
  voice-even.py    목소리 묶음 고르게(2026-12-04, 014) — 말 앞뒤 빈 시간을 같게(앞 0.05초·뒤 0.15초) 자르고, 빠르기가 크게 벗어난 줄만 가운데 쪽으로(높낮이 그대로, 20% 안). 원본은 보관함(replaced/voice/묶음), --undo로 되돌림, 결과 표 묶음/even.json. 새로 넣은 소리도 이걸로 다시 돌리면 됨(늘 원본에서). 세 글자 이하는 빠르게 하지 않음, 묶음/fix.json에 적은 손으로 고친 줄은 건드리지 않음 · --loud --lines 새줄.json --like 앱의 voice-lines.json(2026-12-23, 008): 나중에 받은 녹음이 앞선 녹음보다 크거나 작을 때 크기만 맞춤(원본은 보관함, 여러 번 돌려도 그대로) · --check [--review 폴더](2026-12-05): 앞뒤 자르며 잘린 말소리·짧게 떨어진 첫 글자('아 … 파요')를 찾아 걸린 줄을 이은 mp3로 — 받침 닫힘(식|당)도 걸리니 귀로
  app-install.js   앱으로 설치 차림(2026-12-23): 앱마다 아이콘(media/brand/icons/)·webmanifest를 만들고 앱 머리 줄·installApp 모듈 칸을 넣음·설치 QR(<id>-qr.png)과 QR 한 장(install-qr_guide.html)도 — node tools/app-install.js NNN|--all [--icons 다시 그림] [--check 맞는지만]
  sync-modules.py  common/의 모듈 원본을 앱마다 넣기 · voice-add.py 목소리 zip을 mp3로 넣기 · trash.py 버릴 파일(그림·사진·소리는 저절로 media/archive 보관함 — 비우지 않음)·버린 도구 보관함
  (007/tools/split.py 는 007 편 판 만들기 — 007 README)

 [교과 자료 읽기 — 드라이브 PDF·한글 문서]
  hwp-text.py      한글 본문 글자 뽑기 — HWP 5.0(2026-12-02, 표준 파이썬만)과 옛 HWP 3.0(2026-12-07, soffice + 글상자 글은 파일을 풀어 덧붙임).
                   확장자가 아니라 속을 보고 판단('.hwp.doc'처럼 잘못 붙은 것도) · --images 폴더(HWP 5.0 속 그림 꺼내기). PDF는 pdftotext.
                   쓰는 곳: 통합 1학년 지도안 278개, 과학 실험들 415개(정리는 charum-curriculum). 방법은 그 저장소의 교육과정/통합/README.md.
  drive-text.py    드라이브 공유 폴더 → 글자(2026-12-07) — tree 폴더ID(하위까지 목록) · get 목록 글폴더 [--only 지도안] [--kinds hwp,pdf,pptx] [--raw: 2단 지면 pdf를 읽는 차례대로, 교육과정/수학 때]
                   hwp는 hwp-text, pdf는 pdftotext, pptx는 통째로 받지 않고 Range로 슬라이드·노트 글만(보통 1~5%). 쓰는 곳: 교육과정/국어 천재교육 정리.
                   · doc·ppt·xls(soffice, 2026-12-07) · --ocr 스캔 pdf·jpg를 tesseract 한국어로(OMP_THREAD_LIMIT=1, 설치법은 머리글)
                   · --keep 폴더 원본 남기기(실험 책 쪽 사진처럼 그림이 많은 것은 OCR보다 Claude가 직접 Read로 보는 편이 정확). 쓰는 곳: 과학 실험들.
 [선생님 화면 도구 — 브라우저로 여는 html(주소: https://shim-sung-hyun.github.io/web_app/ + 경로). 자리는 옮기지 않음(주소가 바뀌면 불편)]
  tools/index.html                  도구 모음 한 장(탭 넷: 차름 자료실(자료실을 안에 띄움)·키·연결·말로 맡기는 일·관리 — 2026-12-09, 선생님이 열어 보는 곳, https://shim-sung-hyun.github.io/web_app/tools/) — 아래 화면을 새로 만들거나 바꾸면 여기도 함께 고침
  media/voice/voice-maker.html      목소리 만들기(?app=010처럼 앱 고르기) → 받은 zip은 voice-add.py · ?app=014(&pack=orus-0.92) 014 학생 목소리 · ?app=014-01 014 다음 말 그림판(Azure 선희) · ?audition=014 목소리 후보 들어 보기(Azure·Google 여러 목소리로 같은 문장, ★ 고른 줄을 Claude에게)
  media/voice/listen.html          발음 들어 보기(?f=listen-010.json) — 의심 가는 낱말 소리를 듣고 바름/이상함 골라 결과 복사 → 이상한 것만 '문장 = 읽는 법'으로 다시 만듦 · 여러 목소리를 한 화면에(낱말마다 pack·note·g, 2026-12-23)
  media/prompts/copy.html           프롬프트 복사(?f=파일이름, 단추로 복사·복사한 장은 노랗게) — 새 글은 FILES에 한 줄
  media/library.html                자료실(그림은 모음 단추 → 사진·그림 단추 → 그림풍 3가지, 가나다순, 한 물건 한 카드, 옛 그림은 켤 때만 — 2026-12-15 · 목소리는 낱말로 찾고 소리마다 읽는 글을 보여 줌 — media/voice/texts.json, 2026-12-09 · 탭: 그림·사진 / 목소리 / 자료 보내기 — 2026-11-26 다른 선생님이 그림·소리를 보냄 → donate-admin "새로 온 자료" → "자료 정리해 줘"(media/contrib/CONTRIB.md)) — 다른 선생님도 그림·배경·소품·사진(승인한 것만)을 찾아 보고 받기·zip, 목소리는 문장으로 찾아 듣고 받기. 나누는 범위 media/share.json(2026-11-25)
  charum.org/charum-api/share-review.php  사진 나눔 승인(관리자 로그인, 원본 server/charum-api/share-review.php) — 2026-12-10부터 기증·휴대폰 사진의 마지막 승인(대기함 charum-inbox pending/ → 사진+그림 / 그림만(photosArtOnly) / 빼기 → 서버가 web_app에 바로 넣음). 공통 함수 photo-flow-lib.php. 절차 media/photos/REVIEW.md
  charum.org/charum-api/donate-admin.php  기증 자료(그림·소리) 확인(관리자 로그인) — 기증 사진은 2026-12-10부터 받자마자 charum-inbox로 저절로 감(여기는 못 보낸 것만 다시 보냄)
  media/photos/collect.html         사진 모으기 · snap.html 사진 넣기 · review.html 사진 검토(절차 media/photos/REVIEW.md)
  media/stage/make.html             무대 만들기(시안 2026-12-22 — 누구나: 활동 적기 → 준비물 추천 → 자료실·AI 그림·내 그림 → 놓기 → 앱·웹페이지·무대 파일로 가져가기). 정해지면 도구 모음에 올림
  media/stage/install.html          무대 설치(장소 고르기부터 — AI로 채우기: 제미나이 키·Gemini 3.5 Flash Lite, 그림풍·AI 고르기, 내 저장소 그림 열기 — GitHub 공개 저장소 주소를 넣어 누구나) · arrange.html 배치 고치기 · touchup.html 소품 손질(짝 src-align.py) · touchup.html?parts 010 물질 묶음 그림 손질(원래 그림 한 장을 손질하면 점선 그림에도, 원본 media/materials/parts/src/·손질 지도 hand/<키>.png — parts-panels.py가 그대로 씀, 2026-12-16)
  media/stage/prop-room.html        소품실 보기(짝 prop-room.py) · test.html 무대 보기 · hide-test.html 숨기기 시험(?place=) · hide-judge.html 숨기기 평가
  charum.org/charum-api/voice-admin.php  말길 소리 첨가(옛 이름 학생 목소리 부탁, 2026-12-09 이름 바꿈, 관리자 로그인, 원본 server/charum-api/voice-admin.php, 2026-12-04) — 014 내 말판 등록한 말 → 확인·만들기 → 기기가 받아 감
  charum.org/charum-api/home-count.php  홈 세어 보기와 내보내기(관리자 로그인, 원본 server/charum-api/home-count.php, 2026-12-26 — 새 홈으로 옮길 글·파일을 세고 zip 묶음으로 받기, 게시판 모양 설정 받기, 작업실과 내 비밀글 받기, 읽기만)
  charum.org/charum-api/usage-admin.php  앱 사용 횟수(관리자 로그인, 원본 server/charum-api/usage-admin.php, 2026-11-23)
  tools/meal-line.html             색칠 도안 고르기 — 색칠 당번이 그린 것을 보고 다시 그리기·안 쓰기를 눌러 복사 → Claude가 tools/meal-line.py --mark
  tools/meal-count.html            하나일까, 서넛일까 — 간식·과일·간식 같은 반찬 93가지를 하나·서넛·기존 그림에서 골라 복사(one=·few=·keep=) → Claude가 media/meal/count.json "pick"에 적고 meal_part.py --set 이름=img:1(하나)·img:3(서넛)·as(기존)로 앱에 넣음
  tools/gemini-model-test.html      AI 키 확인 — Gemini 키·Cloudflare 토큰(charum-ai Worker /analyze로 내 계정 사진 분석)을 같은 사진으로, 시간·빠르기 순위, 1분 넘으면 중지, 표시된 모델 차례로(2026-11-25 Cloudflare 합침) · 동의 안 된 Cloudflare 계정은 "Meta 모델 사용에 동의하고 계속" 단추(워커 /agree, 누를 때만)
  gemini_guide · google-tts_guide · cloudflare_guide · azure_guide · elevenlabs_guide · bing_guide .html  키·서비스 받는 법(서비스마다 하나, 저장소 맨 위) — 필요한 곳은 여기에 링크만(2026-11-23)
  (relay/·server/study/의 화면은 수업용 사진 다리 — 앱의 일부라 여기 넣지 않음)

■ 보관함(tools/attic/, 2026-11-14 넣음 — 2027-05-13 뒤 지울 수 있음): 자세한 까닭은 tools/attic/LIST.txt
  cast-shadow · shadow-split · pencil-cut(→ bing-cut·flat-shadow가 대신) · soak-base · bury-base · line-unify(연필풍 무대에서 안 씀)
  white-to-alpha(→ bing-cut --white) · edge-specks(→ clean-edges 마지막 단계)


아래는 도구마다 자세한 쓰는 법.

(저장소 맨 위 폴더에서 아래 글을 그대로 쳐서 돌립니다. Claude Code 세션에서는 "없는 파일 검사 돌려 줘"처럼 말하면 됩니다.)


1. 없는 파일 검사 — check-files.py

   python3 tools/check-files.py
   python3 tools/check-files.py -v      (어디서 몇 개를 봤는지도 보여 줌)

 하는 일: 앱과 설명서가 부르는 GitHub 주소(…github.io/web_app/…)의 파일이 저장소에 정말 있는지 봅니다.
   - 모든 .html 안에 적힌 주소
   - 앱 안에서 이어 붙여 만드는 주소(예: 낱말 그림 media/words/이름.webp, 008 서식지 그림)
   - 사진 모음 목록 media/photos/photos.json
   - 목소리 묶음 목록 media/voice/(leda-0.90, leda-0.92, poem)/index.json
 결과: 맨 끝에 "없는 파일 0"이 나오면 통과입니다.
       없는 것이 있으면 "없는 파일 N"과 함께 파일 이름 ← 그 파일을 부르는 곳이 나옵니다.
 언제: 자료를 옮기거나 지운 뒤, 새 그림·소리를 넣은 뒤, 올리기 전.
 모자란 점: 학생이 고를 때 정해지는 이름(예: 먹이 놀이의 동물_자세.webp)처럼
       코드를 돌려야 알 수 있는 주소는 못 봅니다. 그런 것은 3번 캡처나 앱을 직접 열어 확인합니다.


2. 공통 모듈 검사 — check-modules.py

   python3 tools/check-modules.py
   python3 tools/check-modules.py --diff    (무엇이 다른지 줄로도 보여 줌)

 하는 일: 앱마다 똑같이 들어 있어야 하는 모듈(adminGate 관리 버튼, reportLink 오류 알리기,
   endLesson 수업 끝내기, printFit 출력, holdBubble, keyRelay, photoRelay)을 서로 비교합니다.
   앱마다 다른 것이 당연한 색·게시판 글 번호·설명 주석은 빼고 봅니다.
 결과: 모듈마다 "모두 같음" 또는 가장 많은 앱이 쓰는 판(기준)과 "다름"인 앱 이름.
 읽는 법: "다름"이 곧 잘못은 아닙니다. 앱 구조 때문에 일부러 맞춘 곳도 있습니다.
   2026-10-26 지금 알려진 것:
   - endLesson·reportLink: 007은 관리 화면 표시가 'tmode'라서, 004·005·006은 교사 전용이라서
     "선생님 화면인지" 알아보는 한 줄이 다름
   - keyRelay·photoRelay·adminHold·adminGate·holdBubble(관리 버튼): 2026-11-11 common/으로 옮겨 한 판이 됨(sync-modules.py가 맞춤)
   공통 모듈을 한 앱에서 고쳤다면, 이 검사로 다른 앱이 옛 판으로 남지 않았는지 봅니다.


2-1. 공통 모듈 넣기 — sync-modules.py

   python3 tools/sync-modules.py            (common/이름.js 원본을 앱의 <script id="이름"> 칸에 넣음)
   python3 tools/sync-modules.py --check    (바꾸지 않고, 원본과 다른 앱만 보여 줌)

 하는 일: 공통 모듈 원본은 common/ 한 곳에만 둡니다. 원본을 고친 뒤 이 도구를 돌리면
   그 모듈을 쓰는 모든 앱에 같은 판이 들어갑니다. 앱은 지금처럼 HTML 한 파일로 열립니다.
 새 앱에 넣을 때: 앱 본문 <script> 앞에 빈 칸 <script id="roster"></script>를 두고 돌립니다.
 지금 원본이 있는 모듈: roster(학생 명단 — 넣기·빼기, 뺀 학생 기록 6개월 보관)
 007은 통합본에 넣은 뒤 split.py도 돌립니다.


3. 화면 캡처 — shot.js

   node tools/shot.js 008/animal-home.html
   node tools/shot.js 001/shape-finder.html --wait 3000 --step "click:#startBtn" --step "wait:1500"

 하는 일: 앱 하나를 네 가지 크기로 열어 그림으로 찍습니다.
   1366x768(전자칠판·PC) · 1024x768(태블릿 가로) · 820x1180(태블릿 세로) · phone(휴대폰 390x844)
 결과: shots/앱이름/ 폴더에 1366x768.png, 1024x768.png, 820x1180.png, phone.png
   (shots 폴더는 저장소에 올라가지 않습니다. 설명서용 캡처 앱01.jpg~는 따로 골라 넣습니다.)
 알아 둘 것:
   - 진짜 주소로 열지만 파일은 이 저장소에서 꺼내므로, 아직 올리지 않은 고친 판이 찍힙니다.
   - Gemini·Google 음성 키는 쓰지 않습니다(그 요청은 막음).
   - 글꼴을 못 받는 곳이면 --no-fonts 를 붙입니다.
   - 시작 화면 말고 다른 장면을 찍으려면 --step 을 차례대로 씁니다.
       click:선택자  tap:선택자  press:키  wait:밀리초  eval:자바스크립트
   - --full 은 화면 아래까지 길게, --only 1366x768,phone 은 고른 크기만 찍습니다.
   - 앱에서 오류가 나면 "앱 오류:", 저장소에 없는 파일을 부르면 "저장소에 없음:"이 함께 나옵니다.


4. 그림 가장자리 정리 — clean-edges.py

   python3 tools/clean-edges.py 그림.webp [그림2.webp ...]          (흰 바탕을 막 지운 그림을 그 자리에서 정리)
   python3 tools/clean-edges.py --from a555b70^ 그림.webp ...       (git의 그 판 = 정리 전 원본에서 다시 만듦)
   python3 tools/clean-edges.py --check 그림.webp ...               (고치지 않고 어두운 배경에서 보이는 흰 점 수만)

 하는 일: 흰 바탕에 그린 그림(동물·소품)을 투명 배경으로 매끈하게. 윤곽선 바깥의 '선과 흰 바탕이 섞인 점'을
   지우지 않고 선 색 + 투명도로 바꿔(섞인 만큼 투명), 흰 기운 없이 가장자리가 부드럽게 남습니다.
   그림 안에 갇힌 흰 바탕(다리·가지·풀잎 사이)도 지웁니다 — 자리는 도구 안 HOLES, 풀·나무는 ALL_WHITE_IS_BG.
   흰 털·흰 배·눈 흰자처럼 윤곽선 안의 흰색은 그대로.
 언제: 새 동물·소품 그림을 넣을 때 한 번(흰 바탕을 지운 직후 것에). 그 뒤 어두운 배경에 놓고 확대해서 보고,
   다리 사이 등에 흰 바탕이 갇혀 있으면 HOLES에 그 자리 한 점을 적고 다시 돌림.
 2026-10-31: 79장(007/pics 동물 31 · media/animals 24 · 소품 24)을 정리 전 원본(a555b70^)에서 이 방법으로 다시 만듦.
   예전 방법(밝은 점을 통째로 지움)은 가장자리가 계단처럼 거칠고 흰 점이 남았음(보이는 흰 점: 원본 23,394 → 예전 42,480 → 지금 122).


4-1. 좁은 틈 마무리 — 2026-11-14부터 clean-edges.py의 마지막 단계(옛 edge-specks.py)

   python3 tools/clean-edges.py --specks 그림.webp ...          (이미 정리한 그림에 이 단계만)

 하는 일: 발톱·발가락·다리 사이처럼 좁은 틈에 남은 '윤곽선 + 흰 바탕' 밝은 점을 윤곽선 색으로 풀어냄(윤곽선 바깥쪽만).
 2026-10-31: 009 두더지 발톱 끝 흰 점(선생님 의견)으로 만듦. 동물 55장에 돌림.
   벌(머리와 다리 사이 흰 삼각형)·나비(몸 양옆 흰 점)는 갇힌 흰 바탕이라 그 자리만 따로 투명하게 함.
   다시 정리할 때: clean-edges.py --from a555b70^ (좁은 틈까지 함께) → 벌·나비는 위 자리 확인.

4-2. 숨은 동물 찾기 검사 — hide-check.js (008)

   node tools/hide-check.js [몇 번=5]      (저장소 맨 위에서, playwright 필요 — 클라우드 세션엔 있음)

 하는 일: 서식지마다 쉬움·보통·어려움 장면을 실제로 만들어, 찾을 동물이 앞의 소품·다른 동물에 가려지고 남은 점 수를 셈.
   완전히 가려진(60점 미만) 동물 목록·비율과, '제 소품만으로'인지 '다른 것에'인지를 보여 줌.
 2026-11-01(009 세션, 3번씩): 쉬움 4% · 보통 16% · 어려움 9%가 완전히 가려짐. 거의 모두 제 소품이 아니라
   뒤에 놓인 다른 동물의 소품·빈 소품·다른 동물에 가려짐(사자·전갈을 못 찾은 까닭).
 2026-11-01(008 세션에서 고친 뒤, 5번씩 세 차례): 쉬움·보통·어려움 모두 0%.
 보이는 몫(동물 칠해진 점 중 보이는 %)도 셈: 목표 범위(쉬움 50~65 · 보통 25~35 · 어려움 10~18%, ±5) 안에 든 비율과 목표 밖 목록.
   2026-11-01 실제 모양 방식으로 바꾼 뒤: 세 단계 모두 100% 안(가운데 58 · 31 · 15%).

5. 가림 소품 목록 — props-index.py (008 숨은 동물 찾기)

   python3 tools/props-index.py

 하는 일: media/habitats/props/의 소품 그림을 모두 재서 index.json(크기·꽉 찬 부분·모양 표·쓰는 곳)을 고쳐 쓰고,
   008이 쓰는 동물 그림의 모양 표 media/animals/masks.json도 만듭니다(48칸, 칸마다 칠해졌는지 — 앱이 가려지는 %를 셈).
   동물·소품 그림을 바꾸거나 새로 넣으면 꼭 다시 돌림.
 새 소품: 흰 바탕을 지운 webp를 넣고 → clean-edges.py로 가장자리 정리 → 이 도구를 돌림
   → "places가 비어 있는 소품"으로 나온 것은 index.json에서 쓰는 곳을 채우고 다시 돌림. 앱은 고치지 않아도 됩니다.
 Gemini 프롬프트와 그림체 본보기: media/prompts/


6. 목소리 넣기 — voice-add.py (목소리 만들기 도구 media/voice/voice-maker.html 과 짝)

   python3 tools/voice-add.py 받은파일.zip         (--dry 로 보기만, 나눠 받은 zip은 여러 개를 한 번에)

 하는 일: voice-maker.html에서 받은 zip(wav + voice-meta.json)을 mp3로 바꿔 media/voice/<묶음>/에 넣고 index.json(files·used_by)을 고칩니다.
   한 글자 이름("개.")은 "글자. 개."로 만든 소리라 마지막 마디만 잘라 넣습니다. 문장과 파일 이름(SHA-1 앞 16자리)이 맞지 않으면 넣지 않습니다.
   Azure로 만든 소리는 Leda와 목소리가 달라 같은 묶음에 넣지 않습니다(--pack 다른묶음).

7. ElevenLabs 목소리 장 자르기 — el-cut.py (2026-12-03)

   python3 tools/el-cut.py 받은.zip [더.zip] --list media/prompts/VOICE-007-elevenlabs.txt --app 007 --plan media/voice/elevenlabs-roger/007-plan.json --review /tmp/확인
   (--only 03,07 몇 장만 · --dry 넣지 않고 보기만. faster-whisper가 없으면 pip install faster-whisper — 처음에 음성 인식 모델을 받음)

 하는 일: 복사 화면 글(■ NN장 ▼…▲)의 줄과 받은 mp3를 맞춰 줄마다 자름. 장 하나를 두 번 받았으면 줄마다 더 잘 들리는 쪽.
   쉼으로 나눔 → 음성 인식 → 조각 수가 맞으면 순서대로(순서가 아주 안 맞을 때만 글로 맞춤: 숨·흥얼 조각 버림, 붙은 두 줄은 가운데 조용한 곳에서 나눔), 한 글자 장은 늘 순서대로.
   이름 = 앱 말 SHA-1 앞 16자리. 다른 앱이 먼저 넣은 소리는 덮어쓰지 않고 used_by에 앱만 더함. 다 넣은 뒤 media-index.py.
   --review의 '의심되는말'·'한글자_낱말속에서'(낱말 → 글자 차례로)를 선생님께 드려 귀로 확인(한 글자는 따로 들으면 알기 어려움 — 2026-12-02 선생님).
   인식이 한 줄을 잘못 들으면 글로 맞출 때 줄이 밀릴 수 있음(007 9장 '해예요'→'헤엘') — 그래서 조각 수가 맞으면 순서대로가 먼저.

- trash.py : 버릴 자료 상자. 안 쓰는 파일을 _trash/<날짜>/로 옮기고(--why 이유), 90일 지나면 --empty로 비움. 도구는 --tool(tools/attic/, 180일)·--revive
- defringe.py : 흰 테두리·틈 지우기(2026-11-13). 동물·소품 둘레의 흰 테두리, 가지·갈기 사이 흰 종이를 지움(안쪽 흰 곳은 남김). 풀·나무는 --plant(잎 사이 종이도, 잎 속 흰 점은 잎 색으로), 줄기가 하얗지 않은 나무는 --gaps(가지 사이 종이), 바위·흙은 --depth 3 --fill(몸 안 작은 구멍 메움). 잔뿌리 사이처럼 촘촘한 틈의 살짝 회색인 종이는 --paper [185] --below <줄기 몫>(2026-11-15 땅속 뿌리 — 흰 바위·흰 털에는 쓰지 말 것). 지우면 끊기는 잔뿌리·풀·수풀의 흰 기는 --tint --bg 배경.jpg [--band y0,y1](흰 곳을 그 무대 배경색으로 물들임). 초원(2026-11-15): 빽빽한 풀·덤불 둘레는 --halo, 회백색 잔가지 덤불처럼 가운데 흰 곳이 필요한 것은 --edge .03(바깥에서 3% 띠 안만). 제자리에서 고침, --dry는 셈만.
- stage-intake.py : 받은 빙 연필풍 그림(배경·소품·동물)을 무대 베타에 한 번에 넣기(2026-11-13). 무대 폴더의 intake.json을 읽어 옛 그림 버리기·자르기·흰 종이 지우기·stage.json·밑동·차림표까지. python3 tools/stage-intake.py nature/forest 받은폴더 [--dry]
  그림자 없이 받은 곳(땅속·물속·바닷속·하늘)은 intake.json "shadow": false — 소품을 bing-cut.py로 자름. view·beds·bed·hangTop·dim·hideWeight 같은 무대 값도 intake.json에서 stage.json으로 옮김
- trunk-extend.py : 줄기+뿌리 그림(2026-11-14 땅속). 줄기가 뿌리로 갈라지는 줄(줄기 폭이 위 끝보다 30% 넓어지는 곳)을 찾아 그 위 줄기를 세로로 늘이고(이어 붙이면 이음매가 사다리처럼 보였음) stage.json에 hangAt·hangUp·real을 적음 — 무대가 그 줄을 흙 맨 위에 붙임. 풀 포기는 --green(풀잎 끝 줄만). python3 tools/trunk-extend.py nature/underground treeroots
- bing-cut.py --white: 흰 종이를 완전히 투명하게(가늘고 촘촘한 물풀의 흰 테두리 없애기, 2026-11-14 물속 검정말·붕어마름 — 옛 white-to-alpha.py)
