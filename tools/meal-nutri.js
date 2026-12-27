#!/usr/bin/env node
/* 음식마다 급식 한 몫의 열량·영양소·알레르기 (016 오늘 뭐먹? 영양사용, 2026-12-26 선생님)
   node tools/meal-nutri.js --std            식약처 "전국통합식품영양성분정보(음식) 표준데이터"(공공데이터포털 15100070, 이용허락 제한 없음)를 받아 둠(1분, 키 없음)
   node tools/meal-nutri.js --neis 150 20261207 20261116 …   갈래마다 학교 150곳, 그 주(월요일) 점심의 요리·알레르기·열량·영양소를 나이스에서 받아 둠(학교 이름은 안 적음)
   node tools/meal-nutri.js                  받아 둔 것으로 media/meal/nutri.json(음식 값)과 names.json(실제 급식에 적힌 이름)을 만들고, 실제 급식과 견주어 얼마나 맞는지 적음
   받아 둔 것은 저장소 밖(/tmp/charum-nutri 또는 NUTRI_DIR). NODE_USE_ENV_PROXY=1이 있어야 밖에 닿음.
   값 정하는 차례: ① 식약처 초등학교급식 → 중고등학교급식(한 몫의 0.8) ② HAND(과일·음료·간식 등 식품성분표로 어림) ③ LIKE(비슷한 음식의 값 × 배수) ④ 식약처의 다른 자료 × 그 갈래의 급식 한 몫 ⑤ 같은 끝말의 가운데값.
   학교급 배율은 실제 급식의 합계에 맞춤. 음식 하나의 값은 실제 급식에서 거꾸로 셈하지 않음 — 학교가 하루 합계를 기준에 맞춰 짜므로 김치도 53kcal로 나옴(해 보고 버림). */
const fs = require('fs'), path = require('path'), R = path.join(__dirname, '..'), T = process.env.NUTRI_DIR || '/tmp/charum-nutri', A = process.argv.slice(2), J = f => JSON.parse(fs.readFileSync(f, 'utf8')); fs.mkdirSync(T, { recursive: true });
const H = fs.readFileSync(path.join(R, '016/today-meal.html'), 'utf8'), a0 = H.indexOf('const Meal = (() =>'), Meal = new Function(H.slice(a0, H.indexOf('</script>', a0)) + ';return Meal')();
const X = J(path.join(R, 'media/meal/index.json')); Meal.set(J(path.join(R, 'media/meal/match.json')), X);
const K = 'ENERC CHOCDF PROT FATCE VITA_RAE THIA RIBF VITC CA FE NAT'.split(' '), KO = '열량 탄수화물 단백질 지방 비타민A 티아민 리보플라빈 비타민C 칼슘 철 나트륨'.split(' ');
const KS = ['초등학교', '중학교', '고등학교', '특수학교'], SL = ['rice', 'soup', 'side', 'snack', 'drink'];
const med = L => { L = L.filter(x => x != null && x === x).sort((x, y) => x - y); return L.length ? (L[(L.length - 1) >> 1] + L[L.length >> 1]) / 2 : null; }, cl = s => (s || '').replace(/[^가-힣a-zA-Z]/g, ''), endOf = n => (Meal.end(cl(n)) || {}).name || '';
/* 한 몫: 열량 탄 단 지 비타민A 티아민 리보플라빈 비타민C 칼슘 철 나트륨 */
const HAND = `milk 130 9.4 6.4 7.6 110 .08 .32 1 226 .1 72
choco-milk 160 24 6 4.6 70 .06 .3 1 200 .4 110
banana-milk 170 25 5.5 5 70 .06 .28 1 190 .1 100
strawberry-latte 160 25 5 4.5 60 .05 .25 5 170 .1 90
yogurt 55 12.5 .9 .1 0 .01 .03 0 28 0 15
yogurt-cup 85 12 2.8 2.8 25 .03 .12 1 90 .1 40
squeeze-yogurt 80 12 2.5 2.4 22 .03 .11 1 80 .1 38
yogurt-pudding 90 13 2.6 3 25 .03 .12 1 85 .1 40
biyott 160 22 4.5 6 30 .04 .16 1 120 .4 60
yogurt-drink 110 19 4 2.2 25 .04 .18 1 130 .1 60
apple-juice 55 13.5 .1 .1 0 .01 .01 2 5 .1 5
hallabong-juice 55 13 .5 .1 5 .05 .02 28 9 .1 3
grape-juice 65 16 .2 0 0 .02 .01 2 6 .2 5
mango-juice 60 14.5 .2 .1 15 .02 .02 10 6 .1 5
plum-juice 60 14.5 .3 0 5 .01 .02 3 5 .1 4
maesil 50 12.5 .1 0 0 0 0 2 4 .1 3
greengrape-juice 60 15 .2 0 0 .02 .01 2 6 .1 4
jamong-juice 50 12 .4 .1 2 .03 .02 25 8 .1 2
jamong-tea 60 15 .2 0 1 .01 .01 12 6 .1 3
jamong-ade 75 18.5 .2 0 1 .01 .01 12 6 .1 5
yuja-juice 70 17.5 .1 0 1 .01 .01 12 5 .1 4
gold-kiwi-juice 65 16 .4 .1 1 .01 .02 30 9 .1 3
juice 60 14.5 .3 .1 5 .02 .02 12 7 .1 5
ade 75 18.5 .1 0 0 0 0 6 4 .1 6
sikhye 90 22 .5 .1 0 .01 .01 0 2 .1 5
misutgaru 130 24 4 2 0 .08 .05 0 40 .8 20
tangerine 34 8.6 .6 .1 8 .08 .03 30 12 .1 1
hwanggeumhyang 36 9 .6 .1 8 .07 .03 35 12 .1 1
orange 38 9.4 .7 .1 9 .07 .03 40 27 .1 1
apple 42 11 .2 .1 1 .01 .01 2 3 .1 0
pear 37 9.9 .2 0 0 .01 .01 2 2 .1 0
pineapple 37 9.5 .4 .1 1 .06 .02 30 10 .2 1
grape 45 11.8 .4 .1 1 .04 .02 2 6 .2 1
grape-purple 43 11 .4 .1 1 .04 .02 2 6 .2 1
melon 30 7.6 .8 .1 4 .03 .02 15 6 .2 10
watermelon 37 9.4 .9 .1 40 .04 .03 9 8 .2 1
cherrytomato 13 2.9 .6 .1 30 .03 .02 14 6 .2 3
tomato 15 3.4 .8 .2 34 .04 .02 13 7 .2 4
banana 76 19.6 1 .2 2 .04 .04 5 6 .3 0
persimmon 36 9.6 .3 0 10 .02 .02 10 4 .1 1
gotgam 100 26 .8 .1 8 .01 .02 2 10 .3 2
strawberry 24 6 .6 .1 1 .02 .02 47 12 .3 1
gold-kiwi 42 10.6 .8 .3 2 .01 .03 63 15 .2 2
kiwi 43 10.4 .7 .5 3 .02 .02 55 22 .2 2
mango 37 9.7 .4 .2 32 .02 .03 14 6 .1 1
fruit 38 9.6 .5 .1 5 .03 .02 18 9 .2 1
sangchu 25 3.5 1.2 .7 90 .04 .05 6 28 .7 170
ssam-baechu 24 4 1.1 .6 5 .03 .03 8 25 .4 170
yangbaechu 28 5 1.2 .6 2 .03 .02 12 28 .4 170
mussam 12 3 .1 0 0 0 0 2 6 .1 180
danmuji 8 1.8 .1 0 0 0 0 1 10 .1 400
pickle 18 4.5 .1 0 1 0 .01 2 5 .1 150
veg-sticks 28 5 1 .6 60 .03 .03 6 16 .3 150
baekkimchi 8 1.6 .5 .1 5 .01 .02 6 18 .2 250
chonggak 16 3 1 .3 15 .02 .03 6 25 .3 250
gat-kimchi 16 2.6 1.1 .3 70 .02 .03 10 36 .4 270
pakimchi 18 3.2 1 .3 40 .02 .03 6 24 .4 260
nabak-kimchi 9 2 .3 .1 5 .01 .01 4 10 .1 220
gim 15 1 .8 1 25 .01 .05 1 7 .3 40
icecream 150 18 2.5 7.5 50 .03 .12 0 80 .1 45
cookie 125 17 1.6 5.8 10 .03 .03 0 10 .4 80
cake 190 23 3 9.5 55 .03 .08 1 28 .4 110
choco-cake 210 25 3 11 45 .03 .08 0 30 .9 120
roll-cake 170 23 3 7.5 45 .03 .07 0 25 .4 95
macaron 95 13 1.6 4.2 10 .01 .04 0 14 .3 25
donut 190 22 3 10 8 .06 .04 0 15 .5 140
churros 170 20 2.2 9 5 .04 .03 0 12 .4 120
eggtart 160 15 3 9.8 50 .03 .09 0 30 .4 90
choux 110 11 2.4 6.4 45 .02 .07 0 25 .3 60
bungeoppang 150 31 3.6 1.4 2 .04 .04 0 18 .7 130
hoppang 200 42 5 1.4 0 .06 .05 0 20 .9 190
bread 150 25 4 3.8 15 .06 .06 0 20 .5 190
garlic-bread 160 20 3.2 7.6 35 .06 .05 0 18 .6 210
toast 220 25 7 10 50 .1 .13 1 70 .9 340
waffle 170 23 3 7.4 30 .04 .07 0 25 .6 170
pie 190 23 2 10 10 .05 .04 1 10 .5 140
pecan-pie 210 25 2.6 11.5 25 .06 .05 0 14 .6 120
jelly 45 11 .2 0 0 0 0 5 5 .1 15
oranda 95 18 .8 2.6 0 .01 .01 0 6 .3 30
kkultteok 120 25 2 1.3 0 .03 .01 0 12 .4 100
chapssaltteok 130 29 2.4 .4 0 .03 .02 0 8 .5 60
fruit-mochi 120 27 1.8 .5 1 .02 .02 8 8 .4 45
injeolmi 130 26 3.4 1.4 0 .05 .02 0 18 .6 110
samsaek 70 7 3 3.6 90 .05 .06 6 45 .9 260
hotdog 210 20 7 11 5 .1 .1 2 40 .8 420
sotteok 180 28 4.6 5.4 8 .08 .05 3 20 .7 420
takoyaki 150 18 5 6.4 15 .06 .06 2 30 .6 330
cheeseball 150 17 3.6 7.6 20 .04 .05 0 70 .3 170
cheese-stick 140 11 6 8 40 .03 .08 0 150 .3 240
goroke 180 20 4.4 9.2 8 .07 .05 4 20 .7 240
swirl-potato 140 19 2 6.4 0 .06 .03 8 8 .5 160
wedge 130 18 2.2 5.6 0 .06 .03 9 9 .6 190
gun-goguma 110 26 1.2 .2 30 .07 .04 15 20 .5 15
albutter 120 19 2.2 4 25 .07 .03 14 8 .6 120
sungnyung 40 8.6 .8 .1 0 .01 .01 0 3 .1 2
caprese 75 5 4 4.4 60 .03 .06 10 90 .3 110
kimchi 14 2.4 .8 .2 5 .02 .03 5 20 .2 230
baechu-geotjeori 17 2.6 .8 .5 8 .02 .03 7 22 .3 190
dakkochi 170 11 13 8.2 14 .06 .1 2 14 .7 380
samgyeop 200 1.2 12 16.4 5 .38 .12 1 8 .6 130
geonsaeu 58 6 5.4 1.6 3 .02 .02 1 130 .8 210
japchae 110 16.5 2.8 3.8 28 .06 .06 4 14 .8 240
tteok 110 24 2 .5 0 .02 .01 0 8 .4 80
chamoe 34 8 1 .1 2 .03 .02 18 8 .2 4
pudding 100 15 2.4 3.4 25 .02 .1 0 70 .1 40
plum 26 6.8 .5 .1 10 .02 .02 4 4 .1 1
peach 36 9.4 .6 .1 8 .02 .02 3 4 .1 1
blueberry 22 5.6 .3 .1 1 .02 .01 4 3 .1 0
cherry 30 7.5 .5 .1 1 .02 .02 4 7 .2 0
hallabong 38 9.6 .6 .1 6 .07 .03 38 12 .1 1
hongsi 65 17 .5 .1 15 .02 .03 14 6 .2 1
madeleine 110 13 1.6 5.6 30 .02 .04 0 10 .3 60
financier 115 12 2.2 6.6 25 .02 .05 0 14 .3 55
muffin 180 24 2.8 8.2 30 .05 .07 0 20 .5 130
cream-castella 170 22 3 8 35 .04 .08 0 22 .5 110
croissant 180 20 3.6 9.6 40 .07 .06 0 14 .6 180
cream-omelet 200 24 3.4 9.8 45 .04 .09 0 30 .5 110
gamja-bread 190 38 3.4 2.8 5 .06 .05 6 18 .6 160
sipwonppang 200 28 6 7.2 30 .05 .09 0 110 .5 240
kkwabaegi 170 24 2.8 7 2 .05 .04 0 12 .5 130
chapssal-donut 150 25 2.4 4.6 0 .04 .02 0 10 .5 90
bun-hotdog 260 27 9 13 10 .14 .12 1 45 1 520
croque 250 24 11 12 60 .16 .18 1 170 1 480
snack-wrap 230 24 11 10 20 .12 .1 5 50 1 430
cheesecake 170 14 3 11.5 80 .02 .09 0 35 .3 110
tiramisu 170 18 2.6 9.8 70 .02 .08 0 35 .4 60
naan 160 28 5 3 5 .1 .07 0 30 .9 230
kkotppang 90 18.5 2.6 .6 0 .04 .03 0 10 .4 90
geonppang 80 15 1.8 1.6 0 .03 .02 0 8 .3 70
hodu-gwaja 130 22 2.8 3.6 5 .03 .03 0 14 .5 50
gukhwappang 90 18 2.2 1 2 .03 .03 0 12 .4 80
chocopie 160 25 1.6 6.2 0 .02 .03 0 12 .6 90
ppaeppaero 150 21 2.2 6.6 5 .03 .05 0 25 .5 70
nacho 130 17 1.8 6.2 0 .02 .02 0 30 .4 170
popcorn 90 11 1.6 4.8 0 .03 .02 0 2 .4 130
nuts 110 4 3.6 9.4 0 .06 .06 0 26 .6 2
chocolate 80 9 1.1 4.6 5 .01 .03 0 25 .4 12
gwaja 110 14 1.4 5.6 0 .03 .02 0 12 .3 100
yakgwa 130 21 1.6 4.6 0 .03 .01 0 8 .4 30
marshmallow 35 8.6 .2 0 0 0 0 0 0 0 8
onion-ring 120 13 3 6.4 10 .04 .04 1 50 .3 180
corn 100 21 3.2 1.4 4 .1 .05 5 3 .5 2
gil-gamja 160 26 3 5 5 .1 .05 14 16 .7 240
dujjonku 190 22 3 10 10 .03 .05 0 25 .7 40
bead-ice 90 11 1.6 4.4 30 .02 .07 0 50 .1 30
chaltteok-ice 110 18 1.4 3.6 15 .02 .04 0 30 .2 35
mango-bar 75 18 .3 .3 8 .01 .01 6 5 .1 10
pocket-pie 130 18 1.6 5.8 10 .03 .02 1 8 .4 90
gamgyul-pie 130 18 1.6 5.8 10 .03 .02 2 8 .4 80
omegi 120 25 2.6 1.2 0 .05 .02 0 10 .6 60
mangae 100 22 2 .4 0 .03 .01 0 8 .4 70
jeolpyeon 100 22 1.8 .4 0 .03 .01 0 4 .3 130
baekseolgi 130 29 2.4 .4 0 .04 .01 0 5 .4 130
butter-tteok 150 24 1.8 5.2 30 .02 .02 0 14 .3 90
susu-bukkumi 130 24 2.6 2.6 0 .05 .02 0 10 .6 70
bapburger 330 50 10 10 30 .14 .12 3 50 1.6 620
chaldog 200 24 6.4 8.6 5 .08 .06 1 20 .7 380
dunggulle 2 .4 0 0 0 0 0 0 2 0 2
icetea 60 15 0 0 0 0 .01 1 2 0 6
slush 80 20 0 0 0 0 0 1 2 0 8
soymilk 110 12 5 4.4 0 .06 .05 0 45 .8 110
puree 60 14 .3 .1 3 .02 .02 8 5 .1 3
yogurt-pack 90 17 3 1 10 .03 .13 0 95 .1 45
yogurt-bottle 110 19 4 2.2 25 .04 .18 1 130 .1 60
peach-juice 60 14.5 .2 0 5 .01 .01 2 4 .1 5
pear-juice 60 15 .2 0 0 .01 .01 2 4 .1 4
fruit-yogurt-drink 65 15.5 .6 0 0 .01 .03 0 20 0 15
strawberry-milk 160 24 5.5 4.8 70 .05 .28 1 190 .1 100
ion-drink 45 11 0 0 0 0 0 10 4 0 90
hot-choco 130 21 4.2 3.2 45 .04 .18 0 130 .5 80
water-jelly 45 11.2 0 0 0 0 0 10 20 0 15
lamb 170 1 15 11.6 0 .1 .18 0 8 1.3 180
boiling-seafood 110 7 13 3.2 15 .08 .12 4 45 1.4 450
lobster 130 2 13 7.8 45 .02 .06 0 110 .4 330
garibi 70 2.4 8 3.2 25 .02 .04 1 70 .6 230
boiled-egg 70 .8 6.2 4.6 68 .04 .15 0 26 .9 70
shabu 100 5 9 4.6 25 .08 .1 6 30 1 350
okonomiyaki 160 18 6 7 15 .08 .08 8 45 .9 380
dasima-ssam 14 2.8 1 .1 8 .01 .02 4 60 .5 260
mul-miyeok-ssam 14 2.6 1 .2 15 .01 .03 4 50 .4 260
chicken-mu 14 3.4 .1 0 0 0 0 2 6 .1 200
put-gochu 16 2.8 .7 .3 20 .02 .03 14 9 .3 150
kkaennip-ssam 14 2 1 .3 90 .02 .05 4 30 .5 160
dongchimi 10 2.2 .4 0 1 .01 .01 4 14 .1 300
gambas 110 3 9 7 10 .02 .03 3 30 .6 240
cream-gnocchi 180 24 5 7.4 70 .06 .09 4 60 .7 260
saeu-tapas 110 9 6 5.6 25 .04 .05 2 40 .5 230
ham-tapas 120 9 5.4 7 30 .08 .07 1 70 .5 300
nurungjitang 120 14 7 4 5 .05 .06 3 30 .9 480
honghap 35 2.4 4.6 .8 15 .03 .08 2 25 1.6 420
maesaengi-guk 35 3 3.2 1.2 20 .02 .05 2 40 1.8 420
lasagna 280 27 13 13 70 .15 .2 6 180 1.6 560
dubu-yuringi 130 9 7.4 7.4 5 .05 .05 5 70 1.2 260
beoseot-tangsu 130 17 2.6 5.8 5 .06 .12 3 10 .7 200
dubu-gangjeong 140 14 7 6.6 0 .05 .04 1 70 1.2 260
dak-bossam 130 3 16 5.8 15 .06 .1 3 16 .8 260
hotteok 180 32 3.4 4.6 0 .06 .04 0 14 .8 150
pizza 230 25 10 10 60 .1 .15 3 150 1.2 470
gamja-deulkkae 85 11 3.3 3.5 0 .07 .05 6 45 .8 380
nokcha 2 .3 .1 0 0 0 .02 2 3 .1 2
nurungji 155 34 3 .4 0 .05 .02 0 5 .5 5`;
/* 비슷한 음식(배수) */
const LIKE = `rice-oat=rice-barley rice-yellow=rice-white rice-green=rice-white rice-chickpea=rice-bean rice-nokdu=rice-bean furikake=rice-white*1.1 rice-sticky=rice-white rice-millet=rice-white rice-barley=rice-white rice-sorghum=rice-white rice-yulmu=rice-white
tteokgalbi=hamburg*.6 ori=ori-bulgogi*1.2 cheese-donkatsu=donkatsu*1.35 malatang=yukgaejang*2 cheonggyeongchae=yuchae kkwobaro=tangsuyuk dakbong=crispy-wing jjamppong-guk=ojingeo-muguk*1.6 cheese-salad=salad*1.3 saengseon-gangjeong=dakgangjeong yeolmu-doenjang=baechu-namul gatsuo-guk=miso-guk chicken-katsu=donkatsu aehobak-beoseot=aehobak pasta-cream=spaghetti*1.1 ongsimi=gamja-guk*3 eonyang=bulgogi rice-mix=rice-white rice-brown=rice-white gyeranjjim=egg-fry*1.1 jorangi=tteok-manduguk chop-steak=bulgogi dubu-muchim=broccoli-dubu*1.8 chicken-salad=salad*1.6 memil-jeonbyeong=mandu*.5 mayo-deopbap=bulgogi-deopbap*1.1 chammayo=bulgogi-deopbap
jokbal=suyuk*1.2 sebal=minari saeu-kkaseu=saengseon-kkaseu pokrib=galbijjim*.9 myeongyeop=jinmi*.8 deulgireum-makguksu=bibimguksu chicory-muchim=sangchu-geotjeori*1.6 eomuk-bar=eomukbokkeum*1.6 bibim-mandu=mandu*.7 ori-bokkeum=ori-bulgogi gonyak=haepari rose-tteokbokki=tteokbokki*1.3 cream-tteokbokki=tteokbokki*1.4 camping-gui=samgyeop cheonggyeongchae-geotjeori=sangchu-geotjeori sundubu-white=sundubu chicken-tender=fried-chicken yeongeun-salad=corn-salad kkansyo=saeu-twigim*1.3 yukjeon=dongtae-jeon*1.4 kkotge-doenjang=kkotgetang pasta-salad=macaroni-salad*.6 tortilla=sandwich*.6 dongpayuk=suyuk*1.4 sukju-bokkeum=sukju*5 yuringi=kkanpunggi shrimp-skewer=saeu-twigim*.7 hwangdo-salad=fruit-salad gungchae=maneuljong crab-salad=cabbage-salad rose-jjimdak=jjimdak*1.2 nagasaki=ojingeo-muguk*1.6 jipai=fried-chicken*1.4 kongnamul-pachae=kongnamul-maeun ojingeo-eomuk=ojingeo-cho morning-glory=yuchae bomdong-geotjeori=baechu-geotjeori deunggalbi-kimchi=kimchijjim*1.4 jjajo=saeu-twigim*1.2 ojingeo-sukhoe=ojingeo-cho sausage-gui=sausage butterfly-shrimp=saeu-twigim oi-sagwa=oimuchim*1.2 kongbul=jeyuk*1.1 bunmoja-jjimdak=jjimdak*1.3 mandarin-salad=fruit-salad jjokpa-gim=gimjaban sweetpumpkin-salad=gamja-salad kkosiraegi=miyeok-cho cheese-buldak=dakgalbi*1.2 quesadilla=sandwich*.7 rose-pasta=spaghetti konggaru-guk=baechu-namul*1.8 kkomak=golbaengi donmahawk=samgyeop*1.3 ppuringkle=fried-chicken*1.1 mala-xiangguo=osam*.7 ohyang-jangyuk=suyuk*1.1 muk-salad=dotorimuk tteok-kkochi=tteok-gangjeong*.9 kkaennip-mussam=doraji bol-eomuk=eomukbokkeum broccoli-kkae=broccoli*2 cream-shrimp=saeu-twigim*1.5 pumpkin-soup=cream-soup mu-jangajji=yangpa-jangajji cheese-hamburg=hamburg*1.15 mango-salad=fruit-salad paengi-buldak=beoseot*1.5 pizza-seolgi=pizza*.7 gaji-bokkeum=gaji menbosha=saeu-twigim*1.4 moksal-steak=samgyeop
bangeo=teriyaki-fish jukkumi-muchim=ojingeo-cho memilmuk-muchim=dotorimuk oi-bae=oimuchim bul-jokbal=suyuk*1.3 jjajang-dakgalbi=dakgalbi yeolmu-namul=yuchae oi=oimuchim*.4 kongnamul-dangmyeon=kongnamul*3 ueong-bugak=gimbugak
gondeurebap=rice-mix*1.15 jukkumi-deopbap=bulgogi-deopbap chamchi-bibimbap=bibimbap kimchi-guksu=bibimguksu pasta-oil=spaghetti doganitang=gomtang broccoli-soup=cream-soup corn-soup=cream-soup bibim-dangmyeon=japchae*2.4 jeyuk-deopbap=bulgogi-deopbap paella=bulgogi-deopbap mapa-deopbap=bulgogi-deopbap chashu-deopbap=bulgogi-deopbap chibap=bulgogi-deopbap spam-mayo=bulgogi-deopbap*1.1 jjimdak-deopbap=bulgogi-deopbap muneo-bap=rice-white*1.1 yeonnip-bap=yeongyang-bap*1.1 rice-blueberry=rice-white heundeul-dosirak=bibimbap mukeunji-bap=rice-white*1.15 rice-memil=rice-white mu-bap=rice-white*1.05 jeonbok-bap=rice-white*1.15 rice-tomato=rice-white jangjorim-butter=bibimbap*.95 jjasai=danmuji-muchim gamjamari-shrimp=saeu-twigim*1.3 kadaif-shrimp=saeu-twigim*1.4 napjak-mandu=mandu*.6 menchi=donkatsu*1.1 jjajang-tteokbokki=tteokbokki*1.1 oksusu-jeon=gamja-jeon hobak-jeon=gamja-jeon modum-jeon=dongtae-jeon sausage-jeon=ham-egg-jeon chamnamul-jeon=baechu-jeon parae-jeon=baechu-jeon godeul-kimchi=pakimchi chungwon=saeu-twigim*1.1 goguma-chungwon=saeu-twigim*1.5 saeu-doenjang=doenjangguk*1.1 sundubu-doenjang=doenjangguk*1.4 cream-jjamppong=jjamppong*1.15 jjamppong-sujebi=ongsimi kimchi-sujebi=kimchi-kongnamulguk*3 bomdong=baechu-namul tongsamgyeop=suyuk*1.4 bollak=gajami jjageuri=kimchijjim mandu-jeongol=budae*1.3 tangguk=muguk*1.1 wanja-tang=muguk*1.5 on-memil=soba somyeon=janchiguksu*.5 beoseot-tang=soegogi-beoseot-guk*.6 chamchi-dubu=dubujorim*1.1 maekjeok=samgyeop*.9 deungppyeo-jjim=galbijjim chashu=suyuk*1.1 jeonbok-gui=garibi godeungeo-siraegi=fish-jorim*1.1 buffalo-wing=crispy-wing nakgopsae=nakji*1.3 kkwari-jjim=gochu*1.8 parae-saengchae=musaengchae juksun=gosari baechu-jjim=baechu-namul dasimachae=miyeok-julgi ulwe=yangpa-jangajji buchu-gyeoja=buchu-geotjeori*1.4 tot-dubu=broccoli-dubu*1.4 yuchae-geotjeori=sangchu-geotjeori ssamchu-geotjeori=sangchu-geotjeori oi-kkakdugi=oisobagi curry-gamjachae=gamjachae*1.05 cobb-salad=salad*1.4 gochu-mayo=fried-chicken*1.25 dakdari-twigim=fried-chicken*1.4 tongdak=fried-chicken*1.3 banban-chicken=fried-chicken*1.1 padak=fried-chicken galbi-fried=galbijjim gopchang-jeongol=budae*1.2 cabbage-pickle=pickle mukeunji-dak=jjimdak naengi=chwinamul yachae-gui=saesongi dongcho=chamnamul neutari=beoseot*.8 memilmuk-kimchi=dotorimuk sigeumchi-gochujang=spinach osam=jeyuk*1.3 beoseot-maeuntang=sundubu
jikoba-bap=bulgogi-deopbap*1.1 yetnal-dosirak=bibimbap donkatsu-deopbap=bulgogi-deopbap*1.2 bulgogi-pasta=spaghetti*1.1 goguma-soup=cream-soup*1.1 beoseot-deulkkae=deulkkae-mu sogogi-daepa=yukgaejang toran=muguk*1.3 kongnamul-osaek=kongnamul*1.2 saeu-chip=gwaja crispy-roll=cookie bouchee=chocopie goguma-salad=gamja-salad apple-salad=fruit-salad*.7 waldorf=fruit-salad goguma-gratin=corn-cheese*1.3 danhobak-jjim=gun-goguma*.7 salt-bread=croissant croffle=waffle*1.2 garlic-pie=pie*.7 fresh-castella=cake*.9 dubu-duruchigi=dubujorim*1.4 pork-yachae=jeyuk*.9 steak=bulgogi*1.6 gold-kiwi-juice=juice peach-ade=ade omija-ade=ade mango-mochi=fruit-mochi crab-soup=gyeranguk*1.3 corn-butter=corn*1.2 cereal=cookie*1.2 broccoli-peanut=broccoli-kkae*1.3
gukbap=bibimbap*.8 honghap-mu=jogaetang eolkeun-sujebi=sujebi sogogi-juk=dakjuk kkotteokguk=tteokguk naengi-konggaru=doenjangguk kimchi-muchim=bokkeum-kimchi myeongi=yangpa-jangajji vitamin-geotjeori=sangchu-geotjeori garibi-muchim=ojingeo-cho sigeumchi-matsal=spinach*1.3 gim-muchim=gimjaban saeu-ball=saeu-twigim hash-brown=wedge smile-gamja=wedge jjondeuk-gamja=wedge kkaennip-jeon=donggeurang yuja-tea=ade aloe=ade*.8 lemon-juice=ade greengrape-ade=ade gyeran-bokki=egg-jangjorim*1.2 gamja-beombeok=gamja-salad goguma-danhobak=sweetpumpkin-salad ueong-gangjeong=yeongeun-twigim maneuljjong-ham=maneuljong*1.5 saeu-mu-jorim=fish-jorim*.6 dak-teriyaki=jjimdak*.9
sogogi-baechu=muguk gyeongsang-muguk=muguk*1.1 chamchi-juk=dakjuk mul-miyeok=miyeok-cho miyeokguksu=miyeok-cho*1.1 spam-kimchi=bokkeum-kimchi*1.8 doraji-gui=doraji*1.3 eohyang-gaji=gaji*1.8 kkaennip-geotjeori=sangchu-geotjeori eolgari-geotjeori=sangchu-geotjeori dolnamul=sangchu-geotjeori dolnamul-oi=sangchu-geotjeori dolnamul-sagwa=sangchu-geotjeori*1.2 kkanpung-saeu=saeu-twigim*1.2 bunmoja-rose=rose-tteokbokki meatball-gratin=meatball*1.2 ttalgi-salad=salad jamong-salad=salad orange-salad=salad guun-yachae-salad=salad yeongeun-yuja=yeongeun cookie-bun=bread oksusu-ppang=bread bushman=bread pizza-hoppang=hoppang*1.2 shrimp-potato-pie=pie gyeongdan=kkultteok blueberry-tteok=chapssaltteok ttalgi-cream-tteok=chapssaltteok black-sapphire=grape-purple jjagyechi=jajangmyeon curry-udon=curry steak-deopbap=bulgogi-deopbap*1.1 steak-sotbap=bulgogi-deopbap*1.1 moksal-steak-deopbap=bulgogi-deopbap*1.1 wandukong-bap=rice-bean rice-milssal=rice-mix satae-suyuk=suyuk*.8 jambalaya-chicken=dakgalbi samsaek-naengchae=crab-salad*.8 danhobak-gratin=goguma-gratin tomato-hwangdo=cherrytomato*1.6 kolrabi-stick=veg-sticks paprika=veg-sticks sigeumchi-frittata=gyeranmari*1.2 myeongran-sotbap=albap*.9 ravioli=spaghetti jangeo-gui=teriyaki-fish*1.4 celery-jangajji=pickle dubu-salad=salad*1.4 sogogi-dubu-jjigae=sundubu paengi-jangguk=miso-guk cupcake=cake rainbow-cake=cake crepe-cake=cake chestnut-tart=eggtart gam-mallaengi=gotgam string-cheese=cheese-stick*.6 goguma-latte=banana-milk blueberry-ade=ade zero-soda=ade fruit-pudding=pudding meringue=macaron*.7 cotton-candy=marshmallow
saengseon-twigim=saengseon-kkaseu dak-bbq=dakgalbi chamnamul-sagwa=sangchu-geotjeori*1.2 gamjachae-cheese=gamjachae*1.6
tteokgalsae=tteokgalbi*1.3 quattro-twigim=modum-twigim chizza=chicken-tender*1.7 mukmallaengi=dotorimuk*1.5
ganjang-egg-bap=bibimbap*.8 satae-jjim=satae-suyuk*1.2 sanjeok-kkochi=yukjeon matsal-oi=oimuchim*1.5 hunje-samgyeop=samgyeop jamong=orange choco-cereal=cereal dak-curry=dakgalbi gamja-vienna=gamjajorim*1.4 donyuk-jjajang=jeyuk hotteok-pie=hotteok grape-crimson=grape obokchae=mu-jangajji choco-chapssal=chapssaltteok*1.1 ojingeo-deopbap=bulgogi-deopbap energy-bar=cookie jangeo-gangjeong=saengseon-gangjeong*1.2 gamja-gratin=goguma-gratin goguma-ppang=bread bacon-tteok=tteok-gangjeong vienna-memechu=sausage*1.1 gimmari-gangjeong=tteok-gangjeong*1.1 blueberry-juice=grape-juice ojingeo-tteok=tteokbokki japchae-bap=bibimbap maesaengi-tteokguk=tteokguk banana-latte=banana-milk donyuk-teriyaki=jeyuk bok-chocopop=chocopie*.7 golden-egg=egg-jangjorim pancake=waffle haemul-gratin=goguma-gratin sundubu-jjamppong=sundubu*1.2 hongge-jeon=haemul-pajeon chamchi-jeon=haemul-pajeon sukju-mujangajji=sukju jang-kalguksu=kalguksu*1.1 goguma-jorim=gamjajorim*1.4 kolrabi-sagwa=musaengchae*1.2 nakji-kimchijuk=jeonbokjuk saeu-muguk=muguk isaek-namul=spinach buchu-paengi=spinach yeongeun-sagwa=yeongeun gedari-twigim=saeu-twigim gochu-chamchi-bokkeum=bokkeum-kimchi*1.8 modum-jangajji=yangpa-jangajji strawberry-smoothie=strawberry-latte*.8 abc-juice=apple-juice shine-pudding=pudding choco-cornet=bread*1.2 dalchip=crispy-roll yugwa=crispy-roll ssal-gwaja=crispy-roll heart-pie=cookie danggeun-rapee=musaengchae*1.4 katsu-sando=sandwich*1.2 corn-ball=saeu-ball ttangkong-jorim=nuts maneuljjong-jangajji=yangpa-jangajji chicory-plain=sangchu-geotjeori cream-risotto=paella sogogi-jeongol=budae*.8 eolkeun-gyeran=gyeranguk ojeolpan=japchae*.8 choco-ball=nuts bagel=bread sikppang=bread sigeumchi-ttangkong=spinach*1.5 goguma-pie=pie gunbam=gun-goguma*.7 sogogi-sukju=muguk sigeumchi-paengi=spinach daepae-baechu=samgyeop*.7 wafer=cookie gogi-jjinppang=hoppang froot-cereal=cereal myeolchi-gochujang=myeolchi beet-mu=pickle kimchi-jeyuk=jeyuk yogurt-ice=icecream medovik=cake spam-gamja=gamjajorim*1.6 jalapeno-pickle=pickle saeu-salad=salad*1.4 buchu-gim=spinach deodeok-oi=oimuchim*1.5 ratatouille=gaji-bokkeum bomdong-neutari=spinach*1.2 eomuk-kongnamul=eomukbokkeum ojingeopo=jinmi sukju-matsal=sukju*1.2 yang-kkochi=lamb kiwi-juice=gold-kiwi-juice nakji-bulgogi=jeyuk*.9 yangbaechu-cho=musaengchae gamja-jjigae=gochujang-jjigae monaka=cookie pineapple-juice=mango-juice broccoli-doenjang=broccoli*1.8 haemul-deopbap=bulgogi-deopbap dubu-cutlet=donkatsu*.8 tsukune=tteokgalbi maze-soba=jajangmyeon choco-twist=bread gulbi=gajami padthai=jajangmyeon injeolmi-gwaja=cookie bibim-yachae=musaengchae*1.3 neutari-buchu=beoseot sausage-roll=bread*1.2 curry-tteokbokki=tteokbokki agwipo=jinmi sotteok-gangjeong=tteokbokki*1.1 chocolat-roll=cake aehobak-matsal=aehobak*1.2 kongnamul-matsal=kongnamul*1.2 pain-choco=bread*1.2 neutari-aehobak=beoseot buchu-changfen=mandu*.7 bungeo-ice=icecream*1.2 baek-sundae=sundae pyeonyuk=suyuk cream-curry-udong=udong*1.5 choco-bar=chocolate kongnamul-gyeoja=kongnamul*1.2 bubble-tea=milk corncheese-toast=toast ttangkong-ppang=bread mango-ade=ade moksal-yangnyeom=jeyuk dasima-mu=muguk*.6 chamnamul-mu=musaengchae clam-chowder=cream-soup jjajang-paengi=beoseot*1.4 kimchi-pizza-tangsuyuk=tangsuyuk*1.2 sherbet=icecream*.7 gul-dubu=gul-guk*1.1 bujigaengi=chwinamul
eomuk-kkochi=eomukbokkeum*1.2 myeongtae-pi=jinmi dangam-salad=fruit-salad kimchi-hambak=hamburg hotteok-ball=hotteok mac-cheese=spaghetti goguma-beombeok=gun-goguma
haemul-gyeongdan=donggeurang dalgogi-dubu=dubujorim*1.3 saeu-munamul=mu-namul*1.2 dak-daepa=dak-teriyaki gaeseong-mujjim=galbijjim*.7 rice-lentil=rice-bean ori-yeongeun=ori dakjorim=dak-teriyaki ori-danhobak=ori
donyuk-buchu=pork-yachae milktea=bubble-tea*.8 nurungji-juk=huinjuk kongnamul-kimchijuk=nakji-kimchijuk*.9 grape-pudding=fruit-pudding sujeonggwa=sikhye gochu-bugak=gimbugak bukeochae=jinmi*.8 dak-danhobak=dak-teriyaki
broccoli-matsal=broccoli*1.4 sundae-gangjeong=sundae saeu-oinamul=oi-bokkeum*1.2 kolrabi-mallaengi=mumallaengi eomuk-jeon=eomukbokkeum*1.3 dak-goguma=dak-teriyaki*1.2 ojingeo-ball=saeu-ball kongjulgi=goguma-julgi red-kiwi=kiwi
dallae-gim=gim-muchim gamja-bugak=gimbugak beoseot-sukhoe=neutari juksun-deulkkae=beoseot-deulkkae silpa-namul=spinach doraji-gangjeong=ueong-gangjeong tomato-soup=pumpkin-soup*.8 dalgogi-steak=gajami choco-pretzel=choco-twist
gochu-twigim=modum-twigim hobakseon=aehobak*1.5 yubu-jeongol=yubu-guk*1.5 jjajang-pasta=jajangmyeon grape-salad=fruit-salad kimchi-kalguksu=jang-kalguksu dasima-bap=rice-white egg-tortilla=quesadilla jogae-cheese=garibi
jjajang-jjolbokki=jjajang-tteokbokki oi-deulkkae=oimuchim*1.3 goguma-jeonggwa=goguma-jorim pyogo-gangjeong=beoseot-tangsu ori-kimchi=ori-bulgogi rose-jukkumi=jukkumi*1.2 blueberry-pie=pie bibim-udon=bibimguksu chadol-gui=la-galbi*.8
dwaeji-jjigae=gochujang-jjigae kimchi-janchi=janchiguksu uyuktangmyeon=gogi-guksu yubu-naengchae=samsaek-naengchae yangpa-cho=pachae maneuljjong-jinmi=jinmi chamchi-mu=fish-jorim*.8 strawberry-pudding=pudding jeonbok-jjim=jeonbok-gui
gochu-jangajji=yangpa-jangajji bungeo-tteok=tteok creamcheese-pie=pie jangeo-kkaseu=saengseon-kkaseu tamago-sando=sandwich somtam=samsaek-naengchae dak-gamjaguk=samgyetang*.8 matsal-gyeran=scramble baektae-bap=rice-bean
mogi-bokkeum=beoseot gam-muchim=gam-mallaengi beoseot-gui=saesongi corn-bingsu=icecream samchi-mayo=fish*1.3 tteok-dubuguk=tteokguk*.7 heart-gamja=hash-brown angbutter-tteok=chapssaltteok*1.2 haemul-deulkkae=beoseot-deulkkae*1.2
parae-almond=gimjaban*1.2 greenbean=broccoli*1.2 baengeopo=jwipo kkotjeon=hotteok*.6 pizza-toast=corncheese-toast curry-dubu=dubujorim danhobak-twigim=goguma-twigim yeongeun-saeujeon=aehobak-jeon*1.2 dak-jeon=yukjeon
kodari-siraegi=fish-jorim geonsaeu-dubuguk=dubu-saeujeot saeu-sukju=sukju-bokkeum*.7 ham-paprika=ham-gui*1.2 ori-deulkkae=oritang gajami-yuringi=yuringi buchu-yangbaechu=buchu-geotjeori gonyak-mechuri=jangjorim vienna-gratin=meatball-gratin
aehobak-dwaeji=gochujang-jjigae natto=kongjaban agedashi=dubu-gangjeong*.8 baechu-deulkkae=beoseot-deulkkae bukeo-cho=jinmi ssanghwacha=sikhye*.7 pork-gamja=gamjajorim*1.5
cheese-gamja=gamja-gratin root-bap=rice-mix gimgaru-bap=jumeokbap shabu-guk=shabu ice-bar=mango-bar tomato-oi-salad=salad donyuk-jjim=jeyuk chicken-taco=taco beoseot-eomuk=eomukbokkeum
dangmyeon-bokkeum=japchae pajangguk=gyeranguk buldak-myeon=udon-bokkeum gogi-mari=bulgogi cupbap=bibimbap choco-biscuit=cookie chaeso-jjim=baechu-jjim bulgogi-bake=sausage-roll yangbaechu-bokkeum=sukju-bokkeum
supreme-chicken=dakgangjeong cracker-chicken=ppuringkle dak-chaeso=dakgalbi samgak-gimbap=jumeokbap cream-tteok=chapssaltteok dalbam-latte=milktea algamja-gochujang=gamjajorim snow-mochi=chapssaltteok dak-tteok-gangjeong=dakgangjeong
bajirak-mu=mu-namul*1.1 creamcheese-pretzel=bagel ham-gamja=spam-gamja hongguk-bap=rice-white wanja-kkochi=meatball cheonggyeong-beoseot=cheonggyeongchae siryeal-saeu=saeu-twigim matsal-gyeoja=samsaek-naengchae choco-chewisty=donut
choco-boruppang=boruppang tomato-juice=abc-juice sotteok-pizza=sotteok*1.2 momguk=gomtang yeolmu-geotjeori=yeolmu saeu-tang=kkotgetang gogi-kkochi=sanjeok-kkochi modum-bugak=gimbugak chamchi-jjigae=kimchijjigae
broccoli-bacon=broccoli-matsal neutari-ssukgat=neutari-buchu mussam-mari=mussam oi-jangajji=yangpa-jangajji myeongran-jjigae=altang gyeran-ppang=bread*1.4 dakbal=dakgalbi buchu-deulkkae=buchu-gim marsh-croissant=croissant
jjondeuk-bread=bread ttabao=hoppang gimguk=sundubu-white eorinip-geotjeori=sangchu-geotjeori kimchi-chamchi=bokkeum-kimchi*1.4 beoljip-gamja=wedge pork-muguk=muguk danhobak-jorim=danhobak-jjim baedoraji-cha=yuja-tea
gamja-ball=smile-gamja beoseot-jangjorim=saesongi tigre=financier ojingeo-gangjeong=saengseon-gangjeong carrot-juice=abc-juice broccoli-beoseot=broccoli ori-deopbap=jeyuk-deopbap sigeumchi-dubu=dubu-muchim sora-ppang=choco-cornet
gopdoritang=dakbokkeum*1.1 modum-kimchi=kimchi buchu-namul=buchu-gim doraji-namul=doraji pizza-roll=snack-wrap putmaneul=pachae scone=muffin yangnyeom-galbi=moksal-yangnyeom mat-gamja=wedge
gold-medal=choco-ball taco-salad=nacho-salad jadu-ade=ade okonomi-katsu=donkatsu ori-salad=chicken-salad banana-salad=fruit-salad cheese-filling=chicken-tender aekmagi-cookie=cookie soboro-ppang=bread*1.2
saeu-dakgangjeong=dakgangjeong yeongeun-heugimja=yeongeun-yuja memilmuk=dotorimuk cheongsagwa-ade=ade siru-tteok=baekseolgi hobakip=kkaennip-ssam muneo-salad=saeu-salad
yeondubu-salad=salad*1.3 pork-chop=jeyuk chicory-yuja=sangchu-geotjeori*1.2 pineapple-salad=fruit-salad*.7 omija-pickle=pickle fish-chips=saengseon-kkaseu*1.4 jamaica-chicken=crispy-wing gogi-dubujorim=dubujorim*1.3 imreal=juice mango-sago=juice*1.5 goguma-cake=cake taco=snack-wrap*1.1
kimchi-deopbap=kimchirice*1.1 maje-deopbap=bulgogi-deopbap*1.05 cream-udon=spaghetti*1.1 blueberry-mu=pickle mu-pickle=pickle wellington-hambak=hamburg*1.4 blueberry-salad=salad nacho-salad=salad*1.5 greengrape-salad=salad beoseot-salad=salad mexican-salad=cabbage-salad*1.5 oi-tangtangi=oimuchim oreo-cake=cake mango-cake=cake redvelvet-cake=cake castella=cake*.85 cassava-chip=nacho winterberry-tea=ade*.4 vin-chaud=ade blue-lemonade=ade strawberry-juice=juice cheonggyul=juice buddeul-eomuk=eomukbokkeum gamja-eomuk=eomukbokkeum*.9 boomba-chicken=fried-chicken*1.4 godeungeo-kimchi=godeungeo-siraegi*1.2 yeongeun-gangjeong=yeongeun*1.8 gungchae-deulkkae=gungchae*1.3 ozi-cheese=wedge*1.6 tantan=jjamppong*1.1 dasima-guk=gamja-guk saeu-hobak-guk=saeu-doenjang*.6 gogi-guksu=janchiguksu*1.3 wantang=mandutguk*.5 donyuk-gangjeong=tangsuyuk pork-bbq=pokrib*1.1 jeungpyeon=kkultteok*.9 banhmi=sandwich*.9 kkaechalppang=donut boruppang=bread*1.1 flower-pie=pie fortune-cookie=cookie*.3 beoseot-jeon=buchimgae*.6 mara-budae=sausage*1.2 bunmoja-tteokbokki=tteokbokki*1.2`;
const HV = Object.fromEntries(HAND.split('\n').map(l => { const [k, ...v] = l.split(' '); return [k, v.map(Number)]; })), LV = Object.fromEntries(LIKE.split(/\s+/).map(x => { const [k, v] = x.split('='), [i, m] = v.split('*'); return [k, [i, +(m || 1)]]; }));

async function std() {
  const get = async u => { for (let i = 0; i < 5; i++) try { const r = await fetch(u, { headers: { 'User-Agent': 'Mozilla/5.0' }, signal: AbortSignal.timeout(50000) }); return await r.json(); } catch (e) { await new Promise(r => setTimeout(r, 2000)); } throw Error('못 받음'); };
  const h = await get('https://www.data.go.kr/download/columList.json?pk=15100070&ext=JSON'), q = [['publicDataPk', '15100070'], ...h.tableVO.colNmList.map(c => ['colNmList', c]), ['totalCount', h.totalCount], ['svcTableNm', h.tableVO.svcTableNm], ['perPage', 10000]];
  let L = []; for (let p = 1; p <= Math.ceil(h.totalCount / 10000); p++) L = L.concat(await get('https://www.data.go.kr/download/standard.json?' + new URLSearchParams([...q, ['page', p]]))); fs.writeFileSync(path.join(T, 'std.json'), JSON.stringify(L)); console.log('식약처 음식', L.length);
}
async function neis(per, weeks) {
  const S = J(path.join(R, 'media/meal/schools.json')), add = (d, n) => new Date(Date.UTC(+d.slice(0, 4), +d.slice(4, 6) - 1, +d.slice(6)) + n * 864e5).toISOString().slice(0, 10).replace(/-/g, ''), jobs = [], out = [];
  for (const w of weeks) for (const k of KS) { const L = S[k].slice(); for (let i = 0; i < per && L.length; i++) jobs.push([k, L.splice(Math.floor(Math.random() * L.length), 1)[0], w]); }
  let i = 0, bad = 0; await Promise.all(Array.from({ length: 8 }, async () => { while (i < jobs.length) { const [k, s, w] = jobs[i++]; try {
    const r = await (await fetch(`https://open.neis.go.kr/hub/mealServiceDietInfo?Type=json&ATPT_OFCDC_SC_CODE=${s.slice(0, 3)}&SD_SCHUL_CODE=${s.slice(3)}&MMEAL_SC_CODE=2&MLSV_FROM_YMD=${w}&MLSV_TO_YMD=${add(w, 4)}`, { signal: AbortSignal.timeout(15000) })).json();
    for (const x of r.mealServiceDietInfo?.[1]?.row || []) out.push(JSON.stringify({ k, w: s.slice(0, 3) + i, d: x.MLSV_YMD, m: x.DDISH_NM.split(/<br\s*\/?>/), c: parseFloat(x.CAL_INFO), t: (x.NTR_INFO || '').split(/<br\s*\/?>/).map(z => parseFloat(z.split(':')[1])) })); } catch (e) { bad++; } } }));
  fs.appendFileSync(path.join(T, 'neis.jsonl'), out.join('\n') + '\n'); console.log('끼', out.length, '실패', bad);
}
function build() {
  /* ① 식약처 자료를 우리 그림에 */
  const O = {}, E = {};
  for (const x of J(path.join(T, 'std.json'))) {
    const o = x.FOOD_ORIGIN_NM, g = /^초등/.test(o) ? 0 : /^중고등/.test(o) ? 1 : /^산업체/.test(o) ? 2 : /^외식\(재료/.test(o) ? 3 : /^가정식/.test(o) ? 4 : /^외식\(분석/.test(o) ? 5 : 9; if (g === 9 || g > 3 && /간편조리세트|피자|버거/.test(x.FOOD_NM)) continue;
    const z = parseFloat(x.FOOD_SIZE) || 0, nm = x.FOOD_NM.trim(), i = nm.indexOf('_'), b = i < 0 ? nm : nm.slice(0, i), s = i < 0 ? '' : nm.slice(i + 1).replace(/_/g, ' '), v = K.map(k => x[k] === '' || x[k] == null ? null : +x[k]);
    let id = '', how = 9; for (const [q, h] of i < 0 ? [[nm, 0]] : [[s + ' ' + b, 1], [s + b, 1], [b, 2]]) { const d = Meal.dish(q); if (d.pic && !(s && /김치|깍두기/.test(X[d.pic].name) && !/김치|깍두기/.test(b))) { id = d.pic; how = cl(q) === cl(X[id].name) ? -1 : h; break; } }
    const e = endOf(b); if (g < 2 && z && e) (E[e] = E[e] || []).push([g, z, v]); if (id) (O[id] = O[id] || []).push([how, g, z, v]);
  }
  const serve = L => K.map((_, j) => { const f = g => med(L.filter(x => x[1] === g && x[2]).map(x => x[3][j] == null ? null : x[3][j] * x[2] / 100)); const a = f(0); if (a != null) return a; const b = f(1); return b == null ? null : b * .8; });
  const EV = {}, EZ = {}; for (const e in E) { EV[e] = serve(E[e].map(x => [0, ...x])); EZ[e] = med(E[e].filter(x => x[0] === 0).map(x => x[1])) || med(E[e].map(x => x[1])) * .8; }
  const V = {}, how = {}, best = k => { const L = O[k]; if (!L) return null; const s = L.filter(x => x[1] < 2 && x[2]); if (!s.length) return null; const e = s.filter(x => x[0] < 0), q = s.filter(x => x[0] < 2); return serve(q.length ? [...q, ...e, ...e] : s); };   /* 이름이 꼭 같은 자료는 세 번 세어 가운데값 */
  for (const k in X) { if (HV[k]) { V[k] = HV[k]; how[k] = 2; } else if (!LV[k]) { const b = best(k); if (b && b[0]) { V[k] = b; how[k] = 1; } } }
  for (const k in LV) { if (!X[k]) { console.log('없는 그림', k); continue; } let [i, m] = LV[k]; if (LV[i]) { m *= LV[i][1]; i = LV[i][0]; } if (!V[i]) { console.log('비슷한 음식의 값이 없음', k, i); continue; } V[k] = V[i].map((x, j) => x == null ? null : x * (j > 3 ? Math.min(m, 1.25) : m)); how[k] = 3; }
  const slotMed = s => K.map((_, j) => med(Object.keys(V).filter(k => X[k].slot === s && how[k] === 1).map(k => V[k][j])));
  const SM = Object.fromEntries(SL.map(s => [s, s === 'snack' ? HV.fruit.map((_, j) => med(['cake', 'cookie', 'bread', 'waffle', 'donut', 'kkultteok', 'fruit'].map(k => HV[k][j]))) : s === 'drink' ? HV.juice : slotMed(s)]));
  for (const k in X) if (!V[k]) { const e = endOf(X[k].name), L = (O[k] || []).filter(x => x[1] < 6); if (L.length && EZ[e] && (X[k].slot || 'side') === 'side') { V[k] = K.map((_, j) => med(L.map(x => x[3][j] == null ? null : x[3][j] * EZ[e] / 100))); how[k] = 4; } else { V[k] = EV[e] && X[k].slot !== 'drink' ? EV[e] : SM[X[k].slot] || SM.side; how[k] = 5; } }
  for (const k in V) if (!HV[k]) V[k] = V[k].map((x, j) => x == null ? x : j === 5 ? Math.min(x, .45) : j === 6 ? Math.min(x, .32) : x);      /* 원자료에 가끔 있는 지나치게 큰 값 */
  /* 그림 없는 갈래(-무침 …) */
  const KN = { '-무침': '무침', '-볶음': '볶음', '-튀김': '튀김', '-국': '국', '-조림': '조림', '-샐러드': '샐러드', '-구이': '구이', '-밥': '밥', '-전': '전', '-덮밥': '덮밥', '-면': '국수', '-죽': '죽', '-찜': '찜', '-찌개': '찌개' }, G = {};
  for (const k in KN) G[k] = EV[KN[k]] || SM.side;
  Object.assign(G, { '-밥': V['rice-white'], '-간식': SM.snack, '-음료': HV.juice, '-과일': HV.fruit, '-아이스크림': HV.icecream, '-떡': HV.kkultteok, '-단무지': HV.danmuji, '-김치': V.kimchi, '-겉절이': V['baechu-geotjeori'], '-고기': V.bulgogi, '-채소볶음': V.aehobak, '-쌈': HV.sangchu, '-김': HV.gim, '-달걀': V['egg-fry'], '-말이': V.gyeranmari, '-그라탕': V['corn-cheese'], '-꼬치': HV.sotteok, '?': SM.side, '-소스': [20, 3.6, .6, .4, 5, .01, .01, 1, 5, .2, 160], '-그밖': K.map(() => 0) });
  const val = d => V[d.pic] || G[d.kind] || SM[d.slot] || SM.side, fill = v => v.map(x => x == null ? 0 : x);
  /* ② 실제 급식의 합계에 학교급 배율 맞추기(자리마다 하나씩, 영양소는 함께) */
  const F = [], AL = {}, NM = {}; for (const l of fs.readFileSync(path.join(T, 'neis.jsonl'), 'utf8').trim().split('\n')) { const r = JSON.parse(l); if (!(r.c > 150 && r.c < 2000) || r.t.length < 9 || r.t.some(x => !(x >= 0))) continue;
    const D = Meal.dips(Meal.parse(r.m)), z = SL.map(() => Array(10).fill(0)); for (const d of D) { if (d.opt === 'sub') continue; const w = d.opt ? .4 : 1, s = d.kind === '-소스' ? 2 : Math.max(0, SL.indexOf(d.slot || 'side')), v = fill(val(d)); for (let j = 0; j < 10; j++) z[s][j] += v[j] * w;
      if (d.slot && !d.or && !/\//.test(d.name)) { const o = NM[d.name] = NM[d.name] || { n: 0, c: {}, p: d.pic || d.kind || '', s: d.slot }; o.n++; d.al.forEach(c => { o.c[c] = (o.c[c] || 0) + 1; }); }
      if (!d.or && !/[&/]/.test(d.name) && d.pic && d.al.length) { const o = AL[d.pic] = AL[d.pic] || { n: 0, c: {} }; o.n++; d.al.forEach(c => { o.c[c] = (o.c[c] || 0) + 1; }); } }
    F.push({ k: r.k, w: r.w, d: r.d, y: [r.c, ...r.t.slice(0, 9)], z }); }
  const solve = (M, b) => { const n = b.length; M = M.map((r, i) => [...r, b[i]]); for (let i = 0; i < n; i++) { let p = i; for (let r = i + 1; r < n; r++) if (Math.abs(M[r][i]) > Math.abs(M[p][i])) p = r; [M[i], M[p]] = [M[p], M[i]]; for (let r = 0; r < n; r++) if (r !== i) { const f = M[r][i] / M[i][i]; for (let c = i; c <= n; c++) M[r][c] -= f * M[i][c]; } } return M.map((r, i) => r[n] / r[i]); };
  const train = F.filter((_, i) => i % 6), S = {}, N = {};
  for (const k of KS) { const L = train.filter(x => x.k === k), g0 = k === '초등학교' ? .9 : 1.1, M = SL.map(() => SL.map(() => 0)), b = SL.map(() => 0);     /* 열량·탄·단·지를 저마다의 크기로 나누어 함께 맞춤. 음료(한 팩)는 늘 1 */
    const m = [0, 1, 2, 3].map(j => med(L.map(x => x.y[j]))); for (const x of L) for (const j of [0, 1, 2, 3]) for (let p = 0; p < 4; p++) { b[p] += x.z[p][j] * (x.y[j] - x.z[4][j]) / m[j] ** 2; for (let q = 0; q < 4; q++) M[p][q] += x.z[p][j] * x.z[q][j] / m[j] ** 2; }
    const lam = M.slice(0, 4).map((r, i) => r[i]); for (let p = 0; p < 4; p++) { const h = .25 * Math.max(...lam) / 2; M[p][p] += h; b[p] += h * g0; } M[4][4] = 1; b[4] = 1; S[k] = solve(M, b).map(x => Math.round(x * 100) / 100);
    N[k] = KO.slice(0, 10).map((_, j) => { const r = med(L.map(x => x.y[j] / (x.z.reduce((s, v, i) => s + v[j] * S[k][i], 0) || 1))); return Math.round(r * 100) / 100; }); }      /* 영양소마다 남는 어긋남(비타민·칼슘은 학교 셈이 더 큼) */
  const pre = (x, j, n) => x.z.reduce((s, v, i) => s + v[j] * S[x.k][i], 0) * (n ? N[x.k][j] : 1), test = F.filter((_, i) => !(i % 6)), rep = {};
  for (const k of KS) { const L = test.filter(x => x.k === k); rep[k] = KO.slice(0, 10).map((_, j) => Math.round(med(L.map(x => Math.abs(pre(x, j, 1) / x.y[j] - 1))) * 100)); }
  const wk = {}; { let g = [], last = null; const flush = () => { if (g.length > 3) (wk[g[0].k] = wk[g[0].k] || []).push(Math.abs(g.reduce((s, x) => s + pre(x, 0, 1), 0) / g.reduce((s, x) => s + x.y[0], 0) - 1)); g = []; }; for (const x of F) { if (last && (last.w !== x.w || last.k !== x.k || !(+x.d > +last.d && +x.d - +last.d < 5))) flush(); g.push(x); last = x; } flush(); for (const k in wk) wk[k] = Math.round(med(wk[k]) * 100); }
  console.log('다섯 날 평균 열량이 어긋나는 정도(가운데값 %)', wk);
  console.log('실제 급식', F.length, '끼 · 배율', S, '\n영양소 어긋남', N, '\n하루 값이 어긋나는 정도(가운데값 %)', rep);
  /* 음식을 바꿨을 때의 열량 차이가 맞는 쪽인지: 튀김이 있는 날과 없는 날 */
  const out = {}, rd = (x, j) => x == null ? 0 : j === 5 || j === 6 ? Math.round(x * 100) / 100 : j === 0 || j === 4 || j === 8 || j === 10 ? Math.round(x) : Math.round(x * 10) / 10;
  for (const k in V) out[k] = V[k].map(rd); const al = {}; for (const k in AL) { const o = AL[k]; if (o.n < 4) continue; const L = Object.entries(o.c).map(([c, n]) => [+c, n / o.n]).filter(x => x[1] >= .3).sort((a, b) => a[0] - b[0]); al[k] = [L.filter(x => x[1] >= .6).map(x => x[0]), L.filter(x => x[1] < .6).map(x => x[0])]; }
  const J0 = { 설명: '음식마다 급식 한 몫(초등 크기)의 어림값. 학교급 배율은 자리(밥·국·반찬·간식·음료) 차례, 맞춤은 영양소마다 실제 급식과의 비. 알레르기는 [거의 늘 드는 것, 때때로 드는 것] 번호. tools/meal-nutri.js가 만듦', 출처: '식품의약품안전처 전국통합식품영양성분정보(음식) 표준데이터, 나이스 급식식단정보', 만든날: new Date(Date.now() + 9 * 36e5).toISOString().slice(0, 10), 칸: KO, 배율: S, 맞춤: N, 어긋남: rep, 다섯날어긋남: wk, 음식: out, 갈래: Object.fromEntries(Object.entries(G).map(([k, v]) => [k, v.map(rd)])), 알레르기: al, 어림: Object.fromEntries(Object.entries(how).filter(x => x[1] > 3).map(x => [x[0], 1])) };
  /* 음식 이름을 칠 때 뜨는 목록: 실제 급식에 네 번 넘게 적힌 이름 [이름, 번, 알레르기, 그림이나 갈래, 자리] */
  const NL = Object.entries(NM).filter(([n, o]) => o.n >= 4 && n.length < 19 && /^[가-힣a-zA-Z0-9 &/]+$/.test(n)).sort((a, b) => b[1].n - a[1].n).map(([n, o]) => [n, o.n, Object.entries(o.c).filter(x => x[1] / o.n >= .5).map(x => +x[0]).sort((a, b) => a - b).join('.'), o.p, SL.indexOf(o.s)]);
  fs.writeFileSync(path.join(R, 'media/meal/names.json'), JSON.stringify(NL).replace(/\],\[/g, '],\n[')); console.log('이름', NL.length, Math.round(fs.statSync(path.join(R, 'media/meal/names.json')).size / 1024) + 'KB');
  const f = path.join(R, 'media/meal/nutri.json'); fs.writeFileSync(f, JSON.stringify(J0).replace(/,"(음식|갈래|알레르기|어림|배율|맞춤|어긋남|출처|칸|만든날)":/g, ',\n"$1":').replace(/\],"/g, '],\n"')); const c = Object.values(how).reduce((s, x) => (s[x] = (s[x] || 0) + 1, s), {}); console.log('음식', Object.keys(out).length, '값의 출처(1 급식 자료 2 성분표 3 비슷한 음식 4 다른 자료 5 끝말)', c, '알레르기', Object.keys(al).length, Math.round(fs.statSync(f).size / 1024) + 'KB');
}
(async () => { if (A[0] === '--std') await std(); else if (A[0] === '--neis') await neis(+A[1] || 60, A.slice(2)); else build(); })();
