/* 차름 공통 모듈: 앱으로 설치(installApp) — 원본은 common/installApp.js. 앱 안의 <script id="installApp">는 tools/sync-modules.py가 복사해 넣은 것이라 손으로 고치지 않는다.
   선생님 화면(처음 설정 화면)의 차름 로고 줄 오른쪽에 "설치하기"를 두고, 수업을 마친 화면에서도 권함. 학생 화면·관리 메뉴에는 나오지 않음.
   - 설치 창을 주는 브라우저(크롬·엣지)는 단추 한 번으로 설치 창. 안 주는 브라우저(아이폰·아이패드·맥 사파리·삼성 인터넷 등)는 그 브라우저에 맞는 순서를 보여 줌.
   - 카카오톡·네이버 같은 앱 안의 화면에서는 설치가 안 되므로 다른 브라우저로 여는 단추.
   - "나중에"를 누르면 14일 → 30일 쉬고, 세 번 누르면 권하는 말 없이 작은 단추만 남음. 설치했거나 설치한 앱으로 열었으면 아무것도 안 나옴.
   - www.charum.org 주소에서만 나옴: 아이콘·기록이 주소에 묶이므로 GitHub 주소로 설치하면 나중에 옛 주소에 남음. 서버에 불러오기 파일을 올리면 저절로 나옴.
   - homeLink 다음에 둠(로고 자리를 씀). 앱이 넘겨 줌: InstallApp.set({ id: '001', name: '도형 찾기', color: '#17766F' })
   아이콘·webmanifest·앱 머리 줄은 tools/app-install.js가 만듦. 저장 칸: charum.inst.<id>. 2026-12-23 */
window.InstallApp = (function () {
  var HOW = 'https://www.charum.org/study/doc.html?install_guide', DAY = 864e5;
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
  var on = location.hostname === 'www.charum.org' && top_ && !isApp;
  var ev = null, thanks = 0, box = null, key = '';

  function load() { try { return JSON.parse(localStorage.getItem('charum.inst.' + o.id)) || {}; } catch (e) { return {}; } }
  function keep(x) { var s = load(); for (var k in x) s[k] = x[k]; try { localStorage.setItem('charum.inst.' + o.id, JSON.stringify(s)); } catch (e) {} }
  function later() { var n = (load().no || 0) + 1; keep({ no: n, until: Date.now() + (n > 1 ? 30 : 14) * DAY }); tick(); }

  addEventListener('beforeinstallprompt', function (e) { if (!on) return; e.preventDefault(); ev = e; keep({ done: 0 }); tick(); });
  addEventListener('appinstalled', function () { ev = null; keep({ done: 1 }); if (on) { thanks = Date.now() + 9000; tick(); } });

  var SHARE = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 15V3.5M8 7l4-4 4 4M7.5 10.5H5.5v10h13v-10h-2"/></svg>';
  var DOWN = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 4v10M8 10.5l4 4 4-4M4.5 15.5v4h15v-4"/></svg>';
  /* 브라우저마다 직접 설치하는 순서 */
  function how() {
    var apart = '설치한 앱은 설정과 기록을 따로 저장합니다. 지금 이 화면에 넣은 학생 이름과 기록은 옮겨지지 않으니, 먼저 설치하고 설치한 앱에서 시작해 주세요.';
    var last = '다음부터는 새로 생긴 <b>' + o.name + '</b> 아이콘으로 엽니다.';
    if (inApp) return { s: ['화면 위나 아래의 <b>⋯</b> 또는 <b>⋮</b> 메뉴를 누릅니다.', '<b>' + (ios ? 'Safari로 열기' : '다른 브라우저로 열기') + '</b>를 누릅니다.', '새로 열린 화면에서 <b>설치하기</b>를 누릅니다.'] };
    if (firefox && !ios) return { s: ['이 주소를 <b>크롬</b>이나 <b>엣지</b>에서 엽니다.', '새로 열린 화면에서 <b>설치하기</b>를 누릅니다.'] };
    if (ios) return { s: ['공유 단추 <i>' + SHARE + '</i>를 누릅니다. 보이지 않으면 <b>⋯</b>를 먼저 누릅니다.', '<b>홈 화면에 추가</b>를 누릅니다. 목록에 없으면 아래로 내리거나 <b>더 보기</b>를 누릅니다.', '<b>추가</b>를 누릅니다. ' + last], n: apart };
    if (macSafari) return { s: ['화면 맨 위 메뉴의 <b>파일</b>을 누릅니다.', '<b>Dock에 추가</b> → <b>추가</b>를 누릅니다. ' + last], n: apart };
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
    + '.chInst .go{background:var(--ic);color:#fff}.chInst .no{border-color:transparent;background:none;color:#5E6A72;font-weight:500;padding:5px 8px}'
    + '.chInst button:focus-visible,#chInstHow button:focus-visible{outline:2px solid var(--ic);outline-offset:2px}'
    + '@media (pointer:coarse){.chInst button{min-height:42px}}'
    + '.chInst .w{display:none}.chInst.small .w{display:inline}'
    + '.chHomeSlot.inst,.chHomeSlot.inst.flow{height:auto;display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:6px 12px;margin:6px 0 10px;box-sizing:border-box;max-width:100%}.chHomeSlot.inst .chHomeA{position:static;margin-left:-4px}.chHomeSlot.inst .chInst{margin-left:auto}'
    + '#chInstFix{position:fixed;right:14px;z-index:60;max-width:calc(100vw - 120px)}'
    + '@media (max-width:600px){.chInst.full{flex-wrap:wrap;justify-content:flex-end;padding:9px 10px}.chInst.full .tx{flex:1 1 100%}.chHomeSlot.inst .chInst.full{width:100%}#chInstFix.full{flex-wrap:nowrap;padding:0;border:0;background:none;gap:2px}#chInstFix.full .tx{display:none}#chInstFix.full .w{display:inline}}'
    + '#endCover .chInst{border:0;background:none;padding:0;flex-direction:column;gap:12px;font-size:16px;text-align:center}'
    + '#chInstHow{--ic:#4E6A80;position:fixed;inset:0;z-index:2147483640;background:rgba(30,36,40,.45);display:flex;align-items:center;justify-content:center;padding:18px;font:400 16px/1.65 "Noto Sans KR","Apple SD Gothic Neo",sans-serif;color:#2B3236;word-break:keep-all;letter-spacing:0}'
    + '#chInstHow .p{box-sizing:border-box;width:100%;max-width:460px;max-height:100%;overflow:auto;background:#fff;border-radius:14px;padding:22px 24px 20px;text-align:left}'
    + '#chInstHow h2{font:700 20px/1.4 "Noto Sans KR","Apple SD Gothic Neo",sans-serif;margin:0 0 10px;color:#2B3236}#chInstHow ol{margin:0;padding:0 0 0 1.4em}#chInstHow li{margin:0 0 8px}'
    + '#chInstHow i{display:inline-block;vertical-align:-5px;width:22px;height:22px}#chInstHow svg{width:22px;height:22px;fill:none;stroke:var(--ic);stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}'
    + '#chInstHow .n{margin:12px 0 0;padding:10px 0 0;border-top:1px solid #DDE2E5;font-size:15px;color:#4A555B}'
    + '#chInstHow .r{display:flex;align-items:center;justify-content:space-between;gap:12px;margin-top:16px}#chInstHow a{color:var(--ic);font-size:15px}'
    + '#chInstHow button{font:700 16px/1 "Noto Sans KR","Apple SD Gothic Neo",sans-serif;min-height:44px;padding:0 22px;border-radius:8px;border:0;background:var(--ic);color:#fff;cursor:pointer}'
    + '@media print{.chInst,#chInstHow{display:none!important}}';
  document.head.appendChild(css);

  function quiet(el) { ['pointerdown', 'pointerup', 'mousedown', 'mouseup', 'touchstart', 'touchend', 'click', 'keydown', 'keyup'].forEach(function (t) { el.addEventListener(t, function (e) { e.stopPropagation(); }); }); }
  function openHow() {
    if (document.getElementById('chInstHow')) return;
    var h = how(), d = document.createElement('div'), back = document.activeElement; d.id = 'chInstHow'; d.style.setProperty('--ic', o.color);
    d.setAttribute('role', 'dialog'); d.setAttribute('aria-modal', 'true'); d.setAttribute('aria-label', '설치하는 법');
    d.innerHTML = '<div class="p"><h2>' + (inApp ? '다른 브라우저로 여는 법' : '이 기기에 설치하는 법') + '</h2><ol>' + h.s.map(function (x) { return '<li>' + x + '</li>'; }).join('') + '</ol>'
      + (h.n ? '<p class="n">' + h.n + '</p>' : '') + '<div class="r"><a href="' + HOW + '" target="_blank" rel="noopener">다른 기기에서 설치하는 법</a><button type="button">닫기</button></div></div>';
    function shut() { d.remove(); try { back && back.focus(); } catch (e) {} }
    quiet(d);
    d.addEventListener('click', function (e) { if (e.target === d || e.target.tagName === 'BUTTON') shut(); });
    d.addEventListener('keydown', function (e) { if (e.key === 'Escape') shut(); });
    document.body.appendChild(d); d.querySelector('button').focus();
  }
  function go() {
    if (ev) {
      var e = ev; ev = null;
      try { e.prompt(); e.userChoice.then(function (r) { if (r && r.outcome === 'dismissed') later(); else tick(); }, tick); } catch (x) { openHow(); }
      return;
    }
    if (kakao) { location.href = 'kakaotalk://web/openExternal?url=' + encodeURIComponent(location.href); return; }
    if (inApp && android) { location.href = 'intent://' + location.host + location.pathname + '#Intent;scheme=https;package=com.android.chrome;end'; return; }
    openHow();
  }
  /* full 권하는 말까지 · small 작은 단추만 · thanks 설치 뒤 한마디 · '' 없음 */
  function state() {
    if (!on || !o.id) return '';
    if (thanks > Date.now()) return 'thanks';
    var s = load(); if (s.done && !ev) return '';
    var ask = ev || ios || macSafari || samsung || inApp;
    return ask && !((s.no || 0) >= 3) && !(s.until > Date.now()) ? 'full' : 'small';
  }
  function text(st) {
    if (st === 'thanks') return '설치했습니다. 다음부터는 아이콘으로 여세요.';
    if (inApp) return '이 화면에서는 설치할 수 없습니다. 다른 브라우저로 열어 주세요.';
    if (ios || macSafari) return '설치하면 아이콘으로 바로 열립니다. 먼저 설치한 뒤 시작해 주세요.';
    return '설치하면 아이콘으로 바로 열 수 있습니다.';
  }
  function fill(el, st, end) {
    var label = inApp ? (kakao || android ? '다른 브라우저로 열기' : '여는 법 보기') : '설치하기';
    el.className = 'chInst ' + st; el.style.setProperty('--ic', o.color);
    el.innerHTML = (st === 'small' ? '' : '<span class="tx"></span>') + (st === 'thanks' ? '' : '<button type="button" class="go">' + (inApp ? '' : '<span class="w">앱으로 </span>') + label + '</button>')
      + (st === 'full' && !end ? '<button type="button" class="no">나중에</button>' : '');
    var tx = el.querySelector('.tx'); if (tx) tx.textContent = end && st === 'full' && !inApp ? '설치해 두면 다음 수업은 아이콘으로 바로 시작할 수 있습니다.' : text(st);
    var g = el.querySelector('.go'), n = el.querySelector('.no');
    if (g) { if (st === 'small') g.classList.remove('go'); g.onclick = go; } if (n) n.onclick = later;
  }
  function shown(el) { if (!el || !el.isConnected) return false; var r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0; }
  function tick() {
    if (!document.body) return;
    var st = state(), c = document.body.classList, slot = document.querySelector('.chHomeSlot'), logo = document.getElementById('chHome');
    /* 수업을 마친 화면 */
    var cover = document.querySelector('#endCover .c'), e = document.getElementById('chInstEnd');
    if (cover && (st === 'full' || st === 'thanks')) { if (!e) { e = document.createElement('div'); e.id = 'chInstEnd'; quiet(e); cover.appendChild(e); } if (e.dataset.st !== st) { e.dataset.st = st; fill(e, st, true); } }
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
  setInterval(tick, 500);
  return { set: function (x) { for (var k in x) o[k] = x[k]; tick(); }, how: openHow };
})();
