<?php
/* =====================================================================
   차름 기증 사진 — 관리자 화면 (donate-admin.php) — 2026-11-25 판(썸네일을 보통 그림 주소로)
   charum.org에 "관리자"로 로그인한 사람만 열린다(확인 글자 필요 없음).
   - 서버 맨 위의 charum-api/ 폴더에 donate.php와 함께 둔다(2026-10-25 옮김). 기증 사진은 donate.php가 쌓은 donate-data/ 를 그대로 읽는다.
   - 회원 메뉴의 "기증 사진" 탭은 애드온 addons/charum_donate 가 붙인다(관리자에게만, 기다리는 장 수 표시).
   - 할 수 있는 것: 기증 사진 보기 · 고른 것을 비공개 저장소(charum-inbox)로 보내기 · Claude가 다시 봐 달라고 한
     사진을 보고 "저장 / 빼기" 정하기 · (예비) zip 받기 · 서버에서 지우기.
   - 흐름: 여기서 고름 → 비공개 저장소 inbox/ → Claude가 저작권·초상권·개인 정보를 다시 보고 분류해
     공개 사진 모음(web_app/media/photos)에 넣음. 걸리는 것만 flagged/ 로 → 여기 "다시 볼 사진"에 뜸 →
     저장/빼기를 고르면 decisions/ 에 적힘 → Claude가 다음 정리 때 반영.
   - GitHub 열쇠는 같은 폴더의 donate-config.php 에만 넣는다(저장소·채팅에 넣지 않음).
   - app 900 = 사진 다리(relay/send.html, 연수에서 만든 다른 선생님 앱으로 보낸 사진을 휴대폰에서 기증).
   - 주소: https://www.charum.org/charum-api/donate-admin.php
   ===================================================================== */

require dirname(__DIR__) . '/common/autoload.php';   /* 라이믹스는 한 칸 위(서버 맨 위 폴더)   /* 라이믹스를 불러 로그인 상태를 봄 */
Context::init();
$isAdmin = Rhymix\Framework\Session::isAdmin();
$DIR = __DIR__ . '/donate-data';

function jout($a) { header('Content-Type: application/json; charset=utf-8'); header('Cache-Control: no-store'); echo json_encode($a, JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE); exit; }
function idok($id) { return is_string($id) && preg_match('/^[a-z0-9]{8,40}$/', $id); }
function pending($DIR) { return count(glob($DIR . '/d_*.json') ?: []) + count(glob($DIR . '/m_*.json') ?: []); }   /* 사진 + 자료(2026-11-26) */
function sidok($s) { return is_string($s) && preg_match('/^[a-z0-9-]{3,48}$/', $s); }

/* ---------- 비공개 저장소(GitHub) ---------- */
$GITHUB_TOKEN = ''; $INBOX_REPO = 'Shim-sung-hyun/charum-inbox'; $GH_API = 'https://api.github.com';
if (is_file(__DIR__ . '/donate-config.php')) include __DIR__ . '/donate-config.php';
require_once __DIR__ . '/photo-flow-lib.php';   /* 2026-12-10: 기증 사진은 받자마자 보냄 — 못 보낸 것만 여기서 다시 */
function gh($method, $path, $body = null, $raw = false) {
  global $GITHUB_TOKEN, $INBOX_REPO, $GH_API;
  $url = $GH_API . '/repos/' . $INBOX_REPO . '/contents/' . $path;
  $h = ['Authorization: Bearer ' . $GITHUB_TOKEN, 'Accept: ' . ($raw ? 'application/vnd.github.raw' : 'application/vnd.github+json'),
        'User-Agent: charum-donate', 'X-GitHub-Api-Version: 2022-11-28', 'Content-Type: application/json'];
  $ch = curl_init($url);
  curl_setopt_array($ch, [CURLOPT_CUSTOMREQUEST => $method, CURLOPT_RETURNTRANSFER => true, CURLOPT_HTTPHEADER => $h, CURLOPT_TIMEOUT => 60, CURLOPT_CONNECTTIMEOUT => 10]);
  if ($body !== null) curl_setopt($ch, CURLOPT_POSTFIELDS, json_encode($body, JSON_UNESCAPED_UNICODE));
  $r = curl_exec($ch); $code = (int)curl_getinfo($ch, CURLINFO_HTTP_CODE); curl_close($ch);
  return [$code, $raw ? $r : json_decode((string)$r, true)];
}
/* 파일 하나 올리기(있으면 덮어씀) */
function ghPut($path, $b64, $msg) {
  [$c, $j] = gh('PUT', $path, ['message' => $msg, 'content' => $b64]);
  if ($c === 422 || $c === 409) { [$c2, $old] = gh('GET', $path); if ($c2 === 200 && !empty($old['sha'])) [$c, $j] = gh('PUT', $path, ['message' => $msg, 'content' => $b64, 'sha' => $old['sha']]); }
  return $c === 200 || $c === 201;
}
function ghReady() { global $GITHUB_TOKEN; return strlen($GITHUB_TOKEN) > 20 && function_exists('curl_init'); }

/* 기다리는 장 수(관리자만) */
if (isset($_GET['count'])) jout(['n' => $isAdmin ? pending($DIR) : null]);

/* 사진을 보통 그림 주소로 내줌(관리자만, 2026-11-25) — 화면이 data: 글자 덩어리로 그리면 사이트 보안 설정에 막혀 썸네일이 안 보였음.
   ?img=기증번호&f=img|art  → donate-data의 사진·그림 / ?fimg=다시볼번호&f=photo.jpg|fixed.jpg|art.jpg → 비공개 저장소 flagged/ */
function jpegOut($bin) {
  header('Content-Type: image/jpeg'); header('Cache-Control: private, max-age=600'); header('X-Content-Type-Options: nosniff');
  header('Content-Length: ' . strlen($bin)); echo $bin; exit;
}
/* 새로 온 자료(그림·소리) 파일 그대로 — ?mfile=번호 (관리자만, 2026-11-26) */
if (isset($_GET['mfile'])) {
  if (!$isAdmin) { http_response_code(403); exit; }
  $id = (string)$_GET['mfile'];
  if (!idok($id) || !is_file($DIR . '/m_' . $id . '.json')) { http_response_code(404); exit; }
  $d = json_decode((string)file_get_contents($DIR . '/m_' . $id . '.json'), true);
  $bin = base64_decode((string)($d['file'] ?? ''), true); $mime = (string)($d['mime'] ?? '');
  if (!$bin || !in_array($mime, ['image/png', 'image/jpeg', 'image/webp', 'audio/mpeg'], true)) { http_response_code(404); exit; }
  header('Content-Type: ' . $mime); header('Cache-Control: private, max-age=600'); header('X-Content-Type-Options: nosniff');
  header('Content-Length: ' . strlen($bin)); echo $bin; exit;
}
if (isset($_GET['img']) || isset($_GET['fimg'])) {
  if (!$isAdmin) { http_response_code(403); exit; }
  if (isset($_GET['img'])) {
    $id = (string)$_GET['img']; $f = ($_GET['f'] ?? 'img') === 'art' ? 'art' : 'img';
    if (!idok($id) || !is_file($DIR . '/d_' . $id . '.json')) { http_response_code(404); exit; }
    $d = json_decode((string)file_get_contents($DIR . '/d_' . $id . '.json'), true);
    $bin = base64_decode((string)($d[$f] ?? ''), true);
    if (!$bin) { http_response_code(404); exit; }
    jpegOut($bin);
  }
  $sid = (string)$_GET['fimg']; $fn = (string)($_GET['f'] ?? 'photo.jpg');
  if (!ghReady() || !sidok($sid) || !in_array($fn, ['photo.jpg', 'fixed.jpg', 'art.jpg'], true)) { http_response_code(404); exit; }
  [$c, $bin] = gh('GET', 'flagged/' . $sid . '/' . $fn, null, true);
  if ($c !== 200 || !$bin) { http_response_code(404); exit; }
  jpegOut($bin);
}

/* 목록·사진·지우기(관리자만, 같은 주소에서 연 화면만) */
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
  if (!$isAdmin) jout(['error' => 'login']);
  $o = $_SERVER['HTTP_ORIGIN'] ?? ''; $host = $_SERVER['HTTP_HOST'] ?? '';
  if (!$o || parse_url($o, PHP_URL_HOST) !== preg_replace('/:\d+$/', '', $host)) jout(['error' => 'origin']);   /* 다른 사이트에서 몰래 부르지 못하게 */
  $raw = $GLOBALS['HTTP_RAW_POST_DATA'] ?? file_get_contents('php://input');
  $in = json_decode((string)$raw, true); if (!is_array($in)) jout(['error' => 'bad']);
  $a = $in['a'] ?? '';
  if ($a === 'list') {
    if (pf_ready()) pf_flush_donations($DIR);   /* 서버에 남은 기증 사진은 비공개 저장소로 다시 보냄 */
    $list = [];
    foreach (glob($DIR . '/d_*.json') ?: [] as $f) { $d = json_decode((string)@file_get_contents($f), true); if (!$d) continue;
      $list[] = ['id' => $d['id'], 't' => $d['t']]; }
    usort($list, function ($x, $y) { return $x['t'] <=> $y['t']; });
    jout(['list' => $list]);
  }
  if ($a === 'get') { $id = $in['id'] ?? ''; if (!idok($id) || !is_file($DIR . '/d_' . $id . '.json')) jout(['error' => 'nofile']);
    $d = json_decode((string)file_get_contents($DIR . '/d_' . $id . '.json'), true);
    $d['app'] = $d['app'] ?? '001'; $d['check'] = $d['check'] ?? 'gemini'; $d['shapes'] = $d['shapes'] ?? [];
    jout($d); }
  if ($a === 'del') { $id = $in['id'] ?? ''; if (idok($id)) @unlink($DIR . '/d_' . $id . '.json'); jout(['ok' => true]); }

  /* 고른 기증 사진을 비공개 저장소 inbox/로 보내고, 잘 가면 서버에서 지움 */
  if ($a === 'send') {
    if (!ghReady()) jout(['error' => 'nogh']);
    $id = $in['id'] ?? ''; if (!idok($id) || !is_file($DIR . '/d_' . $id . '.json')) jout(['error' => 'nofile']);
    $d = json_decode((string)file_get_contents($DIR . '/d_' . $id . '.json'), true);
    $sid = 'd' . $id; $msg = '기증 사진 ' . $sid . ' (' . ($d['title'] ?? '') . ')';
    $meta = $d; unset($meta['img'], $meta['art']);
    $meta['app'] = $meta['app'] ?? '001'; $meta['check'] = $meta['check'] ?? 'gemini';
    $meta['sent'] = gmdate('Y-m-d\TH:i:s\Z'); $meta['sid'] = $sid;
    $ok = ghPut('inbox/' . $sid . '/photo.jpg', $d['img'], $msg);
    if ($ok && !empty($d['art'])) $ok = ghPut('inbox/' . $sid . '/art.jpg', $d['art'], $msg);
    if ($ok) $ok = ghPut('inbox/' . $sid . '/meta.json', base64_encode(json_encode($meta, JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT)), $msg);
    if (!$ok) jout(['error' => 'github']);
    @unlink($DIR . '/d_' . $id . '.json');
    jout(['ok' => true, 'sid' => $sid]);
  }
  /* ---------- 새로 온 자료(그림·소리, 2026-11-26) ---------- */
  if ($a === 'mlist') {
    $list = [];
    foreach (glob($DIR . '/m_*.json') ?: [] as $f) { $d = json_decode((string)@file_get_contents($f), true); if (!$d) continue;
      $list[] = ['id' => $d['id'], 't' => $d['t'], 'mime' => $d['mime'], 'size' => $d['size'] ?? 0, 'meta' => $d['meta'] ?? []]; }
    usort($list, function ($x, $y) { return $x['t'] <=> $y['t']; });
    jout(['list' => $list]);
  }
  if ($a === 'mdel') { $id = $in['id'] ?? ''; if (idok($id)) @unlink($DIR . '/m_' . $id . '.json'); jout(['ok' => true]); }
  if ($a === 'msend') {   /* 비공개 저장소 inbox-media/<sid>/ (file.확장자 · meta.json) → Claude가 "자료 정리"(media/contrib/CONTRIB.md 절차) */
    if (!ghReady()) jout(['error' => 'nogh']);
    $id = $in['id'] ?? ''; if (!idok($id) || !is_file($DIR . '/m_' . $id . '.json')) jout(['error' => 'nofile']);
    $d = json_decode((string)file_get_contents($DIR . '/m_' . $id . '.json'), true);
    $sid = 'm' . $id; $msg = '기증 자료 ' . $sid . ' (' . (($d['meta']['name'] ?? '')) . ')';
    $meta = $d['meta'] ?? []; $meta['mime'] = $d['mime']; $meta['received'] = gmdate('Y-m-d\TH:i:s\Z', (int)$d['t']); $meta['sent'] = gmdate('Y-m-d\TH:i:s\Z'); $meta['sid'] = $sid;
    $ok = ghPut('inbox-media/' . $sid . '/file.' . preg_replace('/[^a-z0-9]/', '', (string)$d['ext']), $d['file'], $msg);
    if ($ok) $ok = ghPut('inbox-media/' . $sid . '/meta.json', base64_encode(json_encode($meta, JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT)), $msg);
    if (!$ok) jout(['error' => 'github']);
    @unlink($DIR . '/m_' . $id . '.json');
    jout(['ok' => true, 'sid' => $sid]);
  }
  /* Claude가 다시 봐 달라고 한 사진(flagged/) 목록 + 이미 정한 것(decisions/) */
  if ($a === 'flagged') {
    if (!ghReady()) jout(['list' => [], 'gh' => false]);
    [$c, $dirs] = gh('GET', 'flagged');
    $list = [];
    if ($c === 200 && is_array($dirs)) foreach ($dirs as $e) { if (($e['type'] ?? '') !== 'dir' || !sidok($e['name'])) continue;
      [$c2, $rv] = gh('GET', 'flagged/' . $e['name'] . '/review.json', null, true);
      $list[] = ['sid' => $e['name'], 'review' => $c2 === 200 ? json_decode((string)$rv, true) : null]; }
    $dec = [];
    [$c3, $ds] = gh('GET', 'decisions');
    if ($c3 === 200 && is_array($ds)) foreach ($ds as $e) if (preg_match('/^([a-z0-9-]+)\.json$/', $e['name'] ?? '', $m)) $dec[$m[1]] = true;
    foreach ($list as &$x) $x['decided'] = !empty($dec[$x['sid']]);
    @file_put_contents($DIR . '/flagged-cache.json', json_encode(['t' => time(), 'n' => count(array_filter($list, function ($x) { return !$x['decided']; }))]));   /* 회원 메뉴 탭의 숫자 */
    jout(['list' => $list, 'gh' => true]);
  }
  /* 다시 볼 사진의 그림 한 장(사진·고친 사진) */
  if ($a === 'fimg') {
    $sid = $in['sid'] ?? ''; $fn = $in['f'] ?? 'photo.jpg';
    if (!ghReady() || !sidok($sid) || !in_array($fn, ['photo.jpg', 'fixed.jpg', 'art.jpg'], true)) jout(['error' => 'bad']);
    [$c, $bin] = gh('GET', 'flagged/' . $sid . '/' . $fn, null, true);
    if ($c !== 200) jout(['error' => 'nofile']);
    jout(['b64' => base64_encode($bin)]);
  }
  /* 저장(keep) / 고친 것으로 저장(fixed) / 빼기(drop) — decisions/에 적어 두면 Claude가 다음 정리 때 반영 */
  if ($a === 'decide') {
    $sid = $in['sid'] ?? ''; $v = $in['d'] ?? '';
    if (!ghReady() || !sidok($sid) || !in_array($v, ['keep', 'fixed', 'drop'], true)) jout(['error' => 'bad']);
    $body = json_encode(['sid' => $sid, 'decision' => $v, 'at' => gmdate('Y-m-d\TH:i:s\Z')], JSON_UNESCAPED_UNICODE);
    if (!ghPut('decisions/' . $sid . '.json', base64_encode($body), '결정 ' . $sid . ' ' . $v)) jout(['error' => 'github']);
    @unlink($DIR . '/flagged-cache.json');
    jout(['ok' => true]);
  }
  jout(['error' => 'bad']);
}

header('Content-Type: text/html; charset=utf-8');
header('Cache-Control: no-store');
header('X-Robots-Tag: noindex');
if (!$isAdmin) {
  $login = '/index.php?act=dispMemberLoginForm&success_return_url=' . rawurlencode('/charum-api/donate-admin.php');
  echo '<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>기증 사진</title>'
     . '<body style="font-family:\'Noto Sans KR\',sans-serif;background:#EEF4F2;color:#1A2B2E;display:grid;place-items:center;min-height:90vh;margin:0">'
     . '<div style="background:#fff;border:1px solid #CBDAD7;border-radius:16px;padding:28px 30px;text-align:center;max-width:420px">'
     . '<p style="font-size:18px;margin:0 0 16px">관리자로 로그인해야 볼 수 있어요.</p>'
     . '<a href="' . htmlspecialchars($login) . '" style="display:inline-block;padding:10px 20px;border-radius:10px;background:#17766F;color:#fff;text-decoration:none;font-weight:700">로그인</a></div></body></html>';
  exit;
}
$n = pending($DIR);
?><!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex">
<meta name="referrer" content="no-referrer">
<title>기증 사진 - 차름</title>
<link href="https://fonts.googleapis.com/css2?family=Jua&family=Noto+Sans+KR:wght@400;700&display=swap" rel="stylesheet">
<script src="https://cdnjs.cloudflare.com/ajax/libs/jszip/3.10.1/jszip.min.js"></script>
<style>
:root{--ink:#1A2B2E;--sub:#55686B;--line:#CBDAD7;--pri:#17766F;--bg:#EEF4F2;--ok:#1b7f3a;--err:#c62828}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font-family:'Noto Sans KR','Apple SD Gothic Neo',sans-serif;font-size:15px}
main{max-width:1100px;margin:0 auto;padding:22px 16px 60px}
.top{display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:6px}
.top a{color:var(--sub);font-size:14px}
h1{font-family:'Jua','Noto Sans KR',sans-serif;font-weight:400;font-size:30px;margin:0;color:var(--pri)}
.lead{margin:0 0 14px;color:var(--sub);line-height:1.7}
.card{background:#fff;border:1px solid var(--line);border-radius:16px;padding:14px 16px;margin-bottom:12px}
.row{display:flex;gap:8px;align-items:center;flex-wrap:wrap}
button{font:inherit;padding:8px 13px;border-radius:10px;border:1px solid var(--line);background:#fff;color:var(--ink);cursor:pointer}
button:disabled{opacity:.5}
#state{margin:8px 0 0;min-height:1.5em} #state.err{color:var(--err)} #state.ok{color:var(--ok)}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(340px,1fr));gap:12px}
.it{background:#fff;border:2px solid var(--line);border-radius:14px;padding:8px}
.it.sel{border-color:var(--pri)}
.pair{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:6px;align-items:start}   /* minmax(0,…): 큰 세로 사진 옆 '그림 없음' 칸이 사진 칸을 납작하게 밀던 것(2026-11-25) */
.pair>*{min-width:0}
.pair.one{grid-template-columns:minmax(0,1fr)}   /* 그림(그림으로 바꾼 것)이 없으면 사진만 크게(2026-11-25) */
.pv{position:relative} .pv img,.pv svg{width:100%;display:block;border-radius:8px}
.pv svg{position:absolute;inset:0;height:100%}
.ph{aspect-ratio:4/3;background:#F2F5F4;border-radius:8px;display:grid;place-items:center;color:var(--sub);font-size:13px}
.bar{display:flex;gap:6px;align-items:center;justify-content:space-between;margin-top:6px}
.bar small{color:var(--sub)}
.note{font-size:13px;color:var(--sub);line-height:1.6}
.tag{display:inline-block;font-size:12px;padding:1px 7px;border-radius:999px;border:1px solid var(--line);color:var(--sub);margin-right:4px}
.tag.none{border-color:#E0A100;color:#8A5A00;background:#FFF6DA}
.mpv{height:180px;display:grid;place-items:center;border-radius:8px;overflow:hidden;background:repeating-conic-gradient(#e6ecea 0% 25%,#f8faf9 0% 50%) 0 0/16px 16px}
.mpv img{max-width:100%;max-height:180px;object-fit:contain}
.mpv audio{width:92%}
.minfo{font-size:13px;color:var(--sub);margin-top:4px;overflow-wrap:anywhere}
#mgrid .bar{gap:8px}
#mgrid .bar>span:first-child{flex:1;min-width:0}
#mgrid .bar .row{flex:none;white-space:nowrap;flex-direction:column;align-items:flex-end}
</style>
</head>
<body>
<main>
<div class="top"><h1>기증 사진·자료 <span style="font-size:20px;color:var(--sub)"><?= $n ?>장 기다림</span></h1><a href="/index.php?act=dispMemberInfo">← 회원 정보로</a></div>
<p class="lead" style="background:#fff8d6;border:1px solid #e6d27a;border-radius:10px;padding:8px 12px">기증 사진은 이제 받자마자 비공개 저장소로 가고, Claude가 매일 살펴본 뒤 <a href="/charum-api/share-review.php"><b>사진 나눔</b></a>에서 승인을 기다립니다. 여기 남은 사진은 보내지 못한 것이라 이 화면을 열면 다시 보냅니다. 아래 '새로 온 자료'(그림·소리)는 예전처럼 골라서 보내 주세요.</p>
<p class="lead" hidden>쓸 사진을 골라 <b>"고른 것 보내기"</b>를 누르면 비공개 저장소로 가요. Claude가 저작권·초상권·개인 정보를 한 번 더 보고, 괜찮은 것은 분류해서 <b>차름 사진 모음</b>에 넣어요. 걸리는 것만 아래 <b>"다시 볼 사진"</b>에 이유와 함께 돌아오니, 저장할지 뺄지 골라 주세요.</p>
<section id="flagBox" class="card" hidden>
  <h2 style="margin:0 0 4px;font-size:18px">다시 볼 사진 <span id="flagN" class="note"></span></h2>
  <p class="note" style="margin:0 0 10px">Claude가 걸린다고 본 사진이에요. 이유를 읽고 고르면 Claude가 다음 정리 때 반영해요. "고친 것으로 저장"은 Claude가 가린(흐리게 한) 사진으로 저장해요.</p>
  <div class="grid" id="fgrid"></div>
</section>
<h2 style="margin:18px 0 8px;font-size:18px">새로 온 기증 사진</h2>
<div class="card">
  <p class="note" style="margin-top:0">사람·얼굴·이름·번호·차 번호판·학교 이름이 보이면 <b>지우기</b>. <span class="tag none">검사 안 함</span>이 붙은 사진은 앱 검사 없이 온 것이니 더 꼼꼼히 봐 주세요. 빨간 선은 앱이 찾은 도형이에요.</p>
  <div class="row"><button id="send" type="button" disabled style="background:var(--pri);border-color:var(--pri);color:#fff;font-weight:700">고른 것 보내기</button><button id="zip" type="button" disabled>zip 받기</button><button id="delSel" type="button" disabled>고른 것 서버에서 지우기</button><button id="all" type="button">모두 고르기</button><span id="cnt" class="note"></span></div>
  <p id="state"></p>
</div>
<div class="grid" id="grid"></div>

<h2 style="margin:24px 0 8px;font-size:18px">새로 온 자료 <span class="note">— 차름 자료실 '자료 보내기'로 온 그림·소리</span></h2>
<div class="card">
  <p class="note" style="margin-top:0">유명 캐릭터·남의 그림, 사람 얼굴·이름·학생 작품이 보이거나 소리에 개인 정보가 있으면 <b>지우기</b>. 고른 것을 보내면 Claude가 다듬어(흰 테두리 정리 등) 자료실에 올려요. 보낸 분 이름은 표시를 원한 것만 자료실에 나와요.</p>
  <div class="row"><button id="msend" type="button" disabled style="background:var(--pri);border-color:var(--pri);color:#fff;font-weight:700">고른 것 보내기</button><button id="mdelSel" type="button" disabled>고른 것 서버에서 지우기</button><button id="mall" type="button">모두 고르기</button><span id="mcnt" class="note"></span></div>
  <p id="mstate"></p>
</div>
<div class="grid" id="mgrid"></div>
</main>
<script>
const API='/charum-api/donate-admin.php';
const $=id=>document.getElementById(id);
const say=(t,c)=>{ $('state').textContent=t; $('state').className=c||''; };
let ITEMS={}, SEL=new Set();
async function call(o){ const r=await fetch(API,{method:'POST',credentials:'same-origin',headers:{'Content-Type':'text/plain'},body:JSON.stringify(o)}); const j=await r.json(); if(j.error) throw new Error(j.error); return j; }
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
function overlay(d){ if(!(d.shapes&&d.shapes.length)) return ''; return `<svg viewBox="0 0 1000 1000" preserveAspectRatio="none">${d.shapes.map(s=>{ const b=s.box;
  if(s.pts&&s.pts.length>2) return `<polygon points="${s.pts.map(p=>p.join(',')).join(' ')}" fill="none" stroke="#e53935" stroke-width="5" vector-effect="non-scaling-stroke"/>`;
  return `<ellipse cx="${(b.x0+b.x1)/2}" cy="${(b.y0+b.y1)/2}" rx="${(b.x1-b.x0)/2}" ry="${(b.y1-b.y0)/2}" fill="none" stroke="#e53935" stroke-width="5" vector-effect="non-scaling-stroke"/>`; }).join('')}</svg>`; }
function count(){ $('cnt').textContent=`고름 ${SEL.size} / ${Object.keys(ITEMS).length}`; $('send').disabled=$('zip').disabled=$('delSel').disabled=!SEL.size; }
async function load(){ say('불러오는 중…'); $('grid').innerHTML=''; ITEMS={}; SEL.clear(); count();
  try{ const {list}=await call({a:'list'}); if(!list.length){ say('기다리는 사진이 없어요.','ok'); return; }
    for(const m of list){ const d=await call({a:'get',id:m.id}); ITEMS[d.id]=d;
      const mt=d.meta||{}, sg=mt.suggest||{};
      const el=document.createElement('div'); el.className='it'; el.innerHTML=`<div class="pair${d.art?'':' one'}"><div class="pv"><img src="?img=${encodeURIComponent(d.id)}&f=img" alt="${esc(d.title||'사진')}" onerror="this.parentNode.innerHTML='<div class=ph>사진을 못 불러옴</div>'">${overlay(d)}</div>${d.art?`<div class="pv"><img src="?img=${encodeURIComponent(d.id)}&f=art" alt="그림" onerror="this.remove()"></div>`:''}</div>
        <div class="bar"><span><b>${esc(d.title||'(이름 없음)')}</b><br><small><span class="tag">${d.app==='000'?'제작자 모으기':d.app==='900'?'사진 다리(다른 선생님 앱)':esc(d.app||'001')+' 앱에서'}</span>${mt.place?`<span class="tag">${esc(mt.place)}</span>`:''}${sg.shape?'<span class="tag">도형 찾기</span>':''}${sg.puzzle?'<span class="tag">그림 조각</span>':''}${d.check==='none'?'<span class="tag none">검사 안 함</span>':''}${mt.tags&&mt.tags.length?esc(mt.tags.join(' · '))+' · ':''}${new Date(d.t*1000).toLocaleString('ko-KR')}${mt.note?'<br>'+esc(mt.note):''}${(d.shapes||[]).length?` · 도형 ${d.shapes.length}개 · ${esc([...new Set(d.shapes.map(s=>s.obj))].join(', '))}`:''}</small></span>
        <span class="row"><label><input type="checkbox" data-a="sel"> 고르기</label><button type="button" data-a="del">지우기</button></span></div>`;
      el.querySelector('[data-a=sel]').onchange=e=>{ e.target.checked?SEL.add(d.id):SEL.delete(d.id); el.classList.toggle('sel',e.target.checked); count(); };
      el.querySelector('[data-a=del]').onclick=async()=>{ if(!confirm('이 사진을 서버에서 지울까요?')) return; await call({a:'del',id:d.id}); delete ITEMS[d.id]; SEL.delete(d.id); el.remove(); count(); };
      $('grid').appendChild(el); count(); }
    say(list.length+'장을 불러왔어요.','ok');
  }catch(e){ say(e.message==='login'?'로그인이 풀렸어요. 다시 로그인해 주세요.':'불러오지 못했어요: '+e.message,'err'); } }
$('all').onclick=()=>{ document.querySelectorAll('[data-a=sel]').forEach(c=>{ if(!c.checked){ c.checked=true; c.dispatchEvent(new Event('change')); } }); };
$('zip').onclick=async()=>{ if(typeof JSZip==='undefined'){ say('zip 도구를 불러오지 못했어요. 새로 고침해 주세요.','err'); return; }
  const z=new JSZip(), meta=[], day=new Date().toLocaleDateString('sv-SE');
  for(const id of SEL){ const d=ITEMS[id], sid='d'+id, files={photo:`${sid}/photo.jpg`};
    z.file(files.photo,d.img,{base64:true}); if(d.art){ files.art=`${sid}/art.jpg`; z.file(files.art,d.art,{base64:true}); }
    const mt=d.meta||{}, sg=mt.suggest||{};
    /* 차름 사진 모음(media/photos/photos.json) 한 줄 꼴 그대로(review.html과 같음) */
    meta.push({id:sid,title:d.title,source:d.app==='000'?'maker':'donated',added:day,privacy:'',check:d.check||'gemini',from:d.app||'001',
      tags:[mt.place,...(mt.tags||[])].filter(Boolean),files,suggest:{shape:!!sg.shape,puzzle:!!sg.puzzle},note:mt.note||'',
      uses:{...((d.shapes&&d.shapes.length)||sg.shape||d.app==='001'?{shape:{ok:false,shapes:d.shapes||[]}}:{}),puzzle:false}}); }
  z.file('donations.json',JSON.stringify(meta,null,1));
  const b=await z.generateAsync({type:'blob'}); const l=document.createElement('a'); l.href=URL.createObjectURL(b); l.download='donations-'+day+'.zip'; l.click();
  say(SEL.size+'장을 받았어요. Claude에게 보내 주세요. 그다음 "고른 것 서버에서 지우기".','ok'); };
$('delSel').onclick=async()=>{ if(!confirm(`고른 ${SEL.size}장을 서버에서 지울까요?`)) return; for(const id of [...SEL]){ await call({a:'del',id}); } load(); };
/* 고른 것을 비공개 저장소로 보내기(잘 가면 서버 대기함에서 빠짐) */
$('send').onclick=async()=>{ const ids=[...SEL]; let ok=0;
  for(const id of ids){ say(`보내는 중… ${ok+1} / ${ids.length}`);
    try{ await call({a:'send',id}); ok++; }catch(e){ say(e.message==='nogh'?'서버에 GitHub 열쇠(donate-config.php)가 아직 없어요.':'보내지 못했어요: '+e.message,'err'); return; } }
  await load(); say(`${ok}장을 보냈어요. Claude가 살펴본 뒤 사진 모음에 넣어요.`,'ok'); };
/* Claude가 다시 봐 달라고 한 사진 */
const DEC={keep:'저장',fixed:'고친 것으로 저장',drop:'빼기'};
async function loadFlagged(){
  let r; try{ r=await call({a:'flagged'}); }catch(e){ return; }
  const box=$('flagBox'), g=$('fgrid'); g.innerHTML='';
  if(!r.list.length){ box.hidden=true; return; } box.hidden=false;
  $('flagN').textContent=`${r.list.filter(x=>!x.decided).length}장 기다림`;
  for(const x of r.list){ const rv=x.review||{};
    const el=document.createElement('div'); el.className='it';
    el.innerHTML=`<div class="pair"><div class="pv"><div class="ph">불러오는 중…</div></div>${rv.fixed?'<div class="pv"><div class="ph">고친 사진…</div></div>':''}</div>
      <div style="margin-top:6px"><b>${esc(rv.title||x.sid)}</b> <small class="note">${esc(x.sid)}</small>
      <p class="note" style="margin:4px 0;color:#8A2B12">${esc((rv.reasons||[]).join(' · ')||'이유 없음')}</p>${rv.suggest?`<p class="note" style="margin:0 0 6px">Claude 의견: ${esc(rv.suggest)}</p>`:''}
      <div class="row">${x.decided?'<span class="tag">정함 — 다음 정리 때 반영</span>':`<button data-d="keep" type="button">그대로 저장</button>${rv.fixed?'<button data-d="fixed" type="button">고친 것으로 저장</button>':''}<button data-d="drop" type="button">빼기</button>`}</div></div>`;
    el.querySelectorAll('[data-d]').forEach(b=>b.onclick=async()=>{ if(b.dataset.d==='drop'&&!confirm('이 사진을 빼서 지울까요?')) return;
      try{ await call({a:'decide',sid:x.sid,d:b.dataset.d}); b.parentNode.innerHTML=`<span class="tag">정함(${DEC[b.dataset.d]}) — 다음 정리 때 반영</span>`; }catch(e){ alert('저장하지 못했어요: '+e.message); } });
    g.appendChild(el);
    const pv=el.querySelectorAll('.pv');
    /* 그림은 보통 주소로(2026-11-25 — data: 그림이 보안 설정에 막혀 안 보였음) */
    pv[0].innerHTML=`<img src="?fimg=${encodeURIComponent(x.sid)}&f=photo.jpg" alt="사진" onerror="this.parentNode.innerHTML='<div class=ph>사진을 못 불러옴</div>'">`;
    if(rv.fixed) pv[1].innerHTML=`<img src="?fimg=${encodeURIComponent(x.sid)}&f=fixed.jpg" alt="고친 사진" onerror="this.remove()"><small class="note">고친 사진</small>`;
  } }
load();   /* 다시 볼 사진은 2026-12-10부터 사진 나눔(share-review.php)에서 */
/* ---------- 새로 온 자료(2026-11-26) ---------- */
const msay=(t,c)=>{ $('mstate').textContent=t; $('mstate').className=c||''; };
let MSEL=new Set(), MN=0;
function mcount(){ $('mcnt').textContent=MN?`고름 ${MSEL.size} / ${MN}`:''; $('msend').disabled=$('mdelSel').disabled=!MSEL.size; }
async function mload(){ $('mgrid').innerHTML=''; MSEL.clear(); MN=0; mcount();
  let r; try{ r=await call({a:'mlist'}); }catch(e){ msay('불러오지 못했어요: '+e.message,'err'); return; }
  MN=r.list.length; if(!MN){ msay('기다리는 자료가 없어요.','ok'); mcount(); return; }
  for(const x of r.list){ const m=x.meta||{}, src=`?mfile=${encodeURIComponent(x.id)}`, snd=x.mime==='audio/mpeg';
    const el=document.createElement('div'); el.className='it';
    el.innerHTML=`<div class="mpv">${snd?`<audio controls preload="none" src="${src}"></audio>`:`<img src="${src}" alt="${esc(m.name||'')}" onerror="this.parentNode.textContent='그림을 못 불러옴'">`}</div>
      <div class="bar"><span><b>${esc(m.name||'(이름 없음)')}</b> <span class="tag">${esc(m.kind||'')}</span><br>
        <span class="minfo">${[m.style, m.made&&('만든 방법: '+m.made+(m.tool?' · '+m.tool:'')), m.say&&('문장: '+m.say), m.note&&('메모: '+m.note), m.by&&('보낸 분: '+m.by+(m.showBy?' (자료실에 표시)':' (표시 안 함)')), new Date(x.t*1000).toLocaleString('ko-KR'), Math.round((x.size||0)/1024)+'KB'].filter(Boolean).map(esc).join(' · ')}</span></span>
      <span class="row"><label><input type="checkbox" data-a="msel"> 고르기</label><button type="button" data-a="mdel">지우기</button></span></div>`;
    el.querySelector('[data-a=msel]').onchange=e=>{ e.target.checked?MSEL.add(x.id):MSEL.delete(x.id); el.classList.toggle('sel',e.target.checked); mcount(); };
    el.querySelector('[data-a=mdel]').onclick=async()=>{ if(!confirm('이 자료를 서버에서 지울까요? 되살릴 수 없어요.')) return; await call({a:'mdel',id:x.id}); mload(); };
    $('mgrid').appendChild(el); }
  msay(`${MN}개를 불러왔어요.`,'ok'); mcount(); }
$('mall').onclick=()=>{ document.querySelectorAll('[data-a=msel]').forEach(c=>{ if(!c.checked){ c.checked=true; c.dispatchEvent(new Event('change')); } }); };
$('mdelSel').onclick=async()=>{ if(!confirm(`고른 ${MSEL.size}개를 서버에서 지울까요?`)) return; for(const id of [...MSEL]) await call({a:'mdel',id}); mload(); };
$('msend').onclick=async()=>{ const ids=[...MSEL]; let ok=0;
  for(const id of ids){ msay(`보내는 중… ${ok+1} / ${ids.length}`);
    try{ await call({a:'msend',id}); ok++; }catch(e){ msay(e.message==='nogh'?'서버에 GitHub 열쇠(donate-config.php)가 아직 없어요.':'보내지 못했어요: '+e.message,'err'); return; } }
  await mload(); msay(`${ok}개를 보냈어요. Claude에게 "자료 정리해 줘"라고 하면 다듬어 자료실에 올려요.`,'ok'); };
mload();
</script>
</body>
</html>
