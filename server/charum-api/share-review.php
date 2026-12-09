<?php
/* =====================================================================
   차름 사진 나눔 승인 (share-review.php) — 2026-11-26 판
   charum.org에 "관리자"로 로그인한 사람만 열린다(도구 모음을 여러 사람에게 열면서 잠금 — 선생님).
   예전 media/photos/share-review.html(누구나 열림)은 이 주소로 넘겨 줌.
   사진 목록·나눔 목록은 GitHub 사이트(공개 자료)에서 읽고, 고른 결과는 '승인 줄'로 복사 → Claude가 media/share.json을 고침.
   - 주소: https://www.charum.org/charum-api/share-review.php
   - 2026-12-07: 사진 옆에 만화풍 그림을 함께 보이고 '그림 고치기' 표시. 그림이 없거나 마음에 안 들면 '그림 올리기'로
     직접 그린 그림을 올림 → 비공개 charum-inbox의 cartoon/<사진id>.webp 에 저장 → Claude가 '정리'할 때 배경을 빼고 넣음.
     GitHub 열쇠는 donate-config.php(기증 관리와 같은 것)에만 있다.
   - 2026-12-07: 승인한 사진은 접어 둠(자료실 media/library.html에서 봄). 펼치면 체크를 풀어 나눔에서 뺄 수 있음.
     맨 위는 '새로 온 사진'(지난 승인 뒤), 그 아래 접힌 '전에 넘긴 사진'·'승인한 사진'.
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
/* ---- 그림 올리기: 관리자만, 같은 사이트에서 보낸 것만 ---- */
$GITHUB_TOKEN = ''; $INBOX_REPO = 'Shim-sung-hyun/charum-inbox'; $GH_API = 'https://api.github.com';
if (is_file(__DIR__ . '/donate-config.php')) include __DIR__ . '/donate-config.php';
function gh($method, $path, $body = null) {
  global $GITHUB_TOKEN, $INBOX_REPO, $GH_API;
  $ch = curl_init($GH_API . '/repos/' . $INBOX_REPO . '/contents/' . $path);
  curl_setopt_array($ch, [CURLOPT_CUSTOMREQUEST => $method, CURLOPT_RETURNTRANSFER => true, CURLOPT_TIMEOUT => 60, CURLOPT_CONNECTTIMEOUT => 10,
    CURLOPT_HTTPHEADER => ['Authorization: Bearer ' . $GITHUB_TOKEN, 'Accept: application/vnd.github+json', 'User-Agent: charum-share', 'X-GitHub-Api-Version: 2022-11-28', 'Content-Type: application/json']]);
  if ($body !== null) curl_setopt($ch, CURLOPT_POSTFIELDS, json_encode($body, JSON_UNESCAPED_UNICODE));
  $r = curl_exec($ch); $code = (int)curl_getinfo($ch, CURLINFO_HTTP_CODE); curl_close($ch);
  return [$code, json_decode((string)$r, true)];
}
if (isset($_GET['art'])) {
  header('Content-Type: application/json; charset=utf-8');
  $out = function ($a) { echo json_encode($a, JSON_UNESCAPED_UNICODE); exit; };
  if (strlen($GITHUB_TOKEN) < 20 || !function_exists('curl_init')) $out(['ok' => false, 'err' => 'nogh']);
  if ($_SERVER['REQUEST_METHOD'] === 'GET') {             /* 올려 두고 아직 정리 안 한 그림 목록 */
    [$c, $j] = gh('GET', 'cartoon');
    $ids = [];
    if ($c === 200 && is_array($j)) foreach ($j as $f) if (preg_match('/^([a-z0-9-]+)\.webp$/', $f['name'] ?? '', $m)) $ids[] = $m[1];
    $out(['ok' => true, 'ids' => $ids]);
  }
  $origin = $_SERVER['HTTP_ORIGIN'] ?? '';
  if ($origin && parse_url($origin, PHP_URL_HOST) !== ($_SERVER['HTTP_HOST'] ?? '')) $out(['ok' => false, 'err' => 'origin']);
  $in = json_decode(file_get_contents('php://input'), true) ?: [];
  $id = (string)($in['id'] ?? ''); $data = (string)($in['data'] ?? '');
  if (!preg_match('/^[a-z0-9-]{1,40}$/', $id)) $out(['ok' => false, 'err' => 'id']);
  $bin = base64_decode($data, true);
  if ($bin === false || strlen($bin) > 3000000 || substr($bin, 0, 4) !== 'RIFF' || substr($bin, 8, 4) !== 'WEBP') $out(['ok' => false, 'err' => 'file']);
  $path = 'cartoon/' . $id . '.webp'; $body = ['message' => '그림 올리기: ' . $id, 'content' => base64_encode($bin)];
  [$c] = gh('PUT', $path, $body);
  if ($c === 422 || $c === 409) { [$c2, $old] = gh('GET', $path); if ($c2 === 200 && !empty($old['sha'])) { $body['sha'] = $old['sha']; [$c] = gh('PUT', $path, $body); } }
  $out(['ok' => $c === 200 || $c === 201, 'err' => 'gh' . $c]);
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
  h2 { font-size:17px; margin:22px 0 8px; }
  details > summary { font-size:17px; font-weight:700; margin:22px 0 8px; cursor:pointer; }
  details > summary small { font-weight:400; font-size:14px; color:var(--soft); margin-left:6px; }
  .empty { color:var(--soft); font-size:15px; margin:0 0 6px; }
  .ph { background:var(--card); border:1px solid var(--line); border-radius:8px; padding:8px; }
  .ph.on { background:var(--ok); border-color:var(--okLine); }
  .ph .pair { display:grid; grid-template-columns:minmax(0,1fr) minmax(0,1fr); gap:4px; }
  .ph img { width:100%; height:150px; object-fit:cover; border-radius:4px; cursor:zoom-in; display:block; }
  .ph img.art { object-fit:contain; background:#fff; }
  .ph .none { height:150px; border-radius:4px; background:#efeadd; color:var(--soft); font-size:13px; display:flex; align-items:center; justify-content:center; text-align:center; padding:6px; }
  .ph label.only { font-weight:400; font-size:14px; margin-top:2px; }
  .ph.art .pair img:first-child { opacity:.35; }
  .ph label.fix { font-weight:400; font-size:14px; color:var(--soft); margin-top:2px; }
  .ph.bad { border-color:#c0703a; }
  .ph.bad label.fix { color:#a3501f; font-weight:700; }
  .ph .up { font:inherit; font-size:14px; background:none; border:0; padding:0; margin-top:4px; color:var(--soft); text-decoration:underline; cursor:pointer; }
  .ph .up.need { color:#a3501f; font-weight:700; }
  .ph .sent { font-size:13px; color:#3d6b45; margin-top:4px; }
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
<p class="lead">차름 자료실에서 다른 선생님이 받을 수 있게 할 사진을 고릅니다. 고른 뒤 아래 <b>승인 줄 복사</b>를 눌러 Claude 대화에 붙여 주세요. 이미 승인한 사진은 접혀 있고 <a href="https://shim-sung-hyun.github.io/web_app/media/library.html" target="_blank" rel="noopener">자료실</a>에서 볼 수 있어요.</p>
<p class="check">왼쪽은 사진, 오른쪽은 그 사진을 바꾼 만화풍 그림입니다. 눌러서 크게 보며 확인: 사람 얼굴·몸, 이름표·번호, 학교 이름, 학생 작품이 보이지 않는지. 그림의 글자가 뭉개졌거나 모양이 이상하면 <b>그림 고치기</b>에 표시하세요. 승인한 사진은 사진·그림·색칠 도안이 함께 나뉩니다. 사진은 빼고 그림만 나누려면 <b>그림만 나눔</b>에 표시하세요. 조건은 CC BY-NC 4.0(출처 표시·비영리)입니다.</p>
<div id="grid">불러오는 중…</div>
</main>
<div class="bar"><div>
  <button class="main" id="copy">승인 줄 복사</button>
  <button class="plain" id="all">새 사진 모두 고르기</button>
  <button class="plain" id="none">처음대로 되돌리기</button>
  <span id="msg"></span>
</div></div>
<input type="file" id="file" accept="image/*" hidden>
<dialog id="big"><img id="bigImg" alt=""></dialog>
<script>
(async () => {
  const $ = id => document.getElementById(id);
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const KEY = 'charum.shareReview';
  const GH = 'https://shim-sung-hyun.github.io/web_app/media/';   // 공개 자료(사진·목록)는 GitHub 사이트에서
  let photos = [], ok = new Set(), since = '', opened = {}, on = new Set(), fix = new Set(), sent = new Set(), mine = {}, upFor = null, art = new Set(), share0 = [];
  try {
    const [p, s] = await Promise.all([fetch(GH + 'photos/photos.json', {cache:'no-cache'}).then(r => r.json()), fetch(GH + 'share.json', {cache:'no-cache'}).then(r => r.json())]);
    photos = p.photos || [];
    let saved = null; try { saved = JSON.parse(localStorage.getItem(KEY) || 'null'); } catch (e) {}
    ok = new Set(s.photos || []); since = s.photosApproved || '';
    on = new Set([...ok, ...(saved || []).filter(id => !ok.has(id))]);   /* 승인한 것 + 이 브라우저에서 새로 고른 것 */
    share0 = s.photosArtOnly || []; art = new Set(share0);
    try { const a = JSON.parse(localStorage.getItem(KEY + '.art') || 'null'); if (a && a.since === since) art = new Set(a.ids); } catch (e) {}   /* 승인 날짜가 바뀌면 share.json대로 */
    try { fix = new Set(JSON.parse(localStorage.getItem(KEY + '.fix') || '[]')); } catch (e) {}
  } catch (e) { $('grid').textContent = '목록을 불러오지 못했어요: ' + e.message; return; }
  fetch('?art=1', {cache:'no-store'}).then(r => r.json()).then(j => { if (j.ok) { j.ids.forEach(id => sent.add(id)); draw(); } }).catch(() => {});
  const keep = () => { try { localStorage.setItem(KEY, JSON.stringify([...on].filter(id => !ok.has(id)))); localStorage.setItem(KEY + '.fix', JSON.stringify([...fix])); localStorage.setItem(KEY + '.art', JSON.stringify({since, ids: [...art]})); } catch (e) {} };
  const card = (p, n) => `
      <div class="ph${on.has(p.id) ? ' on' : ''}${on.has(p.id) && art.has(p.id) ? ' art' : ''}${fix.has(p.id) ? ' bad' : ''}" data-n="${n}">
        <div class="pair">
          <img loading="lazy" src="${esc(GH + 'photos/' + ((p.files || {}).photo || p.id + '/photo.jpg'))}" alt="${esc(p.title)} 사진">
          ${mine[p.id] ? `<img class="art" src="${mine[p.id]}" alt="${esc(p.title)} 올린 그림">`
            : (p.files || {}).cartoon ? `<img class="art" loading="lazy" src="${esc(GH + 'photos/' + p.files.cartoon)}" alt="${esc(p.title)} 그림">` : '<div class="none">그림은<br>그리는 중</div>'}
        </div>
        <div class="t">${esc(p.title || p.id)}</div>
        <div class="m">${esc(p.category || '')}${p.place ? ' · ' + esc(p.place) : ''} · ${esc(p.source === 'maker' ? '제작자 사진' : '기증 사진')}</div>
        <label><input type="checkbox" data-k="on" ${on.has(p.id) ? 'checked' : ''}> 나눔</label>
        ${(p.files || {}).cartoon || (p.files || {}).art ? `<label class="only"><input type="checkbox" data-k="art" ${on.has(p.id) && art.has(p.id) ? 'checked' : ''}> 그림만 나눔(사진은 빼기)</label>` : ''}
        ${sent.has(p.id) ? '<div class="sent">✓ 그림을 올려 두었어요. Claude가 정리할 때 넣어요.</div>'
          : `<button class="up${(p.files || {}).cartoon ? '' : ' need'}" data-up>${(p.files || {}).cartoon ? '다른 그림 올리기' : '그림 올리기'}</button>`}
        ${(p.files || {}).cartoon && !sent.has(p.id) ? `<label class="fix"><input type="checkbox" data-k="fix" ${fix.has(p.id) ? 'checked' : ''}> 그림 고치기</label>` : ''}
      </div>`;
  const isNew = p => !ok.has(p.id) && (!since || (p.added || '') >= since);
  function draw() {
    const grp = {nu: [], old: [], ok: []};
    photos.forEach((p, n) => grp[ok.has(p.id) ? 'ok' : isNew(p) ? 'nu' : 'old'].push(card(p, n)));
    const fold = (k, title, note) => grp[k].length ? `<details data-g="${k}"${opened[k] ? ' open' : ''}><summary>${title} ${grp[k].length}장<small>${note}</small></summary><div class="grid">${grp[k].join('')}</div></details>` : '';
    $('grid').innerHTML = `<h2>새로 온 사진 ${grp.nu.length}장</h2>`
      + (grp.nu.length ? `<div class="grid">${grp.nu.join('')}</div>` : '<p class="empty">지난 승인 뒤로 새로 온 사진이 없어요.</p>')
      + fold('old', '전에 넘긴 사진', '나누지 않기로 한 사진. 나누려면 펼쳐서 체크')
      + fold('ok', '승인한 사진', '자료실에서 나누는 중. 빼려면 펼쳐서 체크를 풀기');
    $('grid').querySelectorAll('details').forEach(d => d.ontoggle = () => { opened[d.dataset.g] = d.open; });
    const nf = photos.filter(p => fix.has(p.id)).length;
    const add = [...on].filter(id => !ok.has(id)).length, drop = [...ok].filter(id => !on.has(id)).length;
    $('msg').textContent = `새로 고름 ${add}장` + (drop ? ` · 나눔에서 뺌 ${drop}장` : '') + (nf ? ` · 그림 고치기 ${nf}장` : '');
  }
  $('grid').onclick = e => {
    const box = e.target.closest('.ph'); if (!box) return;
    const p = photos[+box.dataset.n];
    if (e.target.dataset.up !== undefined) { upFor = p.id; $('file').value = ''; $('file').click(); return; }
    if (e.target.tagName === 'IMG') { $('bigImg').src = e.target.src; $('big').showModal(); return; }
    if (e.target.tagName !== 'INPUT') return;
    const k = e.target.dataset.k, set = k === 'fix' ? fix : k === 'art' ? art : on;
    e.target.checked ? set.add(p.id) : set.delete(p.id);
    if (k === 'art' && e.target.checked) on.add(p.id);   /* 그림만 나눔을 고르면 나눔도 켬 */
    if (k === 'on' && !e.target.checked) art.delete(p.id);
    keep(); draw();
  };
  $('big').onclick = () => $('big').close();
  /* 그림 올리기: 긴 변 1024로 줄여 webp로 보냄(흰 배경은 Claude가 정리할 때 뺌) */
  $('file').onchange = async () => {
    const f = $('file').files[0], id = upFor; if (!f || !id) return;
    $('msg').textContent = '그림을 올리는 중…';
    try {
      const img = await createImageBitmap(f), k = Math.min(1, 1024 / Math.max(img.width, img.height));
      const c = document.createElement('canvas'); c.width = Math.round(img.width * k); c.height = Math.round(img.height * k);
      c.getContext('2d').drawImage(img, 0, 0, c.width, c.height);
      const url = c.toDataURL('image/webp', 0.92);
      if (!url.startsWith('data:image/webp')) throw new Error('이 브라우저는 webp로 바꾸지 못해요. 크롬에서 해 주세요.');
      const j = await fetch('?art=1', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({id, data: url.split(',')[1]})}).then(r => r.json());
      if (!j.ok) throw new Error(j.err === 'nogh' ? '서버에 GitHub 열쇠(donate-config.php)가 없어요.' : '보내지 못했어요(' + j.err + ').');
      mine[id] = url; sent.add(id); fix.delete(id); keep(); draw();
      $('msg').textContent = '그림을 올렸어요. Claude에게 "올린 그림 정리해 줘"라고 하면 넣어요.';
    } catch (e) { $('msg').textContent = e.message; }
  };
  $('all').onclick = () => { photos.filter(isNew).forEach(p => on.add(p.id)); keep(); draw(); };
  $('none').onclick = () => { on = new Set(ok); art = new Set(share0); keep(); draw(); };
  $('copy').onclick = async () => {
    const ids = photos.map(p => p.id).filter(id => on.has(id));
    const bad = photos.map(p => p.id).filter(id => fix.has(id));
    const only = ids.filter(id => art.has(id));
    const line = `사진 나눔 승인(${new Date().toISOString().slice(0,10)}): ${ids.length ? ids.join(', ') : '없음'} — media/share.json의 photos를 이것으로 바꿔 줘`
      + `\n그림만 나눔(사진은 빼기): ${only.length ? only.join(', ') : '없음'} — share.json의 photosArtOnly를 이것으로`
      + (sent.size ? `\n올린 그림: ${[...sent].join(', ')} — charum-inbox의 cartoon/에서 가져와 넣어 줘` : '')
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
