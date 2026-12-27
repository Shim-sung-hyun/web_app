/* 차름 공통 모듈: 급식표 읽기(mealTable) — 원본은 common/mealTable.js. 앱 안의 <script id="mealTable">는 tools/sync-modules.py가 복사해 넣은 것이라 손으로 고치지 않는다.
   쓰는 곳: 016/today-meal.html(오늘 뭐먹?), 016/meal-plan.html(영양사용). tools/meal-*.js도 today-meal.html 안의 이 칸을 읽음 */
/* 급식표의 요리 이름 풀기 — 나이스가 주는 글("쇠고기미역국 (5.6.16)")을 이름·그림·자리로 */
const Meal = (() => {
  let RULES = [], PICS = {}, ENDS = [], PAIRS = [], SPELL = [], SAME = new Map();
  const NEG = {'-죽':'soup','-국':'soup','-찌개':'soup','-덮밥':'rice','-밥':'rice','-면':'rice','-음료':'drink','-아이스크림':'snack','-간식':'snack','-과일':'snack','-떡':'snack','-소스':'','-그밖':''};
  const ONE = new Set(['gimbap','friedrice','bibimbap','curry','jajangmyeon','spaghetti','jumeokbap','kimchirice','omurice','mayo-deopbap','bulgogi-deopbap','bibimguksu','jjolmyeon','deulgireum-makguksu','udon-bokkeum','bibim-udon','jjajang-pasta','buldak-myeon','bibim-kalguksu','jjamjja','pasta-cream','pasta-oil','lasagna','yubu-chobap','chammayo','mapa-deopbap','jeyuk-deopbap','jangeo-deopbap','jjajang-bap','hayashi','paella','-면','-덮밥']);   /* 밥 대신 먹는 한 그릇 */
  const NOODLE = new Set(['spaghetti','jajangmyeon','bibimguksu','jjolmyeon','deulgireum-makguksu','udon-bokkeum','bibim-udon','jjajang-pasta','buldak-myeon','bibim-kalguksu','jjamjja','pasta-cream','pasta-oil','lasagna','-면']);   /* 국물 없는 국수: 이것이 주식인 날은 밥 칸에 */
  const BROTH = new Set(['janchiguksu','udong','jjamppong','ramen','ssalguksu','kalguksu','soba','naengmyeon','kimchi-guksu']);   /* 국물 있는 국수: 국그릇에 */
  const SOUPY = /(?:칼국수|잔치국수|온소바|온국수|온모밀|온?메밀국수|쌀국수|고기국수|물국수|멸치국수|장국수|어묵국수|닭국수|콩국수|우동|짬뽕|라멘|라면|온면|냉면|소바|국수전골)$/, DRY = /볶음|비빔|크림|까르보|로제|투움바|쟁반|무침|야[끼키]|카레|짜장|자장|간장|들기름|마제|막국수|샐러드|판모밀|자루/;   /* 그림이 없는 면은 이름을 보고 국그릇에 */
  const SMALL = /밥\s*[-(]?\s*(?:小|1\/2|½)|(?:미니|작은|꼬마|소량|조금|적은|한입|곁들[가-힣]{0,2})\s?[가-힣]{0,6}밥|밥\s*\(\s*(?:소량|미니|작은|조금|적게|적은|소|곁들)[가-힣]{0,3}\s*\)/;   /* 국수에 딸려 나온 밥 */
  const BOWL = new Set(['janchiguksu','hobakjuk','yachaejuk','cream-soup','patjuk','udong','jjamppong','ramen','ssalguksu','kalguksu','soba','naengmyeon','kimchi-guksu','dakjuk','jeonbokjuk','broccoli-soup','corn-soup','pumpkin-soup']);   /* 국이 따로 있으면 식판 옆에 두는 면·죽 */
  const KIM = ['kimchi','kkakdugi','chonggak','yeolmu','baekkimchi','-흰김치','pakimchi','oisobagi','bokkeum-kimchi','buchu-geotjeori','sangchu-geotjeori'];   /* 김치 자리에 놓는 차례 */
  /* 반찬이 세 칸을 넘을 때: 김·쌈·장아찌처럼 곁들이는 것이 맨 먼저 식판 밖으로(2026-12-23 선생님), 그다음 두 번째 김치. 그래도 넘치면 으뜸 반찬(고기·생선) 하나와 나물·무침·조림 하나를 남김 */
  const LIGHT = new Set(['gim', 'gimjaban', 'sangchu', 'yangbaechu', 'mussam', '-쌈', '-김', 'danmuji', 'pickle', '-단무지']), BIT = /^(?:김류|쌈|쌈코너|피클|스틱채소)$/;
  const TOP = /불고기|갈비|제육|[까가]스$|카츠|커틀|스테이크|함박|탕수|깐풍|유린기|꿔바로우|닭|치킨|장각|윙|수육|보쌈$|족발|훈제|삼겹|목살|폭립|폭찹|맥적|바[베비]큐|주물럭|두루치기|오리(?!엔)|고등어|갈치|삼치|꽁치|가자미|조기|굴비|연어|임연수|볼락|생선|장어|돼지|돈육|차슈|고기|마호크/;
  const MID = /강정|너겟|동그랑땡|완자|미트볼|소시지|비엔나|베이컨|햄|동태|코다리|명태|오징어|낙지|주꾸미|쭈꾸미|새우|순대/, TRIM = /멸치|진미|쥐포|건새우|어묵|북어채|명엽|명태[피채]|아귀채|황태채|오징어채|일미|장조림|샐러드|나물|무침|숙회|생채|냉채$|전$|전병|만두|볶이|떡볶|메추리|잡채|스파게티|파스타|면$|우동$|회오리|춘권|빵|피자|버거|계란|달걀|자반$|(?:^|[^튀])김$|햄$|찌개|국$|(?:연근|두부|버섯|떡|고구마|감자|만두|유부|콩|호박)[가-힣]*강정|(?:^|[^야])채볶음/;
  const PLATE = /(?:버거|샌드위치|샌드|토스트|몬테크리스토|핫도그|핫타고|피자|브리또|부리또|또[띠티]아|또띠야|퀘사디아|타코|떡볶이)$/;      /* 밥이 없는 날 밥 칸에 놓을 것 */
  /* 이름 끝에서 크게 보일 말(앞말은 작게) */
  const HEAD = /^(.+?)[&·,\s]*((?:잡곡|비빔|볶음|주먹|덮|김|초|콩나물|흑미)?밥|카레라이스|(?:미역|된장|콩나물|뭇|무|떡|만둣|만두|어묵|김치|김칫|장|북엇|북어|배추|시금치)국|(?:김치|된장|순두부|부대|고추장|비지|청국장)찌개|육개장|(?:갈비|설렁|삼계|감자|매운|곰|해물)탕|칼국수|쌀국수|국수|우동|스파게티|파스타|떡볶이|잡채|불고기|떡갈비|(?:함박)?스테이크|돈가스|돈까스|닭갈비|찜닭|닭강정|탕수육|치킨|(?:계란|달걀)(?:말이|찜)|(?:두부|감자|메추리알|장|연근|우엉|데리야끼)조림|(?:멸치|어묵|제육|오징어|감자|진미채)볶음|나물(?:무침)?|김치|깍두기|겉절이|샐러드|만두|피자|케이크|케익|요구르트|요거트|우유|주스|쥬스|아이스크림)$/;
  const SAUCE = /^(.+?)(?:\s*[-&/,+.* ]\s*|[과와]\s+)([가-힣]*(?:소스|드레싱|양념장?|쌈장|고추장|초장|간장|잼|케찹|케첩|머스터드|머스타드|시럽|데라그라|데미(?:글라|그라)?스?))$/;
  const DAY = /[/\-*~\s]*[가-힣\s]*(?:(?:^|[^투가-힣]|[가-힣]*[^투])데이|국\s?없는\s?날|(?:문화|재료|급식|채식|채소|곡물|여행|생일)의\s?날)(?![가-힣]*(?:지|넛|터디))["'’)\]-]*\s*[-:~]?\s*/g;   /* '채밌데이', '전통식문화의 날' 같은 알림 */
  function clean(x) {
    x = x.replace(/<[^>]*>/g, '').replace(/일회용(?=\s*(?:\(|$))/, '').replace(/\s*⮡.*$/, '').replace(/\*\s?(?:혜송|송|중식|석식|조식|일식|H|K)[\s*]*(?=\(|$)/, '').replace(/[-_(\s]*\d{1,2}월\s*$/, '').replace(/[\s(-]*\d{2,4}년(?:산|도)?\)?\s*$/, '').replace(/(?:\s|-)*\d\/\d+\s*(?:조각|쪽|개)?\s*(?=\(|$)/, '').replace(/^[^가-힣]*(?:알레르기\s?대체식?|(?:자율\/)?대체식|선택\s?\d?)\s*[):]\s*/, '').replace(/^[^가-힣]*추가\s*[:/]\s*/, '').replace(/^[^가-힣]*(?:오전|오후|아침|점심|저녁)\s*-\s*/, '').replace(/_[A-Za-z]{1,2}(?=\s*(\(|$))/, '').replace(/\)\s*[가-힣]?(?:자율|선택|택\s?1)\s*$/, ')').replace(/(\((?:자율|셀프|선택)\))[가-힣]$/, '$1').replace(/\s*-\s*난류.*$/, '').replace(/^[^가-힣]*선택\s+(?=[가-힣])/, '').replace(/^\s*(?:[가-힣]{1,3}\)|[a-z](?=[가-힣]))\s*/, '').replace(/\([^)]*\)|\[[^\]]*\]|\{[^}]*\}/g, '').trim().replace(/^(초|중|고|유|초등|중등|고등)\s?-\s?(?=[가-힣])/, '').replace(/\s?-\s?(초|중|고|유|예|남고|여고|남중|여중|[A-Z]{1,2})$/, '').replace(/^\s*1\/2/, '').replace(/[-:]?\s*(\d+\s*(g|G|ml|개)|[\d.\s]+)$/, '');
    x = x.replace(/^(.{2,}?)\s*[(\[{][^()\[\]{}]*$/, '$1').replace(DAY, '').replace(/^\s*(?:지역|제철|오늘의)?\s*과일\s*[_:!]+\s*(?=[가-힣])/, '').replace(/^[^가-힣a-zA-Z0-9]+|[^가-힣a-zA-Z0-9]+$/g, '').replace(/([가-힣])\s?[a-zA-Z]{1,2}$/, '$1').replace(/^자율(?:선택)?\s*[-:]\s*/, '').replace(/[-:\s/]*(자율배식|자율|희망자만|세종지원)$/, '').replace(/(?:\s+(?:선택|택\s?1?)|\s*-\s*감)$/, '').replace(/([가-힣]{2}죽)보조$/, '$1').replace(/^세종지원\s*/, '').replace(/[*★☆♥♡#@+~^]/g, ' ');
    x = x.replace(/([가-힣]{2})\s?한\s?그릇$/, '$1').replace(/(김밥|주먹밥)\s?(?:반\s?줄|한\s?줄|셀프\s?부식|\d?\s?-\s?석식|개화)$/, '$1').replace(/((?:김치|깍두기|겉절이|[석섞]박지))\s*[-&]?\s*(?:영양량?|완성?품?|완제품?|제조|배식용?|숙성)$/, '$1');
    return x.replace(/^[^가-힣]*선택\)\s*/, '').replace(/\/[가-힣]?$/, '').replace(/\s+/g, ' ').replace(/^[^가-힣a-zA-Z0-9]+|[^가-힣a-zA-Z0-9]+$/g, '');
  }
  /* 이름의 끝말(…국·…구이·…생채)로 갈래를 정하고, 그 갈래에 쓸 수 있는 그림만 붙임(match.json의 ends). 맞는 그림이 없으면 다른 그림을 끌어오지 않고 글씨로 */
  const end = n => ENDS.find(e => e.re.test(n)), slotOf = k => k in NEG ? NEG[k] : k[0] === '-' ? 'side' : (PICS[k] || {}).slot || 'side';
  const has = k => k[0] === '-' || !!PICS[k];                              /* 규칙은 있는데 그림이 아직 오지 않은 음식은 글씨로 */
  function look(q) {
    const e = end(q); for (const [k, re] of RULES) if (re.test(q) && (!e || (k[0] === '-' ? k === e.kind : !PICS[k] || e.ok.has(k)))) return has(k) ? k : e ? e.kind : null;
    return e ? e.kind : null;
  }
  const RAW = /^(과일|감자|고구마|소시지|두부|달걀|채류|채소|어묵)$/, TASTE = /^(?:우리밀|미니|한입|통)*(녹차|초코|말차|커피|모카|카라멜|크림|팥|단팥|슈크림|커스터드|생크림|치즈)$/;           /* 앞말이 재료뿐이면('단호박&고구마튀김') 통째로 보고, 요리면('떡갈비&파채무침') 앞 음식만 봄 */
  const twin = x => x.replace(/쇠고기/g, '소고기').replace(/계란/g, '달걀');
  let KNOWN = new Map();                                                 /* 한 번 읽은 이름은 다시 규칙을 훑지 않음 */
  const find = n => { let k = KNOWN.get(n); if (k === undefined) KNOWN.set(n, k = seek(n)); return k; };
  function seek(n) {
    const n0 = n.replace(/[^가-힣a-zA-Z&/,]/g, ''); n = SPELL.reduce((x, [re, to]) => x.replace(re, to), n0); const same = SAME.get(twin(n0)) || SAME.get(twin(n)); if (same && has(same)) return same;   /* 같은 음식인데 이름만 다른 것(match.json의 same)은 규칙보다 먼저 */
    const p = n.split(/[&/,]/).filter(Boolean);   /* 급식표에 다르게 적힌 말(쁘링클·짬봉·모밀)은 그림을 찾을 때만 바로잡음 */
    if (p.length < 2) {                                                      /* '간장닭갈비구이와상추쌈'은 앞 음식으로 */
      const w = /[가-힣]{2}[와과](?!플|사비|인|퍼|일|자|메기|즙)[가-힣]{2}/.test(n) && n.match(/^([가-힣]{2,}?)(?:와|과)([가-힣]{2,})$/), x = w && end(w[1]); if (x && !RAW.test(x.name) && end(w[2]) && !PAIRS.some(y => y[1].test(n))) return look(w[1]);
      const y = PAIRS.find(y => w && y[1].test(n)); return y && has(y[0]) ? y[0] : p.length ? look(n) : null;
    }
    const pair = PAIRS.find(x => x[1].test(n)); if (pair) return has(pair[0]) ? pair[0] : (end(n) || {}).kind || null;
    const a = end(p[0]), b = end(p[p.length - 1]); let t = null;
    for (const q of a && !TASTE.test(p[0]) && (!RAW.test(a.name) || b && RAW.test(b.name)) ? [p[0]] : [n, ...p]) { const k = look(q); if (k && k[0] !== '-') return k; t = t || k; }
    return t;
  }
  function dish(name) {
    const k = find(name), pic = k && k[0] !== '-' ? k : null, own = pic && (PICS[pic] || {}).name || '';
    let h = name.match(HEAD);
    const at = own ? name.lastIndexOf(own) : -1;
    if (at >= 0 && (name.endsWith(own) || h && h[1].length > at)) h = [name, name.slice(0, at), name.slice(at)];   /* 그림 이름이 그대로 들어 있으면 그 이름을 크게(친환경 + 보리밥), 한가운데서 나누지 않음(숙주나물무침) */
    else if (h && /^(밥|김치)$/.test(h[2]) && !['rice-white', 'rice-mix', 'kimchi'].includes(pic)) h = null;   /* 차조밥·갓김치처럼 그림이 따로 있으면 나누지 않음 */
    if (h && h[2] === '국수' && /.막$/.test(h[1])) h = [name, h[1].slice(0, -1), '막국수'];
    const cut = h && h[1].trim().length > 1;                                 /* 한 글자 앞말(무밥·백김치)은 나누지 않음 */
    return { name, pre: cut ? h[1].trim() : '', head: cut ? h[2] : name, pic, kind: k, slot: k === '-면' && SOUPY.test(name.replace(/&.*$/, '')) && !DRY.test(name) ? 'soup' : k ? slotOf(k) : 'side' };
  }
  /* 알레르기 번호(1~19): '(5.6.13)'이나 끝에 붙은 '5.6.13.'. 이름 뒤 '(2)'·'(80)' 같은 것은 번호 묶음이 따로 있으면 세지 않음 */
  function codes(x) {
    const g = [...x.replace(/<[^>]*>/g, '').matchAll(/\(([\d\s.,·]+)(?:\)|$)/g)].map(m => m[1].match(/\d+/g) || []), o = [];
    g.forEach((a, i) => { if (a.length > 1 || i === g.length - 1) o.push(...a); });
    const m = x.match(/(?:^|[^\d.(])((?:\d{1,2}\s*[.,]\s*)+\d{0,2})\s*$/); if (m) o.push(...m[1].match(/\d+/g));
    return [...new Set(o.map(Number))].filter(n => n > 0 && n < 20).sort((a, b) => a - b);
  }
  /* ── 한 줄에 적힌 표시: 자율(먹고 싶은 사람만) free · 대체식(대신 먹는 것) sub · 선택(고르기) pick. '(다대기자율)'·'(맛선택: …)'처럼 곁들임이나 맛을 고르는 말은 세지 않음 ── */
  function mark(x, rice) {
    if (/\([^)]*[&/,:][^)]*(?:선택\s*\)|\)[^&/,(]*선택[^가-힣]*$)|\([^)]*맛\s?선택|\d가지\s?맛/.test(x) && !/자율|대체/.test(x)) return '';
    if (/대체\s?[식밥]|\(대체\)|알레르기|알러지|제거식|(?:^|[^간])편식|죽식/.test(x) && !/국\s?대체|대체육|유발/.test(x)) return 'sub';
    if (/자율\s?-?선택/.test(x)) return 'pick';
    if (/(?:자율|자울)(?:\s?배식|국)?\s*[*)\s]*$|\((?:[가-힣\d]{0,4}[.\s-])?(?:학생)?자율(?:배식|국)?\s*[*)]|[/)-]\s?자율|^[^가-힣]*(?:\d+%?)?자율|\(희망(?:급식|자만?)?\)|희망자|^[^가-힣]*희망(?!\s?(?:메뉴|식단|찬|의))|사전\s?신청|필요한\s?사람|원하는\s?사람|^[^가-힣]*추가|\(추가\)|추가밥|-추가|\(셀프\)|셀프\s?(?:[쌀흰]|공기)?밥|(?:쌈|쌈채소|셀프|자율|샐러드|채소|야채)\s?(?:코너|바(?![가-힣]))/.test(x) && !/(?:다대기|고수|소스|양념|치즈|토핑)\s?자율/.test(x)) return !rice && /\(\s?(?:자율|추가)밥\)/.test(x) ? '' : 'free';
    if (rice && /보조/.test(x)) return 'free';
    return /\(\s*(?:[가-힣]{1,3}[.\s])?선택(?:식|배식|사항|급식)?\s*\)|^[^가-힣]*선택(?:식단?|\s?\d)?\s*[)\]:]|[-\s)]선택[^가-힣]*$|\(선택급식\)/.test(x) ? 'pick' : '';
  }
  const bare = n => n.replace(/[^가-힣a-zA-Z]/g, ''), endOf = n => (end(bare(n)) || {}).name || '', rawish = n => TASTE.test(n) || RAWFOOD.test(n) || !endOf(n) || RAW.test(endOf(n));
  const RAWFOOD = /^(?:동태|명태|생태|북어|황태|코다리|대구|아귀|고등어|갈치|꽁치|삼치|연어|참치|오징어|낙지|문어|주꾸미|쭈꾸미|새우|건새우|게살|꽃게|조개|바지락|홍합|굴|미역|다시마|김|콩|두부|순두부|유부|소고기|쇠고기|돼지고기|닭고기|오리고기|라이스|옥수수|단호박|버섯)$/;
  const KIMCHI = /(김치류?|깍두기|겉절이|[석섞]박지|동치미|소박이)$/;
  /* 요리가 아닌 줄: 김치 담그는 날·행사 */
  const EVENT = /^(?:.*(?:담그(?:는\s?날|기).*|고사(?:\s?[화파]이팅)?|매화제|체험\s?활동|희망\s?(?:메뉴|식단)|추천\s?메뉴)|(?:배추|총각|파|갓|열무|무|소파|알타리|나박|동치미)*\s?(?:김치|깍[두뚜]기|동치미)[^,/&(]*(?:담기|담[금굼]|발주)[^(]*|담금|절기\s?음식|동지|(?:메리\s?)?크리스마스|(?:기타|급식)?\s?양념류|다시용|고명|(?:셀프|대체식)\s?(?:코너|바)|자율\s?배식)$/;
  /* 두루 이르는 말 뒤 괄호에 진짜 이름이 있으면 그 이름으로: 과일(딸기) → 딸기, 김치(깍두기) → 깍두기, 포도(크림슨) → 크림슨 포도 */
  const GEN = /^(?:제철|계절|오늘의|친환경|생|모[듬둠]|신선한|국내산|국산|우리|후식|혼합|유기농|무농약|\s)*(?:과일|김치류?|김치거리|후식|간식|디저트|음료|죽|떡|빵|케이크|나물|쌈|국|찌개|스프|전|아이스크림|요구르트|요거트|주스|쥬스|파이|도[넛너]츠?|귤|감귤|밀감|오렌지|감|포도|청포도|토마토|키위)$/;
  const GRAPE = /^(?:크림슨|레드글로브|블랙사파이어|씨\s?없는(?:\s?적?포도)?|적|적색|붉은|머루|거봉|샤인머스[캣켓](?:포도)?|샤인|청포도)$/, HOW = /^(?:간장|고추장|분모자|매콤|매운맛?|로제|카레|마라|데리야끼)(?=소스$|맛$|양념$|$)/;
  function inner(r) {
    const m = r.match(/^([^([{]*[가-힣][^([{]*)[([{]\s*([가-힣][^)\]}]*?)\s*[)\]}]/); if (!m || /선택|자율|대체|희망|추가|보조|급식/.test(m[2])) return r;
    const a = clean(m[1]), b = m[2].split(/\s*[,/]\s*/).map(clean).filter(Boolean).join('/'), rest = r.slice(m[0].length); if (!a || !b || a === b || ROLE.test(b) || /^(?:생|제철|계절|조각|친환경)*과일류?$|^(?:후식|간식|디저트|음료|김치류?|나물류?|쌈류?|채소|야채)$/.test(b)) return r;
    if (/^(?:과일|과채|혼합|에너지|어린이|유기농|친환경)*음료수?$/.test(a) && find(b) && dish(b).slot !== 'drink' && !/[,/&]/.test(b)) return b + ' 음료' + rest;
    if (/포도$/.test(a) && GRAPE.test(b)) return (/포도$|샤인|거봉/.test(b) ? b.replace(/^샤인$/, '샤인머스캣') : b.replace(/^(?:적|적색|붉은)$/, '적') + (/^(?:적|적색|붉은)$/.test(b) ? '포도' : ' 포도')) + rest;
    if (GEN.test(a) && find(b)) {
      if (endOf(a) === '쌈' && find(b)[0] === '-') return r;
      const L = b.split(/\s*[,/]\s*/), x = endOf(a), k = q => KIMCHI.test(q) ? '김치' : endOf(q); if (/^(?:후식|간식|디저트|음료)$/.test(a) ? L.every(find) : L.every(q => k(q) === (KIMCHI.test(a) ? '김치' : x))) return (L.length < 2 || KIMCHI.test(a)) ? L.join('/') + rest : r;
    }
    const h = b.match(HOW); if (h && !a.includes(h[0]) && /(?:불고기|강정|갈비|찜|찜닭|떡볶이|치킨|볶음|구이|닭갈비|주물럭|두루치기|조림|덮밥|비빔밥|탕수육?)$/.test(a) && !/(?:소스|드레싱|양념)$/.test(b)) return h[0].replace(/^매운맛$/, '매운') + ' ' + m[1] + rest;
    return r;
  }
  /* 한 줄에 여러 이름: 자리(밥·국·간식·음료)가 다르면 따로 / 같은 갈래를 빗금으로 이었으면 둘 중 고르기(or) / 곁들임('오리훈제/무쌈')이면 앞 음식 하나로 */
  const BOTH = /^(?:과일|나물|무침|생채|쌈|전|튀김|피클|샐러드|만두|김류|스틱채소|채소|소스|냉채|말이|두부|달걀|감자|소시지)$/, ROLE = /^(?:육즙|부찬|주찬|주식|부식|반찬|후식|생과|판|반제|완제|수제|한입|혼합|소스포함|상하|찍먹|직화|제티|데리야끼|뿌링|시즈닝|파슬리|대체식코너|추가|선택|소량|미니)$/;
  const TAIL = /(?:김치|주스|쥬스|우유|음료|짬뽕|붕어빵|찐빵|호빵|요구르트|요거트|아이스크림|마카롱|롤케이크|롤케익)$/, LEAF = /^(?:배추|총각|알타리|열무|깻잎|갓|쪽?파|부추|오이|고들빼기|무|백|봄동|얼갈이|나박|맛|포기|무말랭이)$/;
  const WITH = /(?:사리|당면|소면|치면|치즈|후리[카가]케|^라이스|^[짜자]장|^난|꽃빵|옹심이|새알심?|^꽃잎?떡|^치즈떡|^마시멜로우?|^누룽지|^유부|^순두부)$/;                                 /* 늘 앞 음식에 딸리는 것 */
  const LOOSE = /^(?:(?:중화|옥수수|뉴진|쌀|생|우동|라|칼국수|파스타|메밀)?면|우동|쌀국수|칼국수|국수)$/, with2 = (x, y) => WITH.test(bare(y.name)) || LOOSE.test(bare(y.name)) && (x.slot === 'soup' || /(?:갈비|볶음|찜|찜닭|두루치기|불고기|전골|샤브샤브|구이|치킨|바베큐|스테이크)$/.test(bare(x.name)));      /* '나가사끼짬뽕/우동', '닭갈비&우동' */
  const group = d => KIMCHI.test(d.name) ? '김치' : NOODLE.has(d.pic || d.kind) ? '면' : d.slot === 'rice' ? '밥' : /죽$/.test(bare(d.name)) ? '죽' : d.slot === 'soup' ? '국' : d.slot === 'drink' ? '음료' : endOf(d.name) || d.kind;
  function names(n, pick, must) {   /* 이름 글 하나 → [[이름, 고를 다른 이름들], …] */
    n = n.replace(/^(?:우유|음료|주스|과일|김치|후식|간식|디저트)\d*\s*-\s*(?=.*[/&,])/, '').replace(/^([가-힣\s]*찜닭)\s*[&/,]\s*[가-힣]{0,3}분모자(?:당면|사리)?$/, '분모자 $1');
    if (/[가-힣]\s*[-–]\s*[가-힣]/.test(n) && !/[&/,]/.test(n)) {            /* '과일-사과' → 사과, '콩나물무침-지' → 콩나물무침, '쇠고기뭇국-숙주나물' → 둘 */
      const p = n.split(/\s*[-–]\s*/).filter(x => /[가-힣]/.test(x)), a = endOf(p[0]), b = p.slice(1).find(x => endOf(x) && !/용$/.test(x));
      if (PAIRS.some(x => x[1].test(p.join('&').replace(/[^가-힣a-zA-Z&]/g, '')))) return [[p.join('&')]];
      if (a && !GEN.test(p[0])) return b && (KIMCHI.test(b) && !KIMCHI.test(p[0]) || /^(?:국|찌개|탕|떡국)$/.test(a) && /^(?:나물|무침|볶음|조림|생채)$/.test(endOf(b))) ? [[p[0]], [b]] : [[p[0]]];
      if (b && (GEN.test(p[0]) || /[가-힣]{2}/.test(p[0]))) return [[b]]; if (a) return [[p[0]]];
    }
    { const m = n.match(/^([가-힣\s]*(?:요거트|요구르트|요거타임|아이스크림|주스|에이드|우유))\s*-\s*[가-힣]+(?:[/,&][가-힣]+)+$/); if (m) return [[m[1]]]; }
    const seps = [], p0 = []; n.split(/([&/,])/).forEach((x, i) => { if (i % 2) { seps.push(x); return; } x = clean(x); p0.push([x, seps[seps.length - 1] || '']); });
    let q = p0.filter(([x]) => (/[가-힣a-zA-Z]{2}/.test(x) || /^[귤배감김밥떡빵묵전쌈회죽국면난윙무]$/.test(x))); if (q.some(([x]) => !ROLE.test(x))) q = q.filter(([x]) => !ROLE.test(x)); if (q.length === 2 && /^(?:작은|적은|소량|미니)밥$/.test(q[1][0]) && /밥$/.test(q[0][0])) q.pop(); let p = q.map(x => x[0]); if (p.length < 2) return [[p[0] || n]];
    const last = p[p.length - 1], t = (last.match(TAIL) || [])[0];
    if (t && (t === '김치' || pick || must || q.some(x => x[1] === '/'))) p = p.map((x, i) => i < p.length - 1 && !x.endsWith(t) && (t === '김치' ? LEAF.test(x) : rawish(x) && x.length < 6) && find(x + t) ? x + t : x);   /* '배추/총각김치' → 배추김치, 총각김치 */
    if (p.length === 2 && /^(?:작은|적은|소량|미니|추가)[가-힣]{0,3}밥$/.test(p[0]) && /^(?:김가루|후리[카가]케|김자반|조미김)$/.test(p[1])) return [[p.join('&')]];
    const D = p.map(x => dish(x)), a = endOf(p[0]), sep = i => q[i][1], slash = q.some(x => x[1] === '/');
    if (must && slash && D.every(d => d.kind && d.kind !== '-소스')) return [[p[0], p.slice(1)]];
    if (sep(1) === ',' && a && !RAW.test(a) && !/쌈|채소/.test(a) && !p.slice(1).some(x => !rawish(x) && !/^(?:수육|떡)$/.test(endOf(x)))) return [[p.slice(1).filter(x => !/^(?:오렌탈|육즙)$/.test(x)).concat(p[0]).join(' ')]];   /* '된장국,겨울초' → 겨울초 된장국 */
    if (PAIRS.some(x => x[1].test(n.replace(/[^가-힣a-zA-Z&/,]/g, '')))) return [[p.join('&')]];
    if (p.length === 2 && p.every(x => KIMCHI.test(x) && !/볶/.test(x))) return [[p[0], p.slice(1)]];
    if (!slash && !pick && rawish(p[0]) && !rawish(last) && !KIMCHI.test(last) && D.every(d => d.slot !== 'soup')) return [[p.join('&')]];                 /* '고구마&치즈돈가스'·'초코&딸기라떼'는 한 이름 */
    if (slash && !pick && D.length === 2 && /덮밥$/.test(p[0]) && /밥$/.test(p[1]) && !/덮밥$/.test(p[1])) return [[p[0]]];
    if (sep(1) === ',' && RAWFOOD.test(p[0]) && D[D.length - 1].slot === 'soup') return [[p.join('&')]];
    const g = D.map(group); if ((slash || pick) && D.every(d => d.slot && d.kind) && !D.slice(1).some(d => with2(D[0], d)) && g.every(x => x === g[0]) && !(BOTH.test(g[0]) && !pick)) return [[p[0], p.slice(1)]];
    const plain = d => d.slot === 'rice' && !ONE.has(d.pic || d.kind), noodle = d => group(d) === '면' || BROTH.has(d.pic);
    const apart = (x, y, c) => {                                              /* 자리가 다르면 따로 */
      const s = x.slot, u = y.slot, e = endOf(y.name), f = endOf(x.name); if (!s || !u || !x.kind || !y.kind || with2(x, y)) return false;
      if (plain(x) || plain(y)) return true; if (KIMCHI.test(x.name) !== KIMCHI.test(y.name) && !/볶음김치|볶은김치/.test(n)) return true;
      if (group(x) === '죽' || group(y) === '죽') return true;
      if (s === 'soup' && u === 'side') return /나물|무침|생채/.test(e); if (s === 'side' && u === 'soup') return !/어묵|꼬치/.test(f); if (s === 'soup' && u === 'soup') return false;
      if (s === u) return s === 'snack' ? c === '/' && !/와플|팬케이크|핫케이크|토스트|빙수/.test(x.name) && (f === '과일' || e === '과일' || f !== e) : s === 'side' && c === '/' && /나물|무침|생채/.test(f) && /나물|무침|생채/.test(e);
      if (s === 'side' && u === 'rice') return !noodle(y); if (s === 'rice' && u === 'side') return false;
      if (/^(?:빵|꽃빵|김류|과자)$/.test(e) && (s === 'side' || s === 'rice')) return false; if (/요구르트/.test(f) && /과일|과자|단것볼|튀김/.test(e)) return false; if (e === '과일' && (c !== '/' || /와플|팬케이크|핫케이크|토스트|빙수|요거트/.test(x.name))) return false;
      if (f === '떡' && u === 'soup' && /어묵/.test(y.name)) return false; return true; };
    const out = []; D.forEach((d, i) => { const at = d.kind === '-소스' ? -1 : out.findIndex(o => o.d.kind !== '-소스' && !apart(o.d, d, sep(i))); if (at < 0) { out.push({ d, n: p[i] }); return; } const o = out[at];
      if (d.slot === 'soup' && o.d.slot !== 'soup' && !with2(o.d, d)) { o.n = p[i] + '&' + o.n; o.d = d; } else o.n += '&' + p[i]; });
    return out.map(o => [o.n]);
  }
  function line(raw) {
    const o = line1(raw); if (/^[^가-힣]*오늘의\s?죽/.test(raw)) o.forEach(d => { d.daily = true; }); return o;
  }
  function line1(raw) {
    let r = raw.replace(/<[^>]*>/g, '').replace(/[（［]/g, '(').replace(/[）］]/g, ')').replace(/＆/g, '&').replace(/／/g, '/'), must = /택\s?1|선택급식|^[^가-힣]*(?:\(?(?:자율\s?)?선택(?:식단?)?\s*[)\]:-]|선택\s(?=.*[/&]))/.test(raw);
    r = r.replace(/\(([^()[\]]*)\]/g, '($1)').replace(/([가-힣)])\s*\*\s*(?!혜송|중식|석식|조식|일식)(?=[가-힣]{2})/g, '$1&').replace(/([가-힣)])\s*\+\s*(?=[가-힣(])/g, '$1&').replace(/([가-힣)])\s*(?:or|vs\.?|또는)\s*(?=[가-힣(])/gi, (m, a) => { must = true; return a + '/'; }).replace(/([&/*]\s*[가-힣]+)\s?D(?=[^a-zA-Z가-힣]|$)/, '$1드레싱').replace(/([&/*]\s*[가-힣]+)\s?S(?=[^a-zA-Z가-힣]|$)/, '$1소스');
    const mk = (x, o) => Object.assign(dish(x), { al: codes(raw), more: SMALL.test(r) && /밥/.test(x) }, o);
    if (EVENT.test(clean(r)) || /\(\s*(?:담[는그][^)]*날|담금)[^)]*\)/.test(r)) { const m = r.match(/^[^가-힣]*(?:셀프|자율)\s?(?:코너|배식)\s*\(([^)]*[가-힣][^)]*)\)/); return m ? m[1].split(/[/,]/).map(clean).filter(find).map(x => mk(x, { opt: 'free' })) : []; }
    const part = r.match(/^[^가-힣]*\(([가-힣]*(?:국수|우동|면))\)\s*(장국|육수|국물|고명|양념장|면)$/); if (part) return part[2] === '장국' || part[2] === '육수' ? [mk(part[1])] : [];      /* '(온국수)장국'·'(온국수)고명'은 온국수 한 그릇 */
    const ch = r.match(/^[^가-힣]*선택\s*\(([^)]*[/,][^)]*)\)/), alt = r.match(/\((?:밥은\s*)?(?:선택\s*[:)]?|자율\s*:)\s*([가-힣]{2,})\)/), sub = r.match(/\((?:알레르기|알러지)?\s?(?:대체식?|제거식)\s*[:-]?\s*([가-힣]{2,})\)/); if (ch) { r = ch[1]; must = true; }
    if (sub && find(sub[1]) && endOf(sub[1])) return line(r.replace(sub[0], '')).concat(mk(sub[1], { opt: 'sub', al: [] }));      /* '고등어구이(알레르기대체식 계란부침)' */
    r = inner(r); let n = clean(r).replace(/(스프|수프)\s?\d?[\s&\/,]*(크루통|버터라?바[쉬게트]*|식빵|빵)$/, '$1'); if (!n || /^(?:후식|간식)$/.test(n)) return [];
    const s0 = n.match(SAUCE), s = s0 && (/^\s/.test(n.slice(s0[1].length)) && !/^\s*[-&/,+.*]/.test(n.slice(s0[1].length)) && (rawish(s0[1]) || /^(?:과일|요구르트|채소)$/.test(endOf(s0[1])))) ? null : s0, f = s && find(s[1]), sauce = f && !/^-(소스|그밖)$/.test(f) || s && !f && /^.+?\s*[&/]\s*[가-힣]+$/.test(n) && !/[&/].*[&/]/.test(n) && s[1].length > 2 && !TASTE.test(s[1]) || s && /쌈$|고추$|상추$|배추$|다시마$|춘권$|전$|구이$|만두$|오이$|빵$|고로케$|[가까][스츠]$|짜조$|롤$|미역$|곰피$|브[로루]콜리$|파프리카$|케일$|양파$/.test(s[1]);   /* '두부구이&양념장', '돈까스 소스'는 음식과 소스 두 줄로 */
    if (sauce) n = clean(s[1]);
    const piece = r.split(/[&/,](?![^(]*\))/), all = x => mark(r, x), lead = mark(piece[0] || '', true) && /^[^가-힣]*(?:\([^)]*\)\s*[가-힣]|(?:대체식|알레르기\s?대체|자율(?:\/대체식)?|선택|희망)\s*[):]|추가\s*[:/]|(?:추가|자율|보조|셀프|희망)[가-힣]*밥)/.test(piece[0]);
    let L = names(n, /선택|택\s?1/.test(r), must); if (L.length === 1 && L[0][1] && /^\s*\(자율\)/.test(piece[piece.length - 1])) L = [[L[0][0]], ...L[0][1].map(x => [x])];   /* '배추김치/(자율)갓김치' */
    const spare = x => /^(?:흑미|찹쌀|쌀|흰|완두콩|잡곡)?(?:추가|자율|보조|셀프)\s?(?:백미|현미|찹쌀|쌀|흰|잡곡|흑미|공기)*밥$/.test(x), wide = L.length < 2 || lead || L.some(x => spare(x[0])) && L.every(x => spare(x[0]) || /김$|자반|김치|깍두기/.test(x[0]));      /* '추가밥/김자반'은 둘 다 먹고 싶은 사람만 */
    const out = L.map(([x, or]) => { const d = mk(x), rice = d.slot === 'rice', q = piece.find(y => clean(y) === x.split('&')[0]); let k = wide ? (lead ? mark(piece[0], rice || true) : all(rice)) : q ? mark(q, rice) : ''; if (alt && !or && find(alt[1])) { or = [alt[1]]; k = ''; d.more = false; }
      if (or) { d.or = or.map(y => mk(y, { more: false })); if (k === 'pick') k = ''; } if (k === 'pick') { d.pick = /선택\s?\d/.test(r) ? 2 : 1; k = 'free'; } if (spare(x)) k = k || 'free'; if (k && d.slot && d.pic !== 'milk') d.opt = k; return d; });
    if (sauce) out.push(mk(/^(데라|데미)/.test(s[2]) ? '데미그라스소스' : s[2], { more: false }));   /* 두 가지를 한 줄에 적었으면 번호는 둘 다에 — 빠뜨리지 않는 쪽으로 */
    return out;
  }
  function parse(raw) {   /* raw: '<br/>'로 나뉜 글 조각들 */
    /* '경양식 돈가스 | 돈가스 소스'의 '돈가스 소스'는 돈가스가 한 접시 더 있는 것이 아니라 소스 */
    const bare0 = s => s.replace(/<[^>]*>|\([^()]*\)/g, '').replace(/까스/g, '가스').replace(/\s+/g, ' ').trim();
    raw = raw.map((s, i) => { const m = bare0(s).match(/^([가-힣]{2,})\s소스$/); return m && raw.some((x, j) => j !== i && bare0(x).replace(/\s/g, '').endsWith(m[1])) ? s.replace(/\s+소스/, '소스') : s; });
    let out = raw.flatMap(line);
    /* 줄마다 (선택)이라 적힌 같은 갈래 두 가지는 하나로 묶어 고르기 */
    out.forEach((d, i) => { if (!d.pick || d.gone) return; const L = out.filter((x, j) => j > i && x.pick && !x.gone && (x.pick === 2 && d.pick === 2 || group(x) === group(d)) && x.name !== d.name); if (L.length) { d.or = (d.or || []).concat(L); L.forEach(x => { x.gone = true; delete x.opt; }); delete d.opt; } });
    out = out.filter(d => !d.gone);
    /* 밥이 있는 날의 흰죽·오늘의 죽, 밥·국이 다 있는 날의 닭죽·야채죽(특수학교의 죽식)은 대신 먹는 것. 팥죽·호박죽은 그날 음식 */
    const has = f => out.some(d => !d.opt && f(d)), juk = d => /죽$/.test(bare(d.name)), broth = d => BROTH.has(d.pic) || d.kind === '-면' && d.slot === 'soup', rice = out.some(d => d.slot === 'rice'), guk = has(d => d.slot === 'soup' && !juk(d));
    out.forEach(d => {
      if (d.opt || d.or) return; const n = bare(d.name), plain = /^(?:흰죽|쌀죽|미음|오늘의죽)$/.test(n) || d.daily;
      if (plain ? has(x => x.slot === 'rice') || rice && guk || has(broth) : juk(d) && !/팥|호박|동지|잣|깨|임자|녹두/.test(n) && has(x => x.slot === 'rice') && guk) d.opt = 'sub';
    });
    /* 표시 없이 두 줄로 적힌 맨밥 두 가지(수수밥 | 잡곡밥), 김치와 백김치는 둘 중 하나 */
    const one = (L, i) => { if (L.length === 2 && L[0].name !== L[1].name) { L[i].or = [L[1 - i]]; out = out.filter(d => d !== L[1 - i]); } };
    one(out.filter(d => !d.opt && !d.or && !d.more && d.slot === 'rice' && !ONE.has(d.pic || d.kind) && /(?:[쌀찰흰미곡조콩팥]|보리|수수|기장|귀리|율무|옥수수|강황|녹차)밥$/.test(bare(d.name))), 0);
    { const L = out.filter(d => !d.opt && !d.or && /(?:김치|깍두기|[석섞]박지)$/.test(d.name) && !/동치미|물김치|나박|두부김치|&/.test(d.name)), w = L.findIndex(d => /백김치$/.test(d.name)); if (w >= 0) one(L, 1 - w); }
    if (out.some(d => KIMCHI.test(d.name) && !/^김치류?$/.test(d.name))) out = out.filter(d => !/^김치류?$/.test(d.name) || d.opt);
    return out.filter((d, i) => !d.opt || !out.some((x, j) => x !== d && x.name === d.name && (!x.opt || j < i)));      /* '배추김치 | 배추김치(자율)'은 한 번만 */
  }
  /* 쌈장·초장 같은 소스는 따로 한 줄을 쓰지 않고 찍어 먹는 음식에 붙임(모둠쌈 + 쌈장). 어울리는 음식이 없으면 그대로 한 줄 */
  const DIP = [[/약고추장/, /비빔|밥$/], [/쌈장|된장소스/, /쌈|상추|양배추|깻잎|케일|배추찜|알배기|고추$|오이|당근|스틱/, /수육|보쌈|삼겹|구이|족발/], [/초장|초고추장/, /브로콜리|숙회|양배추|미역|다시마|오징어|한치|두릅|낙지|문어|데침|회/], [/간장|양념장/, /(콩나물|곤드레|무|버섯|영양|나물|비빔|시래기)[가-힣]*밥$|두부|묵|만두|전$|부침|까스|탕수|튀김|^[가-힣]*김$|김구이/], [/드레싱/, /샐러드|야채|채소/], [/시럽|잼/, /빵|토스트|떡|와플|핫케이크|팬케이크|호떡|츄러스/], [/./, /까스|커틀|카츠|탕수|튀김|치킨|너겟|텐더|함박|스테이크|핫도그|소시지|동그랑|계란말이|달걀말이|오므라이스|훈제|오리|새우|감자|춘권|만두|멘보샤|연어|생선|떡갈비|꼬치|구이|전$|샐러드/]];
  const OVER = /카레|커리|하이라이스|[짜자]장밥|덮밥$|(?:참치|치킨|스팸|닭)마요$|[규동]동$/;
  function dips(L) {
    /* '카레라이스 | 기장밥'의 기장밥은 카레를 끼얹는 밥이라 카레라이스에 붙임(식판에 밥을 두 번 놓지 않음) */
    const top = L.find(d => d.slot === 'rice' && !d.opt && !d.or && !d.set && (OVER.test(d.name) || d.kind === '-덮밥') && !/볶음밥|우동|면$|떡볶이/.test(d.name)); if (top) L.forEach(r => { if (r !== top && r.slot === 'rice' && !r.opt && !r.more && !r.or && !r.set && !ONE.has(r.pic || r.kind) && /[밥미]$/.test(bare(r.name))) { r.slot = null; r.to = top; (top.dip = top.dip || []).push(r); } });
    L.forEach(s => {                                                         /* '쌀밥 | 카레소스'는 카레라이스, '쌀밥 | 짜장소스'는 짜장밥 그림으로. 볶음밥·우동이면 그 음식에 딸린 소스 */
      const k = s.kind === '-소스' && s.name.match(/카레|[짜자]장|하이라이스|덮밥/), r = k && L.find(d => d.slot === 'rice' && !d.opt); if (!r) return; s.to = r; (r.dip = r.dip || []).push(s);
      if (!ONE.has(r.pic || r.kind)) { const g = /카레/.test(k[0]) ? 'curry' : /장/.test(k[0]) ? 'jjajang-bap' : (find(s.name.replace(/\s?(?:소스|S)$/, '')) || ''); if (PICS[g] && PICS[g].slot === 'rice') r.pic = r.kind = g; }
    });
    L.forEach((s, i) => {
      if (s.to || s.kind !== '-소스' || /공통|배식|짜장|자장|카레/.test(s.name)) return; const near = L.map((d, j) => [d, j]).filter(([d]) => d.slot && d.kind !== 'drink').sort((a, b) => Math.abs(a[1] - i) - Math.abs(b[1] - i) || a[1] - b[1]).map(x => x[0]);
      const rx = DIP.find(x => x[0].test(s.name)); let d; for (const r of rx.slice(1)) d = d || near.find(x => r.test(x.name) && !/김치|깍두기|국$|탕$|찌개$/.test(x.name));
      if (d) { s.to = d; (d.dip = d.dip || []).push(s); }
    }); return L;
  }
  /* 이름을 적는 차례: 밥 → 국 → 반찬 → 간식 → 음료. 소스는 앞에 적힌 음식을 따라감 */
  function order(all) {
    const P = plan(all), at = d => P.free.includes(d) ? 6 : P.sub.includes(d) ? 7 : d === P.rice ? 0 : d === P.soup && d.slot === 'soup' ? 1 : P.aside.includes(d) ? 1.5 : d.slot === 'snack' || d.pic === 'subak-hwachae' ? 3 : d.slot === 'drink' ? 4 : 2, g = [];
    all.forEach(d => { if (d.slot || !g.length) g.push([d]); else g[g.length - 1].push(d); });
    return g.map((x, i) => [x[0].slot ? at(x[0]) : 2, i, x]).sort((a, b) => a[0] - b[0] || a[1] - b[1]).flatMap(x => x[2]);
  }
  /* 자리 정하기: 김치는 늘 오른쪽 위, 넘치는 반찬·과일·음료는 식판 옆.
     식판에는 모두가 받는 한 끼만 놓음 — 자율(free)은 김치·밥·국·반찬 칸이 비었을 때만 그 자리를 채우고 나머지는 P.free, 대신 먹는 것(sub)은 P.sub */
  const FIRST = /피자(?!설기|붕어빵)|버거|토스트|핫도그|샌드위치|떡볶이|만두|치킨|타코(?!야끼)|[또토]르?띠[아야]|퀘사디아|[브부]리또|빠네|[마갈][늘릭].*(?:빵|바게[트뜨])|바게[트뜨]|감바스/;
  const MUL = /동치미|나박|물김치|숭늉$|누룽지$/, kimchi = d => KIM.includes(d.kind) || KIMCHI.test(d.name) && !/두부김치|[&/,]/.test(d.name);
  function plan(all) {
    const key = d => d.slot === 'drink' && d.pic ? '@' + d.pic : d.name;      /* '멸균유, 우유'처럼 같은 그림인 음료, 두 번 적힌 음식은 하나만 놓음 */
    const rep = d => { const g = all.filter(x => key(x) === key(d)), h = g.filter(x => !x.opt), q = h.length ? h : g; return q.find(x => x.pic && x.name === (PICS[x.pic] || {}).name) || q[0]; };
    let ds = all.filter(d => rep(d) === d), free = ds.filter(d => d.opt === 'free'), sub = ds.filter(d => d.opt === 'sub'); ds = ds.filter(d => !d.opt);
    if (!ds.some(d => d.slot && d.slot !== 'drink')) { ds = ds.concat(sub); sub = []; }          /* 모두 대체식을 먹는 날 */
    const lend = (has, f) => { if (ds.some(has)) return; const d = free.find(f || has); if (d) { ds.push(d); free = free.filter(x => x !== d); } };
    lend(kimchi); lend(d => d.slot === 'rice'); lend(d => d.slot === 'soup' && !MUL.test(d.name));
    const P = { rice: null, soup: null, side: [null, null, null], extra: [], rep }, by = s => ds.filter(d => d.slot === s);
    const rice = by('rice'), one = d => ONE.has(d.pic || d.kind), dish1 = d => one(d) && !NOODLE.has(d.pic || d.kind) && !/김밥|주먹밥|초밥|유부/.test(d.name), bap = rice.find(d => dish1(d) && !d.more) || rice.find(d => !one(d) && d.pic) || rice.find(d => !one(d)) || rice[0], noo = rice.find(d => NOODLE.has(d.pic || d.kind));
    const punch = d => d.pic === 'subak-hwachae', soup = by('soup').filter(d => !punch(d)), guk = soup.find(d => !BOWL.has(d.pic) && d.kind !== '-죽' && !MUL.test(d.name)), more = bap && bap !== noo && (bap.more || rice.some(d => d.more && !NOODLE.has(d.pic || d.kind)));
    const mainNoo = noo && bap !== noo && (more || !guk && !one(bap) && !/미니|무침|샐러드/.test(noo.name) && !soup.some(d => BROTH.has(d.pic)));      /* 국수가 주식이고 밥은 더 주는 날: 국수를 밥 칸에, 밥은 옆에 */
    const plain = mainNoo ? noo : bap, real = (more && !mainNoo && soup.find(d => BROTH.has(d.pic))) || guk || soup.find(d => !MUL.test(d.name)) || soup[0]; P.rice = plain || null; P.soup = real || null;      /* 동치미·숭늉은 다른 국이 없을 때만 국 자리에 */
    const by2 = rice.filter(d => d !== plain), aside = mainNoo || dish1(plain || {}) ? by2.filter(d => !NOODLE.has(d.pic || d.kind)) : [];
    let side = by2.filter(d => !aside.includes(d)).concat(by('side'));                /* 밥이 따로 있는 날의 스파게티는 반찬 칸에 먼저 */
    const inn = []; if (!P.rice) { P.rice = side.concat(by('snack')).find(d => PLATE.test(bare(d.name))) || (x => x.find(d => BROTH.has(d.pic) || d.kind === '-면') || x[0])(soup.filter(d => d !== real && !MUL.test(d.name))) || null; if (P.rice) { inn.push(P.rice); side = side.filter(d => d !== P.rice); } }      /* 밥이 없는 날은 햄버거·샌드위치 같은 것이, 없으면 두 번째 국(국수)이 밥 칸에 */
    const kim = KIM.map(k => side.find(d => d.kind === k)).find(Boolean) || side.find(kimchi);
    if (kim) { P.side[2] = kim; side = side.filter(d => d !== kim); }
    const room = kim ? 2 : 3, one1 = d => d.name.split('&')[0], bit = d => LIGHT.has(d.kind) || BIT.test(endOf(one1(d))), L = side.filter(d => !bit(d) && !kimchi(d)), main = L.filter(d => d.slot === 'side' && !TRIM.test(one1(d))), T1 = main.filter(d => TOP.test(one1(d))), meat = T1[0] || main.find(d => MID.test(d.name)), veg = L.find(d => d !== meat && d.slot === 'side' && !T1.includes(d) && /^(?:나물|무침|생채|겉절이|냉채|조림|볶음|콩자반|묵|잡채|채소|채류|두부|달걀|찜)$/.test(endOf(one1(d))));
    const keep = [...new Set([meat, veg, ...T1, ...L, ...side.filter(kimchi), ...side])].filter(Boolean).slice(0, room), apart = side.filter(d => !keep.includes(d)); side = side.filter(d => keep.includes(d));
    side.forEach((d, i) => { P.side[i] = d; });
    /* 빈 반찬 칸은 간식으로 채움(2026-12-24 선생님) → 떠먹는 요거트 → 옆에 둘 밥 → 자율 반찬 → 남은 국·죽·동치미(작은 그릇). 우유·주스는 늘 식판 밖 */
    const spoon = d => /^(?:yogurt-cup|squeeze-yogurt|yogurt-pudding|gold-kiwi-pudding|biyott)$/.test(d.pic), fill = by('snack').filter(d => FIRST.test(d.name)).concat(by('snack').filter(d => !FIRST.test(d.name)), by('drink').filter(spoon), aside, free.filter(d => d.slot === 'side' || d.slot === 'snack'), soup.filter(d => d !== real)).filter(d => !inn.includes(d));
    for (let i = 0; i < 3 && fill.length; i++) if (!P.side[i]) inn.push(P.side[i] = fill.shift());
    /* 국이 없는 날은 밖에 남은 반찬이나 간식 하나를 빈 국 칸에 */
    if (!P.soup) { const d = apart[0] || fill.filter(x => x.slot !== 'rice' && x.slot !== 'soup' && !spoon(x)).find(x => !x.opt); if (d) inn.push(P.soup = d); }
    P.aside = aside; P.free = free.filter(d => !inn.includes(d)); P.sub = sub;
    P.extra = aside.concat(apart, soup.filter(d => d !== real), by('soup').filter(punch), by('snack'), by('drink')).filter(d => !inn.includes(d));
    return P;
  }
  const rx = p => { try { return new RegExp(p); } catch (e) { return /^$a/; } };   /* 옛 기기가 모르는 규칙은 건너뜀 */
  function set(M, pics) {
    PICS = pics; KNOWN = new Map(); SAME = new Map((M.same || []).flatMap(([k, v]) => v.split(' ').map(x => [twin(x), k]))); RULES = M.rules.map(([k, p]) => [k, rx(p)]); PAIRS = (M.pairs || []).map(([k, p]) => [k, rx(p)]); SPELL = (M.spell || []).map(([p, to]) => [new RegExp(rx(p).source, 'g'), to]);
    ENDS = (M.ends || []).map(([name, kind, re, ok]) => ({ name, kind, re: rx(re), ok: new Set((ok || '').split(' ')) }));
    for (const k in pics) { const e = end((pics[k].name || '').replace(/[^가-힣a-zA-Z]/g, '')); if (e) e.ok.add(k); (pics[k].ends || '').split(' ').forEach(n => ENDS.forEach(x => { if (x.name === n) x.ok.add(k); })); }      /* 그림은 제 이름의 끝말에 저절로 들어가고, 다른 끝말에도 쓰려면 ends에 적음 */
  }
  return { set, clean, find, end, dish, codes, parse, plan, order, dips };
})();
