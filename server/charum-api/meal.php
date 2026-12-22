<?php
/* 차름 오늘 뭐먹? 급식표 (meal.php) — 2026-12-22 판. 앱 016/today-meal.html이 씀
   서버 charum-api/ 폴더에 올림. 나이스(open.neis.go.kr) 급식표를 대신 받아 잠깐 보관했다가 나눠 줌.
   인증키는 옆의 neis-config.php에만(본보기 neis-config.sample.php). 키가 없으면 {"error":"key"} → 앱이 나이스에서 바로 받음(다섯 줄씩).
   보관은 같은 곳 meal-data/ (스스로 만들고 웹에서 막음). 학교 이름·급식표만 있고 쓴 사람 기록은 없음.
   GET ?ping                                   → 상태
   GET ?q=학교이름[&o=교육청]                    → {"schools":[{o,s,n,k,a}],"more":bool}
   GET ?o=교육청&s=학교&from=YYYYMMDD&to=YYYYMMDD → {"meals":[{d,c,m:[요리…]}]}   c: 1 아침 2 점심 3 저녁, 한 번에 7일까지 */

header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');
$allow = ['https://shim-sung-hyun.github.io', 'https://www.charum.org', 'https://charum.org'];
$origin = $_SERVER['HTTP_ORIGIN'] ?? '';
if (in_array($origin, $allow, true)) header('Access-Control-Allow-Origin: ' . $origin);
header('Vary: Origin');
if (($_SERVER['REQUEST_METHOD'] ?? '') === 'OPTIONS') exit;
function out($a) { echo json_encode($a, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES); exit; } /* 오류도 200 + error */

$NEIS_KEY = '';
if (is_file(__DIR__ . '/neis-config.php')) include __DIR__ . '/neis-config.php';
$DIR = __DIR__ . '/meal-data';
if (!is_dir($DIR)) @mkdir($DIR, 0755, true);
if (!file_exists("$DIR/.htaccess")) @file_put_contents("$DIR/.htaccess", "Require all denied\nDeny from all\n");
if (!file_exists("$DIR/index.html")) @file_put_contents("$DIR/index.html", '');

if (isset($_GET['ping'])) out(['ok' => true, 'version' => '2026-12-22', 'key' => $NEIS_KEY !== '', 'writable' => is_writable($DIR)]);
/* 차름 화면에서 온 것만(같은 곳에서 부르면 Origin이 없어 Referer로 봄) */
$ref = preg_match('~^https://[^/]+~', $_SERVER['HTTP_REFERER'] ?? '', $m) ? $m[0] : '';
if (!in_array($origin !== '' ? $origin : $ref, $allow, true)) out(['error' => 'origin']);
if ($NEIS_KEY === '') out(['error' => 'key']);

function get_url($u) {
  if (function_exists('curl_init')) {
    $c = curl_init($u);
    curl_setopt_array($c, [CURLOPT_RETURNTRANSFER => true, CURLOPT_CONNECTTIMEOUT => 3, CURLOPT_TIMEOUT => 8]);
    $r = curl_exec($c); $ok = curl_getinfo($c, CURLINFO_HTTP_CODE) === 200;
    return $ok ? $r : false;
  }
  return @file_get_contents($u, false, stream_context_create(['http' => ['timeout' => 8]]));
}
/* 나이스 한 번 부르기 → 줄들, 자료 없음이면 [], 안 되면 null */
function neis($name, $q) {
  global $NEIS_KEY;
  $r = get_url("https://open.neis.go.kr/hub/$name?" . http_build_query(['KEY' => $NEIS_KEY, 'Type' => 'json', 'pIndex' => 1] + $q));
  $j = $r === false ? null : json_decode($r, true);
  if (isset($j[$name][1]['row'])) return $j[$name][1]['row'];
  return ($j['RESULT']['CODE'] ?? '') === 'INFO-200' ? [] : null;
}
/* 보관한 것이 새것이면 그대로, 아니면 새로 받고, 못 받으면 묵은 것이라도 */
function kept($key, $sec, $make) {
  global $DIR;
  $f = "$DIR/" . sha1($key) . '.json';
  $old = is_file($f) ? json_decode((string)file_get_contents($f), true) : null;
  if ($old && time() - filemtime($f) < $sec) return $old;
  $new = $make();
  if ($new === null) return $old ?: ['error' => 'neis'];
  @file_put_contents($f, json_encode($new, JSON_UNESCAPED_UNICODE), LOCK_EX);
  if (mt_rand(1, 300) === 1) foreach (glob("$DIR/*.json") as $x) if (time() - filemtime($x) > 60 * 86400) @unlink($x);
  return $new;
}

$o = (string)($_GET['o'] ?? '');
if ($o !== '' && !preg_match('/^[A-Z]\d{2}$/', $o)) out(['error' => 'o']);

if (isset($_GET['q'])) {
  $q = preg_replace('/\s+/u', '', (string)$_GET['q']);
  if (!preg_match('/^[가-힣a-zA-Z0-9]{2,30}$/u', (string)$q)) out(['schools' => [], 'more' => false]);
  out(kept("q|$o|$q", 14 * 86400, function () use ($q, $o) {
    $r = neis('schoolInfo', ['pSize' => 40, 'SCHUL_NM' => $q] + ($o !== '' ? ['ATPT_OFCDC_SC_CODE' => $o] : []));
    if ($r === null) return null;
    return ['schools' => array_map(fn($x) => ['o' => $x['ATPT_OFCDC_SC_CODE'], 's' => $x['SD_SCHUL_CODE'], 'n' => $x['SCHUL_NM'], 'k' => $x['SCHUL_KND_SC_NM'], 'a' => $x['ORG_RDNMA'] ?: (string)$x['LCTN_SC_NM']], $r), 'more' => count($r) === 40];
  }));
}

$s = (string)($_GET['s'] ?? ''); $from = (string)($_GET['from'] ?? ''); $to = (string)($_GET['to'] ?? '');
if ($o === '' || !preg_match('/^\d{7,10}$/', $s) || !preg_match('/^20\d{6}$/', $from) || !preg_match('/^20\d{6}$/', $to)) out(['error' => 'args']);
$days = (strtotime($to) - strtotime($from)) / 86400;
if ($days < 0 || $days > 6.5) out(['error' => 'days']);
$past = strtotime($to) < time() - 2 * 86400;                                /* 지난 주는 바뀔 일이 드물어 오래 둠 */
out(kept("m|$o|$s|$from|$to", $past ? 20 * 86400 : 4 * 3600, function () use ($o, $s, $from, $to) {
  $r = neis('mealServiceDietInfo', ['pSize' => 30, 'ATPT_OFCDC_SC_CODE' => $o, 'SD_SCHUL_CODE' => $s, 'MLSV_FROM_YMD' => $from, 'MLSV_TO_YMD' => $to]);
  if ($r === null) return null;
  return ['meals' => array_map(fn($x) => ['d' => $x['MLSV_YMD'], 'c' => (int)$x['MMEAL_SC_CODE'], 'm' => preg_split('~<br\s*/?>~', $x['DDISH_NM'])], $r)];
}));
