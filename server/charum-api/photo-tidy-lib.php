<?php
/* 차름 음식·곳 사진 다듬기 — photo-tidy.php(학생 기기)와 photo-tidy-admin.php(관리자)가 함께 쓰는 부분 (2026-12-09 판)
   014 차름 말길에서 좋아하는 음식·곳에 넣은 사진을 받아, 관리자가 물건만 남기거나(배경 지우기) 네모로 잘라 돌려줌.
   흐름: 학생 기기가 사진 한 장과 그 말(예: 치킨)을 보냄(학생 이름 없음) → 관리자 화면에서 다듬어 보내거나 거절
        → 학생 기기가 다음에 켤 때 받아 그 기기 안의 사진을 바꿈 → 받았다고 알리면(ack) 서버에서 모두 지움.
   기록 폴더: charum-api/photo-tidy-data/ (웹에서 막음)
     t_<번호>.json  부탁 하나 {id, dev, pid, kind:'food'|'place', name, t, st:'wait'|'done'|'no', type}
     t_<번호>.jpg   보낸 사진   ·   t_<번호>.out  다듬은 사진(png 또는 jpg, type에 적음)
     rate.json      오늘 IP별 횟수(IP는 sha1로 바꿔 세기만) */
if (!defined('PT_VERSION')) {
define('PT_VERSION', '2026-12-09');
define('PT_DIR', __DIR__ . '/photo-tidy-data');
define('PT_MAX_IN', 2000000);    /* 보낸 사진 한 장 2MB */
define('PT_MAX_OUT', 3000000);   /* 다듬은 사진 한 장 3MB */
define('PT_MAX_OPEN', 300);      /* 서버에 쌓일 수 있는 부탁 수(안전판) */
define('PT_KEEP_DAYS', 30);      /* 받아 가지 않은 부탁은 30일 뒤 지움 */

if (!is_dir(PT_DIR)) @mkdir(PT_DIR, 0755, true);
if (!file_exists(PT_DIR . '/.htaccess')) @file_put_contents(PT_DIR . '/.htaccess', "Require all denied\nDeny from all\n");
if (!file_exists(PT_DIR . '/index.html')) @file_put_contents(PT_DIR . '/index.html', '');

function pt_lock() { $fp = fopen(PT_DIR . '/lock', 'c'); flock($fp, LOCK_EX); return $fp; }
function pt_read($f, $def) { $j = @file_get_contents($f); $a = $j ? json_decode($j, true) : null; return is_array($a) ? $a : $def; }
function pt_write($f, $a) { file_put_contents($f, json_encode($a, JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE), LOCK_EX); }
function pt_today() { return gmdate('Y-m-d', time() + 32400); }
function pt_path($id, $ext = 'json') { return PT_DIR . '/t_' . $id . '.' . $ext; }
function pt_id_ok($id) { return is_string($id) && preg_match('/^[a-z0-9]{10,24}$/', $id); }
function pt_dev_ok($d) { return is_string($d) && preg_match('/^[a-z0-9]{12,40}$/', $d); }
function pt_pid_ok($p) { return is_string($p) && preg_match('/^[a-z0-9]{4,30}$/', $p); }
function pt_name_ok($s) { return is_string($s) && $s !== '' && mb_strlen($s) <= 12 && preg_match('/^[\x{AC00}-\x{D7A3}0-9A-Za-z ]+$/u', $s); }
function pt_all() { $o = []; foreach (glob(PT_DIR . '/t_*.json') ?: [] as $f) { $r = pt_read($f, null); if ($r) $o[] = $r; } return $o; }
function pt_del($id) { foreach (['json', 'jpg', 'out'] as $e) @unlink(pt_path($id, $e)); }
function pt_sweep() { $old = time() - PT_KEEP_DAYS * 86400; foreach (glob(PT_DIR . '/t_*.json') ?: [] as $f) if (filemtime($f) < $old && preg_match('/t_([a-z0-9]+)\.json$/', $f, $m)) pt_del($m[1]); }
function pt_rate($ip, $limit) {
  $f = PT_DIR . '/rate.json'; $r = pt_read($f, ['day' => '', 'n' => []]); $d = pt_today();
  if ($r['day'] !== $d) $r = ['day' => $d, 'n' => []];
  $k = sha1('pt|' . $ip); $n = ($r['n'][$k] ?? 0) + 1; if ($n > $limit) return false;
  $r['n'][$k] = $n; pt_write($f, $r); return true;
}
/* base64 그림 → [바이트, 'jpeg'|'png'] (머리 글자로 확인), 아니면 [null, ''] */
function pt_img($b64, $max) {
  if (!is_string($b64) || strlen($b64) > $max * 1.4) return [null, ''];
  $b = base64_decode($b64, true); if ($b === false || strlen($b) < 200 || strlen($b) > $max) return [null, ''];
  if (substr($b, 0, 3) === "\xFF\xD8\xFF") return [$b, 'jpeg'];
  if (substr($b, 0, 8) === "\x89PNG\r\n\x1a\n") return [$b, 'png'];
  return [null, ''];
}
function pt_waiting() { $n = 0; foreach (pt_all() as $r) if ($r['st'] === 'wait') $n++; return $n; }
}
