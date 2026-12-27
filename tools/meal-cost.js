#!/usr/bin/env node
/* 급식 재료비 셈 자료 만들기 (016 영양사용, 2026-12-26 선생님) — 가격 당번(meal-price.yml)이 값을 받은 뒤 날마다 돌림
   media/meal/price.json(농산물·수산물)·price-meat.json(고기·달걀)의 1kg 값 + 아래 '음식마다 재료와 1인분 양' → media/meal/cost.json
     node tools/meal-cost.js            만들기
     node tools/meal-cost.js --check    /tmp/charum-nutri/neis.jsonl의 실제 급식으로 한 끼 재료비가 그럴듯한지 봄(meal-nutri.js --neis로 받아 둔 것)
   · 양은 중학생 한 몫의 조리 전 무게(g)를 손으로 적은 어림. 학교급 배율은 nutri.json 것을 씀.
   · 시세 자료에 없는 재료(두부·콩나물·어묵·가공식품·양념)는 FIX의 어림값 — 화면에 '어림값'이라고 적고, 영양사가 학교 단가로 고칠 수 있게 함. */
const fs = require('fs'), path = require('path'), M = path.join(__dirname, '../media/meal/'), rd = f => JSON.parse(fs.readFileSync(M + f, 'utf8'));
/* 시세가 있는 재료: 이름 = 소매(01)·도매(02) 품목번호 / 품종(앞의 것부터) / 1kg이 아닌 단위일 때 그 단위의 무게(kg) */
const LIVE = `쌀 01 111 20kg
찹쌀 01 112
현미 01 115
보리 01 121
잡곡 01 113
콩 01 141
팥 01 142
녹두 01 143
감자 01 152 수미
고구마 01 151
배추 01 211 가을|월동|봄|여름 3
양배추 01 212 - 2.3
시금치 01 213
상추 01 214 적
얼갈이배추 01 215
갓 01 216
수박 01 221 - 8
참외 01 222 - 3
오이 01 223 다다기 2
애호박 01 224 애호박 .3
토마토 01 225
딸기 01 226
무 01 231 가을|월동|봄|고랭지 1.6
당근 01 232 무세척
열무 01 233
풋고추 01 242 풋고추
오이고추 01 242 오이맛
꽈리고추 01 242 꽈리
마늘 01 258
양파 01 245 양파|햇양파
대파 01 246 대파
쪽파 01 246 쪽파
고춧가루 01 248 국산
가지 01 251 - .45
미나리 01 252
깻잎 01 253
부추 01 254
피망 01 255
파프리카 01 256 - .2
멜론 01 257 - 1.8
알배추 01 279 - .9
브로콜리 01 280 - .3
방울토마토 01 422
땅콩 01 314
느타리버섯 01 315 느타리
팽이버섯 01 316
새송이버섯 01 317
사과 01 411 후지 3
배 01 412 신고 6.5
복숭아 01 413 백도 3
청포도 01 414 샤인
포도 01 414 캠벨|거봉
귤 01 415 노지|시설 .95
단감 01 416 - 1
바나나 01 418
참다래 01 419 - 1
파인애플 01 420 - 1.8
오렌지 01 421 네이블 2.2
망고 01 428 - .4
블루베리 01 429
골드키위 01 437 - 1.2
한라봉 01 439 - 1.5
체리 01 425
고등어 01 611 국산(냉장) .45
갈치 01 613 국산(냉장) .45
명태 01 615 냉동 .7
삼치 01 616 - .7
오징어 01 619 연근해(냉동)|연근해(냉장) .3
새우 02 654|- 새우
굴 02 -|굴 굴
홍합 02 -|홍합
마른미역 02 -|마른미역
다시마 02 -|건다시마
김 02 -|김 - .25
북어 02 -|북어 황태 .8
들깨 02 -|들깨 수입`;
/* 고기·달걀(price-meat.json): 이름 = 축종 품목 등급에 든 말 */
const MEAT = `돼지앞다리 4304 25
돼지삼겹살 4304 27
돼지갈비 4304 28
돼지목살 4304 68
소고기 4301 36 1등급
소양지 4301 40 1등급
소갈비 4401 31
닭고기 9901
달걀 9903
우유 9908 01`;
/* 시세 자료가 없는 재료의 1kg 어림값(원). 학교마다 다름 */
const FIX = `두부 5500 콩나물 3500 숙주 3500 어묵 8000 햄 11000 소시지 11000 베이컨 17000 떡볶이떡 5000 떡국떡 5000 당면 8000 국수 3500 우동면 3500 파스타면 3500 라면사리 5000 쌀국수면 5000 만두 8500 냉동튀김 10500 돈가스 10500 새우튀김 16000 치킨너겟 10500 치즈 14000 버터 16000 우유 2700 생크림 9000 완제품김치 4700 삶은나물 8500 도라지 13000 연근 7500 우엉 8500 미역줄기 3500 단무지 2800 피클 4500 묵 3800 낙지 15000 주꾸미 13000 조개살 13000 오리고기 14500 순대 6500 참치캔 10500 연어 28000 흰살생선 11000 장어 38000 전복 42000 양고기 26000 랍스터 30000 꽃게 14000 곱창 13000 카레가루 9500 짜장가루 9000 토마토소스 5500 크림소스 7500 드레싱 6500 소스 5500 표고버섯 13000 양송이버섯 11000 곤약 3500 단호박 3800 옥수수캔 3800 황도캔 4000 삶은콩비지 3000 청국장 8000 된장 4500 고추장 5500 유부 13000 만두피 6000 밀가루 1800 부침가루 2500 식용유 3000 깨 15000 잔멸치 22000 건새우 24000 진미채 26000 쥐포 28000 황태포 38000 명엽채 24000 조미김 45000 콩자반콩 10000 옥수수 4500 빵 9500 케이크 16000 과자 13000 떡 8500 푸딩 7000 젤리 7000 아이스크림 9000 피자 11000 초콜릿 17000 견과 19000 주스 3500 요구르트 4500 떠먹는요거트 6500 두유 3300 차 1200 양념 6000 메추리알 7500 산나물 11000 해초 9000 메밀면 4500 뇨끼 9000 골뱅이 17000 꼬막살 15000 해파리 9000 가리비 18000 족발 15000 양념육 13000`;
/* 음식마다 재료(g). 양념은 갈래마다 저절로 더함(YN). 앞에 = 이면 양념 없음 */
const R = `rice-white: 쌀80
rice-mix rice-sorghum rice-millet rice-barley rice-black rice-oat rice-yulmu rice-memil rice-yellow rice-green rice-tomato rice-blueberry furikake: 쌀72 잡곡8
rice-brown: 쌀60 현미20
rice-bean rice-chickpea: 쌀72 콩9
rice-red-bean: 쌀72 팥7
rice-nokdu: 쌀72 녹두7
rice-sticky: 쌀40 찹쌀35 팥5
rice-corn: 쌀72 옥수수캔12
rice-bam yeongyang-bap yeonnip-bap: 쌀55 찹쌀20 견과12
goguma-bap: 쌀72 고구마25
mu-bap kongnamulbap: 쌀80 콩나물45 무15 돼지앞다리20
gondeurebap mukeunji-bap: 쌀80 삶은나물30
jeonbok-bap: 쌀80 전복20
muneo-bap: 쌀80 낙지25
friedrice: 쌀85 돼지앞다리25 양파15 당근12 애호박12 달걀20
kimchirice: 쌀85 완제품김치45 돼지앞다리25 양파10 달걀25
paella: 쌀85 새우25 오징어20 파프리카12 양파12
albap: 쌀85 단무지12 완제품김치20 조미김3 소스12
jumeokbap: 쌀70 조미김3 참치캔15 당근5
yubu-chobap: 쌀75 유부25 당근5
gimbap: 쌀75 조미김4 단무지15 햄15 달걀20 당근12 시금치10
bibimbap: 쌀85 소고기20 콩나물25 시금치15 당근12 애호박15 달걀50 고추장15
yeolmu-bibimbap: 쌀85 열무45 달걀50 고추장15
chamchi-bibimbap chammayo: 쌀85 참치캔35 양배추15 조미김2 드레싱10
jangjorim-butter: 쌀85 소고기30 버터6 달걀25
curry hayashi: 쌀85 돼지앞다리35 감자35 양파30 당근15 카레가루18
jajangmyeon: 우동면130 돼지앞다리35 양파40 양배추25 짜장가루20
jjajang-bap: 쌀85 돼지앞다리35 양파40 감자25 양배추20 짜장가루20
mayo-deopbap chibap: 쌀85 닭고기55 달걀30 양파15 드레싱12
spam-mayo: 쌀85 햄35 달걀30 양파15 드레싱12
omurice: 쌀85 달걀55 햄15 양파15 당근8 소스20
bulgogi-deopbap: 쌀85 소고기60 양파25 당근8 팽이버섯8
jeyuk-deopbap chashu-deopbap: 쌀85 돼지앞다리70 양파25 양배추20 대파5
jjimdak-deopbap: 쌀85 닭고기70 양파20 당근10 당면8
mapa-deopbap: 쌀85 두부60 돼지앞다리25 양파15 대파5
jangeo-deopbap: 쌀85 장어45 양파10 달걀20
jukkumi-deopbap: 쌀85 주꾸미60 양파20 양배추20
heundeul-dosirak: 쌀85 완제품김치25 달걀50 소시지25 조미김2 잔멸치3
bibimguksu jjolmyeon deulgireum-makguksu: 메밀면80 양배추15 오이15 달걀25 소스20
udon-bokkeum: 우동면130 새우20 양배추25 양파15 숙주15 소스15
spaghetti: 파스타면65 소고기20 양파25 토마토소스60 양송이버섯8
pasta-cream rose-pasta: 파스타면65 베이컨15 양파20 크림소스60 양송이버섯10
pasta-oil: 파스타면65 새우20 마늘8 브로콜리10
lasagna: 파스타면35 소고기25 토마토소스50 치즈25 양파15
miyeokguk maesaengi-guk: 마른미역3 소고기18 마늘1
doenjangguk miso-guk: 배추30 두부20 된장10 대파3
geundae-guk auk-guk: 산나물20 두부15 된장10 건새우1
ugeojiguk konggaru-guk: 배추50 소양지18 된장9 대파4
saeu-doenjang: 새우18 무20 애호박12 된장10
sundubu-doenjang doenjangjjigae: 두부45 애호박20 감자20 양파12 된장12 조개살6
cheongguk: 청국장22 두부40 완제품김치20 돼지앞다리12
yukgaejang: 소양지28 삶은나물18 숙주20 대파12 고춧가루1.5
dakgaejang: 닭고기35 삶은나물18 숙주20 대파12 고춧가루1.5
kongnamulguk: 콩나물40 대파4 다시마.8
kimchi-kongnamulguk: 콩나물30 완제품김치25 대파4
eomukguk eomuk-maeuntang: 어묵35 무30 대파4 다시마.8
kimchijjigae jjageuri: 완제품김치50 돼지앞다리30 두부30 양파8 대파4
kongbiji: 삶은콩비지60 돼지앞다리20 완제품김치25
gochujang-jjigae: 돼지앞다리25 감자35 애호박20 양파12 두부20 고추장9
sundubu sundubu-white: 두부80 조개살12 달걀20 양파10 대파4
budae: 햄25 소시지15 완제품김치25 두부25 라면사리12 양파10
gomtang galbitang doganitang: 소양지40 무25 대파5 당면6
gopchang-jeongol: 곱창45 양배추25 양파15 대파6 팽이버섯8
tteokguk jorangi: 떡국떡95 소고기18 달걀15 대파4
tteok-manduguk: 떡국떡50 만두50 소고기10 달걀15 대파4
sundaeguk: 순대45 돼지앞다리12 대파5 들깨2
mandutguk mandu-jeongol: 만두80 달걀15 소고기8 대파4
muguk soegogi-beoseot-guk soegogi-dangmyeon: 소고기22 무40 대파4 느타리버섯6
gyeranguk: 달걀30 양파8 대파4
bugeoguk: 황태포6 무25 두부15 달걀12 대파3
samgyetang samgyetang-leg nurungjitang: 닭고기85 찹쌀10 마늘4 대파5
dakjuk: 쌀35 찹쌀15 닭고기30 당근6 애호박6
huinjuk sungnyung: = 쌀25
yachaejuk: 쌀35 찹쌀10 당근10 애호박12 느타리버섯8
hobakjuk: 단호박90 찹쌀20
patjuk: 팥35 찹쌀25
jeonbokjuk: 쌀45 전복25 당근6
gamjatang: 돼지갈비85 감자40 배추25 들깨3 대파5
oritang: 오리고기65 무20 미나리6 들깨3
chueotang: 흰살생선30 배추35 들깨4 된장8
kkotgetang kkotge-doenjang: 꽃게50 무25 애호박12 된장7 대파4
jogaetang honghap: 조개살20 무10 대파4 풋고추1
daseulgi: 조개살15 배추25 된장9 부추3
gul-guk: 굴25 무25 두부15 대파3
maeuntang jiri altang: 흰살생선45 무30 두부15 미나리4 대파4
yeonpotang bulnak: 낙지40 무25 배추20 팽이버섯6 소고기10
ojingeo-muguk ojingeo-jjigae: 오징어28 무35 대파4
dubu-saeujeot tangguk: 두부40 무25 애호박10 대파3
yubu-guk gatsuo-guk: 유부8 무15 우동면20 대파3
beoseot-tang beoseot-maeuntang: 느타리버섯15 팽이버섯10 두부15 무20 소고기8
gamja-guk ongsimi: 감자50 양파10 애호박10 달걀10 대파4
mukguk: 묵60 완제품김치20 조미김1
deulkkae-mu: 무55 들깨5 표고버섯3
naengguk: 오이35 마른미역1
nabak-kimchi dongchimi: 완제품김치70
wanja-tang: 돼지앞다리25 두부20 무15 달걀8
cream-soup broccoli-soup corn-soup pumpkin-soup: = 크림소스45 우유50 양파10 옥수수캔8
sujebi kimchi-sujebi jjamppong-sujebi: 만두피45 감자25 애호박15 양파10 조개살6
kalguksu janchiguksu: 국수60 애호박15 당근6 달걀12 조개살6
udong: 우동면110 어묵15 유부5 대파4
soba on-memil: 메밀면80 무15 조미김1 대파3
kimchi-guksu: 국수60 완제품김치35 오이12 달걀12
ramen ssalguksu: 쌀국수면60 돼지앞다리20 숙주30 양파10 대파4
jjamppong jjamppong-guk nagasaki cream-jjamppong: 오징어18 새우12 조개살10 양배추25 양파15 우동면25
malatang: 소양지22 배추25 숙주20 당면8 두부15 어묵12 소스15
subak-hwachae: = 수박60 황도캔25 주스60
kimchi bokkeum-kimchi baekkimchi godeul-kimchi chonggak kkakdugi seokbakji yeolmu pakimchi gat-kimchi oisobagi oi-kkakdugi buchu-kimchi: = 완제품김치38
kkaennip: 깻잎10
baechu-geotjeori bomdong bomdong-geotjeori: 알배추38 고춧가루1.2 쪽파2
buchu-geotjeori buchu-gyeoja: 부추22 양파10 고춧가루.8
sangchu-geotjeori chicory-muchim ssamchu-geotjeori chamnamul-geotjeori yuchae-geotjeori cheonggyeongchae-geotjeori: 상추22 양파8 고춧가루.8
spinach sigeumchi-gochujang: 시금치50 깨.5
cheonggyeongchae yuchae yeolmu-namul geundae morning-glory sebal naengi dongcho: 산나물42 깨.5
yeolmu-doenjang baechu-namul baechu-jjim siraegi: 얼갈이배추55 된장5 깨.5
chwinamul chamnamul minari kkaennip-namul: 산나물38 들깨1
gosari juksun goguma-julgi: 삶은나물40 들깨1
doraji deodeok: 도라지32 고추장4
samsaek: 도라지12 삶은나물14 시금치18
kongnamul kongnamul-maeun kongnamul-pachae: 콩나물48 당근3 대파3 깨.5
kongnamul-dangmyeon: 콩나물40 당면10 양파8
sukju sukju-bokkeum: 숙주48 당근4 미나리3
sukju-bokkeum: 숙주45 돼지앞다리25 양파8
mu-namul musaengchae: 무52 고춧가루.6 대파2
mumallaengi mu-jangajji ulwe gungchae: 단무지30 고춧가루.5
danmuji danmuji-muchim chicken-mu mussam: = 단무지32
pickle cabbage-pickle jjasai yangpa-jangajji: = 피클32
kkaennip-mussam: 단무지25 햄10 파프리카10 깻잎3
oimuchim nogak oijimuchim oi-sagwa oi-bae: 오이42 양파6 고춧가루.7
oi veg-sticks: = 오이35 당근12
oi-bokkeum: 오이45 당근4
gochu put-gochu: = 오이고추25 된장5
kkwari-jjim: 꽈리고추28 밀가루3
aehobak aehobak-beoseot: 애호박45 양파8 당근4
gaji gaji-bokkeum: 가지48 양파8 대파2
maneuljong: 산나물35 고추장4
beoseot saesongi neutari: 새송이버섯25 느타리버섯20 양파8 파프리카5
yachae-gui: 애호박25 새송이버섯20 파프리카15 방울토마토15
broccoli broccoli-kkae broccoli-dubu: 브로콜리38 소스8
yangbaechu ssam-baechu: = 양배추40 된장8
sangchu kkaennip-ssam: = 상추20 깻잎4 된장8
dasima-ssam mul-miyeok-ssam: = 해초35 소스10
miyeok-julgi: 미역줄기35 양파6 당근3
miyeok-cho kkosiraegi tot dasimachae parae-saengchae tot-dubu: 해초28 무12 오이8
yeongeun ueong ueong-bugak: 연근35 깨.5
kongjaban: 콩자반콩18
gim: = 조미김3
gimjaban gimbugak twigak: 조미김6
jjokpa-gim: 쪽파20 조미김4
myeolchi: 잔멸치11 견과3
geonsaeu: 건새우11 견과2
jinmi: 진미채17 소스5
myeongyeop: 명엽채15 소스4
jwipo: 쥐포15 소스5
dotorimuk cheongpomuk muk-salad memilmuk-muchim memilmuk-kimchi: 묵70 오이8 상추4 조미김1
gonyak haepari: 곤약35 오이12 당근6 양배추10 소스8
bibim-dangmyeon japchae: 당면18 돼지앞다리12 시금치8 당근8 양파10 표고버섯3
gochu-japchae: 돼지앞다리30 피망15 양파15 표고버섯4
pachae: 대파25 고춧가루.8
eomukbokkeum bol-eomuk eomuk-bar: 어묵42 양파10 당근4 피망4
sausage sausage-gui: 소시지45 양파12 피망6 소스10
ham-gui: 햄42
ham-egg-jeon sausage-jeon: 햄35 달걀18 밀가루4
tteokbokki gungjung-tteok jjajang-tteokbokki cream-tteokbokki rose-tteokbokki tteok-kkochi tteok-gangjeong: 떡볶이떡65 어묵15 양배추12 대파3 소스14
cream-gnocchi: 뇨끼55 크림소스35
gamjajorim albutter: 감자65 당근6 양파6
gamjachae curry-gamjachae: 감자52 양파8 당근5 햄6
wedge gamja-twigim swirl-potato: = 냉동튀김50 식용유6
goguma-twigim matang: 고구마65 식용유8 소스5
yeongeun-twigim modum-twigim beoseot-tangsu: 감자20 당근10 양파12 고구마15 밀가루14 식용유9
gamja-salad sweetpumpkin-salad: 감자60 달걀12 오이6 드레싱12
macaroni-salad corn-salad corn-cheese pasta-salad: 옥수수캔35 파스타면8 드레싱12 파프리카4
salad cabbage-salad cheese-salad yeongeun-salad: = 양배추28 상추8 방울토마토12 드레싱13
fruit-salad hwangdo-salad mandarin-salad mango-salad: = 양배추12 황도캔25 사과18 드레싱12
chicken-salad cobb-salad: = 닭고기22 상추10 양배추20 방울토마토12 드레싱14
crab-salad: = 어묵18 오이15 양배추15 드레싱12
caprese: = 토마토45 치즈18 드레싱6
dubujorim dubu-gui ondubu dubu-muchim dubu-jeon dubu-gangjeong dubu-yuringi: 두부80 양파5 대파3
chamchi-dubu: 두부70 참치캔15
mapa: 두부65 돼지앞다리22 양파12 대파4
dubu-kimchi: 두부60 완제품김치35 돼지앞다리20
gyeranmari omelet scramble gyeranjjim: 달걀55 당근4 대파2 치즈2
egg-fry boiled-egg: = 달걀55
jangjorim egg-jangjorim: 메추리알48 꽈리고추4
meat-jangjorim: 소고기38 메추리알18 꽈리고추4
buchimgae kimchi-jeon buchu-jeon baechu-jeon chamnamul-jeon parae-jeon: 부침가루20 완제품김치20 부추8 양파8 식용유6
haemul-pajeon okonomiyaki: 부침가루20 오징어15 쪽파10 양배추12 식용유6
aehobak-jeon hobak-jeon gamja-jeon oksusu-jeon nokdu-jeon: 애호박35 감자12 달걀10 부침가루8 식용유5
dongtae-jeon modum-jeon: 흰살생선42 달걀18 밀가루5 식용유5
donggeurang meatball: 돼지앞다리45 두부12 양파8 달걀8 소스8
yukjeon: 소고기50 달걀18 밀가루5
memil-jeonbyeong gimmari napjak-mandu bibim-mandu mandu jjinmandu mandu-gangjeong chungwon goguma-chungwon jjajo menbosha: 만두58 양배추8 식용유4 소스5
goroke menchi chaldog cheese-stick: = 냉동튀김55 식용유7 소스8
donkatsu cheese-donkatsu saengseon-kkaseu saeu-kkaseu chicken-katsu: = 돈가스85 식용유10 소스15 양배추10
fried-chicken dakgangjeong ppuringkle buffalo-wing chicken-tender jipai banban-chicken gochu-mayo padak tongdak dakdari-twigim yuringi kkanpunggi: 닭고기95 밀가루10 식용유10 소스12
dakdari dakbong crispy-wing dakkochi chicken-steak: 닭고기110 소스12
dakbokkeum jjimdak rose-jjimdak bunmoja-jjimdak: 닭고기105 감자28 양파14 당근8 당면5
dakgalbi jjajang-dakgalbi cheese-buldak paengi-buldak: 닭고기80 양배추25 고구마12 떡볶이떡10 양파10 치즈5
mukeunji-dak: 닭고기90 완제품김치40
dak-bossam: 닭고기85 상추10 양파8
bulgogi eonyang chop-steak shabu: 소고기65 양파18 당근5 팽이버섯8 대파4
ori ori-bokkeum ori-bulgogi: 오리고기65 부추8 양파12 양배추10
jeyuk ganjang-jeyuk osam donyuk-beoseot kongbul: 돼지앞다리75 양파18 양배추14 대파4 고추장5
maekjeok moksal-steak: 돼지목살80 부추5 양파8
samgyeop camping-gui tongsamgyeop dongpayuk: 돼지삼겹살80 마늘3 양파8
suyuk ohyang-jangyuk chashu: 돼지목살85 마늘3 대파5
jokbal bul-jokbal: 족발75 마늘2
galbijjim maeun-galbijjim pokrib galbi-fried deungppyeo-jjim: 돼지갈비115 감자18 당근8 양파10
deunggalbi-kimchi: 돼지갈비105 완제품김치40
kimchijjim: 돼지목살65 완제품김치48 두부15
donmahawk: 돼지목살100 소스12
la-galbi: 소갈비85 배8 양파6
lamb: 양고기75 소스8
tteokgalbi hamburg cheese-hamburg: 돼지앞다리45 소고기25 양파14 소스14
tangsuyuk kkwobaro: 돼지앞다리62 밀가루12 식용유10 양파10 당근5 소스14
sundae jjin-sundae: 순대60 양배추18 깻잎2 양파8
nakgopsae: 낙지25 곱창20 새우15 양파12 대파4
mala-xiangguo: 돼지앞다리30 배추20 숙주15 새우10 당면6 소스15
nakji: 낙지55 양파14 당근5 대파4
jukkumi jukkumi-muchim: 주꾸미55 양파14 양배추12 대파4
ojingeo ojingeo-sukhoe: 오징어60 양파15 양배추12 당근5
ojingeo-cho: 오징어35 오이18 무12 미나리4
ojingeo-eomuk: 오징어20 어묵22 양파8
ojingeo-twigim: 오징어50 밀가루12 식용유9
golbaengi: 골뱅이32 오이14 양배추10 국수8
kkomak: 꼬막살35 양파5
garibi: 가리비45 치즈10
agujjim: 흰살생선60 콩나물45 미나리6
boiling-seafood gambas: 새우35 오징어20 홍합25 옥수수15 마늘4
kkansyo cream-shrimp kadaif-shrimp saeu-twigim gamjamari-shrimp butterfly-shrimp shrimp-skewer: 새우튀김60 식용유7 소스12
lobster: 랍스터60 치즈10
jeonbok-gui: 전복45 버터4
fish godeungeo-siraegi: 고등어75 무8
galchi: 갈치70
teriyaki-fish bangeo: 삼치72 소스8
gajami bollak: 흰살생선75 식용유4
salmon: 연어65 소스10
fish-jorim kkongchi-kimchi: 고등어65 무35 대파4
saengseon-gangjeong: 명태65 밀가루6 식용유6 소스10
saeu-tapas ham-tapas: = 빵25 새우12 치즈8 드레싱6
somyeon: = 국수25
tangerine: = 귤95
strawberry: = 딸기65
apple: = 사과70
pear: = 배75
banana: = 바나나90
pineapple: = 파인애플95
kiwi: = 참다래80
gold-kiwi: = 골드키위80
grape: = 청포도70
grape-purple: = 포도80
cherrytomato: = 방울토마토60
orange: = 오렌지100
melon: = 멜론110
persimmon hongsi gotgam: = 단감80
watermelon: = 수박160
chamoe: = 참외100
tomato: = 토마토75
plum peach: = 복숭아85
mango: = 망고70
blueberry: = 블루베리30
cherry: = 체리40
fruit: = 사과35 귤40
hallabong hwanggeumhyang: = 한라봉90
corn: = 옥수수110
gun-goguma: = 고구마95
gil-gamja: = 냉동튀김70
nuts: = 견과15
milk: = 우유200
yogurt-cup squeeze-yogurt biyott yogurt-pudding: = 떠먹는요거트85
yogurt yogurt-drink fruit-yogurt-drink yogurt-pack yogurt-bottle: = 요구르트100
choco-milk strawberry-milk banana-milk strawberry-latte hot-choco: = 우유200
soymilk misutgaru: = 두유150
dunggulle icetea: = 차150
bread croissant toast garlic-bread hoppang bungeoppang gukhwappang gyeranppang kkwabaegi donut chapssal-donut muffin madeleine financier waffle churros cheeseball hotteok kkotppang gamja-bread sipwonppang cream-castella cream-omelet hodu-gwaja choux: = 빵48
cake choco-cake cheesecake roll-cake tiramisu eggtart macaron pie pecan-pie gamgyul-pie butter-tteok dujjonku: = 케이크48
pizza quesadilla: = 피자85
burger bapburger sandwich croque snack-wrap hotdog bun-hotdog tortilla naan sotteok takoyaki onion-ring: = 빵40 햄22 치즈6 양배추10 소스8
tteok kkultteok chapssaltteok injeolmi jeolpyeon omegi mangae baekseolgi pizza-seolgi susu-bukkumi fruit-mochi yakgwa: = 떡50
cookie geonppang chocopie ppaeppaero nacho oranda popcorn gwaja pocket-pie marshmallow: = 과자25
chocolate: = 초콜릿18
juice apple-juice grape-juice mango-juice peach-juice plum-juice pear-juice jamong-juice greengrape-juice hallabong-juice yuja-juice maesil sikhye jamong-tea jamong-ade ade ion-drink: = 주스150
jelly pudding water-jelly puree: = 젤리75
icecream bead-ice chaltteok-ice mango-bar slush: = 아이스크림75
jikoba-bap: 쌀85 닭고기65 떡볶이떡25 양파15 소스14
yetnal-dosirak: 쌀85 달걀50 소시지20 완제품김치30
donkatsu-deopbap: 쌀85 돈가스80 달걀30 양파25
bulgogi-pasta: 파스타면65 소고기40 양파20 양송이버섯8
goguma-soup: = 크림소스40 우유60 고구마50 양파10
beoseot-deulkkae: 표고버섯15 느타리버섯20 들깨6 대파3
sogogi-daepa: 소고기28 대파35 무20 고춧가루1.5
toran: 소고기20 감자50 무25 대파4
kongnamul-osaek: 콩나물40 오이10 당근8 파프리카5
saeu-chip crispy-roll bouchee cereal: = 과자25
goguma-salad: 고구마60 드레싱12 옥수수캔6
apple-salad: = 양배추22 상추12 사과35 드레싱13
waldorf: = 사과50 드레싱15 양배추10
goguma-gratin: 고구마70 치즈20 옥수수캔10
danhobak-jjim: = 단호박90
salt-bread croffle garlic-pie fresh-castella: = 빵50
dubu-duruchigi: 두부80 돼지앞다리30 양파10 대파4
pork-yachae: 돼지앞다리55 양파20 당근8 피망8
steak: 소고기100 양송이버섯10 브로콜리10 소스12
gold-kiwi-juice peach-ade omija-ade: = 주스200
mango-mochi: = 떡50
crab-soup: 어묵20 달걀25 팽이버섯8 대파3
corn-butter: = 옥수수110 버터5
broccoli-peanut: 브로콜리38 땅콩5 소스8
gukbap: 쌀70 소고기20 콩나물25 무20 대파5
honghap-mu: 홍합35 무35 대파4
eolkeun-sujebi: 만두피45 감자25 애호박15 양파10 고춧가루1
sogogi-juk: 쌀50 소고기20 당근6 애호박6
kkotteokguk: 떡국떡95 소고기15 달걀15 대파4
naengi-konggaru: 삶은나물25 된장10 대파3
kimchi-muchim: = 완제품김치40
myeongi: 깻잎15 소스5
vitamin-geotjeori: 상추40 양파6 고춧가루1
garibi-muchim: 조개살40 양파12 오이12 소스8
sigeumchi-matsal: 시금치40 어묵12
gim-muchim: 조미김6
saeu-ball: 새우40 밀가루8 식용유6
hash-brown smile-gamja jjondeuk-gamja: = 냉동튀김50 식용유6
kkaennip-jeon: 깻잎8 돼지앞다리25 두부15 달걀15 식용유5
yuja-tea aloe lemon-juice greengrape-ade: = 주스200
gyeran-bokki: 달걀55 떡볶이떡20 양파8 소스12
gamja-beombeok: 감자70 드레싱8
goguma-danhobak: 고구마35 단호박35 드레싱5
ueong-gangjeong: 우엉40 밀가루6 식용유6 소스10
maneuljjong-ham: 산나물30 햄25
saeu-mu-jorim: 무70 새우18 소스8
dak-teriyaki: 닭고기90 양파15 소스14
sogogi-baechu: 소고기22 배추45 된장4 대파4
gyeongsang-muguk: 소고기22 무40 콩나물15 대파5 고춧가루1
chamchi-juk: 쌀50 참치캔25 당근6 애호박6
mul-miyeok: 해초35 마늘1
miyeokguksu: 해초35 오이10 당근5 소스8
spam-kimchi: 완제품김치45 햄28 대파3
doraji-gui: 도라지40 고추장5 식용유3
eohyang-gaji: 가지55 돼지앞다리18 대파4 소스10
kkaennip-geotjeori: 깻잎18 양파8 고춧가루1
eolgari-geotjeori: 얼갈이배추50 양파5 고춧가루1.5
dolnamul: 산나물40 고춧가루1
dolnamul-oi: 산나물30 오이15 고춧가루1
dolnamul-sagwa: 산나물30 사과20 고춧가루1
kkanpung-saeu: 새우튀김60 식용유7 소스12
bunmoja-rose: 당면25 떡볶이떡25 소시지15 크림소스25 양파10
meatball-gratin: 돼지앞다리40 소고기15 토마토소스20 치즈15
ttalgi-salad: = 양배추20 상추12 딸기25 드레싱13
jamong-salad orange-salad: = 양배추20 상추12 오렌지25 드레싱13
guun-yachae-salad: 가지15 애호박20 파프리카12 새송이버섯12 상추8 드레싱10
yeongeun-yuja: 연근40 소스8
cookie-bun oksusu-ppang pizza-hoppang bushman: = 빵55
shrimp-potato-pie: = 냉동튀김70 식용유7
gyeongdan blueberry-tteok ttalgi-cream-tteok: = 떡50
black-sapphire: = 포도80
jjagyechi: 라면사리65 달걀50 치즈12 짜장가루12
curry-udon: 우동면130 돼지앞다리25 감자20 양파20 당근8 카레가루15
steak-deopbap steak-sotbap: 쌀85 소고기70 양파15 마늘3 소스10
moksal-steak-deopbap: 쌀85 돼지목살75 양파18 피망6 소스14
wandukong-bap: 쌀72 콩9
rice-milssal: 쌀72 잡곡8
satae-suyuk: 소고기80 부추6 대파4
jambalaya-chicken: 닭고기90 토마토소스20 소시지10 양파10 피망5
samsaek-naengchae: 오이20 어묵15 달걀12 당근8 소스8
danhobak-gratin: 단호박70 치즈20 옥수수캔8
tomato-hwangdo: = 방울토마토35 황도캔30
kolrabi-stick: = 무50
paprika: = 파프리카45
sigeumchi-frittata: 달걀55 시금치12 치즈8 방울토마토8
myeongran-sotbap: 쌀85 조개살20 조미김1 버터3
ravioli: 파스타면60 치즈15 토마토소스45
jangeo-gui: 장어60 소스8
celery-jangajji: = 피클32
dubu-salad: 두부45 상추12 양배추15 방울토마토10 드레싱12
sogogi-dubu-jjigae: 두부50 소고기15 애호박12 양파10 고추장3 대파4
paengi-jangguk: 팽이버섯22 두부12 유부5 대파3
cupcake rainbow-cake crepe-cake chestnut-tart: = 케이크50
gam-mallaengi: = 단감80
string-cheese: = 치즈25
goguma-latte: = 우유150 고구마40
blueberry-ade zero-soda: = 주스200
fruit-pudding: = 푸딩90
meringue cotton-candy: = 과자13
saengseon-twigim: 명태65 밀가루8 식용유8
dak-bbq: 닭고기85 양파8 피망5 소스12
chamnamul-sagwa: 산나물30 사과20 고춧가루1
gamjachae-cheese: 감자55 치즈12 햄5
tteokgalsae: 돼지앞다리40 소고기20 새우20 치즈12 양파10
quattro-twigim: 고구마20 당근15 옥수수캔12 대파5 밀가루12 식용유10
chizza: 닭고기80 치즈20 토마토소스12 식용유8
mukmallaengi: 묵60 양파10 당근5 피망5
ganjang-egg-bap: 쌀85 달걀50 조미김2
satae-jjim: 돼지앞다리75 감자20 당근10
sanjeok-kkochi: 햄15 소고기12 단무지10 달걀15 대파5
matsal-oi: 오이45 어묵20
hunje-samgyeop: 돼지삼겹살75
jamong: = 오렌지90
choco-cereal dalchip yugwa ssal-gwaja heart-pie: = 과자25
dak-curry: 닭고기85 양파12 당근8 소스12
gamja-vienna: 감자45 소시지30 양파8
donyuk-jjajang: 돼지앞다리60 양파15 양배추15 애호박8 소스12
hotteok-pie goguma-ppang choco-cornet pancake: = 빵55
grape-crimson: = 포도70
obokchae: 무35 오이10
choco-chapssal: = 떡50
ojingeo-deopbap: 쌀85 오징어40 양파15 양배추20 당근8 고추장12
energy-bar: = 견과20 과자10
jangeo-gangjeong: 장어55 밀가루8 식용유8 소스12
gamja-gratin: 감자60 치즈15 햄8 우유30
bacon-tteok: 떡볶이떡50 베이컨20
vienna-memechu: 소시지30 메추리알30 양파8 피망5
gimmari-gangjeong: 떡볶이떡45 당면8 김2 식용유7 소스12
blueberry-juice abc-juice strawberry-smoothie: = 주스150
ojingeo-tteok: 오징어35 떡볶이떡40 양배추12 대파4 고추장10
japchae-bap: 쌀85 당면18 돼지앞다리20 당근8 양파10 시금치10
maesaengi-tteokguk: 떡국떡75 굴20 해초15
banana-latte: = 우유180 바나나25
donyuk-teriyaki: 돼지앞다리80 양파12 소스12
bok-chocopop: = 초콜릿18
golden-egg: = 달걀55
haemul-gratin: 새우20 오징어20 치즈18 우유30 브로콜리8
sundubu-jjamppong: 두부70 오징어18 조개살10 배추15 양파10
hongge-jeon: 어묵20 부추8 양파8 달걀25 밀가루8 식용유5
chamchi-jeon: 참치캔25 당근6 양파8 달걀25 밀가루8 식용유5
sukju-mujangajji: 숙주40 무20
jang-kalguksu: 국수60 감자20 애호박12 양파8 달걀12 고추장10
goguma-jorim: 고구마65 소스5
kolrabi-sagwa: 무40 사과20 고춧가루1
nakji-kimchijuk: 쌀45 낙지20 완제품김치25
saeu-muguk: 새우18 무40 대파4
isaek-namul: 콩나물30 시금치30
buchu-paengi: 부추25 팽이버섯25
yeongeun-sagwa: 연근35 사과20 드레싱10
gedari-twigim: 어묵55 밀가루8 식용유8
gochu-chamchi-bokkeum: 참치캔45 양파15 당근8 애호박8 고추장6
modum-jangajji: 양파15 오이15 무15
shine-pudding: = 푸딩90
danggeun-rapee: 당근50 드레싱6
katsu-sando: = 빵50 돈가스45 양배추10
corn-ball: 옥수수캔35 밀가루12 식용유8
ttangkong-jorim: 땅콩25 소스5
maneuljjong-jangajji: 꽈리고추35
chicory-plain: 상추35 고춧가루1
cream-risotto: 쌀70 우유60 베이컨12 양파12 치즈8
sogogi-jeongol: 소고기45 표고버섯10 팽이버섯12 배추25 당면8 양파10
eolkeun-gyeran: 달걀35 양파12 대파6
ojeolpan: 소고기15 오이12 당근12 표고버섯10 달걀12 밀가루12
choco-ball: = 견과8 초콜릿12
bagel sikppang pain-choco choco-twist sausage-roll: = 빵60
sigeumchi-ttangkong: 시금치45 땅콩5
goguma-pie ttangkong-ppang gogi-jjinppang: = 빵60
gunbam: = 고구마60
sogogi-sukju: 소고기20 숙주35 무15 대파4
sigeumchi-paengi: 시금치35 팽이버섯20
daepae-baechu: 돼지삼겹살50 알배추40 숙주20
wafer froot-cereal monaka injeolmi-gwaja: = 과자25
myeolchi-gochujang: 잔멸치14 고추장4
beet-mu: 무40 피클10
kimchi-jeyuk: 돼지앞다리65 완제품김치35 양파10
yogurt-ice sherbet bungeo-ice: = 아이스크림90
medovik chocolat-roll: = 케이크60
spam-gamja: 감자55 햄25
jalapeno-pickle: = 피클30
saeu-salad: 새우25 상추35 방울토마토12 드레싱12
buchu-gim: 부추30 조미김2
deodeok-oi: 도라지25 오이30 고추장4
ratatouille: 가지30 애호박25 파프리카12 토마토소스25
bomdong-neutari: 시금치35 느타리버섯20 들깨3
eomuk-kongnamul: 어묵35 콩나물35 고춧가루1
ojingeopo agwipo: 진미채18 소스4
sukju-matsal: 숙주40 어묵12 오이10
yang-kkochi: 양고기70
kiwi-juice pineapple-juice mango-ade: = 주스180
nakji-bulgogi: 낙지35 돼지앞다리40 양파12 고추장6
yangbaechu-cho: 양배추50 당근4
gamja-jjigae: 감자50 돼지앞다리20 애호박12 양파10 고추장8
broccoli-doenjang: 브로콜리45 된장3 드레싱8
haemul-deopbap: 쌀85 새우20 오징어25 배추15 양파12
dubu-cutlet: 두부65 밀가루8 식용유8
tsukune: 돼지앞다리70 양파10 소스8
maze-soba: 라면사리100 돼지앞다리30 달걀15 조미김1
gulbi: 갈치55
padthai: 쌀국수면70 새우20 숙주20 달걀15 땅콩3
bibim-yachae: 양배추30 오이15 당근8 고추장6
neutari-buchu: 느타리버섯35 부추15
curry-tteokbokki: 떡볶이떡70 어묵15 카레가루6 양파10
sotteok-gangjeong: 소시지30 떡볶이떡40 소스12
aehobak-matsal: 애호박45 어묵12 양파8
kongnamul-matsal: 콩나물45 어묵12
neutari-aehobak: 느타리버섯30 애호박25
buchu-changfen: 만두피30 새우20 부추8
baek-sundae: 순대65 양배추20 들깨3
pyeonyuk: 돼지앞다리70
cream-curry-udong: 우동면120 카레가루10 우유25 소고기12 양파12
choco-bar: = 초콜릿25
kongnamul-gyeoja: 콩나물40 오이10 어묵8
bubble-tea: = 우유150 떡15
corncheese-toast: = 빵45 옥수수캔20 치즈12
moksal-yangnyeom: 돼지목살80 소스10
dasima-mu: 무45 다시마2 대파4
chamnamul-mu: 무40 산나물10 고춧가루1
clam-chowder: 조개살15 감자25 우유60 크림소스15
jjajang-paengi: 팽이버섯40 짜장가루6 돼지앞다리10 양파10
kimchi-pizza-tangsuyuk: 돼지앞다리70 완제품김치20 치즈15 밀가루12 식용유10
gul-dubu: 굴25 두부40 무15 대파4
bujigaengi: 산나물40
eomuk-kkochi: 어묵60 고추장5 대파3
myeongtae-pi: 진미채15 소스5
dangam-salad: = 단감40 상추25 드레싱12
kimchi-hambak: 돼지앞다리45 소고기20 완제품김치20 소스12
hotteok-ball: = 빵50
mac-cheese: 파스타면45 치즈15 우유25
goguma-beombeok: 고구마80 견과3
haemul-gyeongdan: 오징어30 새우20 달걀15 당근5
dalgogi-dubu: 흰살생선45 두부50 고추장4
saeu-munamul: 무60 새우15
dak-daepa: 닭고기90 대파20 소스12
gaeseong-mujjim: 무60 소고기20 돼지앞다리25 소스12
rice-lentil: 쌀80 잡곡10
ori-yeongeun: 오리고기50 연근35 소스12
dakjorim: 닭고기90 감자20 당근10 소스12
ori-danhobak: 오리고기50 단호박50 양파10 소스10
donyuk-buchu: 돼지앞다리60 부추20 양파10
milktea: 우유120 소스8
nurungji-juk: 쌀50
kongnamul-kimchijuk: 쌀45 콩나물25 완제품김치25
grape-pudding: = 포도60 소스10
sujeonggwa: = 차3 소스12
gochu-bugak: 풋고추15 소스4
bukeochae: 황태포12 소스5
dak-danhobak: 닭고기75 단호박40 소스12
broccoli-matsal: 브로콜리50 어묵15
sundae-gangjeong: 순대70 소스15
saeu-oinamul: 오이50 새우12
kolrabi-mallaengi: 무50 고춧가루1
eomuk-jeon: 어묵45 달걀15 당근5
dak-goguma: 닭고기75 고구마40 소스12
ojingeo-ball: 오징어30 냉동튀김30
kongjulgi: 산나물42 들깨2
red-kiwi: = 참다래80
dallae-gim: 산나물20 조미김5
gamja-bugak: 감자40 소스3
beoseot-sukhoe: 새송이버섯35 느타리버섯25 고추장5
juksun-deulkkae: 산나물35 들깨6 대파4
silpa-namul: 쪽파40 깨.5
doraji-gangjeong: 도라지40 소스12
tomato-soup: 토마토80 양파15 생크림5
dalgogi-steak: 흰살생선80 버터4
choco-pretzel: = 빵60
gochu-twigim: 풋고추25 돼지앞다리20 냉동튀김15
hobakseon: 애호박60 소고기15 달걀8
yubu-jeongol: 유부25 팽이버섯10 배추25 대파4
jjajang-pasta: 파스타면70 돼지앞다리25 양파30 짜장가루18
grape-salad: 포도40 상추20 드레싱12
kimchi-kalguksu: 국수70 완제품김치35 애호박12
dasima-bap: 쌀85 다시마1
egg-tortilla: = 빵40 달걀40 햄15 치즈10
jogae-cheese: 조개살45 치즈15
jjajang-jjolbokki: 떡볶이떡50 라면사리15 짜장가루12 어묵12
oi-deulkkae: 오이55 들깨4
goguma-jeonggwa: 고구마60 소스8
pyogo-gangjeong: 표고버섯50 소스14
ori-kimchi: 오리고기65 완제품김치35
rose-jukkumi: 주꾸미55 양배추25 생크림8 소스12
blueberry-pie: = 빵60
bibim-udon: 우동면130 오이15 고추장15
chadol-gui: 소고기80
dwaeji-jjigae: 돼지앞다리40 감자25 애호박15 고추장8
kimchi-janchi: 국수60 완제품김치30 달걀12
uyuktangmyeon: 국수60 소고기30 대파4
yubu-naengchae: 유부15 오이25 당근8 드레싱8
yangpa-cho: 양파50 고춧가루.8
maneuljjong-jinmi: 진미채10 산나물25 고추장4
chamchi-mu: 무60 참치캔30 소스8
strawberry-pudding: = 딸기20 우유60 소스8
jeonbok-jjim: 조개살50
gochu-jangajji: 오이고추35
bungeo-tteok: = 떡60
creamcheese-pie: = 빵60 치즈10
jangeo-kkaseu: 새우튀김60 소스12
tamago-sando: = 빵50 달걀60
somtam: 무45 방울토마토15 땅콩4
dak-gamjaguk: 닭고기40 감자40 대파4
matsal-gyeran: 어묵20 팽이버섯20 달걀30
baektae-bap: 쌀80 콩10
mogi-bokkeum: 새송이버섯40 양파12 당근5
gam-muchim: 단감40 고추장5
beoseot-gui: 새송이버섯40 느타리버섯20
corn-bingsu: = 우유80 옥수수캔15
samchi-mayo: 삼치80 드레싱12
tteok-dubuguk: 떡국떡50 두부40 달걀12 대파4
heart-gamja: 냉동튀김50
angbutter-tteok: = 떡45 팥10 버터8
haemul-deulkkae: 오징어15 새우10 조개살10 들깨6 콩나물15
parae-almond: 조미김6 견과4
greenbean: 산나물50 마늘3
baengeopo: 진미채12 고추장4
kkotjeon: = 찹쌀30
pizza-toast: = 빵45 치즈15 햄10
curry-dubu: 두부75 카레가루8 양파10
danhobak-twigim: 단호박60 냉동튀김10
yeongeun-saeujeon: 연근40 새우15 달걀12
dak-jeon: 닭고기55 달걀20
kodari-siraegi: 흰살생선80 얼갈이배추30 고추장5
geonsaeu-dubuguk: 두부50 건새우3 애호박12 대파4
saeu-sukju: 숙주60 새우25 부추5
ham-paprika: 햄40 파프리카25 양파10
ori-deulkkae: 오리고기40 들깨6 부추8 감자20
gajami-yuringi: 흰살생선80 양배추20 소스12
buchu-yangbaechu: 부추12 양배추35 고춧가루.8
gonyak-mechuri: 메추리알40 곤약25 꽈리고추8
vienna-gratin: 소시지40 치즈18 옥수수캔15
aehobak-dwaeji: 돼지앞다리35 애호박35 고추장7 대파4
natto: 콩20
agedashi: 두부80 소스8
baechu-deulkkae: 배추50 들깨6 대파4
bukeo-cho: 황태포10 오이15 고추장4
ssanghwacha: = 차3 견과2
pork-gamja: 돼지앞다리45 감자45 당근8
cheese-gamja: 감자70 치즈12
root-bap: 쌀75 우엉8 연근8 당근5
gimgaru-bap: 쌀75 조미김3 깨1
shabu-guk: 소고기25 알배추25 팽이버섯10 표고버섯5
ice-bar: 아이스크림70
tomato-oi-salad: 방울토마토35 오이25 양파5 드레싱8
donyuk-jjim: 돼지앞다리75 무25 고추장6
chicken-taco: 만두피30 치킨너겟40 상추8 토마토10 드레싱6
beoseot-eomuk: 어묵35 표고버섯15 양파8 소스4
dangmyeon-bokkeum: 당면25 소고기20 양파10 피망5 소스5
pajangguk: 대파15 달걀15 유부5
buldak-myeon: 라면사리90 닭고기20 고추장8
gogi-mari: 소고기45 팽이버섯10 파프리카8 소스6
cupbap: 쌀80 소고기25 완제품김치15 달걀15 조미김1
choco-biscuit: 과자18 초콜릿7
chaeso-jjim: 알배추30 숙주20 단호박12 표고버섯8 돼지앞다리15
bulgogi-bake: 빵50 소고기20 치즈8
yangbaechu-bokkeum: 양배추50 베이컨10
supreme-chicken: 치킨너겟75 크림소스15
cracker-chicken: 치킨너겟80 치즈5
dak-chaeso: 닭고기65 양배추20 파프리카10 양파10 소스8
samgak-gimbap: 쌀40 참치캔15 조미김2
cream-tteok: 떡30 생크림12
dalbam-latte: 우유150 양념5
algamja-gochujang: 감자70 고추장8
snow-mochi: 떡30 아이스크림10
dak-tteok-gangjeong: 치킨너겟60 떡볶이떡25 고추장8
bajirak-mu: 무60 조개살15
creamcheese-pretzel: 빵55 치즈12
ham-gamja: 햄30 감자45 소스6
hongguk-bap: 쌀85 잡곡5
wanja-kkochi: 냉동튀김65 소스8
cheonggyeong-beoseot: 얼갈이배추40 표고버섯15 새송이버섯15
siryeal-saeu: 새우튀김55 과자5
matsal-gyeoja: 어묵20 오이20 당근8 드레싱6
choco-chewisty: 빵45 초콜릿10
choco-boruppang: 빵45 초콜릿8
tomato-juice: 토마토150
sotteok-pizza: 소시지35 떡볶이떡30 치즈12 토마토소스8
momguk: 해초25 돼지앞다리20 대파5
yeolmu-geotjeori: 열무50 고춧가루2
saeu-tang: 새우35 무30 애호박12 고춧가루2
gogi-kkochi: 돼지목살65 파프리카12 대파10 소스6
modum-bugak: 조미김5 연근12 가지8 식용유5
chamchi-jjigae: 참치캔30 두부30 감자25 고추장4
broccoli-bacon: 브로콜리45 베이컨15
neutari-ssukgat: 느타리버섯40 미나리20 깨1
mussam-mari: 피클30 파프리카20 오이15
oi-jangajji: 오이45 소스6
myeongran-jjigae: 명태25 두부35 무25 고춧가루1
gyeran-ppang: 빵40 달걀45
dakbal: 닭고기70 고추장10
buchu-deulkkae: 부추45 깨3
marsh-croissant: 빵40 초콜릿5 젤리6
jjondeuk-bread: 빵50 치즈10 양념6
ttabao: 빵45 부추15 돼지앞다리15
gimguk: 두부60 조미김1 대파3
eorinip-geotjeori: 상추45 고춧가루1
kimchi-chamchi: 완제품김치50 참치캔20
beoljip-gamja: 냉동튀김70
pork-muguk: 돼지앞다리25 무45 대파3
danhobak-jorim: 단호박70 견과3 소스5
baedoraji-cha: 배25 도라지4
gamja-ball: 냉동튀김70
beoseot-jangjorim: 새송이버섯45 꽈리고추8 소스8
tigre: 케이크35 초콜릿8
ojingeo-gangjeong: 오징어60 부침가루10 고추장8
carrot-juice: 당근120
broccoli-beoseot: 브로콜리40 양송이버섯20 느타리버섯15
ori-deopbap: 쌀85 오리고기70 양파15 고추장8
sigeumchi-dubu: 시금치45 두부25
sora-ppang: 빵45 초콜릿12
gopdoritang: 닭고기65 곱창25 감자25 고추장8
modum-kimchi: 완제품김치50
buchu-namul: 부추50 깨1
doraji-namul: 도라지45 깨1
pizza-roll: 만두피30 치즈15 토마토소스12 햄10
putmaneul: 쪽파45 고추장4
scone: 빵55 버터5
yangnyeom-galbi: 돼지갈비110 소스12
mat-gamja: 냉동튀김70
gold-medal: 초콜릿20
taco-salad: 상추25 소고기15 과자10 토마토12 치즈6
jadu-ade: 주스90
okonomi-katsu: 돈가스90 소스12
ori-salad: 오리고기35 상추30 드레싱8
banana-salad: 바나나50 양배추15 떠먹는요거트15 견과3
cheese-filling: 치킨너겟85 치즈8
aekmagi-cookie: 과자30
soboro-ppang: 빵65
saeu-dakgangjeong: 치킨너겟50 새우튀김25 고추장8
yeongeun-heugimja: 연근45 깨3 드레싱6
memilmuk: 묵70 소스4 조미김1
cheongsagwa-ade: 주스90
siru-tteok: 떡55 팥8
hobakip: 삶은나물40 된장5
muneo-salad: 낙지25 상추30 방울토마토10 드레싱8
yeondubu-salad: 두부60 양배추12 상추12 방울토마토10 드레싱12
pork-chop: 돼지앞다리75 양파18 피망10 소스14
chicory-yuja: 상추22 양파8 소스4
pineapple-salad: = 양배추22 상추10 파인애플18 드레싱13
omija-pickle: 무40
fish-chips: 흰살생선60 밀가루10 식용유9 냉동튀김30
jamaica-chicken: 닭고기110 소스12
gogi-dubujorim: 두부80 돼지앞다리20 양파5 대파3
imreal mango-sago: = 주스150
goguma-cake: = 케이크48
taco: = 빵30 소고기25 양배추15 치즈5 소스8
kimchi-deopbap: 쌀85 완제품김치50 돼지앞다리20 햄10 조미김1
maje-deopbap: 쌀85 돼지앞다리50 달걀25 부추5 조미김1 소스8
cream-udon: 우동면130 크림소스60 베이컨8 양송이버섯8
mu-pickle: 무40
blueberry-mu: 무40 블루베리3
wellington-hambak: 돼지앞다리40 소고기20 양파10 빵20 소스10
blueberry-salad: = 양배추22 상추10 블루베리10 드레싱13
nacho-salad: = 양배추20 상추10 방울토마토12 과자8 드레싱13
greengrape-salad: = 양배추22 상추10 청포도18 드레싱13
beoseot-salad: = 양배추20 상추10 새송이버섯15 방울토마토8 드레싱12
mexican-salad: = 양배추25 햄8 사과8 옥수수캔5 드레싱13
chamnamul-oi: 산나물20 오이25
oreo-cake mango-cake redvelvet-cake castella: = 케이크48
flower-pie: = 케이크35
cassava-chip: = 과자25
fortune-cookie: = 과자8
winterberry-tea nokcha: = 차150
vin-chaud strawberry-juice blue-lemonade cheonggyul: = 주스150
buddeul-eomuk: 어묵42 양파10 당근4 피망4
gamja-eomuk: 감자40 어묵25 양파5
boomba-chicken: 닭고기70 밀가루8 식용유6 크림소스15 양송이버섯4
donyuk-gangjeong: 돼지앞다리55 밀가루6 식용유6 소스10 땅콩2
yeongeun-gangjeong: 연근45 밀가루6 식용유6 소스10
godeungeo-kimchi: 고등어55 완제품김치35 양파5 대파3
gungchae-deulkkae meowi: 산나물40 들깨4 양파5
ssukgat: 산나물40
parae-muchim: 해초25 무15
oi-tangtangi: 오이50 마늘1
ozi-cheese: 냉동튀김50 치즈10 베이컨5 식용유5
pork-bbq: 돼지목살75 소스12 양파8
beoseot-jeon: 느타리버섯30 달걀18 부침가루6 식용유5
mara-budae: 소시지25 햄15 양배추15 양파10 떡볶이떡8 소스10
bunmoja-tteokbokki: 당면25 떡볶이떡30 어묵15 양배추12 대파3 소스14
tantan: 라면사리90 돼지앞다리20 숙주15 대파4 견과4
gogi-guksu: 국수70 돼지앞다리40 대파4
dasima-guk: 다시마2 감자30 대파3
gamja-deulkkae: 감자40 들깨5 양파5
saeu-hobak-guk: 새우12 애호박30 양파5
wantang: 만두45 새우5 대파3
nurungji: = 쌀45
jeungpyeon: = 떡50
banhmi: = 빵45 돼지앞다리20 오이5 당근5 무5 소스8
kkaechalppang: = 빵45 생크림8
boruppang: = 빵45`;
const GAL = '?:산나물25 돼지앞다리15|-그밖:양념2|-무침:산나물40|-볶음:돼지앞다리20 양파20 양배추15|-튀김:냉동튀김55 식용유7|-국:무25 두부15 소고기10 대파4|-조림:감자40 돼지앞다리10|-샐러드:양배추28 상추8 드레싱13|-구이:돼지앞다리55 양파10|-밥:쌀72 잡곡8|-전:부침가루18 애호박20 달걀10 식용유5|-덮밥:쌀85 돼지앞다리45 양파25|-면:국수65 애호박15 달걀12|-죽:쌀40 당근8 애호박8|-찜:돼지앞다리45 감자20 당근8|-찌개:두부35 돼지앞다리18 애호박15 양파10|-음료:주스150|-과일:사과70|-아이스크림:아이스크림75|-떡:떡50|-케이크:케이크48|-빵:빵48|-소스:소스18|-김치:완제품김치38|-겉절이:알배추38|-간식:빵30|-고기:돼지앞다리70 양파15|-채소볶음:애호박40 양파10|-쌈:상추20|-김:조미김3|-달걀:달걀55|-말이:달걀55 당근4|-그라탕:옥수수캔35 치즈10|-꼬치:떡볶이떡30 소시지25|-단무지:단무지32';
const YN = { side: 11, soup: 6, rice: 0 };          // 갈래마다 더하는 양념(g, 1kg 6,000원) — 간장·기름·설탕·마늘 따위
const X = rd('index.json'), N = rd('nutri.json'), P = rd('price.json'), MP = fs.existsSync(M + 'price-meat.json') ? rd('price-meat.json') : null;
const day = s => Date.UTC(+s.slice(0, 4), s.slice(4, 6) - 1, +s.slice(6)) / 864e5, now = day(P.받은날), r0 = v => v == null ? null : Math.round(v);
const I = {}, warn = [];
for (const l of LIVE.split('\n')) {
  const [n, s, code, v0 = '-', u = 1] = l.split(' '), V = v0 === '-' ? [''] : v0.split('|');
  const nm = code.startsWith('-|') ? code.slice(2) : '', cd = nm ? '' : code.split('|')[0];
  let L = P.값.filter(x => x.s === s && (nm ? x.n === nm : x.i === cd || (code.includes('|') && x.n === n)) && x.kg && x.d && /상품|大|L과|M과|^$/.test(x.g));
  if (!L.length) L = P.값.filter(x => x.s === s && (nm || n) === x.n && x.kg && x.d);
  /* 요즘(20일 안) 조사한 품종 가운데 앞에 적은 것부터, 없으면 가장 나중에 조사한 것(제철이 아닌 과일) */
  const rank = x => { const k = V.findIndex(w => x.v.startsWith(w)); return k < 0 ? 99 : k; }, own = V[0] && L.some(x => rank(x) < 99), F = L.filter(x => now - day(x.d) <= 20 && (!own || rank(x) < 99));
  const b = (F.length ? F.sort((a, c) => rank(a) - rank(c)) : L.filter(x => !own || rank(x) < 99).sort((a, c) => day(c.d) - day(a.d)))[0];
  if (!b) { warn.push('시세 없음 ' + n); continue; }
  I[n] = [b.kg / u, b.w / u || null, b.m / u || null, b.y / u || null].map(r0); I[n].push(now - day(b.d) <= 20 ? 1 : 2, b.d, (s === '02' ? '도매 ' : '') + b.v);
}
for (const l of MEAT.split('\n')) {
  const [n, k, i, g] = l.split(' '); let L = (MP ? MP.값 : []).filter(x => x.c.startsWith(k + '|' + (i || '')) && x.kg); if (g) L = L.filter(x => x.g === g).concat(L);
  const b = L[0]; if (!b) { warn.push('고기 시세 없음 ' + n); continue; }
  const m = /(\d+)\s*(g|구|개|L)/.exec(b.u) || /(kg)/i.exec(b.u), per = !m ? .1 : /kg/i.test(m[1]) ? 1 : m[2] === 'g' ? m[1] / 1000 : m[2] === 'L' ? +m[1] : m[1] * .06;      /* 달걀 한 개 60g */
  I[n] = [b.kg / per, b.w / per || null, b.m / per || null, b.y / per || null].map(r0); I[n].push(1, b.d, [b.v, b.g].filter(Boolean).join(' '));
}
const FM = {}; FIX.split(/\s+/).forEach((w, i, a) => { if (i % 2 === 0) FM[w] = +a[i + 1]; });
/* 고기 시세를 받기 전에 쓰는 어림값(소비자가격) */
for (const [k, v] of Object.entries({ 돼지앞다리: 15000, 돼지삼겹살: 26000, 돼지갈비: 15000, 돼지목살: 24000, 소고기: 45000, 소양지: 55000, 소갈비: 33000, 닭고기: 6500, 달걀: 4000 })) if (!I[k]) FM[k] = v;
for (const k in FM) if (!I[k]) I[k] = [FM[k], null, null, null, 0];
const parse = (s, slot, w) => { const bare = s.startsWith('= '), a = s.replace(/^= /, '').trim().split(/\s+/).map(t => { const m = /^(\D+?)([\d.]+)$/.exec(t); if (!m || !I[m[1]]) { warn.push('모르는 재료 ' + t + ' ' + w); return null; } return [m[1], +m[2]]; }).filter(Boolean); if (!bare && YN[slot]) a.push(['양념', YN[slot]]); return a; };
const D = {}, done = {};
for (const l of R.split('\n')) { const [a, b] = l.split(': '); for (const id of a.split(' ')) { if (!X[id]) { if (id !== 'buchu-jeon' && id !== 'gyeranppang') warn.push('없는 음식 ' + id); continue; } D[id] = parse(b, X[id].slot, id); } }
const G = {}; for (const l of GAL.split('|')) { const [a, b] = l.split(':'); G[a] = parse(b, /밥|면|죽/.test(a) ? 'rice' : /국|찌개/.test(a) ? 'soup' : /음료|과일|떡|빵|케|아이|간식|소스|김치|쌈|김$|단무지/.test(a) ? 'snack' : 'side', a); }
const miss = Object.keys(X).filter(k => N.음식[k] && !D[k]);
/* 쓰는 재료만, 음식은 번호로 줄여 적음 */
const used = [...new Set(Object.values(D).concat(Object.values(G)).flat().map(x => x[0]))], ix = Object.fromEntries(used.map((k, i) => [k, i])), pk = o => Object.fromEntries(Object.entries(o).map(([k, a]) => [k, a.flatMap(([n, g]) => [ix[n], g])]));
const out = { 설명: '재료마다 [이름, 1kg 값, 지난주, 지난달, 지난해, 종류(1 시세 2 제철 때 시세 0 어림값), 조사일, 품종]. 음식은 [재료 번호, 1인분 g, …] 되풀이(중학생 한 몫). tools/meal-cost.js가 만듦', 출처: [P.출처, MP && MP.출처].filter(Boolean), 받은날: P.받은날, 고기: MP ? 1 : 0, 재료: used.map(k => [k, ...I[k]]), 음식: pk(D), 갈래: pk(G) };
const won = a => a.reduce((s, [n, g]) => s + I[n][0] * g / 1000, 0);
/* 이름에 적힌 고기와 재료표의 고기가 다르면 바꿈(화면의 meat()와 같게) */
const swap = (n, a) => { const to = /돼지|돈육|돈불|제육|한돈/.test(n) ? '돼지앞다리' : /쇠고기|소고기|한우|소불고기|차돌|우육/.test(n) ? '소고기' : /닭|치킨/.test(n) ? '닭고기' : /오리/.test(n) ? '오리고기' : ''; const M4 = /^(돼지앞다리|소고기|소양지|닭고기|오리고기)$/; return to && !a.some(x => x[0] === to || (to === '돼지앞다리' && /^돼지/.test(x[0])) || (to === '소고기' && /^소/.test(x[0]) && x[0] !== '소스' && x[0] !== '소시지')) ? a.map(x => M4.test(x[0]) ? [to, x[1]] : x) : a; };
function check() {
  const src = fs.readFileSync(path.join(__dirname, '../common/mealTable.js'), 'utf8'), Meal = new Function(src.slice(src.indexOf('const Meal = (() =>')) + ';return Meal')(); Meal.set(rd('match.json'), X);
  const SL = ['rice', 'soup', 'side', 'snack', 'drink'], H = {}, T = {}; let c = 0;
  for (const l of fs.readFileSync((process.env.NUTRI_DIR || '/tmp/charum-nutri') + '/neis.jsonl', 'utf8').trim().split('\n')) { const r = JSON.parse(l); let t = 0; for (const d of Meal.dips(Meal.parse(r.m))) { if (d.opt === 'sub') continue; const k = d.pic, s = Math.max(0, SL.indexOf(d.slot || 'side')), a = D[k] || G[d.kind] || G['-무침'], f = d.slot === 'drink' ? 1 : N.배율[r.k][s] / N.배율['중학교'][s], w = won(swap(d.name, a)) * f * (d.opt ? .4 : 1); t += w; const o = T[d.name] = T[d.name] || [0, 0]; o[0]++; o[1] += w; } (H[r.k] = H[r.k] || []).push(t); c++; }
  for (const k in H) { const a = H[k].sort((x, y) => x - y), q = p => Math.round(a[Math.floor(a.length * p)]); console.log(k, a.length + '끼', '평균', Math.round(a.reduce((x, y) => x + y, 0) / a.length), '10%', q(.1), '가운데', q(.5), '90%', q(.9)); }
  console.log('돈이 많이 드는 음식:', Object.entries(T).sort((a, b) => b[1][1] - a[1][1]).slice(0, 40).map(([n, o]) => `${n} ${Math.round(o[1] / o[0])}×${o[0]}`).join(', '));
}
module.exports = { D, G, I, won, X, N };
if (require.main === module) {
  if (process.argv[2] !== '--check') { fs.writeFileSync(M + 'cost.json', JSON.stringify(out)); console.log('재료', used.length, '(시세', used.filter(k => I[k][4]).length + ')', '음식', Object.keys(D).length, '크기', fs.statSync(M + 'cost.json').size); }
  if (process.argv[2] === '--check') check();
  console.log('빠진 음식', miss.length, miss.map(k => k + '=' + X[k].name).join(' ')); console.log([...new Set(warn)].join('\n'));
}
