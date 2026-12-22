# 차름 기증 사진 정리 절차 (Claude가 따름)

차름 사진 모음은 **한 앱만을 위한 자료가 아니다.** 낱말·도형·색·장소·분류·퍼즐·말하기 등
앞으로 만들 여러 학습에 계속 쓰는 공용 자료이므로, 사진마다 무엇이 보이는지를 넓게 적어 둔다.

## 흐름 (2026-12-10부터 — 선생님은 마지막 승인만)

1. **들어옴**: 기증 사진은 charum.org가 받자마자 비공개 저장소 `Shim-sung-hyun/charum-inbox`의 `inbox/<sid>/`
   (photo.jpg · art.jpg(있으면) · meta.json)로 보낸다(`server/charum-api/photo-flow-lib.php`). 선생님 휴대폰 사진은
   사진 넣기(snap.html)가 `phone/<물건>/날짜.jpg`로 넣는다. 고르는 사람은 없다.
2. **Claude가 매일 검토**(예약 작업 "기증 사진 매일 정리", 아래 "매일 정리" 절차): 사진마다 **직접 보고** 권리 검토·분류를 해서
   **비공개** 대기함 `pending/`에 넣는다. 걸리는 사진도 같은 대기함에 `review.status: "check"`와 까닭으로 넣는다(가릴 수 있으면 `fixed.jpg`).
   **승인 전 사진은 공개 저장소(web_app)에 절대 넣지 않는다.**
3. **그림 당번(대기함)**: charum-inbox의 Actions(`pending-cartoon.yml`)가 대기함 사진에 만화풍 그림 `pending/<id>/cartoon.webp`를 그린다
   (web_app의 tools/photo-cartoon.py를 그대로 씀, 비밀 CF_ACCOUNT_ID·CF_API_TOKEN은 charum-inbox 저장소 Settings에).
4. **선생님 승인**: 회원 메뉴 "사진 나눔 N" → `charum.org/charum-api/share-review.php`. 사진마다 사진+그림 나눔 / 그림만 나눔 / 빼기를 고르고
   "승인하기" → 서버가 web_app에 바로 넣음(media/photos/<id>/, photos.json 한 줄, share.json의 photos·photosArtOnly) →
   대기함에서 지우고 `log.json`에 적음. 그림만 나눔은 사진을 공개하지 않는다(files에 cartoon만).
   web_app의 photo-cartoon Actions가 photos.json이 바뀐 것을 보고 자료실 목록(catalog.json)을 다시 만든다.
5. 승인한 사진의 "그림 고치기"는 서버가 `media/photos/cartoon-redo.json`에 적고 그림 당번이 다시 그린다.
   "그림 올리기"(직접 그린 그림)는 charum-inbox `cartoon/<id>.webp` → 매일 정리 때 `tools/cartoon-take.py --inbox`로 넣는다.

## 매일 정리 (예약 작업이 따름 — 선생님이 "기증 사진 정리해 줘"라고 해도 같음)

1. 두 저장소를 준비: web_app(지금 세션)과 charum-inbox(`add_repo`로 붙여 `../charum-inbox`에 clone).
2. **할 일이 있는지 먼저**: `inbox/` 아래 폴더, `phone/`의 사진 가운데 `log.json`의 `phone`에 없는 것, `cartoon/*.webp`,
   옛 `flagged/`·`decisions/`. 하나도 없으면 아무것도 바꾸지 않고 곧바로 끝낸다(사용량 아끼기).
3. 새 사진마다 Read로 직접 보고 아래 "권리 검토"·"분류". id는 photos.json과 pending.json 어디에도 없는 것으로.
   사진은 긴 쪽 1280, 위치 정보 없이 다시 저장해 `pending/<id>/photo.jpg`. 걸리는데 가릴 수 있으면 흐리게 한 `fixed.jpg`.
   `pending/pending.json`의 `items`에 한 줄(아래 꼴) — `files.photo`는 `<id>/photo.jpg`. 기증 사진은 `inbox/<sid>/`를 지우고,
   휴대폰 사진은 `phone/`에 그대로 두고 `log.json`에 `{"phone": 경로, "title", "result": "대기함", "id", "date", "why"}`.
   폴더 이름과 다른 물건이면(예: '의자' 폴더의 벽시계) 사진대로 이름 짓고, 이미 사진 모음에 같은 사진이 있으면 대기함에 넣지 않고 log에 "이미 있음".
4. 옛 `flagged/<sid>/`가 있으면 그 사진도 `review.status: "check"`로 대기함에 옮긴다(`decisions/`가 있으면 그 결정대로).
5. `cartoon/*.webp`가 있으면 `python3 tools/cartoon-take.py --inbox ../charum-inbox` — 승인한 사진은 web_app에, 대기함 사진은 대기함에 넣는다.
   web_app이 바뀌었으면 `python3 tools/media-index.py` 뒤 web_app main에 올린다.
6. charum-inbox를 커밋해 main에 올린다(`git -c push.negotiate=true push origin HEAD:main`). 그러면 그림 당번(대기함)이 돈다.
7. 끝에 한두 줄로: 대기함에 넣은 것(걸린 것은 까닭), 넣지 않은 것.

`pending/pending.json` 한 줄 = photos.json 한 줄과 같은 칸 + 아래 둘(승인할 때 서버가 이 둘을 떼고 photos.json에 넣음):
```json
"review": {"status": "ok", "reasons": [], "suggest": "", "fixed": false},
"origin": {"sid": "d2612..."}            // 휴대폰 사진은 {"phone": "phone/의자/2026....jpg"}
```
걸린 사진 예: `"review": {"status": "check", "reasons": ["위에 놓인 작은 인형이 캐릭터일 수 있음"], "suggest": "인형을 흐리게 한 사진으로 저장하면 됨", "fixed": true}`.
`rights.notes`에는 선생님이 승인 화면에서 읽을 한 줄(무엇을 흐리게 했는지 등), `rights.status`는 ok/check.

**어디서 온 기증인가** (meta의 `app`): 000 제작자 사진 모으기 · 001·002 차름 앱의 휴대폰 받기 · **900 사진 다리**
(연수에서 만든 다른 선생님 앱으로 보낸 사진을 휴대폰에서 기증, `note`에 보낸 앱 주소). 900은 차름 앱 밖에서 찍혀
수업 장면이 섞이기 쉬우니 사람·학생 작품·교실 게시물을 더 꼼꼼히 본다. 목록에는 `source:"donated"`, `from:"900"`.

공개 저장소에는 **선생님이 승인한 사진만** 들어간다. 비공개 저장소의 사진은 누구도 볼 수 없다.

## 권리 검토 (하나라도 걸리면 review.status "check")

| 볼 것 | 걸리는 경우 | 고칠 수 있으면 |
|---|---|---|
| 초상권 | 사람 얼굴·몸(작게라도 알아볼 수 있으면), 액자·화면·포스터 속 사람 사진 | 그 부분 흐리게 |
| 개인 정보 | 이름표·이름 스티커, 전화번호, 차 번호판, 주소·집 번지·동 호수, 학교·기관 이름, 학생 명단·서류 | 흐리게 |
| 저작권 | 학생·남의 그림·만들기 작품이 주인공처럼 크게, 캐릭터 인형·스티커가 또렷하게, 책 표지·포스터·화면 속 영상이 크게 | 가리거나 잘라 냄 |
| 사생활 | 남의 집 안, 개인 주택이 주소와 함께 알아볼 수 있게 | 빼는 쪽을 권함 |
| 찍은 사람 | 인터넷에서 받은 사진·남이 찍은 사진으로 보이면(워터마크·화면 캡처) | 빼기 |

**상표·상품 포장은 가리지 않는다**(2026-12-07 선생님: 지우면 무슨 물건인지 알기 어려워짐 — 딱풀·치약·우유갑·색연필 상자의 상표와 포장 그림은 그대로). 가리는 것은 얼굴·몸, 이름·번호 같은 개인 정보, 학교·기관 이름, 화면 속 내용. 작게 스쳐 보이는 것(멀리 있는 책등)은 걸지 않는다. 애매하면 check로 두어 선생님이 승인 화면에서 정한다.
`check: none`(앱 검사 없이 온 것)은 더 꼼꼼히 본다.

(옛 방식 `flagged/<sid>/review.json` 꼴 — 지금은 대기함 한 줄의 `review`에 같은 뜻으로):
```json
{"title": "오븐과 전자레인지", "reasons": ["위에 놓인 작은 인형이 캐릭터일 수 있음"],
 "suggest": "인형 부분을 흐리게 한 사진(고친 사진)으로 저장하면 됨", "fixed": true}
```

## 분류 (photos.json 한 줄)

```
id        영문 폴더 이름(물건 이름, 예: oven-microwave). 겹치면 -2
title     학생이 아는 말로 된 이름("이것" 금지)
category  가전·전자기기 / 가구 / 생활용품 / 학용품 / 음식 / 동물 / 식물 / 탈것 / 길·시설 / 학교 시설 / 건물 / 자연 / 작품 / 놀이 / 옷 / 기타
objects   사진에 또렷이 보이는 것들(주인공 먼저) — 나중에 낱말 앱이 찾아 씀
place     교실·복도·화장실·급식실·운동장·바깥·집·가게·교통·기타
colors    주된 색 2~3개(빨강·주황·노랑·초록·파랑·남색·보라·분홍·갈색·흰색·검정·회색·은색·베이지)
shapes    또렷한 모양(원·세모·네모·원기둥·원뿔 …)
tags      장소 + 주제 몇 개
source    maker(제작자 사진·모으기) / donated(선생님 기증) / free(남이 공개한 무료 사진 — rights.license에 이용 조건·찍은 사람·원본 주소를 꼭 적고, 쓰는 앱 설명서에 출처를 적음. 자료실로는 안 나누고 그림 당번도 건너뜀)
added     넣은 날(한국 날짜)
privacy   maker-checked
check     gemini / none / maker
rights    {owner, consent, review: "날짜 Claude 검토", status: ok|check, notes}
files     {photo, art(있으면), line(있으면)}
uses      앱별 쓰임: shape {ok:false, shapes:[…]}(도형이 또렷하면 — sample-maker에서 확인 뒤 ok) · puzzle (그림이 생기면 true)
```

사진은 긴 쪽 1280, 위치 정보 없이(JPEG 다시 저장). 넣은 뒤 art-maker·line-maker로 끝 그림·도안을 만들 수 있다.

## 소리도 같은 생각으로

`media/voice/`의 미리 만든 목소리도 공용 자료다. 묶음(`leda-0.92` 등)의 `index.json`에 글과 파일을 적고,
쓰는 앱은 `used_by`에 더한다. 한 앱만을 위해 앱 폴더에 넣지 않는다.
