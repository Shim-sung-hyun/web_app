<?php
/* 차름 학생 목소리 부탁 — voice-req.php(학생 기기)와 voice-admin.php(관리자)가 함께 쓰는 부분 (2026-12-04 판)
   014 내 말판에서 보호자·선생님이 등록한 말(좋아하는 음식·곳·가족)을 학생 목소리로 바꿔 달라는 부탁.
   흐름: 학생 기기가 문장만 보냄(학생 이름 없음) → 관리자가 확인(읽는 법 고치기·빼기) → 서버가 ElevenLabs(내 말판 학생 목소리 Hope·MyungIn)로 만듦
        → 학생 기기가 받아 그 기기 안에 저장 → 받았다고 알리면(ack) 서버에서 지움. 거절한 부탁도 기기가 받으면 지움.
   기록 폴더: charum-api/voice-req-data/ (웹에서 막음)
     r_<번호>.json  부탁 하나 {id, dev, voice, lines[], t, st:'wait'|'done'|'no', clips{문장: mp3 base64}}
     rate.json      오늘 IP별 횟수(IP는 sha1로 바꿔 세기만)
   열쇠: 같은 폴더의 voice-config.php 의 $ELEVEN_KEY·$ELEVEN_VOICE_F·$ELEVEN_VOICE_M (저장소에는 voice-config.sample.php만)
   2026-12-06: Google Chirp3-HD → ElevenLabs v3로 바꿈(내 말판 판의 말이 ElevenLabs라 목소리를 하나로). 'kore'=여, 'orus'=남 자리 이름은 그대로. */
if (!defined('VR_VERSION')) {
define('VR_VERSION', '2026-12-06');
define('VR_DIR', __DIR__ . '/voice-req-data');
define('VR_MAX_LINES', 24);      /* 부탁 하나에 문장 수 */
define('VR_MAX_LEN', 30);        /* 문장 하나 글자 수 */
define('VR_MAX_OPEN', 300);      /* 서버에 쌓일 수 있는 부탁 수(안전판) */
define('VR_KEEP_DAYS', 30);      /* 받아 가지 않은 부탁은 30일 뒤 지움 */
define('VR_EL_MODEL', 'eleven_v3');
define('VR_EL_TAG', '[natural, clear, calm, steady pace] ');   /* 판의 말(VOICE-014-elevenlabs-all)을 받을 때와 같은 말투 */

if (!is_dir(VR_DIR)) @mkdir(VR_DIR, 0755, true);
if (!file_exists(VR_DIR . '/.htaccess')) @file_put_contents(VR_DIR . '/.htaccess', "Require all denied\nDeny from all\n");
if (!file_exists(VR_DIR . '/index.html')) @file_put_contents(VR_DIR . '/index.html', '');

function vr_lock() { $fp = fopen(VR_DIR . '/lock', 'c'); flock($fp, LOCK_EX); return $fp; }
function vr_read($f, $def) { $j = @file_get_contents($f); $a = $j ? json_decode($j, true) : null; return is_array($a) ? $a : $def; }
function vr_write($f, $a) { file_put_contents($f, json_encode($a, JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE), LOCK_EX); }
function vr_today() { return gmdate('Y-m-d', time() + 32400); }
function vr_path($id) { return VR_DIR . '/r_' . $id . '.json'; }
function vr_id_ok($id) { return is_string($id) && preg_match('/^[a-z0-9]{10,24}$/', $id); }
function vr_dev_ok($d) { return is_string($d) && preg_match('/^[a-z0-9]{12,40}$/', $d); }
/* 문장: 한글·숫자·영문·띄어쓰기·마침표·쉼표만, 끝은 마침표 */
function vr_line_ok($s) { return is_string($s) && mb_strlen($s) <= VR_MAX_LEN && preg_match('/^[\x{AC00}-\x{D7A3}0-9A-Za-z ,]+\.$/u', $s); }
function vr_all() { $o = []; foreach (glob(VR_DIR . '/r_*.json') ?: [] as $f) { $r = vr_read($f, null); if ($r) $o[] = $r; } return $o; }
function vr_sweep() { $old = time() - VR_KEEP_DAYS * 86400; foreach (glob(VR_DIR . '/r_*.json') ?: [] as $f) if (filemtime($f) < $old) @unlink($f); }
function vr_rate($ip, $limit) {
  $f = VR_DIR . '/rate.json'; $r = vr_read($f, ['day' => '', 'n' => []]); $d = vr_today();
  if ($r['day'] !== $d) $r = ['day' => $d, 'n' => []];
  $k = sha1('vr|' . $ip); $n = ($r['n'][$k] ?? 0) + 1; if ($n > $limit) return false;
  $r['n'][$k] = $n; vr_write($f, $r); return true;
}
/* 열쇠 읽기 → ['key'=>, 'kore'=>여 목소리 ID, 'orus'=>남 목소리 ID], 다 있으면 ok */
function vr_conf() {
  $ELEVEN_KEY = $ELEVEN_VOICE_F = $ELEVEN_VOICE_M = '';
  if (is_file(__DIR__ . '/voice-config.php')) require __DIR__ . '/voice-config.php';
  $c = ['key' => trim($ELEVEN_KEY), 'kore' => trim($ELEVEN_VOICE_F), 'orus' => trim($ELEVEN_VOICE_M)];
  $c['ok'] = $c['key'] !== '' && $c['kore'] !== '' && $c['orus'] !== '';
  return $c;
}
/* ElevenLabs v3 → mp3 base64. 실패하면 [null, 까닭] */
function vr_tts($text, $voice, $c) {
  $vid = $c[$voice === 'orus' ? 'orus' : 'kore'];
  $body = json_encode(['text' => VR_EL_TAG . $text, 'model_id' => VR_EL_MODEL], JSON_UNESCAPED_UNICODE);
  $ch = curl_init('https://api.elevenlabs.io/v1/text-to-speech/' . rawurlencode($vid) . '?output_format=mp3_44100_128');
  curl_setopt_array($ch, [CURLOPT_POST => true, CURLOPT_POSTFIELDS => $body, CURLOPT_RETURNTRANSFER => true, CURLOPT_TIMEOUT => 60,
                          CURLOPT_HTTPHEADER => ['Content-Type: application/json', 'Accept: audio/mpeg', 'xi-api-key: ' . $c['key']]]);
  $res = curl_exec($ch); $code = curl_getinfo($ch, CURLINFO_HTTP_CODE); curl_close($ch);
  if ($code !== 200 || !$res || strlen($res) < 500) {
    $j = $res ? json_decode($res, true) : null; $m = $j['detail']['message'] ?? ($j['detail']['status'] ?? (is_string($j['detail'] ?? null) ? $j['detail'] : ''));
    return [null, 'ElevenLabs ' . $code . ' ' . mb_substr((string)$m, 0, 120)];
  }
  return [base64_encode($res), ''];
}
}
