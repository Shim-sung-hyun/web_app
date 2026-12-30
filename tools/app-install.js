#!/usr/bin/env node
/* 앱으로 설치 차림 — 앱마다 아이콘·webmanifest를 만들고, 앱 머리(head)와 끝에 설치에 필요한 줄을 넣는다. (2026-12-23)

     node tools/app-install.js 001 002        # 그 앱만
     node tools/app-install.js --all          # 아래 표의 앱 모두
     node tools/app-install.js --all --check  # 바꾸지 않고, 빠지거나 어긋난 것만 적음
     node tools/app-install.js 001 --icons    # 아이콘까지 다시 그림(처음 넣는 앱은 저절로 그림)

   만드는 것
     media/brand/icons/<id>.png(512) · <id>-192.png · <id>-180.png(아이폰)   아이콘
     media/brand/icons/<id>-qr.png                                           설치 QR(여는 주소 끝에 ?install — 찍으면 설치 화면이 바로)
     install-qr_guide.html                                                   모든 앱 QR 한 장(A4 출력) — APPS에서 hide가 없는 앱만
     NNN/앱.webmanifest                                                      이름·아이콘·여는 주소
     NNN/앱.html  <head>의 "설치" 줄 셋 + homeLink 다음에 installApp 모듈 칸
   새 앱(007 새 편도): 아래 APPS에 한 줄을 넣고 → 이 도구 → python3 tools/sync-modules.py (모듈 내용은 sync가 채움).
   여는 주소는 늘 https://www.charum.org/study/NNN/앱.html — 서버에 불러오기 파일(server-loader.html)을 올려야 설치 단추가 나온다.
   그림은 새로 받지 않고 그 앱에 이미 있는 표시·자료실 그림으로 만든다. 바탕은 영역 색, 가운데 흰 판
   hide: QR 한 장에 싣지 않는 까닭 — 서버에 올려 공개하면 지우고 다시 돌림.
   (안드로이드가 둥글게 잘라도 그림이 안 잘리게 그림은 가운데 60% 안). */
const fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '..'), GH = 'https://shim-sung-hyun.github.io/web_app/', WEB = 'https://www.charum.org/study/';
const ICONS = 'media/brand/icons/';

const img = (f, s = 300, st = '') => `<img src="${'data:image/' + (f.endsWith('png') ? 'png' : 'webp') + ';base64,' + fs.readFileSync(path.join(ROOT, 'media', f)).toString('base64')}" style="width:${s}px;height:${s}px;object-fit:contain;${st}">`;
const box = (t, c, ink, w) => `<b style="width:${w}px;height:${w}px;line-height:${w - 18}px;border:12px solid ${c};border-radius:${w * .2}px;box-sizing:border-box;color:${ink};font:400 ${w * .62}px/${w - 24}px Jua;text-align:center;background:#fff">${t}</b>`;
const part = (file, from, to) => { const s = fs.readFileSync(path.join(ROOT, file), 'utf8'), a = s.indexOf(from); return s.slice(a, s.indexOf(to, a) + to.length); };

/* id · 앱 파일 · 이름(short가 있으면 아이콘 밑에는 그것) · 영역 색(단추) · 열릴 때 바탕 · 아이콘 바탕 · 아이콘 그림 */
const APPS = [
  { id: '001', file: '001/shape-finder', name: '도형 찾기', color: '#17766F', bg: '#EEF4F2', art: () => `<svg width="320" height="290" viewBox="0 0 320 290" fill="none" stroke-width="22" stroke-linejoin="round"><circle cx="160" cy="70" r="56" stroke="#17766F"/><path d="M75 158 L139 268 H11 Z" fill="#E2A33A" stroke="#E2A33A" stroke-width="14"/><rect x="190" y="160" width="106" height="106" stroke="#5B9E3C"/></svg>` },
  { id: '002', file: '002/picture-puzzle', name: '내 그림 퍼즐', color: '#4E6A80', bg: '#E8EEF2', art: () => `<svg width="320" height="320" viewBox="2 2 44 44"><path d="M8 8h11a4 4 0 1 1 8 0h13v12a4 4 0 1 0 0 8v12H27a4 4 0 1 0-8 0H8V28a4 4 0 1 1 0-8z" fill="#C9D8E2" stroke="#4E6A80" stroke-width="2.6" stroke-linejoin="round"/></svg>` },
  { id: '003', file: '003/rainbow-finder', name: '무지개 찾기', color: '#B7791F', bg: '#FBF1DF', art: () => `<svg width="340" height="210" viewBox="0 0 340 210">${['#E53935', '#F57C00', '#FDD835', '#2E9E44', '#1E6FD9', '#1A237E', '#9C27B0'].map((c, i) => { const a = Math.PI * (1 - i / 6); return `<circle cx="${170 + 138 * Math.cos(a)}" cy="${178 - 138 * Math.sin(a)}" r="31" fill="${c}"/>`; }).join('')}</svg>` },
  { id: '004', file: '004/poem-recite', name: '시 외우기', color: '#2F5D8A', bg: '#FAF6EC', art: () => `<b style="font:800 290px/1 'Nanum Myeongjo';color:#2A2A28">시</b>` },
  { id: '005', file: '005/place-value', name: '큰 수 읽기', color: '#1B6E87', bg: '#EDF3F6', art: () => `<div style="display:flex;gap:10px">${box('1', '#1B6E87', '#1B6E87', 112)}${box('0', '#9BB9C2', '#7E9AA3', 112)}${box('0', '#9BB9C2', '#7E9AA3', 112)}</div>` },
  { id: '006', file: '006/place-count', name: '자리 이름 익히기', color: '#1E7F6A', bg: '#EDF4F1', art: () => `<div style="display:flex;gap:14px">${box('십', '#1E7F6A', '#14594A', 160)}${box('일', '#9CC9BD', '#7FA79C', 160)}</div>` },
  { id: '007', hide: '편마다 따로 실음', file: '007/word-learn', name: '낱말 익히기', color: '#2F5D8A', bg: '#F4F1EA', back: '#3D6FB6', art: () => img('words/sagwa.webp', 310) },
  { id: '007-1', file: '007/word-learn-1', name: '낱말 익히기 1편', made: '007/tools/split.py', color: '#2F5D8A', bg: '#F4F1EA', back: '#3D6FB6', art: () => word('words/eomma.webp', '1편') },
  { id: '007-2', file: '007/word-learn-2', name: '낱말 익히기 2편', made: '007/tools/split.py', color: '#2F5D8A', bg: '#F4F1EA', back: '#3D6FB6', art: () => word('words/sinhodeung.webp', '2편') },
  { id: '007-3', file: '007/word-learn-3', name: '낱말 익히기 3편', made: '007/tools/split.py', color: '#2F5D8A', bg: '#F4F1EA', back: '#3D6FB6', art: () => word('words/chaekgabang.webp', '3편') },
  { id: '007-4', hide: '공개 전(2027-01-04)', file: '007/word-learn-4', name: '낱말 익히기 4편', made: '007/tools/split.py', color: '#2F5D8A', bg: '#F4F1EA', back: '#3D6FB6', art: () => word('words/beoseu.webp', '4편') },
  { id: '008', file: '008/animal-home', name: '동물이 사는 곳', color: '#6A4C9C', bg: '#F1ECE1', art: () => img('animals/saseum.webp', 340) },
  { id: '009', file: '009/animal-riddle', name: '동물 다섯 고개', color: '#6A4C9C', bg: '#F1ECE1', back: '#8A6D3B', art: () => img('animals/bueongi.webp', 340) },
  { id: '010', file: '010/material-sort', name: '무엇으로 만들었을까', color: '#6A4C9C', bg: '#F5F2FA', art: null },
  { id: '011', file: '011/color-score', name: '색깔 악보', color: '#B0487A', bg: '#FBF3F6', art: () => `<svg width="340" height="296" viewBox="0 0 46 40">${[8, 16, 24, 32].map(y => `<line x1="0" x2="46" y1="${y}" y2="${y}" stroke="#E2B5CA"/>`).join('')}<circle cx="8" cy="30" r="7" fill="#D6463C"/><circle cx="23" cy="21" r="7" fill="#F0C233"/><circle cx="38" cy="12" r="7" fill="#55AEDC"/></svg>` },
  { id: '012', file: '012/popart', name: '팝아트 변환기', color: '#B4001A', bg: '#FFD700', back: '#FFD700', plain: true, art: () => part('012/popart.html', '<svg width="187"', '</svg>').replace('width="187" height="192"', 'width="350" height="360"') },
  { id: '013', hide: '서버에 올리기 전', file: '013/our-song', name: '우리 반 노래', color: '#B0487A', bg: '#EFE8DF', back: '#7A2C53', art: () => `<svg width="300" height="300" viewBox="0 0 100 100" fill="#B0487A"><ellipse cx="25" cy="79" rx="15" ry="11" transform="rotate(-20 25 79)"/><ellipse cx="75" cy="69" rx="15" ry="11" transform="rotate(-20 75 69)"/><path d="M33 20 L90 8 V69 H82 V28 L41 37 V79 H33 Z"/></svg>` },
  { id: '014-01', hide: '서버에 올리기 전', file: '014/next-word', name: '다음 말 그림판', short: '다음 말', color: '#3D6FB6', bg: '#F6F4EF', art: () => img('actions/masida.webp', 340) },
  { id: '015', hide: '서버에 올리기 전', file: '015/from-where', name: '어디에서 났을까', color: '#C2662D', bg: '#FBF3EA', art: () => img('words/baechu.webp', 320) },
  { id: '016', repo: 'charum-meal', file: '016/today-meal', name: '오늘 뭐먹?', short: '뭐먹?', color: '#17766F', bg: '#CFDAD3', back: '#17766F', plain: 1, art: () => img('brand/icons/016-tray.webp', 452, 'transform:rotate(-12deg);filter:drop-shadow(0 9px 12px rgba(5,35,30,.45))') },
  { id: '017', hide: '서버에 올리기 전', file: '017/day-by-day', name: '날짜 알기', color: '#17766F', bg: '#C4D1D2', back: '#5E8285', art: () => `<svg width="290" height="300" viewBox="0 0 290 300"><rect x="8" y="26" width="274" height="266" rx="22" fill="#fff" stroke="#3E5558" stroke-width="12"/><path d="M8 92 V48 a22 22 0 0 1 22-22 H260 a22 22 0 0 1 22 22 V92 Z" fill="#C8453B" stroke="#3E5558" stroke-width="12"/><path d="M82 6 V48 M208 6 V48" stroke="#3E5558" stroke-width="16" stroke-linecap="round"/><text x="145" y="250" text-anchor="middle" font-family="Jua" font-size="150" fill="#2B3236">1</text></svg>` },
  { id: '018', hide: '서버에 올리기 전', file: '018/today-wear', name: '오늘 뭐입?', short: '뭐입', color: '#4D5924', bg: '#C2CCD5', back: '#8496A8', art: () => fs.readFileSync(ROOT + '/media/wear/icon.svg', 'utf8') },
];
function word(f, t) { return `<div style="position:relative;width:340px;height:350px;text-align:center">${img(f, 270)}<b style="position:absolute;left:0;right:0;bottom:0;font:400 74px/1 Jua;color:#2F5D8A">${t}</b></div>`; }
/* 010은 앱 표시(나무·쇠 결)를 앱의 texSVG로 그림 — 페이지 안에서 앱 표시를 그대로 옮겨 옴 */
APPS.find(a => a.id === '010').art = () => '<div id="m010" style="width:320px;height:320px;border-radius:64px;border:14px solid #4B2E83;box-sizing:border-box;overflow:hidden"></div>';
async function mark010(br, p) {
  const q = await br.newPage(); await q.route('**/*', r => /^(file|data|blob):/.test(r.request().url()) ? r.continue() : r.abort());
  await q.goto('file://' + path.join(ROOT, '010/material-sort.html')); await q.waitForFunction(() => document.querySelector('#mark svg'));
  const svg = await q.evaluate(() => document.querySelector('#mark').innerHTML); await q.close();
  await p.evaluate(h => { const m = document.getElementById('m010'); m.innerHTML = h; Object.assign(m.firstChild.style, { width: '100%', height: '100%', display: 'block' }); }, svg); await p.waitForTimeout(300);
}

/* QR — 앱의 사진 받기 부품(common/photoRelay.js)에 있는 QR 코드를 그대로 꺼내 씀 */
const QR = new Function(fs.readFileSync(path.join(ROOT, 'common/photoRelay.js'), 'utf8').match(/const QR=\(function\(\)\{[\s\S]*?\n\}\)\(\);/)[0] + 'return QR')();
const qrUrl = a => WEB + a.file + '.html?install';
const LEVEL = { '001': '수학', '002': '놀이', '003': '미술', '004': '국어', '005': '수학', '006': '수학', '007': '국어', '008': '과학', '009': '과학', '010': '과학', '011': '음악', '012': '도구', '013': '음악', '014': '국어', '015': '사회', '016': '수학', '017': '수학', '018': '실과' };
const qrPage = () => `<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<!-- 깃허브 주소로 열면 www.charum.org로 넘김. 깃허브에서 그대로 보려면 주소 끝에 ?stay -->
<script>/\\.github\\.io$/.test(location.hostname)&&!/stay/.test(location.search)&&location.replace('https://www.charum.org/study/doc.html?'+location.pathname.replace(/^\\/[^\\/]+\\//,'').replace(/\\.html$/,'')+location.hash)</script>
<title>차름 앱 설치 QR</title>
<!-- 모든 앱 설치 QR 한 장 — tools/app-install.js가 만듦(손으로 고치지 않음). 주소: https://www.charum.org/study/doc.html?install-qr_guide -->
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Jua&family=Noto+Sans+KR:wght@400;700&display=swap" rel="stylesheet">
<style>
*{box-sizing:border-box}
body{margin:0;background:#F6F4EE;color:#24302B;font-family:'Noto Sans KR','Apple SD Gothic Neo',sans-serif;line-height:1.7;word-break:keep-all;-webkit-text-size-adjust:100%}
.wrap{max-width:940px;margin:0 auto;padding:26px 16px 60px}
h1{font-family:'Jua','Noto Sans KR',sans-serif;font-weight:400;font-size:31px;margin:0 0 4px;color:#2E6B57}
p{margin:0 0 6px}.top{display:flex;gap:16px;align-items:flex-end;justify-content:space-between;flex-wrap:wrap;margin-bottom:18px}
.top button{font:700 16px/1 inherit;font-family:inherit;min-height:44px;padding:0 22px;border-radius:8px;border:0;background:#2E6B57;color:#fff;cursor:pointer}
.note{color:#5D6A64;font-size:15px}a{color:#2E6B57}
.g{display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:12px}
.a{display:flex;align-items:center;gap:14px;background:#fff;border:1px solid #D6DDD8;border-radius:10px;padding:12px 14px;color:inherit;text-decoration:none;break-inside:avoid}
.a .q{width:118px;height:118px;image-rendering:pixelated;flex:none}.a .i{width:46px;height:46px;border-radius:11px;display:block;margin-bottom:6px}
.a small{display:block;color:#5D6A64;font-size:13px;line-height:1.4}.a b{display:block;font-size:17px;line-height:1.35}
@page{size:A4;margin:11mm}
@media print{body{background:#fff}.wrap{max-width:none;padding:0 1mm 0 0}.top button,.no-print{display:none}.top{margin-bottom:4mm}h1{font-size:22pt}p{font-size:10.5pt}.g{grid-template-columns:repeat(3,1fr);gap:3mm}.a{padding:2.5mm;gap:3mm;border-radius:2mm}.a .q{width:30mm;height:30mm}.a .i{width:10mm;height:10mm;border-radius:2.4mm}.a b{font-size:11pt}.a small{font-size:8.5pt}}
</style>
</head>
<body>
<div class="wrap">
<h1>차름 앱 설치 QR</h1>
<div class="top"><div><p>휴대폰이나 패드의 카메라로 QR을 비추고, 화면에 뜬 주소를 누르면 그 앱의 설치 화면이 열립니다.</p>
<p class="note">아이폰·아이패드는 먼저 설치한 뒤 학생 이름을 넣어 주세요. <span class="no-print">설치가 안 되면 <a href="https://www.charum.org/study/doc.html?install_guide">기기마다 설치하는 법</a>을 봅니다.</span></p></div>
<button type="button" onclick="print()">출력</button></div>
<div class="g">
${APPS.filter(a => !a.hide).map(a => `<a class="a" href="${qrUrl(a)}" target="_blank" rel="noopener"><img class="q" src="${GH}${ICONS}${a.id}-qr.png" alt="${a.name} 설치 QR"><span><img class="i" src="${GH}${ICONS}${a.id}-180.png" alt=""><small>차름 ${LEVEL[a.id.slice(0, 3)]}</small><b>${a.name}</b></span></a>`).join('\n')}
</div>
</div>
</body>
</html>
`;

const args = process.argv.slice(2), CHECK = args.includes('--check'), REDRAW = args.includes('--icons');
const want = args.includes('--all') ? APPS : APPS.filter(a => args.includes(a.id) || args.includes(a.id.split('-')[0]));
if (!want.length) { console.log('쓰는 법: node tools/app-install.js 001 | --all [--icons] [--check]'); process.exit(1); }

const page = a => `<!doctype html><meta charset="utf-8"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Jua&family=Nanum+Myeongjo:wght@800&display=block"><style>*{margin:0}body{width:512px;height:512px;background:${a.back || a.color};display:flex;align-items:center;justify-content:center}
.p{${a.plain ? '' : 'width:416px;height:416px;border-radius:92px;background:#fff;'}display:flex;align-items:center;justify-content:center}b{display:block}</style><div class="p">${a.art()}</div>`;
const manifest = a => JSON.stringify({
  id: '/study/' + a.file + '.html', name: a.name, short_name: a.short || a.name, lang: 'ko', start_url: WEB + a.file + '.html', scope: WEB + a.file + '.html',
  display: 'standalone', orientation: 'any', background_color: a.bg, theme_color: a.bg,
  related_applications: [{ platform: 'webapp', url: (a.repo ? GH.replace('web_app', a.repo) : GH) + a.file + '.webmanifest' }],   /* 설치가 정말 끝났는지 앱이 스스로 알아보는 데 씀(installApp의 ask) */
  icons: [192, 512].map(n => ({ src: GH + ICONS + a.id + (n === 512 ? '' : '-192') + '.png', sizes: n + 'x' + n, type: 'image/png', purpose: 'any' }))
    .concat({ src: GH + ICONS + a.id + '.png', sizes: '512x512', type: 'image/png', purpose: 'maskable' }),
}, null, 2) + '\n';
const head = a => `<!-- 설치(tools/app-install.js) -->\n<link rel="manifest" href="${a.repo ? GH.replace('web_app', a.repo) : GH}${a.file}.webmanifest">\n<link rel="apple-touch-icon" href="${GH}${ICONS}${a.id}-180.png">\n<meta name="apple-mobile-web-app-capable" content="yes">\n<meta name="apple-mobile-web-app-title" content="${a.short || a.name}">\n<!-- /설치 -->`;
const setLine = a => `<script>InstallApp.set({id:'${a.id}',name:'${a.short || a.name}',${a.short ? `full:'${a.name}',` : ''}color:'${a.color}'});</script>`;
/* 앱 html에 넣기(있으면 바꿈). 007 편 판은 split.py가 만들므로 여기서 고치지 않고 맞는지만 봄 */
function dress(a, s) {
  s = s.replace(/\n?<!-- 설치\(tools\/app-install\.js\) -->[\s\S]*?<!-- \/설치 -->/, '').replace(/<meta name="apple-mobile-web-app-(title|capable)"[^>]*>\n?/g, '');
  s = s.replace(/(<title>[^<]*<\/title>)/, (_, t) => t + '\n' + head(a));
  if (/<script id="installApp">/.test(s)) return s.replace(/<script>InstallApp\.set\([^<]*<\/script>/, () => setLine(a));
  const at = s.indexOf('<script id="homeLink">'); if (at < 0) throw Error(a.file + ' homeLink 칸이 없음');
  let end = s.indexOf('</script>', at) + 9;
  const next = s.slice(end).match(/^\s*<script>\s*HomeLink[\s\S]*?<\/script>/); if (next) end += next[0].length;
  return s.slice(0, end) + '\n<script id="installApp"></script>\n' + setLine(a) + s.slice(end);
}

(async () => {
  let bad = 0, br = null; const put = (f, t, what) => {
    const p = path.join(ROOT, f), was = fs.existsSync(p) ? fs.readFileSync(p, 'utf8') : null;
    if (was === t) return; if (CHECK) { bad++; console.log('어긋남', f, what); return; }
    fs.mkdirSync(path.dirname(p), { recursive: true }); fs.writeFileSync(p, t); console.log('씀', f);
  };
  for (const a of want) {
    const at = a.repo ? `../${a.repo}/` : '';   /* 다른 저장소의 앱(016)은 옆 폴더에 그 저장소가 있을 때만 */
    if (a.repo && !fs.existsSync(path.join(ROOT, at))) { console.log('옆에', a.repo, '저장소가 없어 건너뜀:', a.id); continue; }
    const pic = path.join(ROOT, ICONS, a.id + '.png');
    if (!fs.existsSync(pic) || (REDRAW && !CHECK)) {
      if (CHECK) { bad++; console.log('없음', ICONS + a.id + '.png'); }
      else {
        br = br || await require('playwright').chromium.launch();
        fs.mkdirSync(path.dirname(pic), { recursive: true });
        const p = await br.newPage({ viewport: { width: 512, height: 512 } }); await p.setContent(page(a), { waitUntil: 'load' });
        if (a.id === '010') await mark010(br, p);
        const ok = await p.evaluate(async () => { await document.fonts.ready; return ['Jua', 'Nanum Myeongjo'].filter(f => document.body.innerHTML.replace(/base64,[^"]+/g, '').includes(f)).every(f => [...document.fonts].some(x => x.family.replace(/"/g, '') === f && x.status === 'loaded')); });
        if (!ok) console.log('주의: 글꼴을 못 받음 —', a.id);
        const big = await p.screenshot(); fs.writeFileSync(pic, big);
        for (const n of [192, 180]) {
          await p.setViewportSize({ width: n, height: n });
          await p.setContent(`<style>*{margin:0}img{width:${n}px;height:${n}px;display:block}</style><img src="data:image/png;base64,${big.toString('base64')}">`);
          fs.writeFileSync(pic.replace('.png', `-${n}.png`), await p.screenshot());
          await p.setViewportSize({ width: 512, height: 512 });
        }
        await p.close(); console.log('그림', ICONS + a.id + '.png');
      }
    }
    const qr = path.join(ROOT, ICONS, a.id + '-qr.png');
    if (!fs.existsSync(qr) || (REDRAW && !CHECK)) {
      if (CHECK) { bad++; console.log('없음', ICONS + a.id + '-qr.png'); }
      else {
        br = br || await require('playwright').chromium.launch();
        const p = await br.newPage({ viewport: { width: 640, height: 640 } });
        await p.setContent('<style>*{margin:0}body{background:#fff}svg{display:block;width:640px;height:640px}</style>' + QR.svg(qrUrl(a), 640)); fs.writeFileSync(qr, await p.screenshot()); await p.close(); console.log('QR', ICONS + a.id + '-qr.png');
      }
    }
    put(at + a.file + '.webmanifest', manifest(a), 'webmanifest');
    const h = path.join(ROOT, at + a.file + '.html'); if (!fs.existsSync(h)) { console.log('아직 없는 앱', a.file); continue; }
    const s = fs.readFileSync(h, 'utf8');
    if (a.made) { if (dress(a, s) !== s) { bad += CHECK ? 1 : 0; console.log('편 판은', a.made, '를 돌려 맞춤:', a.file); } } else put(at + a.file + '.html', dress(a, s), '설치 줄');
  }
  put('install-qr_guide.html', qrPage(), 'QR 한 장');
  if (br) await br.close();
  if (CHECK) console.log(bad ? `고칠 것 ${bad}` : '모두 맞음'); process.exitCode = bad ? 1 : 0;
})();
