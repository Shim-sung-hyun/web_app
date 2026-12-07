<?php
/* =====================================================================
   차름 사진 나눔 승인 (share-review.php) — 2026-11-26 판
   charum.org에 "관리자"로 로그인한 사람만 열린다(도구 모음을 여러 사람에게 열면서 잠금 — 선생님).
   예전 media/photos/share-review.html(누구나 열림)은 이 주소로 넘겨 줌.
   사진 목록·나눔 목록은 GitHub 사이트(공개 자료)에서 읽고, 고른 결과는 '승인 줄'로 복사 → Claude가 media/share.json을 고침.
   - 주소: https://www.charum.org/charum-api/share-review.php
   ===================================================================== */
require dirname(__DIR__) . '/common/autoload.php';   /* 라이믹스는 한 칸 위(서버 맨 위 폴더) */
Context::init();
$isAdmin = Rhymix\Framework\Session::isAdmin();
header('Content-Type: text/html; charset=utf-8');
header('Cache-Control: no-store');
header('X-Robots-Tag: noindex');
if (!$isAdmin) {
  $login = '/index.php?act=dispMemberLoginForm&success_return_url=' . rawurlencode('/charum-api/share-review.php');
  echo '<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>사진 나눔 승인</title>'
     . '<body style="font-family:\'Noto Sans KR\',sans-serif;background:#f6f2e8;color:#2b2a27;display:grid;place-items:center;min-height:90vh;margin:0">'
     . '<div style="background:#fff;border:1px solid #d9d3c4;border-radius:12px;padding:28px 30px;text-align:center;max-width:420px">'
     . '<p style="font-size:18px;margin:0 0 16px">관리자로 로그인해야 볼 수 있어요.</p>'
     . '<a href="' . htmlspecialchars($login) . '" style="display:inline-block;padding:10px 20px;border-radius:8px;background:#34495e;color:#fff;text-decoration:none;font-weight:700">로그인</a></div></body></html>';
  exit;
}
?>
<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>사진 나눔 승인</title>
<!-- 사진 나눔 승인(2026-11-25 선생님: 확인하고 내가 승인한 사진만 자료실에서 나누기).
     photos.json의 사진을 보며 나눔/안 나눔을 고르고 '승인 줄 복사' → Claude 대화에 붙이면 Claude가 media/share.json의 photos를 고침.
     지금 승인된 것은 share.json에서 읽어 미리 켜 둠. 이 화면은 저장소를 바꾸지 않음(고른 것은 이 브라우저에 잠시 기억). -->
<style>
  :root { --ink:#2b2a27; --soft:#6f6a60; --line:#d9d3c4; --paper:#f6f2e8; --card:#fffdf8; --ok:#e3efd9; --okLine:#7aa05a; --btn:#34495e; }
  * { box-sizing:border-box; }
  body { margin:0; background:var(--paper); color:var(--ink); font:16px/1.6 "Apple SD Gothic Neo","Malgun Gothic","Noto Sans KR",sans-serif; }
  main { max-width:1000px; margin:0 auto; padding:24px 16px 110px; }
  h1 { font-size:22px; margin:0 0 4px; }
  .lead { color:var(--soft); font-size:15px; margin:0 0 6px; }
  .check { font-size:14px; color:var(--soft); margin:0 0 16px; }
  .grid { display:grid; grid-template-columns:repeat(auto-fill,minmax(280px,1fr)); gap:12px; }
  .ph { background:var(--card); border:1px solid var(--line); border-radius:8px; padding:8px; }
  .ph.on { background:var(--ok); border-color:var(--okLine); }
  .ph .pair { display:grid; grid-template-columns:minmax(0,1fr) minmax(0,1fr); gap:4px; }
  .ph img { width:100%; height:150px; object-fit:cover; border-radius:4px; cursor:zoom-in; display:block; }
  .ph img.art { object-fit:contain; background:#fff; }
  .ph .none { height:150px; border-radius:4px; background:#efeadd; color:var(--soft); font-size:13px; display:flex; align-items:center; justify-content:center; text-align:center; padding:6px; }
  .ph label.fix { font-weight:400; font-size:14px; color:var(--soft); margin-top:2px; }
  .ph.bad { border-color:#c0703a; }
  .ph.bad label.fix { color:#a3501f; font-weight:700; }
  .ph .t { font-weight:700; margin-top:6px; }
  .ph .m { font-size:13px; color:var(--soft); }
  .ph label { display:flex; gap:8px; align-items:center; margin-top:6px; font-weight:700; cursor:pointer; }
  .ph input { width:20px; height:20px; }
  .bar { position:fixed; left:0; right:0; bottom:0; background:var(--paper); border-top:1px solid var(--line); padding:10px 16px; }
  .bar div { max-width:1000px; margin:0 auto; display:flex; gap:10px; align-items:center; flex-wrap:wrap; }
  button.main { font:inherit; font-weight:700; color:#fff; background:var(--btn); border:0; border-radius:8px; padding:10px 16px; cursor:pointer; }
  button.plain { font:inherit; font-size:14px; background:none; border:0; color:var(--soft); text-decoration:underline; cursor:pointer; }
  #msg { font-size:14px; color:var(--soft); }
  dialog { border:0; padding:0; background:transparent; max-width:96vw; }
  dialog img { max-width:96vw; max-height:90vh; display:block; }
  dialog::backdrop { background:rgba(0,0,0,.8); }
</style>
</head>
<body>
<main>
<h1>사진 나눔 승인</h1>
<p class="lead">차름 자료실에서 다른 선생님이 받을 수 있게 할 사진을 고릅니다. 고른 뒤 아래 <b>승인 줄 복사</b>를 눌러 Claude 대화에 붙여 주세요.</p>
<p class="check">왼쪽은 사진, 오른쪽은 그 사진을 바꾼 만화풍 그림입니다. 눌러서 크게 보며 확인: 사람 얼굴·몸, 이름표·번호, 학교 이름, 학생 작품이 보이지 않는지. 그림의 글자가 뭉개졌거나 모양이 이상하면 <b>그림 고치기</b>에 표시하세요. 승인한 사진은 사진·그림·색칠 도안이 함께 나뉘고, 조건은 CC BY-NC 4.0(출처 표시·비영리)입니다.</p>
<div class="grid" id="grid">불러오는 중…</div>
</main>
<div class="bar"><div>
  <button class="main" id="copy">승인 줄 복사</button>
  <button class="plain" id="all">모두 고르기</button>
  <button class="plain" id="none">모두 빼기</button>
  <span id="msg"></span>
</div></div>
<dialog id="big"><img id="bigImg" alt=""></dialog>
<script>
(async () => {
  const $ = id => document.getElementById(id);
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const KEY = 'charum.shareReview';
  const GH = 'https://shim-sung-hyun.github.io/web_app/media/';   // 공개 자료(사진·목록)는 GitHub 사이트에서
  let photos = [], on = new Set(), fix = new Set();
  try {
    const [p, s] = await Promise.all([fetch(GH + 'photos/photos.json', {cache:'no-cache'}).then(r => r.json()), fetch(GH + 'share.json', {cache:'no-cache'}).then(r => r.json())]);
    photos = p.photos || [];
    let saved = null; try { saved = JSON.parse(localStorage.getItem(KEY) || 'null'); } catch (e) {}
    on = new Set(saved || s.photos || []);
    try { fix = new Set(JSON.parse(localStorage.getItem(KEY + '.fix') || '[]')); } catch (e) {}
  } catch (e) { $('grid').textContent = '목록을 불러오지 못했어요: ' + e.message; return; }
  const keep = () => { try { localStorage.setItem(KEY, JSON.stringify([...on])); localStorage.setItem(KEY + '.fix', JSON.stringify([...fix])); } catch (e) {} };
  function draw() {
    $('grid').innerHTML = photos.map((p, n) => `
      <div class="ph${on.has(p.id) ? ' on' : ''}${fix.has(p.id) ? ' bad' : ''}" data-n="${n}">
        <div class="pair">
          <img loading="lazy" src="${esc(GH + 'photos/' + ((p.files || {}).photo || p.id + '/photo.jpg'))}" alt="${esc(p.title)} 사진">
          ${(p.files || {}).cartoon ? `<img class="art" loading="lazy" src="${esc(GH + 'photos/' + p.files.cartoon)}" alt="${esc(p.title)} 그림">` : '<div class="none">그림은<br>그리는 중</div>'}
        </div>
        <div class="t">${esc(p.title || p.id)}</div>
        <div class="m">${esc(p.category || '')}${p.place ? ' · ' + esc(p.place) : ''} · ${esc(p.source === 'maker' ? '제작자 사진' : '기증 사진')}</div>
        <label><input type="checkbox" data-k="on" ${on.has(p.id) ? 'checked' : ''}> 나눔</label>
        ${(p.files || {}).cartoon ? `<label class="fix"><input type="checkbox" data-k="fix" ${fix.has(p.id) ? 'checked' : ''}> 그림 고치기</label>` : ''}
      </div>`).join('');
    const nf = photos.filter(p => fix.has(p.id)).length;
    $('msg').textContent = `${on.size} / ${photos.length}장 고름` + (nf ? ` · 그림 고치기 ${nf}장` : '');
  }
  $('grid').onclick = e => {
    const box = e.target.closest('.ph'); if (!box) return;
    const p = photos[+box.dataset.n];
    if (e.target.tagName === 'IMG') { $('bigImg').src = e.target.src; $('big').showModal(); return; }
    if (e.target.tagName !== 'INPUT') return;
    const set = e.target.dataset.k === 'fix' ? fix : on;
    e.target.checked ? set.add(p.id) : set.delete(p.id); keep(); draw();
  };
  $('big').onclick = () => $('big').close();
  $('all').onclick = () => { photos.forEach(p => on.add(p.id)); keep(); draw(); };
  $('none').onclick = () => { on.clear(); keep(); draw(); };
  $('copy').onclick = async () => {
    const ids = photos.map(p => p.id).filter(id => on.has(id));
    const bad = photos.map(p => p.id).filter(id => fix.has(id));
    const line = `사진 나눔 승인(${new Date().toISOString().slice(0,10)}): ${ids.length ? ids.join(', ') : '없음'} — media/share.json의 photos를 이것으로 바꿔 줘`
      + (bad.length ? `\n그림 고치기: ${bad.join(', ')} — 사진과 비교해 뭉개진 글자·이상한 모양을 고쳐 줘` : '');
    try { await navigator.clipboard.writeText(line); }
    catch (e) { prompt('아래 줄을 복사해 Claude 대화에 붙여 주세요', line); }
    fix.clear(); keep(); draw();   /* 그림 고치기 표시는 한 번 보내면 지움(고친 그림은 다음에 다시 봄) */
    $('msg').textContent = `복사했어요(나눔 ${ids.length}장${bad.length ? ', 그림 고치기 ' + bad.length + '장' : ''}). Claude 대화에 붙여 주세요.`;
  };
  draw();
})();
</script>
</body>
</html>
