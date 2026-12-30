/* 깃허브 주소 → 정식 주소(2026-12-30 선생님: 앱 여는 단추도 charum.org로) — 원본은 common/appMove.js, 앱의 "/설치" 줄 바로 뒤에 넣음(화면을 그리기 전에 돌아야 함)
   · 깃허브 주소로 열면: 정식 주소가 열리는지 물어 2.5초 안에 답이 오면 넘어감. 답이 없으면(인터넷이 없거나 막힌 학교) 여기서 그대로 씀.
     APPS에 적은 저장 칸과 학생 명단을 주소의 # 뒤에 실어 보냄(# 뒤는 서버로 가지 않음). 옛 주소의 것은 지우지 않음.
   · db: 주소에 실을 수 없는 큰 저장(녹음)이 이 기기에 있으면 넘어가지 않고 여기서 계속 씀.
   · 정식 주소: 깃허브에서 온 것이 맞을 때 한 번만, 비어 있는 칸만 채움. 명단은 없는 학생만 더하고, 이름이 같으면 정식의 학생으로 봄(기록의 학생 번호도 맞춤).
   · 확인할 때 깃허브에 머물려면 주소 끝에 ?stay. 급식 앱(016)은 자기 것(mealMove)을 씀 */
(function () {
  var APPS = { '013/our-song': { keys: ['charum013songs', 'charum013'], db: ['charum013', 1, 'rec'] }, '014/next-word': { keys: ['nextword2.opt', 'nextword2.log'], pupils: 1 } };
  var L = location, OLD = 'shim-sung-hyun.github.io', NEW = 'https://www.charum.org/study/', S = 'webapp.students', at = (L.pathname.match(/(\d{3}\/[a-z0-9-]+)\.html$/) || [])[1], A = APPS[at], root = document.documentElement; if (!A) return;
  var keys = A.keys.concat(A.pupils ? S : []);
  function get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function hashBut(x) { return L.hash.slice(1).split('&').filter(function (p) { return p && p.indexOf('moved=') !== 0; }).concat(x || []).join('&'); }
  function big(no, yes) {                                                    /* 큰 저장이 비었으면 no, 있거나 모르면 yes */
    if (!A.db || !window.indexedDB) return no();
    try {
      var q = indexedDB.open(A.db[0], A.db[1]), made = false; q.onupgradeneeded = function () { made = true; q.transaction.abort(); };      /* 없던 저장을 새로 만들지 않음 */
      q.onerror = function (e) { if (made) { e.preventDefault(); no(); } else yes(); };
      q.onsuccess = function () { try { var d = q.result, c = d.transaction(A.db[2]).objectStore(A.db[2]).count(); c.onsuccess = function () { d.close(); c.result ? yes() : no(); }; c.onerror = function () { d.close(); yes(); }; } catch (e) { yes(); } };
    } catch (e) { yes(); }
  }
  if (L.hostname === OLD) {
    if (/[?&]stay\b/.test(L.search) || /[#&]send=/.test(L.hash) || !window.fetch || document.referrer.indexOf(NEW) === 0) return;      /* 정식 화면에서 '바로 열기'로 되돌아온 사람은 여기서 씀 */
    var done = false, stay = function () { done = true; clearTimeout(late); root.style.visibility = ''; }, late = setTimeout(function () { stay(); }, 2500); root.style.visibility = 'hidden';
    big(function () {
      fetch(NEW + at + '.html', { mode: 'no-cors', cache: 'no-store' }).then(function () {
        if (done) return; clearTimeout(late); var o = {}, x; keys.forEach(function (k) { var v = get(k); if (v) o[k] = v; });
        x = encodeURIComponent(JSON.stringify(o)); if (x.length > 1500000) return stay();
        done = true; setTimeout(function () { root.style.visibility = ''; }, 8000); var h = hashBut(x.length > 6 ? 'moved=' + x : ''); L.replace(NEW + at + '.html' + L.search + (h ? '#' + h : ''));
      }).catch(function () { if (!done) stay(); });
    }, stay);
  } else if (L.hostname === 'www.charum.org') {
    var m = L.hash.match(/[#&]moved=([^&]*)/), flag = 'webapp.from.' + at; if (!m) return;
    if (document.referrer.indexOf('https://' + OLD + '/') === 0 && !get(flag)) try {
      var d = JSON.parse(decodeURIComponent(m[1]));
      if (A.pupils && d[S]) {
        var old = JSON.parse(d[S]), now = JSON.parse(get(S) || '[]'); delete d[S];
        if (Array.isArray(old) && Array.isArray(now)) {
          old.forEach(function (x) { if (!x || typeof x.id !== 'string' || !x.id || typeof x.name !== 'string') return; var y = now.filter(function (z) { return z.id === x.id || z.name === x.name; })[0];
            if (!y) now.push({ id: x.id, name: x.name }); else if (y.id !== x.id) A.keys.forEach(function (k) { if (typeof d[k] === 'string') d[k] = d[k].split(JSON.stringify(x.id)).join(JSON.stringify(y.id)); }); });
          if (old.length) localStorage.setItem(S, JSON.stringify(now));
        }
      }
      A.keys.forEach(function (k) { if (typeof d[k] === 'string' && get(k) === null) { JSON.parse(d[k]); localStorage.setItem(k, d[k]); } });
      localStorage.setItem(flag, '1');
    } catch (e) {}
    var r = hashBut(); history.replaceState(history.state, '', L.pathname + L.search + (r ? '#' + r : ''));
  }
})();
