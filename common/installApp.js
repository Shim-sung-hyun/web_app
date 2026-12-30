/* 차름 공통 모듈: 앱으로 설치(installApp) — 원본은 common/installApp.js. 앱 안의 <script id="installApp">는 tools/sync-modules.py가 복사해 넣은 것이라 손으로 고치지 않는다.
   선생님 화면(처음 설정 화면)의 차름 로고 줄 오른쪽에 "설치하기"를 두고, 수업을 마친 화면에서도 권함. 학생 화면·관리 메뉴에는 나오지 않음.
   - 설치 창을 주는 브라우저(크롬·엣지)는 단추 한 번으로 설치 창. 안 주는 브라우저(아이폰·아이패드·맥 사파리·삼성 인터넷 등)는 그 브라우저에 맞는 순서를 보여 줌.
   - 카카오톡·네이버 같은 앱 안의 화면에서는 설치가 안 되므로 다른 브라우저로 여는 단추.
   - "나중에"를 누르면 14일 → 30일 쉬고, 세 번 누르면 권하는 말 없이 작은 단추만 남음. 설치했거나 설치한 앱으로 열었으면 아무것도 안 나옴.
   - www.charum.org 주소에서만 나옴: 아이콘·기록이 주소에 묶이므로 GitHub 주소로 설치하면 나중에 옛 주소에 남음. 서버에 불러오기 파일을 올리면 저절로 나옴.
   - homeLink 다음에 둠(로고 자리를 씀). 앱이 넘겨 줌: InstallApp.set({ id: '001', name: '도형 찾기', color: '#17766F' })
   - QR(2026-12-23 선생님): 넓은 화면에는 "QR로 설치" 단추 → 이 앱 주소의 QR. 휴대폰·패드로 찍으면 앱이 주소 끝 ?install로 열려 설치 화면이 바로 뜸(설치한 앱에서도 QR 단추는 보임 — 다른 기기에 설치할 때).
     QR 그림 media/brand/icons/<id>-qr.png, 모든 앱 QR 한 장은 install-qr_guide.html — 둘 다 tools/app-install.js가 만듦.
   - 설치가 끝날 때까지 안내(2026-12-29 선생님): 안드로이드는 '설치'를 누른 순간 appinstalled가 오고 아이콘은 한참 뒤에 생김 → 누른 뒤 창을 켜 두고 "설치하고 있습니다"와 늦을 수 있다는 말을 보임.
     정말 깔렸는지는 getInstalledRelatedApps로 2초마다 물어봄(webmanifest의 related_applications). 알 수 없는 브라우저에서는 끝났다고 말하지 않고, 아이콘이 보이면 닫게 함. 컴퓨터는 appinstalled를 그대로 믿음.
   - 설치한 뒤 찾기(2026-12-31 선생님: 맥에서 아이콘을 못 찾음, 휴대폰에서 곧바로 '닫기'를 누르는 사람이 많음): 창을 닫으면 화면 아래 작은 줄(#chInstBar)로 이어서 알리고, 끝나면 안드로이드는 '앱 열기', 컴퓨터는 '찾는 법'(where). 전체 화면(수업 중)에는 안 보임. 새로 고쳐도 10분 안이면 이어서 물어봄.
     '앱 열기'는 intent 주소 — 못 열면 이 화면이 ?install로 다시 열리고, 그때는 단추 없이 찾는 자리만 보임. 맥·윈도에는 긴 이름(webmanifest name)으로 깔려 full로 받음.
   - 앱이 다른 화면에서 따로 권할 때(016의 급식 화면): InstallApp.state()가 'full'이면 권해도 되는 때, 단추에는 InstallApp.go / later / never(설치 안 함 — 그만 권하고 작은 단추만). InstallApp.set({ days: 7 })이면 '나중에'는 늘 그 날수만 쉬고 저절로 그만두지 않음. apart는 설치한 앱이 기록을 따로 두는 기기(아이폰·맥 사파리).
   아이콘·webmanifest·앱 머리 줄은 tools/app-install.js가 만듦. 저장 칸: charum.inst.<id>. 2026-12-23 */
window.InstallApp = (function () {
  var HOW = 'https://www.charum.org/study/doc.html?install_guide', ALLQR = 'https://www.charum.org/study/doc.html?install-qr_guide';
  var PIC = 'https://shim-sung-hyun.github.io/web_app/media/brand/icons/', DAY = 864e5, born = Date.now();
  var o = { id: '', name: '이 앱', color: '#4E6A80' };
  var ua = navigator.userAgent || '';
  var ios = /iPhone|iPad|iPod/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1);
  var android = /Android/.test(ua), kakao = /KAKAOTALK/i.test(ua);
  var inApp = kakao || /NAVER\(|DaumApps|Line\/|FBAN|FBAV|Instagram|; wv\)/.test(ua);
  var samsung = /SamsungBrowser/.test(ua), whale = /Whale\//.test(ua), edge = /Edg(e|A|iOS)?\//.test(ua), firefox = /Firefox|FxiOS/.test(ua);
  var macSafari = !ios && /Macintosh/.test(ua) && /Safari/.test(ua) && !/Chrome|Chromium|Edg|Whale|Firefox/.test(ua);
  function mm(m) { try { return matchMedia('(display-mode: ' + m + ')').matches; } catch (e) { return false; } }
  /* 열 때 한 번만 봄: 수업 중 전체 화면이 되면 display-mode가 바뀌므로 */
  var isApp = mm('standalone') || mm('minimal-ui') || mm('window-controls-overlay') || navigator.standalone === true;
  var top_ = true; try { top_ = window.top === window; } catch (e) { top_ = false; }
  var here = location.hostname === 'www.charum.org' && top_, on = here && !isApp;
  var byQr = on && /[?&]install\b/.test(location.search);   /* QR로 들어옴 → 설치 화면을 바로 */
  if (/[?&]install\b/.test(location.search)) try { history.replaceState(history.state, '', location.pathname + location.hash); } catch (e) {}
  var asks = !ios && 'onbeforeinstallprompt' in window;   /* 설치 창을 줄 수 있는 브라우저(크롬·엣지) */
  var ev = null, thanks = 0, began = 0, ended = 0, slow = 0, box = null, key = '', told = 0, bar = null, barKey = '';
  var mac = !ios && /Macintosh/.test(ua), win = /Windows/.test(ua), tried = false;   /* tried: '앱 열기'가 안 되어 되돌아옴 */
  try { tried = !!sessionStorage.getItem('charum.inst.tried'); sessionStorage.removeItem('charum.inst.tried'); } catch (e) {}
  function full() { return ios || android ? o.name : o.full || o.name; }

  function load() { try { return JSON.parse(localStorage.getItem('charum.inst.' + o.id)) || {}; } catch (e) { return {}; } }
  function keep(x) { var s = load(); for (var k in x) s[k] = x[k]; try { localStorage.setItem('charum.inst.' + o.id, JSON.stringify(s)); } catch (e) {} }
  function never() { keep({ no: 99 }); tick(); }
  function later() { if (o.days) { keep({ until: Date.now() + o.days * DAY }); tick(); return; } var n = (load().no || 0) + 1; keep({ no: n, until: Date.now() + (n > 1 ? 30 : 14) * DAY }); tick(); }

  addEventListener('beforeinstallprompt', function (e) { if (!on) return; e.preventDefault(); if (began) return; ev = e; ended = slow = told = 0; keep({ done: 0 }); tick(); draw(); });
  addEventListener('appinstalled', function () { ev = null; keep({ done: 1 }); if (!on) return; if (android) begin(); else finish(); });
  /* 설치하는 동안: began = 누른 때, 끝났는지 물어봄 */
  function begin() { if (began || thanks) return; began = Date.now(); told = 0; keep({ t: began }); ask(); tick(); draw(); }
  function finish() { began = 0; ended = 1; thanks = Date.now() + 9000; keep({ done: 1, t: 0 }); tick(); draw(); }
  function ask() {
    if (!began) return;
    if (Date.now() - began > 3e5) { began = 0; keep({ done: 1, t: 0 }); tick(); return; }   /* 5분이 지나면 그만 물어봄(창의 말은 그대로) */
    if (navigator.getInstalledRelatedApps) try { navigator.getInstalledRelatedApps().then(function (l) { if (began && (l || []).some(function (a) { return a.platform === 'webapp'; })) finish(); }, function () {}); } catch (e) {}
    setTimeout(ask, 2000);
  }

  /* 안드로이드: 설치한 앱으로 넘어감. 누를 때만 됨 */
  function openApp() {
    try { sessionStorage.setItem('charum.inst.tried', '1'); } catch (e) {}
    var u = location.host + location.pathname + '?install'; location.href = 'intent://' + u + '#Intent;scheme=https;S.browser_fallback_url=' + encodeURIComponent('https://' + u) + ';end';
  }
  /* 설치한 앱을 찾는 자리 */
  function where() {
    var n = full(), t = n.replace(/[?!]/g, ''), rago = (t.charCodeAt(t.length - 1) - 44032) % 28 ? '이라고' : '라고';
    if (android) return '<p>홈 화면에서 <b>' + n + '</b> 아이콘을 찾습니다. 없으면 홈 화면을 위로 쓸어 올려 앱 목록에서 찾습니다.</p>';
    if (ios) return '<p>홈 화면의 뒤쪽을 넘겨 <b>' + n + '</b> 아이콘을 찾습니다. 없으면 홈 화면 가운데를 아래로 쓸어내리고 이름을 씁니다.</p>';
    if (macSafari) return '<p>화면 아래 <b>Dock</b>에서 <b>' + n + '</b> 아이콘을 찾습니다.</p>';
    if (mac) return '<ol><li><b>command(⌘)</b>와 <b>스페이스</b>를 함께 누르고, <b>' + t + '</b>' + rago + ' 쓴 다음 <b>return</b>을 누릅니다.</li><li>앱이 열리면 화면 아래 Dock의 그 아이콘을 <b>오른쪽 클릭</b> → <b>옵션</b> → <b>Dock에 유지</b>를 누릅니다. 다음부터는 Dock에서 바로 엽니다.</li></ol><p class="n">파일은 Finder의 <b>이동 → 홈 → 응용 프로그램</b> 안 <b>' + (edge ? 'Edge' : 'Chrome') + ' 앱</b> 폴더에 있습니다.</p>';
    if (win) return '<ol><li><b>시작</b> 단추를 누르고 <b>' + t + '</b>' + rago + ' 쓴 다음 <b>Enter</b>를 누릅니다. 바탕 화면에 아이콘이 생기기도 합니다.</li><li>앱이 열리면 화면 아래의 그 아이콘을 <b>오른쪽 클릭</b> → <b>작업 표시줄에 고정</b>을 누릅니다. 다음부터는 거기서 바로 엽니다.</li></ol>';
    return '<p>바탕 화면이나 앱 목록에서 <b>' + n + '</b> 아이콘을 찾습니다.</p>';
  }

  var SHARE = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 15V3.5M8 7l4-4 4 4M7.5 10.5H5.5v10h13v-10h-2"/></svg>';
  var DOWN = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 4v10M8 10.5l4 4 4-4M4.5 15.5v4h15v-4"/></svg>';
  var QRI = '<svg class="qi" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 4h6v6H4zM14 4h6v6h-6zM4 14h6v6H4zM14 14h2.5v2.5H14zM20 14v2.5M17 20h3v-1M14 20v-.5"/></svg>';
  /* 브라우저마다 직접 설치하는 순서 */
  function how() {
    var apart = '설치한 앱은 설정과 기록을 따로 저장합니다. 지금 이 화면에 넣은 학생 이름과 기록은 옮겨지지 않으니, 먼저 설치하고 설치한 앱에서 시작해 주세요.';
    var last = '다음부터는 새로 생긴 <b>' + full() + '</b> 아이콘으로 엽니다.';
    if (inApp) return { s: ['화면 위나 아래의 <b>⋯</b> 또는 <b>⋮</b> 메뉴를 누릅니다.', '<b>' + (ios ? 'Safari로 열기' : '다른 브라우저로 열기') + '</b>를 누릅니다.', '새로 열린 화면에서 <b>설치하기</b>를 누릅니다.'] };
    if (firefox && !ios) return { s: ['이 주소를 <b>크롬</b>이나 <b>엣지</b>에서 엽니다.', '새로 열린 화면에서 <b>설치하기</b>를 누릅니다.'] };
    if (ios) return { s: ['공유 단추 <i>' + SHARE + '</i>를 누릅니다. 보이지 않으면 <b>⋯</b>를 먼저 누릅니다.', '<b>홈 화면에 추가</b>를 누릅니다. 목록에 없으면 아래로 내리거나 <b>더 보기</b>를 누릅니다.', '<b>추가</b>를 누릅니다. 홈 화면 뒤쪽에 <b>' + o.name + '</b> 아이콘이 생기고, 다음부터는 그것으로 엽니다.'], n: apart };
    if (macSafari) return { s: ['화면 맨 위 메뉴의 <b>파일</b>을 누릅니다.', '<b>Dock에 추가</b> → <b>추가</b>를 누릅니다. 화면 아래 Dock에 생긴 아이콘으로 엽니다.'], n: apart };
    if (samsung) return { s: ['아래쪽 <b>≡</b>를 누릅니다.', '<b>현재 페이지 추가</b> → <b>홈 화면</b>을 누릅니다. ' + last] };
    if (whale) return { s: ['주소창 오른쪽이나 메뉴에 <b>앱 설치</b>가 있으면 누릅니다.', '없으면 이 주소를 <b>크롬</b>이나 <b>엣지</b>에서 열어 설치합니다.'] };
    if (android) return { s: ['오른쪽 위 <b>⋮</b>를 누릅니다.', '<b>홈 화면에 추가</b> → <b>설치</b>를 누릅니다. ' + last] };
    if (edge) return { s: ['오른쪽 위 <b>⋯</b> → <b>앱</b>을 누릅니다. 없으면 <b>기타 도구</b> 안에 있습니다.', '<b>이 사이트를 앱으로 설치</b>를 누릅니다. ' + last], n: '주소창 오른쪽에 <b>앱에서 열기</b>가 보이면 이미 설치된 것입니다.' };
    return { s: ['주소창 오른쪽의 설치 단추 <i>' + DOWN + '</i>를 누릅니다.', '단추가 없으면 오른쪽 위 <b>⋮</b> → <b>전송, 저장, 공유</b> → <b>페이지를 앱으로 설치</b>를 누릅니다. ' + last], n: '주소창 오른쪽에 <b>앱에서 열기</b>가 보이면 이미 설치된 것입니다.' };
  }

  var css = document.createElement('style');
  css.textContent = '.chInst{--ic:#4E6A80;box-sizing:border-box;display:flex;align-items:center;gap:6px 10px;font:500 14px/1.45 "Noto Sans KR","Apple SD Gothic Neo",sans-serif;color:#33404A;text-align:left;letter-spacing:0;word-break:keep-all}'
    + '.chInst.full{padding:5px 6px 5px 14px;background:rgba(255,255,255,.94);border:1px solid var(--ic);border-radius:10px}'
    + '.chInst button{font:inherit;font-weight:700;margin:0;min-height:34px;padding:5px 14px;border-radius:7px;border:1px solid var(--ic);background:#fff;color:var(--ic);cursor:pointer;white-space:nowrap;box-shadow:none;letter-spacing:0}'
    + '.chInst .go{background:var(--ic);color:#fff}.chInst .qr{display:none;align-items:center;gap:6px;font-weight:500;padding:5px 12px 5px 9px}.chInst .qi{width:18px;height:18px;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linejoin:round}@media (min-width:700px){.chInst .qr{display:inline-flex}}.chInst .no{border-color:transparent;background:none;color:#5E6A72;font-weight:500;padding:5px 8px}'
    + '.chInst button:focus-visible,#chInstHow button:focus-visible{outline:2px solid var(--ic);outline-offset:2px}'
    + '@media (pointer:coarse){.chInst button{min-height:42px}}'
    + '.chInst .w{display:none}.chInst.small .w{display:inline}'
    + '.chHomeSlot.inst,.chHomeSlot.inst.flow{height:auto;display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:6px 12px;margin:6px 0 10px;box-sizing:border-box;max-width:100%}.chHomeSlot.inst .chHomeA{position:static;margin-left:-4px}.chHomeSlot.inst .chInst{margin-left:auto}'
    + '#chInstFix{position:fixed;right:14px;z-index:60;max-width:calc(100vw - 120px)}'
    + '@media (max-width:600px){.chInst.full{flex-wrap:wrap;justify-content:flex-end;padding:9px 10px}.chInst.full .tx{flex:1 1 100%}.chHomeSlot.inst .chInst.full{width:100%}}'
    + '@media (max-width:1000px){#chInstFix.full{flex-wrap:nowrap;padding:0;border:0;background:none;gap:2px}#chInstFix.full .tx{display:none}#chInstFix.full .w{display:inline}}'
    + '#endCover .chInst{border:0;background:none;padding:0;flex-direction:column;gap:12px;font-size:16px;text-align:center}'
    + '#chInstHow{--ic:#4E6A80;position:fixed;inset:0;z-index:2147483640;background:rgba(30,36,40,.45);display:flex;align-items:center;justify-content:center;padding:18px;font:400 16px/1.65 "Noto Sans KR","Apple SD Gothic Neo",sans-serif;color:#2B3236;word-break:keep-all;letter-spacing:0}'
    + '#chInstHow .p{box-sizing:border-box;width:100%;max-width:460px;max-height:100%;overflow:auto;background:#fff;border-radius:14px;padding:22px 24px 20px;text-align:left}'
    + '#chInstHow h2{font:700 20px/1.4 "Noto Sans KR","Apple SD Gothic Neo",sans-serif;margin:0 0 10px;color:#2B3236}#chInstHow ol{margin:0;padding:0 0 0 1.4em}#chInstHow li{margin:0 0 8px}'
    + '#chInstHow i{display:inline-block;vertical-align:-5px;width:22px;height:22px}#chInstHow svg{width:22px;height:22px;fill:none;stroke:var(--ic);stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}'
    + '#chInstHow .n{margin:12px 0 0;padding:10px 0 0;border-top:1px solid #DDE2E5;font-size:15px;color:#4A555B}'
    + '#chInstHow .q{display:block;width:min(100%,250px);margin:0 auto 10px;image-rendering:pixelated}#chInstHow .hd{display:flex;align-items:center;gap:14px;margin:0 0 14px}#chInstHow .hd img{width:64px;height:64px;border-radius:14px}#chInstHow .hd h2{margin:0}#chInstHow p{margin:0 0 12px}'
    + '#chInstHow .bar{height:6px;border-radius:3px;background:#DDE2E5;overflow:hidden;margin:2px 0 14px}#chInstHow .bar i{display:block;width:32%;height:100%;border-radius:3px;background:var(--ic);animation:chInstGo 1.8s ease-in-out infinite alternate}@keyframes chInstGo{from{transform:translateX(0)}to{transform:translateX(212%)}}@media (prefers-reduced-motion:reduce){#chInstHow .bar i{animation:none;width:100%;opacity:.45}}'
    + '#chInstHow .do{display:block;width:100%;text-align:center;min-height:56px;font-size:19px;margin:4px 0 20px}#chInstHow .p.in .r button,#chInstHow .p.ev .r button,#chInstHow .p.steps .r button,#chInstHow .p.wait .r button{background:none;color:#4A555B;border:1px solid #AEB8BD;font-weight:500;padding:0 14px}'
    + '#chInstHow .r{display:flex;align-items:center;justify-content:space-between;gap:12px;margin-top:16px}#chInstHow a{color:var(--ic);font-size:15px}'
    + '#chInstHow button{font:700 16px/1 "Noto Sans KR","Apple SD Gothic Neo",sans-serif;min-height:44px;padding:0 22px;border-radius:8px;border:0;background:var(--ic);color:#fff;cursor:pointer}'
    + '#chInstBar{--ic:#4E6A80;position:fixed;left:50%;bottom:calc(16px + env(safe-area-inset-bottom,0px));transform:translateX(-50%);z-index:2147483600;box-sizing:border-box;width:max-content;max-width:calc(100vw - 24px);display:flex;align-items:center;gap:8px 12px;padding:10px 10px 10px 16px;background:#fff;color:#2B3236;border:1px solid var(--ic);border-radius:12px;box-shadow:0 3px 14px rgba(30,36,40,.22);font:400 16px/1.5 "Noto Sans KR","Apple SD Gothic Neo",sans-serif;word-break:keep-all;letter-spacing:0;text-align:left}'
    + '#chInstBar button{font:700 16px/1 "Noto Sans KR","Apple SD Gothic Neo",sans-serif;margin:0;min-height:44px;padding:0 16px;border-radius:8px;border:0;background:var(--ic);color:#fff;cursor:pointer;white-space:nowrap}#chInstBar .x{background:none;color:#4A555B;font-weight:500;padding:0 10px}@media (max-width:600px){#chInstBar{width:calc(100vw - 24px);flex-wrap:wrap;justify-content:flex-end}#chInstBar span{flex:1 1 100%}}'
    + '@media print{.chInst,#chInstBar,#chInstHow{display:none!important}}';
  document.head.appendChild(css);

  function quiet(el) { ['pointerdown', 'pointerup', 'mousedown', 'mouseup', 'touchstart', 'touchend', 'click', 'keydown', 'keyup'].forEach(function (t) { el.addEventListener(t, function (e) { e.stopPropagation(); }); }); }
  var pane = null, paneKind = '', paneKey = '', busy = false;
  function open(kind) {
    if (pane) return;
    var d = document.createElement('div'), back = document.activeElement; d.id = 'chInstHow'; d.style.setProperty('--ic', o.color);
    d.setAttribute('role', 'dialog'); d.setAttribute('aria-modal', 'true');
    d.shut = function () { d.remove(); pane = null; try { back && back.focus(); } catch (e) {} };
    quiet(d);
    d.addEventListener('click', function (e) { var b = e.target.closest ? e.target.closest('button') : null; if (b && b.className === 'do') { go(); return; } if (b && b.className === 'do opn') { openApp(); return; } if (e.target === d || b) d.shut(); });
    d.addEventListener('keydown', function (e) { if (e.key === 'Escape') d.shut(); });
    pane = d; paneKind = kind; paneKey = ''; document.body.appendChild(d); draw(); var f = d.querySelector('button'); if (f) f.focus();
  }
  function openHow() { open('how'); }
  function steps(h) { return '<ol>' + h.s.map(function (x) { return '<li>' + x + '</li>'; }).join('') + '</ol>' + (h.n ? '<p class="n">' + h.n + '</p>' : ''); }
  function foot(link, word, close) { return '<div class="r"><a href="' + link + '" target="_blank" rel="noopener">' + word + '</a><button type="button">' + close + '</button></div>'; }
  function draw() {
    if (!pane || busy) return;
    var k = paneKind, t = '', h = '';
    if (k === 'qr') {
      t = '휴대폰·패드에 설치하기';
      h = '<h2>' + t + '</h2><img class="q" alt="' + o.name + ' 설치 QR" src="' + PIC + o.id + '-qr.png"><ol><li>휴대폰이나 패드의 <b>카메라</b>로 QR을 비춥니다.</li><li>화면에 뜬 주소를 누르면 <b>' + o.name + '</b> 설치 화면이 열립니다.</li></ol>'
        + '<p class="n">학생 이름과 기록은 기기마다 따로 저장됩니다.</p>' + foot(ALLQR, '모든 앱 QR 보기 · 출력', '닫기');
    } else if (k === 'how') {
      t = inApp ? '다른 브라우저로 여는 법' : '이 기기에 설치하는 법';
      h = '<h2>' + t + '</h2>' + steps(how()) + foot(HOW, '다른 기기에서 설치하는 법', '닫기');
    } else {   /* QR로 들어옴 */
      t = full() + ' 설치하기'; var s = load(), m; if (began) slow = Date.now() - began > 18e4 ? 3 : Date.now() - began > 45000 ? 2 : 1;
      if (slow && !ended && !ev) {
        t = full() + ' 설치 중'; k = 'busy';
        m = (slow === 3 ? '' : '<div class="bar" aria-hidden="true"><i></i></div>') + '<p role="status">' + (slow === 1 ? '설치하고 있습니다. 기기나 인터넷에 따라 1분 넘게 걸릴 수 있으니 잠시 기다려 주세요.' : slow === 2 ? '조금 오래 걸리고 있습니다. 멈춘 것이 아니니 조금 더 기다려 주세요.' : '지금쯤 설치가 끝났을 수 있습니다. 아이콘이 생겼는지 확인해 주세요.') + '</p><p class="n">' + '이 창을 닫아도 설치는 이어집니다. 끝나면 화면 아래에 알려 드립니다.</p>';
      }
      else if (ended || (s.done && !ev)) { if (ended) t = full() + ' 설치 끝'; m = '<p role="status">' + (ended ? '설치했습니다. ' : '이미 설치되어 있습니다. ') + (android && !tried ? '' : '이렇게 엽니다.') + '</p>' + (android && !tried ? '<button type="button" class="do opn">앱 열기</button>' : '') + where(); k = 'done'; told = 1; }
      else if (ev) { m = '<button type="button" class="do">설치하기</button>'; k = 'ev'; }
      else if (inApp && (kakao || android)) { m = '<p>이 화면에서는 설치할 수 없습니다.</p><button type="button" class="do">다른 브라우저로 열기</button>'; k = 'in'; }
      else if (asks && Date.now() - born < 5000) { m = '<p>설치 준비를 하고 있습니다. 잠시만 기다려 주세요.</p>'; k = 'wait'; }
      else { m = steps(how()); k = 'steps'; }
      h = '<div class="hd"><img alt="" src="' + PIC + o.id + '-180.png"><h2>' + t + '</h2></div>' + m + foot(HOW, '설치가 안 될 때', k === 'done' || k === 'busy' ? '닫기' : '설치하지 않고 열기');
    }
    if (paneKey === h) return; paneKey = h;
    pane.setAttribute('aria-label', t); pane.innerHTML = '<div class="p ' + k + '">' + h + '</div>';
  }
  function go() {
    if (ev) {
      var e = ev; ev = null; busy = true;
      try { e.prompt(); e.userChoice.then(function (r) { busy = false; if (r && r.outcome === 'dismissed') later(); else { if (pane && paneKind !== 'in') pane.shut(); begin(); if (!pane) open('in'); } paneKey = ''; draw(); }, function () { busy = false; tick(); draw(); }); } catch (x) { busy = false; openHow(); }
      return;
    }
    if (kakao) { location.href = 'kakaotalk://web/openExternal?url=' + encodeURIComponent(location.origin + location.pathname + '?install'); return; }
    if (inApp && android) { location.href = 'intent://' + location.host + location.pathname + '?install#Intent;scheme=https;package=com.android.chrome;end'; return; }
    if (!pane) openHow();
  }
  /* 창을 닫은 뒤: 화면 아래 작은 줄로 이어서 알림. 끝났다는 말을 창에서 보았으면(told) 안 나옴 */
  function drawBar() {
    var k = !on || pane || document.fullscreenElement || document.webkitFullscreenElement ? '' : began ? (Date.now() - began > 18e4 ? 'late' : 'busy') : ended && !told ? 'done' : '';
    if (k === barKey) return; barKey = k; if (bar) { bar.remove(); bar = null; } if (!k) return;
    bar = document.createElement('div'); bar.id = 'chInstBar'; bar.style.setProperty('--ic', o.color); bar.setAttribute('role', 'status'); quiet(bar);
    bar.innerHTML = '<span>' + (k === 'busy' ? '<b>' + full() + '</b> 앱을 설치하고 있습니다. 끝나면 알려 드립니다.' : k === 'late' ? '설치가 끝났을 수 있습니다. 홈 화면에서 <b>' + full() + '</b> 아이콘을 찾아보세요.' : '<b>' + full() + '</b> 앱을 설치했습니다.') + '</span>'
      + (k === 'done' ? '<button type="button" class="x">닫기</button><button type="button" class="y">' + (android ? '앱 열기' : '찾는 법') + '</button>' : '');
    var x = bar.querySelector('.x'), y = bar.querySelector('.y'); if (x) x.onclick = function () { told = 1; drawBar(); }; if (y) y.onclick = function () { if (android) openApp(); else { open('in'); drawBar(); } };
    document.body.appendChild(bar);
  }
  /* full 권하는 말까지 · small 작은 단추만 · thanks 설치 뒤 한마디 · '' 없음 */
  function state() {
    if (!on || !o.id) return '';
    if (began) return 'busy';
    if (thanks > Date.now()) return 'thanks';
    var s = load(); if (s.done && !ev) return '';
    var ask = ev || ios || macSafari || samsung || inApp;
    return ask && !((s.no || 0) >= 3) && !(s.until > Date.now()) ? 'full' : 'small';
  }
  function text(st) {
    if (st === 'busy') return '설치하고 있습니다. 조금 걸릴 수 있습니다.';
    if (st === 'thanks') return '설치했습니다. 다음부터는 아이콘으로 여세요.';
    if (inApp) return '이 화면에서는 설치할 수 없습니다. 다른 브라우저로 열어 주세요.';
    if (ios || macSafari) return '설치하면 아이콘으로 바로 열립니다. 먼저 설치한 뒤 시작해 주세요.';
    return '설치하면 아이콘으로 바로 열 수 있습니다.';
  }
  function fill(el, st, end) {
    var label = inApp ? (kakao || android ? '다른 브라우저로 열기' : '여는 법 보기') : '설치하기';
    el.className = 'chInst ' + st; el.style.setProperty('--ic', o.color);
    el.innerHTML = (st === 'small' || st === 'only' ? '' : '<span class="tx"></span>') + (st === 'thanks' || st === 'busy' || st === 'only' ? '' : '<button type="button" class="go">' + (inApp ? '' : '<span class="w">앱으로 </span>') + label + '</button>')
      + (st === 'full' && !end ? '<button type="button" class="no">나중에</button>' : '') + (end ? '' : '<button type="button" class="qr">' + QRI + 'QR로 설치</button>');
    var tx = el.querySelector('.tx'); if (tx) tx.textContent = end && st === 'full' && !inApp ? '설치해 두면 다음 수업은 아이콘으로 바로 시작할 수 있습니다.' : text(st);
    var g = el.querySelector('.go'), n = el.querySelector('.no');
    if (g) { if (st === 'small') g.classList.remove('go'); g.onclick = go; } if (n) n.onclick = later;
    var q = el.querySelector('.qr'); if (q) q.onclick = function () { open('qr'); };
  }
  function wide() { try { return matchMedia('(min-width:700px)').matches; } catch (e) { return false; } }
  function shown(el) { if (!el || !el.isConnected) return false; var r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0; }
  function tick() {
    if (!document.body) return;
    drawBar(); var st = state(); if (bar && (st === 'busy' || st === 'thanks')) st = ''; st = st || (here && o.id && wide() ? 'only' : ''), c = document.body.classList, slot = document.querySelector('.chHomeSlot'), logo = document.getElementById('chHome');
    /* 수업을 마친 화면 */
    var cover = document.querySelector('#endCover .c'), e = document.getElementById('chInstEnd');
    if (cover && (st === 'full' || st === 'thanks' || st === 'busy')) { if (!e) { e = document.createElement('div'); e.id = 'chInstEnd'; quiet(e); cover.appendChild(e); } if (e.dataset.st !== st) { e.dataset.st = st; fill(e, st, true); } }
    else if (e) e.remove();
    /* 처음 설정 화면: 카드 위 로고 줄 / 카드가 없는 앱은 고정 로고와 같은 높이 오른쪽(좁으면 말을 빼고 단추만 — 제목을 가리지 않게) */
    var inSlot = !!slot && shown(slot.querySelector('.chHomeA'))   /* 로고 줄은 높이가 0일 때가 있어 로고로 잼 */,
      fix = !inSlot && logo && logo.classList.contains('on');
    var show = st && !cover && !c.contains('admin') && !c.contains('tmode') && (inSlot || fix);
    if (slot) {
      slot.classList.toggle('inst', !!(show && inSlot));
      var card = slot.nextElementSibling, w = show && inSlot && card ? card.offsetWidth : 0;   /* 로고 줄 폭을 카드에 맞춤(가운데로 모이는 화면 005) */
      if (!w) slot.style.width = ''; else if (Math.abs(slot.offsetWidth - w) > 3) slot.style.width = w + 'px';
    }
    if (!show) { if (box) { box.remove(); box = null; key = ''; } return; }
    if (!box) { box = document.createElement('div'); quiet(box); key = ''; }
    var home = inSlot ? slot : document.body; if (box.parentNode !== home) { home.appendChild(box); key = ''; }
    if (key !== st + inSlot) { key = st + inSlot; fill(box, st); box.id = inSlot ? 'chInstIn' : 'chInstFix'; if (inSlot) box.style.top = ''; }
    if (!inSlot) { var t = Math.max(8, Math.round(logo.getBoundingClientRect().top - 2)) + 'px'; if (box.style.top !== t) box.style.top = t; }
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', tick); else tick();
  setInterval(function () { tick(); if (paneKind === 'in') draw(); }, 500);
  return { set: function (x) { for (var k in x) o[k] = x[k]; var t0 = on && android && x.id && !began ? load().t : 0; if (t0 && Date.now() - t0 < 6e5) { began = Math.max(t0, Date.now() - 12e4); ask(); } tick(); if (byQr && o.id) { byQr = false; open('in'); } }, how: openHow, state: state, go: go, later: later, never: never, apart: ios || macSafari, label: inApp ? '다른 브라우저로 열기' : '설치하기' };
})();
