<?php
/* =====================================================================
   차름 두 기기 잇기 (pair-relay.php) — 2026-12-08 판
   014 말길·다음 말 그림판의 관문을 "학생 태블릿 + 선생님 휴대폰" 두 대로 진행할 때 쓴다.
   - 학생 태블릿이 번호 4자리를 만들고(open), 선생님 휴대폰(014/gate-remote.html)이 QR로 그 번호에 붙는다(join).
   - 태블릿은 지금 판정 상태(st, 작은 JSON)를 올리고(poll에 실어서), 휴대폰은 그 상태를 받아 보여 준다.
   - 휴대폰이 누른 단추(send: 보여 줬어요·반응 없음·○○ 집음…)는 태블릿이 다음 poll에서 가져가는 순간 지운다.
   - 오가는 것은 물건 이름과 차례 번호뿐(학생 이름·사진은 보내지 않음). 데이터베이스 없음.
   - 같은 폴더의 pair-relay-data/ 에 저장(웹에서 직접 열리지 않게 막음). 쓰지 않으면 30분, 처음부터 3시간이면 지움.
   - 점검: 주소창에서 그냥 열기 → "ok": true
   ===================================================================== */

$ALLOW_ORIGINS = ['https://shim-sung-hyun.github.io', 'https://www.charum.org', 'https://charum.org'];
$MAX_BODY      = 8192;
$MAX_ST        = 4096;    // 태블릿 상태 JSON 최대
$MAX_M         = 512;     // 휴대폰 단추 하나 최대
$MAX_Q         = 40;      // 쌓아 두는 단추 수
$TTL_IDLE      = 1800;    // 쓰지 않으면
$TTL_CAP       = 10800;   // 처음부터
$PEER_SEC      = 8;       // 이 시간 안에 부르면 "연결됨"
$OPEN_PER_HOUR = 120;     // 한 곳(IP)에서 한 시간에 여는 번호
$JOIN_PER_HOUR = 120;     // 번호 넣기(틀린 번호 마구 넣기 막기)
$POLL_PER_HOUR = 40000;   // 두 기기가 1초마다 부름 — 학교는 IP 하나를 여럿이 씀
$MAX_ACTIVE    = 400;

header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');
header('X-Content-Type-Options: nosniff');
function out($a) { http_response_code(200); echo json_encode($a, JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE); exit; }

$origin = $_SERVER['HTTP_ORIGIN'] ?? '';
if ($origin && in_array($origin, $ALLOW_ORIGINS, true)) {
  header('Access-Control-Allow-Origin: ' . $origin); header('Vary: Origin');
  header('Access-Control-Allow-Methods: POST, OPTIONS'); header('Access-Control-Allow-Headers: Content-Type'); header('Access-Control-Max-Age: 600');
}
if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') { http_response_code(204); exit; }

$DIR = __DIR__ . '/pair-relay-data';
if (!is_dir($DIR)) {
  @mkdir($DIR, 0700, true);
  @file_put_contents($DIR . '/.htaccess', "Require all denied\nDeny from all\n");
  @file_put_contents($DIR . '/index.html', '');
}
if ($_SERVER['REQUEST_METHOD'] === 'GET') out(['ok' => true, 'name' => 'charum pair relay', 'version' => '2026-12-08', 'data_dir' => is_writable($DIR) ? 'ok' : 'cannot write']);
if ($_SERVER['REQUEST_METHOD'] !== 'POST') out(['error' => 'method']);
if (!$origin || !in_array($origin, $ALLOW_ORIGINS, true)) out(['error' => 'origin']);

$raw = file_get_contents('php://input', false, null, 0, $MAX_BODY + 1);
if ($raw === false || strlen($raw) > $MAX_BODY) out(['error' => 'toolarge']);
$in = json_decode($raw, true);
if (!is_array($in)) out(['error' => 'bad']);
$a = (string)($in['a'] ?? '');
$now = time();

function rnd($n) { return rtrim(strtr(base64_encode(random_bytes($n)), '+/', '-_'), '='); }

/* 오래된 번호 치우기(가끔) */
if (mt_rand(1, 50) === 1) {
  foreach (glob($DIR . '/p_*.json') ?: [] as $f) {
    $s = json_decode((string)@file_get_contents($f), true);
    if (!is_array($s) || ($s['exp'] ?? 0) < $now - 60) @unlink($f);
  }
  foreach (glob($DIR . '/r_*') ?: [] as $f) if (filemtime($f) < $now - 7200) @unlink($f);
}

/* 한 곳(IP)에서 한 시간 횟수 — IP는 해시로만 */
function rate($kind, $limit) {
  global $DIR, $now;
  $ip = $_SERVER['REMOTE_ADDR'] ?? '';
  $f = $DIR . '/r_' . substr(hash('sha256', $ip . '|' . $kind . '|' . intdiv($now, 3600) . '|charum-pair'), 0, 24);
  $n = (int)@file_get_contents($f);
  if ($n >= $limit) out(['error' => 'busy']);
  @file_put_contents($f, (string)($n + 1), LOCK_EX);
}

/* 번호 파일을 잠그고 읽고 쓰기 */
function withCode($code, $fn) {
  global $DIR, $now;
  if (!preg_match('/^\d{4}$/', (string)$code)) out(['status' => 'gone']);
  $f = $DIR . '/p_' . $code . '.json';
  if (!is_file($f)) out(['status' => 'gone']);
  $h = fopen($f, 'c+'); if (!$h) out(['status' => 'gone']);
  flock($h, LOCK_EX);
  $s = json_decode(stream_get_contents($h), true);
  if (!is_array($s) || ($s['exp'] ?? 0) < $now) { flock($h, LOCK_UN); fclose($h); @unlink($f); out(['status' => 'gone']); }
  $save = function ($s) use ($h) { ftruncate($h, 0); rewind($h); fwrite($h, json_encode($s, JSON_UNESCAPED_UNICODE)); fflush($h); };
  try { $r = $fn($s, $save); } finally { flock($h, LOCK_UN); fclose($h); }
  return $r;
}
function roleOf($s, $sid) {
  $h = hash('sha256', (string)$sid);
  if (hash_equals($s['s'], $h)) return 's';
  if ($s['t'] && hash_equals($s['t'], $h)) return 't';
  return '';
}

/* 학생 태블릿: 번호 만들기 */
if ($a === 'open') {
  rate('open', $OPEN_PER_HOUR);
  if (count(glob($DIR . '/p_*.json') ?: []) >= $MAX_ACTIVE) out(['error' => 'busy']);
  for ($i = 0; $i < 30; $i++) {
    $code = str_pad((string)random_int(0, 9999), 4, '0', STR_PAD_LEFT);
    $f = $DIR . '/p_' . $code . '.json';
    if (is_file($f)) { $o = json_decode((string)@file_get_contents($f), true); if (is_array($o) && ($o['exp'] ?? 0) >= $now) continue; @unlink($f); }
    $h = @fopen($f, 'x'); if (!$h) continue;
    $sid = rnd(18);
    fwrite($h, json_encode(['s' => hash('sha256', $sid), 't' => '', 'st' => null, 'q' => [], 'ls' => $now, 'lt' => 0, 't0' => $now, 'exp' => $now + $TTL_IDLE]));
    fclose($h);
    out(['code' => $code, 'sid' => $sid]);
  }
  out(['error' => 'busy']);
}

/* 선생님 휴대폰: 번호에 붙기(다시 붙으면 앞의 휴대폰은 떨어짐) */
if ($a === 'join') {
  rate('join', $JOIN_PER_HOUR);
  withCode($in['code'] ?? '', function ($s, $save) use ($now, $TTL_IDLE, $TTL_CAP) {
    $sid = rnd(18);
    $s['t'] = hash('sha256', $sid); $s['lt'] = $now; $s['q'] = [];
    $s['exp'] = min($s['t0'] + $TTL_CAP, $now + $TTL_IDLE);
    $save($s);
    out(['sid' => $sid, 'st' => $s['st']]);
  });
}

/* 두 기기 모두: 부르기 — 태블릿은 상태를 올리고 단추를 가져가고, 휴대폰은 상태를 받아 감 */
if ($a === 'poll') {
  rate('poll', $POLL_PER_HOUR);
  withCode($in['code'] ?? '', function ($s, $save) use ($in, $now, $TTL_IDLE, $TTL_CAP, $PEER_SEC, $MAX_ST) {
    $r = roleOf($s, $in['sid'] ?? '');
    if (!$r) out(['status' => 'gone']);
    $s['exp'] = min($s['t0'] + $TTL_CAP, $now + $TTL_IDLE);
    if ($r === 's') {
      $s['ls'] = $now;
      if (isset($in['st']) && is_array($in['st'])) {
        $j = json_encode($in['st'], JSON_UNESCAPED_UNICODE);
        if (strlen($j) <= $MAX_ST) $s['st'] = $in['st'];
      }
      $q = $s['q']; $s['q'] = []; $save($s);
      out(['status' => 'ok', 'peer' => $s['t'] && $s['lt'] >= $now - $PEER_SEC, 'm' => $q]);
    }
    $s['lt'] = $now; $save($s);
    out(['status' => 'ok', 'peer' => $s['ls'] >= $now - $PEER_SEC, 'st' => $s['st']]);
  });
}

/* 선생님 휴대폰: 단추 보내기 */
if ($a === 'send') {
  $m = $in['m'] ?? null;
  if (!is_array($m) || strlen(json_encode($m, JSON_UNESCAPED_UNICODE)) > $MAX_M) out(['error' => 'bad']);
  withCode($in['code'] ?? '', function ($s, $save) use ($in, $m, $now, $MAX_Q) {
    if (roleOf($s, $in['sid'] ?? '') !== 't') out(['status' => 'gone']);
    if (count($s['q']) >= $MAX_Q) array_shift($s['q']);
    $s['q'][] = $m; $s['lt'] = $now; $save($s);
    out(['ok' => true]);
  });
}

/* 어느 쪽이든: 닫기 */
if ($a === 'close') {
  $code = (string)($in['code'] ?? '');
  if (preg_match('/^\d{4}$/', $code) && is_file($DIR . '/p_' . $code . '.json')) {
    $s = json_decode((string)@file_get_contents($DIR . '/p_' . $code . '.json'), true);
    if (is_array($s) && roleOf($s, $in['sid'] ?? '') === 's') @unlink($DIR . '/p_' . $code . '.json');
  }
  out(['ok' => true]);
}

out(['error' => 'bad']);
