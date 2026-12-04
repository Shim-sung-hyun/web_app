<?php
/* =====================================================================
   차름 학생 목소리 부탁 — 학생 기기 쪽 (voice-req.php) — 2026-12-04 판
   014 내 말판이 등록한 말의 문장을 보내고(ask), 만들어진 소리를 받아 가고(get), 받았다고 알림(ack → 지움).
   학생 이름·기기 정보는 받지 않음. dev = 기기에서 만든 아무 글자(그 기기의 부탁만 찾으려고).
   한도: IP 하루 40번 · 부탁 하나 문장 24개 · 문장 30자 · 서버에 쌓이는 부탁 300개.
   점검: ?ping → "ok": true
   ===================================================================== */
require __DIR__ . '/voice-lib.php';
$ALLOW_ORIGINS = ['https://shim-sung-hyun.github.io', 'https://www.charum.org', 'https://charum.org'];
function out($a) { header('Content-Type: application/json; charset=utf-8'); header('Cache-Control: no-store'); echo json_encode($a, JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE); exit; }

$origin = $_SERVER['HTTP_ORIGIN'] ?? '';
if ($origin && in_array($origin, $ALLOW_ORIGINS, true)) {
  header('Access-Control-Allow-Origin: ' . $origin); header('Vary: Origin');
  header('Access-Control-Allow-Methods: POST, OPTIONS'); header('Access-Control-Allow-Headers: Content-Type'); header('Access-Control-Max-Age: 600');
}
if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') { http_response_code(204); exit; }
if (isset($_GET['ping'])) out(['ok' => true, 'version' => VR_VERSION, 'writable' => is_writable(VR_DIR), 'key' => is_file(__DIR__ . '/voice-config.php')]);
if ($_SERVER['REQUEST_METHOD'] !== 'POST') out(['error' => 'method']);
if (!$origin || !in_array($origin, $ALLOW_ORIGINS, true)) out(['error' => 'origin']);
$in = json_decode((string)file_get_contents('php://input', false, null, 0, 20000), true);
if (!is_array($in)) out(['error' => 'bad']);
$a = $in['a'] ?? ''; $dev = $in['dev'] ?? '';
if (!vr_dev_ok($dev)) out(['error' => 'dev']);
$ip = $_SERVER['REMOTE_ADDR'] ?? '';
$lock = vr_lock();
vr_sweep();

if ($a === 'ask') {
  if (!vr_rate($ip, 40)) out(['error' => 'rate']);
  $voice = ($in['voice'] ?? '') === 'orus' ? 'orus' : 'kore';
  $lines = [];
  foreach ((array)($in['lines'] ?? []) as $s) { $s = trim((string)$s); if (vr_line_ok($s) && !in_array($s, $lines, true)) $lines[] = $s; if (count($lines) >= VR_MAX_LINES) break; }
  if (!$lines) out(['error' => 'lines']);
  /* 같은 기기·같은 목소리로 기다리는 부탁이 있으면 그 부탁을 고쳐 씀(쌓이지 않게) */
  foreach (vr_all() as $r) if ($r['dev'] === $dev && $r['voice'] === $voice && $r['st'] === 'wait') {
    $r['lines'] = $lines; $r['t'] = time(); vr_write(vr_path($r['id']), $r); out(['ok' => true, 'id' => $r['id']]);
  }
  if (count(glob(VR_DIR . '/r_*.json') ?: []) >= VR_MAX_OPEN) out(['error' => 'full']);
  $id = substr(bin2hex(random_bytes(8)), 0, 14);
  vr_write(vr_path($id), ['id' => $id, 'dev' => $dev, 'voice' => $voice, 'lines' => $lines, 't' => time(), 'st' => 'wait', 'clips' => new stdClass()]);
  out(['ok' => true, 'id' => $id]);
}
if ($a === 'get') {   /* 이 기기의 부탁들: 기다림은 문장 수만, 다 됐으면 소리까지, 거절은 문장 */
  $o = [];
  foreach (vr_all() as $r) if ($r['dev'] === $dev) {
    $x = ['id' => $r['id'], 'voice' => $r['voice'], 'st' => $r['st'], 'n' => count($r['lines'])];
    if ($r['st'] === 'done') $x['clips'] = $r['clips'];
    if ($r['st'] === 'no') $x['lines'] = $r['lines'];
    $o[] = $x;
  }
  out(['ok' => true, 'reqs' => $o]);
}
if ($a === 'ack') {   /* 받았음 → 지움 */
  $id = $in['id'] ?? ''; if (!vr_id_ok($id)) out(['error' => 'id']);
  $r = vr_read(vr_path($id), null);
  if ($r && $r['dev'] === $dev && $r['st'] !== 'wait') @unlink(vr_path($id));
  out(['ok' => true]);
}
out(['error' => 'a']);
