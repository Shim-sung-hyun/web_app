<?php
/* =====================================================================
   차름 사진 나눔 승인 (share-review.php) — 2026-12-10 판
   charum.org에 "관리자"로 로그인한 사람만 열린다.
   - 주소: https://www.charum.org/charum-api/share-review.php (회원 메뉴 "사진 나눔 N" 탭, N = 승인 기다리는 사진)
   - 2026-12-10: 기증·휴대폰 사진은 Claude가 매일 검토해 비공개 charum-inbox의 pending/(대기함)에 넣고,
     그림 당번이 대기함에서 만화풍 그림까지 그려 둔다. 여기서 사진마다 "사진+그림 나눔 / 그림만 나눔 / 빼기"를 고르고
     "승인하기"를 누르면 이 화면이 바로 공개 web_app(media/photos, photos.json, share.json)에 넣는다 — 승인 줄 복사는 없어짐.
     예전 기증 관리의 "다시 볼 사진"도 여기로 합침(Claude가 걸린다고 본 사진은 까닭과 흐리게 한 사진이 함께 뜸).
   - 승인한 사진: 나눔 끄기·그림만 나눔·그림 고치기(그림 당번이 다시 그림)·그림 올리기(직접 그린 그림 → charum-inbox cartoon/ → Claude가 매일 넣음).
   - GitHub 열쇠는 donate-config.php에만. 열쇠는 charum-inbox와 web_app 두 저장소에 Contents 읽기·쓰기 권한이 있어야 한다.
   ===================================================================== */
require dirname(__DIR__) . '/common/autoload.php';   /* 라이믹스는 한 칸 위(서버 맨 위 폴더) */
Context::init();
$isAdmin = Rhymix\Framework\Session::isAdmin();
header('Cache-Control: no-store');
header('X-Robots-Tag: noindex');
if (!$isAdmin) {
  header('Content-Type: text/html; charset=utf-8');
  $login = '/index.php?act=dispMemberLoginForm&success_return_url=' . rawurlencode('/charum-api/share-review.php');
  echo '<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>사진 나눔 승인</title>'
     . '<body style="font-family:\'Noto Sans KR\',sans-serif;background:#f6f2e8;color:#2b2a27;display:grid;place-items:center;min-height:90vh;margin:0">'
     . '<div style="background:#fff;border:1px solid #d9d3c4;border-radius:12px;padding:28px 30px;text-align:center;max-width:420px">'
     . '<p style="font-size:18px;margin:0 0 16px">관리자로 로그인해야 볼 수 있어요.</p>'
     . '<a href="' . htmlspecialchars($login) . '" style="display:inline-block;padding:10px 20px;border-radius:8px;background:#34495e;color:#fff;text-decoration:none;font-weight:700">로그인</a></div></body></html>';
  exit;
}
require __DIR__ . '/photo-flow-lib.php';
$DIR = __DIR__ . '/donate-data';
function jout($a) { header('Content-Type: application/json; charset=utf-8'); echo json_encode($a, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES); exit; }
function sameSite() { $o = $_SERVER['HTTP_ORIGIN'] ?? ''; return !$o || parse_url($o, PHP_URL_HOST) === preg_replace('/:\d+$/', '', $_SERVER['HTTP_HOST'] ?? ''); }
function today() { return gmdate('Y-m-d', time() + 32400); }   /* 한국 날짜 */
$ID = '/^[a-z0-9-]{1,40}$/';

/* ---- 대기함 사진 보기(비공개 저장소에서 가져다 보여 줌) ---- */
if (isset($_GET['pimg'])) {
  $id = (string)$_GET['pimg']; $f = (string)($_GET['f'] ?? 'photo.jpg');
  if (!preg_match($ID, $id) || !in_array($f, ['photo.jpg', 'fixed.jpg', 'cartoon.webp'], true) || !pf_ready()) { http_response_code(404); exit; }
  $bin = pf_get($INBOX_REPO, 'pending/' . $id . '/' . $f);
  if ($bin === null) { http_response_code(404); exit; }
  header('Content-Type: ' . ($f === 'cartoon.webp' ? 'image/webp' : 'image/jpeg'));
  header('Cache-Control: private, max-age=300');
  echo $bin; exit;
}

/* ---- 화면에 필요한 것 한 번에: 대기함 + 사진 모음 + 나눔 목록(최신, GitHub API로) ---- */
if (isset($_GET['state'])) {
  if (!pf_ready()) jout(['ok' => false, 'err' => 'nogh']);
  pf_flush_donations($DIR, 5);   /* 서버에 남은 기증 사진이 있으면 보냄 */
  $pend = json_decode((string)pf_get($INBOX_REPO, 'pending/pending.json'), true) ?: ['items' => []];
  $photos = json_decode((string)pf_get($PUBLIC_REPO, 'media/photos/photos.json'), true);
  $share = json_decode((string)pf_get($PUBLIC_REPO, 'media/share.json'), true);
  if (!$photos || !$share) jout(['ok' => false, 'err' => 'public']);
  $redo = json_decode((string)pf_get($PUBLIC_REPO, 'media/photos/cartoon-redo.json'), true) ?: [];
  [$c, $up] = pf_gh($INBOX_REPO, 'GET', 'contents/cartoon');
  $sent = [];
  if ($c === 200 && is_array($up)) foreach ($up as $f) if (preg_match('/^([a-z0-9-]+)\.webp$/', $f['name'] ?? '', $m)) $sent[] = $m[1];
  $slim = [];
  foreach ($photos['photos'] as $p) $slim[] = ['id' => $p['id'], 'title' => $p['title'] ?? '', 'category' => $p['category'] ?? '', 'place' => $p['place'] ?? '',
    'source' => $p['source'] ?? '', 'added' => $p['added'] ?? '', 'files' => $p['files'] ?? new stdClass];
  @file_put_contents($DIR . '/pending-cache.json', json_encode(['t' => time(), 'n' => count($pend['items'] ?? [])]));
  jout(['ok' => true, 'pending' => $pend['items'] ?? [], 'photos' => $slim, 'share' => ['photos' => $share['photos'] ?? [], 'art' => $share['photosArtOnly'] ?? [], 'since' => $share['photosApproved'] ?? ''],
        'redo' => $redo, 'sent' => $sent]);
}

/* ---- 승인하기: 대기함 사진을 공개 저장소에 넣고, 나눔 목록을 고치고, 대기함에서 지움 ---- */
if (isset($_GET['apply'])) {
  if ($_SERVER['REQUEST_METHOD'] !== 'POST' || !sameSite()) jout(['ok' => false, 'err' => 'origin']);
  if (!pf_ready()) jout(['ok' => false, 'err' => 'nogh']);
  $in = json_decode(file_get_contents('php://input'), true) ?: [];
  $decide = is_array($in['decide'] ?? null) ? $in['decide'] : [];        /* id => both | art | drop */
  $useFixed = is_array($in['fixed'] ?? null) ? $in['fixed'] : [];       /* id => true(고친 사진으로) */
  $on = array_values(array_filter((array)($in['on'] ?? []), function ($x) use ($ID) { return is_string($x) && preg_match($ID, $x); }));
  $art = array_values(array_filter((array)($in['art'] ?? []), function ($x) use ($ID) { return is_string($x) && preg_match($ID, $x); }));
  $redoAdd = array_values(array_filter((array)($in['redo'] ?? []), function ($x) use ($ID) { return is_string($x) && preg_match($ID, $x); }));
  foreach ($decide as $id => $v) if (!preg_match($ID, (string)$id) || !in_array($v, ['both', 'art', 'drop'], true)) unset($decide[$id]);

  $pend = json_decode((string)pf_get($INBOX_REPO, 'pending/pending.json'), true) ?: ['items' => []];
  $byId = []; foreach ($pend['items'] ?? [] as $it) $byId[$it['id']] = $it;
  $done = [];   /* 대기함에서 뺄 것: id => 결과 */
  $T = today();

  /* 1) 공개 저장소 web_app — 커밋 하나 */
  $r = pf_commit($PUBLIC_REPO, '사진 나눔 승인(' . $T . ')', function () use (&$done, $decide, $useFixed, $on, $art, $redoAdd, $byId, $T, $INBOX_REPO, $PUBLIC_REPO) {
    $done = [];
    $photos = json_decode((string)pf_get($PUBLIC_REPO, 'media/photos/photos.json')); if (!$photos) return 'public';
    $share = json_decode((string)pf_get($PUBLIC_REPO, 'media/share.json')); if (!$share) return 'public';
    $have = []; foreach ($photos->photos as $p) $have[$p->id] = 1;
    $shareOn = array_values(array_unique($on)); $shareArt = array_values(array_unique(array_intersect($art, $on)));
    $files = [];
    foreach ($decide as $id => $v) {
      if (empty($byId[$id])) continue;
      if ($v === 'drop') { $done[$id] = 'drop'; continue; }
      if (!empty($have[$id])) { $done[$id] = $v; continue; }   /* 이미 들어가 있음(지난번에 대기함만 못 지움) */
      $it = $byId[$id]; $rv = $it['review'] ?? []; $fx = !empty($useFixed[$id]) && !empty($rv['fixed']);
      $cart = !empty($it['files']['cartoon']) ? pf_get($INBOX_REPO, 'pending/' . $id . '/cartoon.webp') : null;
      if ($v === 'art' && $cart === null) continue;             /* 그림이 아직 없으면 그림만 나눔은 못 함 → 대기함에 둠 */
      $e = $it; unset($e['review'], $e['origin'], $e['pendingSince']);
      $e['added'] = $T;
      $note = trim(($e['rights']['notes'] ?? '') . ($fx ? ' · 흐리게 한 사진으로 저장(선생님 결정)' : '') . ($v === 'art' ? ' · 사진은 나누지 않고 그림만(선생님 결정)' : ''), ' ·');
      $e['rights']['notes'] = $note; $e['rights']['status'] = 'ok';
      $e['files'] = [];
      if ($v === 'both') {
        $ph = pf_get($INBOX_REPO, 'pending/' . $id . '/' . ($fx ? 'fixed.jpg' : 'photo.jpg'));
        if ($ph === null) continue;
        $files['media/photos/' . $id . '/photo.jpg'] = $ph; $e['files']['photo'] = $id . '/photo.jpg';
      }
      if ($cart !== null) { $files['media/photos/' . $id . '/cartoon.webp'] = $cart; $e['files']['cartoon'] = $id . '/cartoon.webp'; }
      $photos->photos[] = json_decode(json_encode($e, JSON_UNESCAPED_UNICODE));
      $shareOn[] = $id; if ($v === 'art') $shareArt[] = $id;
      $done[$id] = $v;
    }
    $okIds = []; foreach ($photos->photos as $p) $okIds[$p->id] = 1;
    $share->photos = array_values(array_unique(array_filter($shareOn, function ($x) use ($okIds) { return !empty($okIds[$x]); })));
    $share->photosArtOnly = array_values(array_unique(array_intersect($shareArt, $share->photos)));
    $share->photosApproved = $T;
    if ($files || array_filter($done, function ($v) { return $v !== 'drop'; })) $files['media/photos/photos.json'] = pf_json($photos);
    $files['media/share.json'] = pf_json($share);
    if ($redoAdd) {
      $old = json_decode((string)pf_get($PUBLIC_REPO, 'media/photos/cartoon-redo.json'), true) ?: [];
      $files['media/photos/cartoon-redo.json'] = json_encode(array_values(array_unique(array_merge($old, $redoAdd))), JSON_UNESCAPED_UNICODE) . "\n";
    }
    return $files;
  });
  if ($r !== true) jout(['ok' => false, 'err' => 'public-' . $r]);

  /* 2) 비공개 저장소 — 대기함에서 빼고 기록 */
  $left = 0;
  if ($done) {
    $r2 = pf_commit($INBOX_REPO, '사진 나눔 승인: 대기함 정리(' . $T . ')', function () use ($done, $T, $INBOX_REPO, &$left) {
      $pend = json_decode((string)pf_get($INBOX_REPO, 'pending/pending.json'), true) ?: ['items' => []];
      $log = json_decode((string)pf_get($INBOX_REPO, 'log.json'), true) ?: [];
      $keep = []; $files = [];
      $W = ['both' => '사진 모음·나눔', 'art' => '그림만 나눔(사진은 버림)', 'drop' => '뺌'];
      foreach ($pend['items'] as $it) {
        if (!isset($done[$it['id']])) { $keep[] = $it; continue; }
        foreach (['photo.jpg', 'fixed.jpg', 'cartoon.webp'] as $f) if ($f !== 'cartoon.webp' || !empty($it['files']['cartoon'])) $files['pending/' . $it['id'] . '/' . $f] = null;
        $log[] = array_merge($it['origin'] ?? [], ['title' => $it['title'] ?? '', 'result' => $W[$done[$it['id']]], 'id' => $done[$it['id']] === 'drop' ? null : $it['id'], 'date' => $T, 'why' => '선생님 승인 화면']);
      }
      /* 없는 파일을 지우라고 하면 GitHub가 거절함 → 있는 것만 */
      [$c, $tree] = pf_gh($INBOX_REPO, 'GET', 'git/trees/main?recursive=1');
      $exists = []; if ($c === 200) foreach ($tree['tree'] ?? [] as $t) $exists[$t['path']] = 1;
      foreach (array_keys($files) as $p) if (empty($exists[$p])) unset($files[$p]);
      $pend['items'] = $keep; $left = count($keep);
      $files['pending/pending.json'] = pf_json($pend);
      $files['log.json'] = pf_json($log);
      return $files;
    });
    if ($r2 !== true) jout(['ok' => false, 'err' => 'inbox-' . $r2, 'published' => true]);
  }
  pf_pending_forget($DIR);
  jout(['ok' => true, 'done' => $done]);
}

/* ---- 그림 올리기(직접 그린 그림) → 비공개 저장소 cartoon/<id>.webp ---- */
if (isset($_GET['art'])) {
  if ($_SERVER['REQUEST_METHOD'] !== 'POST' || !sameSite()) jout(['ok' => false, 'err' => 'origin']);
  if (!pf_ready()) jout(['ok' => false, 'err' => 'nogh']);
  $in = json_decode(file_get_contents('php://input'), true) ?: [];
  $id = (string)($in['id'] ?? ''); $bin = base64_decode((string)($in['data'] ?? ''), true);
  if (!preg_match($ID, $id)) jout(['ok' => false, 'err' => 'id']);
  if ($bin === false || strlen($bin) > 3000000 || substr($bin, 0, 4) !== 'RIFF' || substr($bin, 8, 4) !== 'WEBP') jout(['ok' => false, 'err' => 'file']);
  jout(['ok' => pf_put($INBOX_REPO, 'cartoon/' . $id . '.webp', base64_encode($bin), '그림 올리기: ' . $id), 'err' => 'gh']);
}
header('Content-Type: text/html; charset=utf-8');
?>
<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>사진 나눔 승인</title>
<style>
  :root { --ink:#2b2a27; --soft:#6f6a60; --line:#d9d3c4; --paper:#f6f2e8; --card:#fffdf8; --ok:#e3efd9; --okLine:#7aa05a; --warn:#a3501f; --btn:#34495e; }
  * { box-sizing:border-box; }
  body { margin:0; background:var(--paper); color:var(--ink); font:16px/1.6 "Apple SD Gothic Neo","Malgun Gothic","Noto Sans KR",sans-serif; }
  main { max-width:1000px; margin:0 auto; padding:24px 16px 110px; }
  h1 { font-size:22px; margin:0 0 4px; }
  .lead { color:var(--soft); font-size:15px; margin:0 0 16px; }
  .grid { display:grid; grid-template-columns:repeat(auto-fill,minmax(280px,1fr)); gap:12px; }
  h2 { font-size:17px; margin:22px 0 8px; }
  details > summary { font-size:17px; font-weight:700; margin:22px 0 8px; cursor:pointer; }
  details > summary small, h2 small { font-weight:400; font-size:14px; color:var(--soft); margin-left:6px; }
  .empty { color:var(--soft); font-size:15px; margin:0 0 6px; }
  .ph { background:var(--card); border:1px solid var(--line); border-radius:8px; padding:8px; }
  .ph.on { background:var(--ok); border-color:var(--okLine); }
  .ph.drop { opacity:.55; }
  .ph.warn { border-color:#c0703a; }
  .ph .pair { display:grid; grid-template-columns:minmax(0,1fr) minmax(0,1fr); gap:4px; }
  .ph img { width:100%; height:150px; object-fit:cover; border-radius:4px; cursor:zoom-in; display:block; }
  .ph img.art { object-fit:contain; background:#fff; }
  .ph.artonly .pair img:first-child { opacity:.3; }
  .ph .none { height:150px; border-radius:4px; background:#efeadd; color:var(--soft); font-size:13px; display:flex; align-items:center; justify-content:center; text-align:center; padding:6px; }
  .ph .t { font-weight:700; margin-top:6px; }
  .ph .m { font-size:13px; color:var(--soft); }
  .ph .rv { font-size:14px; margin:4px 0 2px; color:#3d6b45; }
  .ph.warn .rv { color:var(--warn); }
  .ph .sg { font-size:13px; color:var(--soft); margin:0 0 2px; }
  .ph label { display:flex; gap:8px; align-items:center; margin-top:4px; cursor:pointer; font-size:15px; }
  .ph label.b { font-weight:700; }
  .ph label.s { font-size:14px; color:var(--soft); }
  .ph input { width:19px; height:19px; margin:0; }
  .ph .up { font:inherit; font-size:14px; background:none; border:0; padding:0; margin-top:4px; color:var(--soft); text-decoration:underline; cursor:pointer; }
  .ph .up.need { color:var(--warn); font-weight:700; }
  .ph .sent { font-size:13px; color:#3d6b45; margin-top:4px; }
  .bar { position:fixed; left:0; right:0; bottom:0; background:var(--paper); border-top:1px solid var(--line); padding:10px 16px; }
  .bar div { max-width:1000px; margin:0 auto; display:flex; gap:10px; align-items:center; flex-wrap:wrap; }
  button.main { font:inherit; font-weight:700; color:#fff; background:var(--btn); border:0; border-radius:8px; padding:10px 18px; cursor:pointer; }
  button.main:disabled { opacity:.5; cursor:default; }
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
<p class="lead">기증 사진과 휴대폰으로 넣은 사진은 Claude가 매일 살펴보고, 만화풍 그림까지 그려서 여기에 올려 둡니다. 사진마다 <b>사진+그림 나눔 / 그림만 나눔 / 빼기</b>를 고르고 아래 <b>승인하기</b>를 누르면 바로 <a href="https://shim-sung-hyun.github.io/web_app/media/library.html" target="_blank" rel="noopener">자료실</a>과 앱에서 쓸 수 있습니다. 고르지 않은 사진은 다음에 다시 보입니다. 사진을 눌러 크게 보며 사람 얼굴·몸, 이름표·번호, 학교 이름, 학생 작품이 없는지 확인해 주세요. 나누는 조건은 CC BY-NC 4.0(출처 표시·비영리)입니다.</p>
<div id="grid">불러오는 중…</div>
</main>
<div class="bar"><div>
  <button class="main" id="apply" disabled>승인하기</button>
  <span id="msg"></span>
</div></div>
<input type="file" id="file" accept="image/*" hidden>
<dialog id="big"><img id="bigImg" alt=""></dialog>
<script>
(async () => {
  const $ = id => document.getElementById(id);
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const GH = 'https://shim-sung-hyun.github.io/web_app/media/photos/';
  let S = null, opened = {}, upFor = null, mine = {};
  const dec = {}, fixed = {};               /* 대기함: id → both|art|drop, 고친 사진으로 */
  let on = new Set(), art = new Set(), redo = new Set(), sent = new Set(), on0 = '', art0 = '';
  const say = t => { $('msg').textContent = t; };

  async function load() {
    say('불러오는 중…');
    try { S = await fetch('?state=1', {cache:'no-store'}).then(r => r.json()); } catch (e) { S = {ok:false, err:e.message}; }
    if (!S.ok) { $('grid').textContent = S.err === 'nogh' ? '서버에 GitHub 열쇠(donate-config.php)가 없어요.' : '목록을 불러오지 못했어요(' + S.err + ').'; say(''); return; }
    on = new Set(S.share.photos); art = new Set(S.share.art); on0 = [...on].sort().join(); art0 = [...art].sort().join();
    redo = new Set(); sent = new Set(S.sent);
    for (const k in dec) delete dec[k];
    S.pending.forEach(p => { const ok = (p.review || {}).status !== 'check'; if (ok) dec[p.id] = 'both'; fixed[p.id] = !!(p.review || {}).fixed; });
    say(''); draw();
  }
  const hasArt = p => !!(p.files || {}).cartoon;
  function pendCard(p) {
    const rv = p.review || {}, warn = rv.status === 'check', d = dec[p.id] || '';
    const img = f => `?pimg=${encodeURIComponent(p.id)}&f=${f}`;
    const photo = rv.fixed && fixed[p.id] ? img('fixed.jpg') : img('photo.jpg');
    const radio = (v, label, dis) => `<label class="b"><input type="radio" name="d_${esc(p.id)}" data-d="${v}" ${d === v ? 'checked' : ''} ${dis ? 'disabled' : ''}> ${label}</label>`;
    return `<div class="ph${warn ? ' warn' : ''}${d === 'both' || d === 'art' ? ' on' : ''}${d === 'art' ? ' artonly' : ''}${d === 'drop' ? ' drop' : ''}" data-p="${esc(p.id)}">
      <div class="pair"><img src="${photo}" alt="${esc(p.title)} 사진">
        ${hasArt(p) ? `<img class="art" src="${img('cartoon.webp')}" alt="${esc(p.title)} 그림">` : '<div class="none">그림은<br>그리는 중</div>'}</div>
      <div class="t">${esc(p.title || p.id)}</div>
      <div class="m">${esc(p.category || '')}${p.place ? ' · ' + esc(p.place) : ''} · ${p.source === 'maker' ? '내 사진' : '기증 사진'}</div>
      <div class="rv">${warn ? '살펴볼 것: ' + esc((rv.reasons || []).join(' · ') || '까닭 없음') : '✓ 문제 없음' + (p.rights && p.rights.notes ? ' — ' + esc(p.rights.notes) : '')}</div>
      ${rv.suggest ? `<p class="sg">Claude 의견: ${esc(rv.suggest)}</p>` : ''}
      ${rv.fixed ? `<label class="s"><input type="checkbox" data-fix ${fixed[p.id] ? 'checked' : ''}> 흐리게 한 사진으로</label>` : ''}
      ${radio('both', '사진+그림 나눔')}${radio('art', '그림만 나눔(사진은 버림)', !hasArt(p))}${radio('drop', '빼기')}
      ${d ? '<button class="up" data-clear>나중에 고르기</button>' : ''}
    </div>`;
  }
  function doneCard(p, n) {
    const f = p.files || {}, isOn = on.has(p.id), isArt = isOn && art.has(p.id);
    return `<div class="ph${isOn ? ' on' : ''}${isArt ? ' artonly' : ''}" data-n="${n}">
      <div class="pair">${f.photo ? `<img loading="lazy" src="${esc(GH + f.photo)}" alt="${esc(p.title)} 사진">` : '<div class="none">사진 없음<br>(그림만)</div>'}
        ${mine[p.id] ? `<img class="art" src="${mine[p.id]}" alt="${esc(p.title)} 올린 그림">` : f.cartoon ? `<img class="art" loading="lazy" src="${esc(GH + f.cartoon)}" alt="${esc(p.title)} 그림">` : '<div class="none">그림은<br>그리는 중</div>'}</div>
      <div class="t">${esc(p.title || p.id)}</div>
      <div class="m">${esc(p.category || '')}${p.place ? ' · ' + esc(p.place) : ''}</div>
      <label class="b"><input type="checkbox" data-k="on" ${isOn ? 'checked' : ''}> 나눔</label>
      ${f.cartoon && f.photo ? `<label class="s"><input type="checkbox" data-k="art" ${isArt ? 'checked' : ''}> 그림만 나눔(사진은 빼기)</label>` : ''}
      ${f.cartoon && f.photo && !sent.has(p.id) ? `<label class="s"><input type="checkbox" data-k="redo" ${redo.has(p.id) || S.redo.includes(p.id) ? 'checked' : ''} ${S.redo.includes(p.id) ? 'disabled' : ''}> 그림 고치기${S.redo.includes(p.id) ? '(다시 그리는 중)' : '(다시 그림)'}</label>` : ''}
      ${sent.has(p.id) ? '<div class="sent">✓ 올린 그림은 Claude가 다음 정리 때 넣습니다.</div>'
        : f.photo ? `<button class="up${f.cartoon ? '' : ' need'}" data-up>${f.cartoon ? '직접 그린 그림 올리기' : '그림 올리기'}</button>` : ''}
    </div>`;
  }
  function draw() {
    const grp = {ok: [], old: []};
    S.photos.forEach((p, n) => grp[on.has(p.id) ? 'ok' : 'old'].push(doneCard(p, n)));
    const fold = (k, title, note) => grp[k].length ? `<details data-g="${k}"${opened[k] ? ' open' : ''}><summary>${title} ${grp[k].length}장<small>${note}</small></summary><div class="grid">${grp[k].join('')}</div></details>` : '';
    $('grid').innerHTML = `<h2>승인할 사진 ${S.pending.length}장<small>✓ 문제 없는 사진은 '사진+그림 나눔'이 미리 골라져 있습니다</small></h2>`
      + (S.pending.length ? `<div class="grid">${S.pending.map(pendCard).join('')}</div>` : '<p class="empty">승인을 기다리는 사진이 없습니다.</p>')
      + fold('ok', '나누는 사진', '자료실에서 나누는 중. 빼거나 그림만 나누려면 펼쳐서')
      + fold('old', '나누지 않는 사진', '앱에서만 쓰는 사진. 나누려면 펼쳐서 체크');
    $('grid').querySelectorAll('details').forEach(d => d.ontoggle = () => { opened[d.dataset.g] = d.open; });
    count();
  }
  function count() {
    const v = Object.values(dec), a = v.filter(x => x !== 'drop').length, dr = v.filter(x => x === 'drop').length;
    const ch = [...on].sort().join() !== on0 || [...art].sort().join() !== art0, rd = redo.size;
    const parts = []; if (a) parts.push(`넣을 사진 ${a}장`); if (dr) parts.push(`뺄 사진 ${dr}장`); if (ch) parts.push('나눔 바꿈'); if (rd) parts.push(`그림 고치기 ${rd}장`);
    $('apply').disabled = !parts.length; say(parts.join(' · '));
  }
  $('grid').onclick = e => {
    if (e.target.tagName === 'IMG') { $('bigImg').src = e.target.src; $('big').showModal(); return; }
    const pc = e.target.closest('[data-p]');
    if (pc) {
      const id = pc.dataset.p;
      if (e.target.dataset.clear !== undefined) { delete dec[id]; draw(); return; }
      if (e.target.dataset.d) { dec[id] = e.target.dataset.d; draw(); return; }
      if (e.target.dataset.fix !== undefined) { fixed[id] = e.target.checked; draw(); return; }
      return;
    }
    const box = e.target.closest('[data-n]'); if (!box) return;
    const p = S.photos[+box.dataset.n];
    if (e.target.dataset.up !== undefined) { upFor = p.id; $('file').value = ''; $('file').click(); return; }
    const k = e.target.dataset.k; if (!k) return;
    const set = k === 'art' ? art : k === 'redo' ? redo : on;
    e.target.checked ? set.add(p.id) : set.delete(p.id);
    if (k === 'art' && e.target.checked) on.add(p.id);
    if (k === 'on' && !e.target.checked) art.delete(p.id);
    draw();
  };
  $('big').onclick = () => $('big').close();
  $('apply').onclick = async () => {
    $('apply').disabled = true; say('넣는 중… 사진이 많으면 1분쯤 걸립니다.');
    const body = {decide: dec, fixed, on: [...on], art: [...art], redo: [...redo]};
    let j; try { j = await fetch('?apply=1', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(body)}).then(r => r.json()); } catch (e) { j = {ok:false, err:e.message}; }
    if (!j.ok) { say(j.published ? '자료실에는 넣었지만 대기함을 정리하지 못했습니다. 다시 승인하기를 눌러 주세요.' : '넣지 못했습니다(' + j.err + '). 잠시 뒤 다시 눌러 주세요.'); $('apply').disabled = false; return; }
    const d = Object.values(j.done || {}); await load();
    say(`승인했습니다${d.length ? ` — 넣음 ${d.filter(x => x !== 'drop').length}장, 뺌 ${d.filter(x => x === 'drop').length}장` : ''}. 자료실에는 몇 분 뒤에 보입니다.`);
  };
  /* 그림 올리기: 긴 변 1024로 줄여 webp로 보냄(흰 배경은 Claude가 정리할 때 뺌) */
  $('file').onchange = async () => {
    const f = $('file').files[0], id = upFor; if (!f || !id) return;
    say('그림을 올리는 중…');
    try {
      const img = await createImageBitmap(f), k = Math.min(1, 1024 / Math.max(img.width, img.height));
      const c = document.createElement('canvas'); c.width = Math.round(img.width * k); c.height = Math.round(img.height * k);
      c.getContext('2d').drawImage(img, 0, 0, c.width, c.height);
      const url = c.toDataURL('image/webp', 0.92);
      if (!url.startsWith('data:image/webp')) throw new Error('이 브라우저는 webp로 바꾸지 못해요. 크롬에서 해 주세요.');
      const j = await fetch('?art=1', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({id, data: url.split(',')[1]})}).then(r => r.json());
      if (!j.ok) throw new Error(j.err === 'nogh' ? '서버에 GitHub 열쇠(donate-config.php)가 없어요.' : '보내지 못했어요(' + j.err + ').');
      mine[id] = url; sent.add(id); redo.delete(id); draw();
      say('그림을 올렸습니다. Claude가 다음 정리 때 넣습니다.');
    } catch (e) { say(e.message); }
  };
  load();
})();
</script>
</body>
</html>
