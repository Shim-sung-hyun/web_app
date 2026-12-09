<?php
/* =====================================================================
   차름 음식·곳 사진 다듬기 — 학생 기기 쪽 (photo-tidy.php) — 2026-12-09 판
   014 차름 말길이 좋아하는 음식·곳에 넣은 사진을 보내고(ask), 다듬은 사진을 받아 가고(get), 받았다고 알림(ack → 지움).
   학생 이름·기기 정보는 받지 않음. dev = 기기에서 만든 아무 글자, pid = 그 기기 안 사진 번호.
   한도: IP 하루 30장 · 한 장 2MB · 서버에 쌓이는 부탁 300개 · 30일 지나면 지움.
   점검: ?ping → "ok": true
   ===================================================================== */
require __DIR__ . '/photo-tidy-lib.php';
$ALLOW_ORIGINS = ['https://shim-sung-hyun.github.io', 'https://www.charum.org', 'https://charum.org'];
function out($a) { header('Content-Type: application/json; charset=utf-8'); header('Cache-Control: no-store'); echo json_encode($a, JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE); exit; }

$origin = $_SERVER['HTTP_ORIGIN'] ?? '';
if ($origin && in_array($origin, $ALLOW_ORIGINS, true)) {
  header('Access-Control-Allow-Origin: ' . $origin); header('Vary: Origin');
  header('Access-Control-Allow-Methods: POST, OPTIONS'); header('Access-Control-Allow-Headers: Content-Type'); header('Access-Control-Max-Age: 600');
}
if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') { http_response_code(204); exit; }
if (isset($_GET['ping'])) out(['ok' => true, 'version' => PT_VERSION, 'writable' => is_writable(PT_DIR)]);
if ($_SERVER['REQUEST_METHOD'] !== 'POST') out(['error' => 'method']);
if (!$origin || !in_array($origin, $ALLOW_ORIGINS, true)) out(['error' => 'origin']);
$in = json_decode((string)file_get_contents('php://input', false, null, 0, 3000000), true);
if (!is_array($in)) out(['error' => 'bad']);
$a = $in['a'] ?? ''; $dev = $in['dev'] ?? '';
if (!pt_dev_ok($dev)) out(['error' => 'dev']);
$ip = $_SERVER['REMOTE_ADDR'] ?? '';
$lock = pt_lock();
pt_sweep();

if ($a === 'ask') {
  $pid = $in['pid'] ?? ''; $name = trim((string)($in['name'] ?? '')); $kind = ($in['kind'] ?? '') === 'place' ? 'place' : 'food';
  if (!pt_pid_ok($pid) || !pt_name_ok($name)) out(['error' => 'bad']);
  [$img, $type] = pt_img($in['img'] ?? '', PT_MAX_IN); if (!$img || $type !== 'jpeg') out(['error' => 'img']);
  if (!pt_rate($ip, 30)) out(['error' => 'rate']);
  /* 같은 기기·같은 사진의 부탁이 있으면 지우고 새로(다시 맞춘 사진) */
  foreach (pt_all() as $r) if ($r['dev'] === $dev && $r['pid'] === $pid) pt_del($r['id']);
  if (count(glob(PT_DIR . '/t_*.json') ?: []) >= PT_MAX_OPEN) out(['error' => 'full']);
  $id = substr(bin2hex(random_bytes(8)), 0, 14);
  file_put_contents(pt_path($id, 'jpg'), $img, LOCK_EX);
  pt_write(pt_path($id), ['id' => $id, 'dev' => $dev, 'pid' => $pid, 'kind' => $kind, 'name' => $name, 't' => time(), 'st' => 'wait', 'type' => '']);
  out(['ok' => true, 'id' => $id]);
}
if ($a === 'get') {   /* 이 기기의 부탁들: 다 됐으면 다듬은 사진까지 */
  $o = [];
  foreach (pt_all() as $r) if ($r['dev'] === $dev) {
    $x = ['id' => $r['id'], 'pid' => $r['pid'], 'st' => $r['st']];
    if ($r['st'] === 'done' && is_file(pt_path($r['id'], 'out'))) { $x['type'] = $r['type']; $x['img'] = base64_encode((string)file_get_contents(pt_path($r['id'], 'out'))); }
    $o[] = $x;
  }
  out(['ok' => true, 'reqs' => $o]);
}
if ($a === 'ack') {   /* 받았음 → 지움 */
  $id = $in['id'] ?? ''; if (!pt_id_ok($id)) out(['error' => 'id']);
  $r = pt_read(pt_path($id), null);
  if ($r && $r['dev'] === $dev && $r['st'] !== 'wait') pt_del($id);
  out(['ok' => true]);
}
if ($a === 'drop') {   /* 기기에서 그 사진을 지웠음 → 부탁도 지움 */
  $pid = $in['pid'] ?? ''; if (!pt_pid_ok($pid)) out(['error' => 'bad']);
  foreach (pt_all() as $r) if ($r['dev'] === $dev && $r['pid'] === $pid) pt_del($r['id']);
  out(['ok' => true]);
}
out(['error' => 'a']);
