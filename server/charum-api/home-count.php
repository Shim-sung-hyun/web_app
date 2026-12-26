<?php
/* =====================================================================
   차름 홈 세어 보기·내보내기 — 관리자 화면 (home-count.php) — 2026-12-26 여섯째 판
   charum.org에 "관리자"로 로그인한 사람만 열린다.
   새 홈(저장소 home/)으로 옮길 글·댓글·파일이 몇 개이고 얼마나 큰지 센다.
   - 읽기만 한다. DB와 파일을 바꾸거나 지우지 않고, 관리자의 브라우저로만 내려보낸다.
   - 세어 보기: 숫자와 게시판·사이트 이름만. 닫힌 게시판은 이름에 학생 이름이 있을 수 있어 이름을 내보내지 않는다.
   - 내보내기: 누구나 볼 수 있는 글·댓글과 거기 붙은 파일만 zip 묶음으로. 비밀글·닫힌 게시판·상담 글과
     이메일·IP·비밀번호·아이디·회원 이름(user_name)·확장 변수(주소만 빼고)는 넣지 않는다.
   - 모양 받기(셋째 판): 누구나 보는 게시판·페이지의 꾸밈 설정(위쪽 제목·설명·그림, 갤러리·목록, 칸 수, 메뉴)만 작은 zip 하나로.
     정해 둔 칸만 넣고, 닫힌 게시판은 이름도 넣지 않는다.
   - 작업실과 비밀글 받기(다섯째 판): 관리자만 보는 게시판 work의 글과, 누구나 보는 게시판에 관리자가 비밀글로 둔 글만 따로.
     다른 닫힌 게시판, 상담 글, 남이 쓴 비밀글은 넣지 않는다.
     누르는 동안에만 $ROOM이 켜지고, 위의 두 받기에는 여전히 들어가지 않는다.
   - 웹앱 기록 받기(여섯째 판): 이 폴더의 usage-data·puzzle-rank-data·seek-rank-data·relay-data·file-relay-data·voice-req-data·
     photo-tidy-data·donate-data에서 사용 횟수·순위표(별명)·연수 코드·사용량·아직 끝나지 않은 부탁만 글 파일 하나로.
     열쇠(…-config.php)·IP 횟수·지금 열린 번호는 넣지 않는다. 받은 파일은 새 홈의 관리 → 웹앱에 넣는다.
   - 주소: https://www.charum.org/charum-api/home-count.php
   - 다 세었으면 서버에서 지워도 된다.
   ===================================================================== */
require dirname(__DIR__) . '/common/autoload.php';   /* 라이믹스는 한 칸 위(서버 맨 위 폴더) */
Context::init();
$isAdmin = Rhymix\Framework\Session::isAdmin();

const LIMIT_FILES = 20000;               /* Cloudflare Pages 무료: 파일 수 */
const LIMIT_ONE = 26214400;              /* 파일 하나 25MiB */
const LIMIT_ROW = 2000000;               /* Cloudflare D1: 글 하나 2MB */
const PART = 20971520;                   /* 파일 묶음 하나 20MB(깃허브 웹 올리기 한도 25MB보다 작게) */
const STEP_SEC = 6;                      /* 한 번에 이만큼만 일하고 이어서 부른다(호스팅 시간 제한에 안 걸리게) */
const ROOM = 'work';                     /* 작업실 게시판 */
$ROOM = false;                           /* 참이면 작업실 글만 고른다 */
$ROOT = rtrim(defined('RX_BASEDIR') ? RX_BASEDIR : dirname(__DIR__), '/') . '/';

function jout($a) {
  header('Content-Type: application/json; charset=utf-8'); header('Cache-Control: no-store');
  echo json_encode($a, JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE | JSON_INVALID_UTF8_SUBSTITUTE); exit;
}

/* ---------- DB (읽기만) ---------- */
function db() {
  static $p = null;
  if ($p) return $p;
  $c = Rhymix\Framework\Config::get('db.master');
  $p = new PDO('mysql:host=' . $c['host'] . ';port=' . (int)(empty($c['port']) ? 3306 : $c['port']) . ';dbname=' . $c['database'] . ';charset=' . (empty($c['charset']) ? 'utf8' : $c['charset']),
    $c['user'], $c['pass'], [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION, PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC]);
  try { $p->exec('SET SESSION TRANSACTION READ ONLY'); } catch (Exception $e) {}
  return $p;
}
function rows($sql, $args = []) { $s = db()->prepare($sql); $s->execute($args); return $s->fetchAll(); }
function one($sql, $args = []) { $r = rows($sql, $args); return $r ? reset($r[0]) : null; }
function tables() {   /* 표 이름 => [진짜 이름, 크기, 칸 목록] */
  static $t = null;
  if ($t !== null) return $t;
  $pre = (string)Rhymix\Framework\Config::get('db.master.prefix'); $all = []; $t = [];
  foreach (rows('SELECT TABLE_NAME AS n, DATA_LENGTH + INDEX_LENGTH AS s FROM information_schema.TABLES WHERE TABLE_SCHEMA = DATABASE()') as $r) $all[$r['n']] = (int)$r['s'];
  if (!isset($all[$pre . 'documents']) && isset($all[$pre . '_documents'])) $pre .= '_';
  foreach ($all as $n => $s) { $in = $pre === '' || strncmp($n, $pre, strlen($pre)) === 0; $t[$in ? substr($n, strlen($pre)) : '(다른 것) ' . $n] = ['name' => $n, 'size' => $s, 'cols' => []]; }
  $by = []; foreach ($t as $k => $v) $by[$v['name']] = $k;
  foreach (rows('SELECT TABLE_NAME AS n, COLUMN_NAME AS c FROM information_schema.COLUMNS WHERE TABLE_SCHEMA = DATABASE()') as $r) if (isset($by[$r['n']])) $t[$by[$r['n']]]['cols'][strtolower($r['c'])] = 1;
  return $t;
}
function has($table, $col = null) { $t = tables(); return isset($t[$table]) && ($col === null || isset($t[$table]['cols'][$col])); }
function t($table) { $t = tables(); if (!isset($t[$table])) throw new RuntimeException('표 없음: ' . $table); return '`' . $t[$table]['name'] . '`'; }

/* ---------- 게시판: 누구나 볼 수 있는 곳만 '옮길 곳' ---------- */
function mods() {
  static $m = null;
  if ($m !== null) return $m;
  $m = [];
  foreach (rows('SELECT module_srl, module, mid, browser_title FROM ' . t('modules')) as $r) {
    $title = trim(html_entity_decode(strip_tags((string)$r['browser_title']), ENT_QUOTES, 'UTF-8'));
    $m[(int)$r['module_srl']] = ['mid' => $r['mid'], 'type' => $r['module'], 'title' => $title === '' || strpos($title, '$user_lang') === 0 ? $r['mid'] : $title, 'shut' => ''];
  }
  if (has('module_grants')) {   /* 권한: 0 = 누구나. 접근·목록·보기 가운데 하나라도 '누구나'가 아니면 닫힌 곳 */
    $g = [];
    foreach (rows('SELECT module_srl, name, group_srl FROM ' . t('module_grants') . " WHERE name IN ('access','list','view')") as $r) $g[(int)$r['module_srl']][$r['name']][] = (int)$r['group_srl'];
    foreach ($g as $id => $names) foreach ($names as $groups) if (isset($m[$id]) && !in_array(0, $groups, true)) $m[$id]['shut'] = '회원·관리자만 보는 곳';
  }
  if (has('module_extra_vars')) foreach (rows('SELECT module_srl FROM ' . t('module_extra_vars') . " WHERE name = 'consultation' AND value = 'Y'") as $r) if (isset($m[(int)$r['module_srl']])) $m[(int)$r['module_srl']]['shut'] = '쓴 사람만 보는 상담 게시판';
  return $m;
}
function isOpen($id) { $m = mods(); return isset($m[$id]) && $m[$id]['shut'] === ''; }
function pubSql($a = '') { global $ROOM; if ($ROOM) return '1=1'; return has('documents', 'status') ? "{$a}status = 'PUBLIC'" : (has('documents', 'is_secret') ? "{$a}is_secret <> 'Y'" : '1=1'); }
function pubCmt($a = '') { global $ROOM; $w = []; if (has('comments', 'status')) $w[] = "{$a}status = 1"; if (!$ROOM && has('comments', 'is_secret')) $w[] = "{$a}is_secret <> 'Y'"; return $w ? implode(' AND ', $w) : '1=1'; }
function roomDocs() {   /* 작업실 글 + 열린 게시판에 관리자가 비밀글로 둔 것 */
  $o = []; $id = []; foreach (mods() as $k => $m) if ($m['type'] === 'board') $id[$m['mid']] = $k;
  if (!isset($id[ROOM])) throw new RuntimeException('작업실 게시판을 찾지 못함');
  foreach (rows('SELECT document_srl AS d FROM ' . t('documents') . ' WHERE module_srl = ?', [$id[ROOM]]) as $r) $o[(int)$r['d']] = $id[ROOM];
  foreach (hidden() as $r) if ($r['mine']) $o[(int)$r['d']] = (int)$r['m'];
  return $o;
}
function hidden() {   /* 열린 게시판의 비밀글. mine: 관리자가 썼는가 */
  if (!has('documents', 'status') || !has('member', 'is_admin')) return [];
  $L = rows('SELECT d.document_srl AS d, d.module_srl AS m, CASE WHEN x.is_admin = \'Y\' THEN 1 ELSE 0 END AS mine FROM ' . t('documents') . ' d LEFT JOIN ' . t('member') . " x ON x.member_srl = d.member_srl WHERE d.status = 'SECRET'");
  $m = mods(); return array_values(array_filter($L, function ($r) use ($m) { return isOpen((int)$r['m']) && $m[(int)$r['m']]['type'] === 'board'; }));
}
function openDocs() {   /* 옮길 글 번호 => 게시판 */
  global $ROOM; if ($ROOM) return roomDocs();
  $o = [];
  foreach (rows('SELECT document_srl, module_srl FROM ' . t('documents') . ' WHERE ' . pubSql()) as $r) if (isOpen((int)$r['module_srl'])) $o[(int)$r['document_srl']] = (int)$r['module_srl'];
  return $o;
}

/* ---------- 1. 글·댓글·DB ---------- */
function stepBase() {
  $b = [];
  foreach (mods() as $id => $m) $b[$id] = $m + ['go' => 0, 'stay' => 0, 'cmt' => 0, 'bytes' => 0];
  $lost = 0; $max = 0; $big = 0;
  foreach (rows('SELECT module_srl, ' . pubSql() . ' AS pub, COUNT(*) AS n, SUM(LENGTH(content)) AS len, MAX(LENGTH(content)) AS mx, SUM(LENGTH(content) > ' . LIMIT_ROW . ') AS big FROM ' . t('documents') . ' GROUP BY module_srl, pub') as $r) {
    $id = (int)$r['module_srl']; $n = (int)$r['n'];
    if (!isset($b[$id])) { $lost += $n; continue; }
    if ($r['pub'] && isOpen($id)) { $b[$id]['go'] += $n; $b[$id]['bytes'] += (int)$r['len']; $max = max($max, (int)$r['mx']); $big += (int)$r['big']; } else $b[$id]['stay'] += $n;
  }
  $cmtAll = 0;
  if (has('comments')) {
    $cmtAll = (int)one('SELECT COUNT(*) FROM ' . t('comments'));
    foreach (rows('SELECT d.module_srl AS m, COUNT(*) AS n, SUM(LENGTH(c.content)) AS len FROM ' . t('comments') . ' c JOIN ' . t('documents') . ' d ON d.document_srl = c.document_srl WHERE ' . pubSql('d.') . ' AND ' . pubCmt('c.') . ' GROUP BY d.module_srl') as $r) {
      $id = (int)$r['m']; if (isset($b[$id]) && isOpen($id)) { $b[$id]['cmt'] += (int)$r['n']; $b[$id]['bytes'] += (int)$r['len']; }
    }
  }
  $who = ['admin' => 0, 'member' => 0, 'guest' => 0];   /* 누가 쓴 글인가(수만) */
  if (has('member', 'is_admin')) {
    foreach (rows('SELECT d.module_srl AS m, CASE WHEN x.is_admin = \'Y\' THEN \'admin\' WHEN x.member_srl IS NOT NULL THEN \'member\' ELSE \'guest\' END AS w, COUNT(*) AS n FROM ' . t('documents') . ' d LEFT JOIN ' . t('member') . ' x ON x.member_srl = d.member_srl WHERE ' . pubSql('d.') . ' GROUP BY m, w') as $r)
      if (isOpen((int)$r['m'])) $who[$r['w']] += (int)$r['n'];
  }
  $boards = []; $pages = [];
  $k = 0;
  foreach ($b as $m) {
    if ($m['shut'] !== '') { $k++; $m['title'] = '닫힌 게시판 ' . $k; $m['mid'] = ''; }
    if ($m['go'] + $m['stay'] > 0 || $m['type'] === 'board') $boards[] = $m;
    elseif ($m['type'] === 'page' && $m['shut'] === '') $pages[] = ['mid' => $m['mid'], 'title' => $m['title']];
  }
  usort($boards, function ($x, $y) { return $y['go'] - $x['go'] ?: $y['stay'] - $x['stay']; });
  $tb = []; $dbAll = 0;
  foreach (tables() as $k => $v) { $tb[] = ['n' => $k, 's' => $v['size']]; $dbAll += $v['size']; }
  usort($tb, function ($x, $y) { return $y['s'] - $x['s']; });
  jout(['ok' => true, 'ver' => ['rhymix' => defined('RX_VERSION') ? RX_VERSION : '?', 'php' => PHP_VERSION, 'db' => (string)one('SELECT VERSION()')],
    'boards' => $boards, 'pages' => $pages, 'lost' => $lost, 'max' => $max, 'big' => $big, 'cmtAll' => $cmtAll, 'who' => $who,
    'members' => has('member') ? (int)one('SELECT COUNT(*) FROM ' . t('member')) : 0,
    'tables' => array_slice($tb, 0, 8), 'dbAll' => $dbAll]);
}

/* ---------- 2. 붙은 파일 ---------- */
function relPath($u) {   /* './files/attach/…' → 'files/attach/…', 밖을 가리키면 '' */
  $u = preg_replace('~^(\./|/)+~', '', (string)$u);
  return strncmp($u, 'files/', 6) === 0 && strpos($u, '..') === false && strpos($u, "\0") === false ? $u : '';
}
function stepFiles($after) {
  global $ROOT;
  $end = microtime(true) + STEP_SEC; $docs = openDocs(); $cm = []; $any = [];
  foreach (rows('SELECT document_srl AS i FROM ' . t('documents') . (has('comments') ? ' UNION ALL SELECT comment_srl FROM ' . t('comments') : '')) as $r) $any[(int)$r['i']] = 1;
  if (has('comments')) foreach (rows('SELECT comment_srl, document_srl FROM ' . t('comments') . ' WHERE ' . pubCmt()) as $r) if (isset($docs[(int)$r['document_srl']])) $cm[(int)$r['comment_srl']] = (int)$r['document_srl'];
  $o = ['go' => [0, 0], 'stay' => [0, 0], 'lost' => [0, 0], 'gone' => 0, 'odd' => 0, 'ext' => [], 'big' => []];
  $done = false;
  do {
    $L = rows('SELECT file_srl, upload_target_srl AS t, source_filename AS s, uploaded_filename AS u, file_size AS z FROM ' . t('files') . ' WHERE file_srl > ? ORDER BY file_srl LIMIT 500', [$after]);
    if (!$L) { $done = true; break; }
    foreach ($L as $r) {
      $after = (int)$r['file_srl']; $t = (int)$r['t']; $doc = isset($docs[$t]) ? $t : (isset($cm[$t]) ? $cm[$t] : 0);
      $rel = relPath($r['u']); $size = (int)$r['z']; $on = false;
      if ($rel === '') $o['odd']++; elseif (is_file($ROOT . $rel)) { $on = true; $size = (int)filesize($ROOT . $rel); }
      $k = $doc ? 'go' : (isset($any[$t]) ? 'stay' : 'lost');
      if ($k === 'go' && !$on) { $o['gone']++; continue; }
      $o[$k][0]++; $o[$k][1] += $size;
      if ($k !== 'go') continue;
      $e = strtolower(pathinfo((string)$r['s'], PATHINFO_EXTENSION)); if (!preg_match('/^[a-z0-9]{1,5}$/', $e)) $e = '기타';
      if (!isset($o['ext'][$e])) $o['ext'][$e] = [0, 0];
      $o['ext'][$e][0]++; $o['ext'][$e][1] += $size;
      if ($size > LIMIT_ONE) $o['big'][] = [$doc, $e, $size];
    }
  } while (microtime(true) < $end);
  jout(['ok' => true, 'after' => $after, 'done' => $done] + $o);
}

/* ---------- 3. 글 속 그림·동영상·링크 ---------- */
function where($u, $mine) {   /* [종류, 사이트 또는 경로] */
  $u = trim(html_entity_decode($u, ENT_QUOTES, 'UTF-8'));
  if (strncasecmp($u, 'data:', 5) === 0) return ['data', ''];
  if ($u === '' || $u[0] === '#' || preg_match('~^(javascript|mailto|tel|about|blob|file):~i', $u)) return ['no', ''];
  if (strncmp($u, '//', 2) === 0) $u = 'https:' . $u;
  $host = '';
  if (preg_match('~^https?://([^/?#:]+)(?::\d+)?(.*)$~is', $u, $m)) { $host = preg_replace('/^www\./', '', strtolower($m[1])); $u = $m[2]; if (!isset($mine[$host])) return ['out', $host]; }
  elseif (preg_match('~^[a-z][a-z0-9+.-]*:~i', $u)) return ['no', ''];
  return ['own', $u, $host];
}
function stepScan($after) {
  global $ROOT;
  $end = microtime(true) + STEP_SEC; $docs = openDocs(); $done = false; $seen = 0;
  $mine = [preg_replace('/^www\.|:\d+$/', '', strtolower(isset($_SERVER['HTTP_HOST']) ? $_SERVER['HTTP_HOST'] : '')) => 1, 'charum.org' => 1, 'truespedu.org' => 1];
  $o = ['img' => ['own' => 0, 'else' => 0, 'data' => 0, 'out' => 0], 'gone' => 0, 'goneDocs' => 0, 'loose' => [0, 0], 'hosts' => [], 'frames' => [], 'old' => 0, 'flash' => 0, 'script' => 0, 'comp' => [], 'down' => 0, 'inner' => 0];
  do {
    $L = rows('SELECT document_srl AS d, content AS c FROM ' . t('documents') . ' WHERE document_srl > ? AND ' . pubSql() . ' ORDER BY document_srl LIMIT 50', [$after]);
    if (!$L) { $done = true; break; }
    $paths = [];
    foreach ($L as $r) {
      $after = (int)$r['d']; if (!isset($docs[$after])) continue;
      $seen++; $h = []; $fr = []; $lostHere = false; $oldHere = false; $inner = false; $down = false;
      preg_match_all('~<(img|iframe|embed|object|video|audio|source|a)\b[^>]*+>~i', (string)$r['c'], $tags, PREG_SET_ORDER);
      foreach ($tags as $g) {
        $tag = strtolower($g[1]);
        if (preg_match('~\beditor_component\s*=\s*["\']?([\w-]+)~i', $g[0], $cc)) { $o['comp'][$cc[1]] = (isset($o['comp'][$cc[1]]) ? $o['comp'][$cc[1]] : 0) + 1; }
        if (!preg_match('~\b' . ($tag === 'a' ? 'href' : ($tag === 'object' ? 'data' : 'src')) . '\s*=\s*(?:"([^"]*+)"|\'([^\']*+)\'|([^\s>"\']++))~i', $g[0], $x)) continue;
        $u = end($x); $w = where($u, $mine);
        if ($w[0] === 'own' && $w[2] === 'truespedu.org') $oldHere = true;
        if ($tag === 'a') { if ($w[0] === 'own') { if (strpos($u, 'procFileDownload') !== false) $down = true; else $inner = true; } continue; }
        if (preg_match('~\.swf(\?|$)~i', $u)) $o['flash']++;
        if ($tag === 'iframe' || $tag === 'embed' || $tag === 'object') { if ($w[0] === 'out') $fr[$w[1]] = 1; continue; }
        if ($w[0] === 'data') $o['img']['data']++;
        elseif ($w[0] === 'out') { $o['img']['out']++; $h[$w[1]] = 1; }
        elseif ($w[0] === 'own') {
          $p = relPath(rawurldecode(preg_replace('/[?#].*$/s', '', $w[1])));
          if (strncmp($p, 'files/attach/', 13) !== 0) { $o['img']['else']++; continue; }
          $o['img']['own']++;
          if (is_file($ROOT . $p)) $paths[$p] = 1; else { $o['gone']++; $lostHere = true; }
        }
      }
      foreach ($h as $k => $_) $o['hosts'][$k] = (isset($o['hosts'][$k]) ? $o['hosts'][$k] : 0) + 1;
      foreach ($fr as $k => $_) $o['frames'][$k] = (isset($o['frames'][$k]) ? $o['frames'][$k] : 0) + 1;
      $o['goneDocs'] += $lostHere ? 1 : 0; $o['old'] += $oldHere ? 1 : 0; $o['inner'] += $inner ? 1 : 0; $o['down'] += $down ? 1 : 0;
      if (preg_match('~<script\b~i', (string)$r['c'])) $o['script']++;
    }
    if ($paths) {   /* 글에는 있는데 첨부 목록에 없는 그림(주소만 적어 넣은 것) */
      $q = []; foreach (array_keys($paths) as $p) { $q[] = './' . $p; $q[] = $p; }
      $known = [];
      foreach (array_chunk($q, 400) as $part) foreach (rows('SELECT uploaded_filename AS u FROM ' . t('files') . ' WHERE uploaded_filename IN (' . implode(',', array_fill(0, count($part), '?')) . ')', $part) as $f) $known[relPath($f['u'])] = 1;
      foreach ($paths as $p => $_) if (!isset($known[$p])) { $o['loose'][0]++; $o['loose'][1] += (int)filesize($ROOT . $p); }
    }
  } while (microtime(true) < $end);
  jout(['ok' => true, 'after' => $after, 'done' => $done, 'seen' => $seen] + $o);
}

/* ---------- 4. 서버 폴더 크기 ---------- */
function folders() {
  global $ROOT;
  $d = [];
  foreach (['', 'files/'] as $p) foreach (@scandir($ROOT . $p) ?: [] as $n) if ($n !== '.' && $n !== '..' && $p . $n !== 'files' && is_dir($ROOT . $p . $n) && !is_link($ROOT . $p . $n)) $d[] = $p . $n;
  return $d;
}
function stepDisk($i) {
  global $ROOT;
  $d = folders(); $end = microtime(true) + STEP_SEC; $out = [];
  for (; $i < count($d) && microtime(true) < $end; $i++) {
    $n = 0; $s = 0; $cut = false; $stop = microtime(true) + 15;
    try {
      foreach (new RecursiveIteratorIterator(new RecursiveDirectoryIterator($ROOT . $d[$i], FilesystemIterator::SKIP_DOTS), RecursiveIteratorIterator::LEAVES_ONLY, RecursiveIteratorIterator::CATCH_GET_CHILD) as $f) {
        if ($f->isLink() || !$f->isFile()) continue;
        $n++; $s += $f->getSize();
        if ($n % 500 === 0 && microtime(true) > $stop) { $cut = true; break; }
      }
    } catch (Exception $e) { $cut = true; }
    $out[] = ['d' => $d[$i], 'n' => $n, 's' => $s, 'cut' => $cut];
  }
  jout(['ok' => true, 'after' => $i, 'done' => $i >= count($d), 'dirs' => $out]);
}

/* ---------- 5. 내보내기 ---------- */
function pick($table, $a, $cols) {   /* 있는 칸만 고른다(판마다 칸이 다를 수 있음) */
  $q = []; foreach ($cols as $c => $as) $q[] = (has($table, $c) ? "$a.$c" : 'NULL') . " AS $as";
  return implode(', ', $q);
}
function goFiles() {   /* 옮길 파일: 첨부 목록 + 글에만 주소가 적힌 그림. 순서가 늘 같아야 묶음 번호가 안 바뀐다 */
  global $ROOT;
  $docs = openDocs(); $cm = []; $L = []; $seen = []; $gone = [];
  if (has('comments')) foreach (rows('SELECT comment_srl AS c, document_srl AS d FROM ' . t('comments') . ' WHERE ' . pubCmt()) as $r) if (isset($docs[(int)$r['d']])) $cm[(int)$r['c']] = (int)$r['d'];
  foreach (rows('SELECT file_srl AS i, upload_target_srl AS t, source_filename AS s, uploaded_filename AS u FROM ' . t('files') . ' ORDER BY file_srl') as $r) {
    $t = (int)$r['t']; $doc = isset($docs[$t]) ? $t : (isset($cm[$t]) ? $cm[$t] : 0); if (!$doc) continue;
    $rel = relPath($r['u']); if ($rel === '' || !is_file($ROOT . $rel)) { $gone[] = (int)$r['i']; continue; }
    $L[] = ['id' => (int)$r['i'], 'doc' => $doc, 'cmt' => isset($docs[$t]) ? 0 : $t, 'name' => (string)$r['s'], 'path' => $rel, 'size' => (int)filesize($ROOT . $rel)]; $seen[$rel] = 1;
  }
  global $ROOM; $dir = $ROOM ? '(?:images|filebox)' : 'images';   /* 작업실 글은 파일 상자의 그림도 */
  $more = []; $after = 0;
  while ($P = rows('SELECT document_srl AS d, content AS c FROM ' . t('documents') . " WHERE document_srl > ? AND content LIKE '%files/attach/%' AND " . pubSql() . ' ORDER BY document_srl LIMIT 100', [$after])) foreach ($P as $r) {
    $after = (int)$r['d']; if (!isset($docs[$after])) continue;
    if (!preg_match_all('~\bsrc\s*=\s*["\']?(?:https?:)?(?://(?:www\.)?(?:charum|truespedu)\.org)?\.?/?(files/attach/' . $dir . '/[^"\'\s>?#]+)~i', html_entity_decode((string)$r['c'], ENT_QUOTES, 'UTF-8'), $m)) continue;
    foreach ($m[1] as $u) { $rel = relPath(rawurldecode($u)); if ($rel !== '' && !isset($seen[$rel]) && preg_match('/\.(jpe?g|png|gif|webp|bmp|svg)$/i', $rel) && is_file($ROOT . $rel)) { $seen[$rel] = 1; $more[$rel] = ['id' => 0, 'doc' => $after, 'cmt' => 0, 'name' => basename($rel), 'path' => $rel, 'size' => (int)filesize($ROOT . $rel)]; } }
  }
  ksort($more, SORT_STRING); foreach ($more as $f) $L[] = $f;
  $n = 0; $sum = PART + 1;   /* 묶음 나누기 */
  foreach ($L as &$f) { if ($sum + $f['size'] > PART) { $n++; $sum = 0; } $sum += $f['size']; $f['part'] = $n; } unset($f);
  return [$L, $n, $gone];
}
function risky($h, $mine) {   /* 새 홈에 올리기 전에 사람이 볼 글: 전화번호·주민번호·남의 이메일 */
  $x = strip_tags(html_entity_decode(preg_replace('/<[^>]*>/', ' ', (string)$h), ENT_QUOTES, 'UTF-8')); $k = [];
  if (preg_match('/(?<!\d)\d{6}\s*-\s*[1-4]\d{6}(?!\d)/', $x)) $k[] = '주민번호 꼴';
  if (preg_match('/(?<!\d)01[016789][-. ]?\d{3,4}[-. ]?\d{4}(?!\d)/', $x)) $k[] = '휴대폰 번호';
  if (!$mine && preg_match('/[\w.+-]+@[\w-]+\.[\w.]{2,}/', $x)) $k[] = '이메일';
  return $k;
}
function posts($each) {   /* 옮길 글을 하나씩 만들어 $each에 넘긴다 */
  $docs = openDocs(); $m = mods(); $cat = []; $boss = []; $cm = []; $url = []; $risk = [];
  if (has('document_categories')) foreach (rows('SELECT category_srl AS i, title AS t FROM ' . t('document_categories')) as $r) $cat[(int)$r['i']] = $r['t'];
  if (has('member', 'is_admin')) foreach (rows('SELECT member_srl AS i FROM ' . t('member') . " WHERE is_admin = 'Y'") as $r) $boss[(int)$r['i']] = 1;
  if (has('comments')) foreach (rows('SELECT c.document_srl AS d, c.comment_srl AS id, c.content AS html, ' . pick('comments', 'c', ['parent_srl' => 'parent', 'nick_name' => 'nick', 'member_srl' => 'who', 'regdate' => 'date']) . ' FROM ' . t('comments') . ' c WHERE ' . pubCmt('c.') . ' ORDER BY c.comment_srl') as $r) {
    if (!isset($docs[(int)$r['d']])) continue;
    $mine = isset($boss[(int)$r['who']]); if ($k = risky($r['html'], $mine)) $risk[(int)$r['d']] = array_merge(isset($risk[(int)$r['d']]) ? $risk[(int)$r['d']] : [], $k);
    $cm[(int)$r['d']][] = ['id' => (int)$r['id'], 'parent' => (int)$r['parent'], 'nick' => $r['nick'], 'mine' => $mine, 'date' => $r['date'], 'html' => $r['html']];
  }
  if (has('document_extra_vars', 'value')) foreach (rows('SELECT document_srl AS d, ' . pick('document_extra_vars', 'e', ['eid' => 'k', 'var_idx' => 'i']) . ', value AS v FROM ' . t('document_extra_vars') . " e WHERE value LIKE 'http%'") as $r)
    if (isset($docs[(int)$r['d']]) && preg_match('~^https?://\S+$~', trim($r['v']))) $url[(int)$r['d']][(string)($r['k'] ?: $r['i'])] = trim($r['v']);   /* 앱 주소 같은 링크만 */
  $after = 0;
  while ($L = rows('SELECT d.document_srl AS id, d.module_srl AS m, d.content AS html, ' . pick('documents', 'd', ['title' => 'title', 'category_srl' => 'cat', 'nick_name' => 'nick', 'member_srl' => 'who', 'regdate' => 'date', 'last_update' => 'edit', 'readed_count' => 'hits', 'voted_count' => 'likes', 'is_notice' => 'notice', 'tags' => 'tags']) . ' FROM ' . t('documents') . ' d WHERE d.document_srl > ? AND ' . pubSql('d.') . ' ORDER BY d.document_srl LIMIT 100', [$after])) foreach ($L as $r) {
    $after = $id = (int)$r['id']; if (!isset($docs[$id])) continue;
    $mine = isset($boss[(int)$r['who']]); $k = array_merge(risky($r['title'] . ' ' . $r['html'], $mine), isset($risk[$id]) ? $risk[$id] : []);
    $each(['id' => $id, 'board' => $m[(int)$r['m']]['mid'], 'cat' => isset($cat[(int)$r['cat']]) ? $cat[(int)$r['cat']] : '', 'title' => $r['title'], 'nick' => $r['nick'], 'mine' => $mine, 'date' => $r['date'], 'edit' => $r['edit'],
      'hits' => (int)$r['hits'], 'likes' => (int)$r['likes'], 'notice' => $r['notice'], 'tags' => $r['tags'], 'links' => isset($url[$id]) ? $url[$id] : new stdClass, 'check' => array_values(array_unique($k)), 'html' => $r['html'], 'comments' => isset($cm[$id]) ? $cm[$id] : []]);
  }
}
function js($a) { return json_encode($a, JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE | JSON_INVALID_UTF8_SUBSTITUTE); }
function stepPlan() {
  list($L, $n, $gone) = goFiles(); $part = []; $p = 0; $c = 0; $check = []; $bad = []; $m = mods();
  foreach ($L as $f) { if (!isset($part[$f['part']])) $part[$f['part']] = ['n' => $f['part'], 'count' => 0, 'size' => 0]; $part[$f['part']]['count']++; $part[$f['part']]['size'] += $f['size']; }
  posts(function ($d) use (&$p, &$c, &$check) { $p++; $c += count($d['comments']); if ($d['check']) $check[] = [$d['board'], $d['id'], implode(', ', $d['check'])]; });
  jout(['ok' => true, 'posts' => $p, 'cmts' => $c, 'files' => count($L), 'gone' => count($gone), 'parts' => array_values($part), 'check' => $check]);
}
/* 작업실: 글과 파일을 한데 담는다. 새 홈은 파일 하나가 25MB까지라 그보다 큰 것은 빼고 이름만 알린다 */
function roomFiles() {
  list($L, , $gone) = goFiles(); $big = []; $go = []; $n = 1; $sum = 0;
  foreach ($L as $f) {
    if ($f['size'] > LIMIT_ONE) { $big[] = ['doc' => $f['doc'], 'name' => $f['name'], 'size' => $f['size']]; continue; }
    if ($sum > 0 && $sum + $f['size'] > PART) { $n++; $sum = 0; } $sum += $f['size']; $f['part'] = $n; $go[] = $f;
  }
  return [$go, $n, $gone, $big];
}
function stepRoom($n) {   /* 0이면 몇 개인지만, 1부터는 묶음 */
  global $ROOT, $ROOM;
  $ROOM = true; list($L, $last, $gone, $big) = roomFiles(); $one = 0; $np = 0; $nc = 0; $buf = [];
  if ($n < 0 || $n > $last) jout(['error' => 'bad']);
  if ($n < 2) posts(function ($d) use (&$one, &$np, &$nc, &$buf) { $np++; $nc += count($d['comments']); if ($d['board'] !== ROOM) $one++; $buf[] = js($d); });
  if ($n === 0) jout(['ok' => true, 'posts' => $np - $one, 'one' => $one, 'rest' => count(array_filter(hidden(), function ($r) { return !$r['mine']; })), 'cmts' => $nc, 'files' => count($L), 'gone' => count($gone), 'parts' => $last, 'big' => $big]);
  $E = [];
  if ($n === 1) {
    $put = function ($name, $str) use (&$E) { $E[] = [$name, null, gzdeflate($str, 6), strlen($str), hexdec(hash('crc32b', $str))]; };
    $put('room/posts.json', "[\n" . implode(",\n", $buf) . "\n]"); $put('room/files.json', "[\n" . implode(",\n", array_map('js', $L)) . "\n]");
    $put('room/info.json', js(['made' => date('c'), 'posts' => $np, 'comments' => $nc, 'files' => count($L), 'parts' => $last, 'gone' => $gone, 'big' => $big]));
  }
  $seen = []; foreach ($L as $f) if ($f['part'] === $n && !isset($seen[$f['path']])) { $seen[$f['path']] = 1; $E[] = [$f['path'], $ROOT . $f['path']]; }
  zipOut("charum-room-$n.zip", $E);
}
function zipOut($name, $E) {   /* 서버에 zip 기능이 없어도 되게 직접 쓴다. $E: [안의 이름, 파일 경로 또는 null, 글(이미 줄임), 원래 크기, crc] */
  $dt = getdate(); $time = ($dt['hours'] << 11) | ($dt['minutes'] << 5) | ($dt['seconds'] >> 1); $date = (($dt['year'] - 1980) << 9) | ($dt['mon'] << 5) | $dt['mday'];
  $dir = ''; $at = 0; $heads = [];
  foreach ($E as $i => $e) {
    if ($e[1] !== null) { $size = $raw = (int)filesize($e[1]); $crc = hexdec(hash_file('crc32b', $e[1])); $how = 0; } else { $size = strlen($e[2]); $raw = $e[3]; $crc = $e[4]; $how = 8; }
    $core = pack('vvvvvVVVvv', 20, 0x0800, $how, $time, $date, $crc, $size, $raw, strlen($e[0]), 0);
    $heads[$i] = "PK\x03\x04" . $core . $e[0];
    $dir .= "PK\x01\x02" . pack('v', 20) . $core . pack('vvvVV', 0, 0, 0, 0, $at) . $e[0];
    $at += strlen($heads[$i]) + $size;
  }
  $end = "PK\x05\x06" . pack('vvvvVVv', 0, 0, count($E), count($E), strlen($dir), $at, 0);
  while (ob_get_level()) ob_end_clean(); @ini_set('zlib.output_compression', '0');
  header('Content-Type: application/zip'); header('Content-Disposition: attachment; filename="' . $name . '"'); header('Cache-Control: no-store, no-transform'); header('X-Accel-Buffering: no');
  header('Content-Length: ' . ($at + strlen($dir) + strlen($end)));
  foreach ($E as $i => $e) { echo $heads[$i]; if ($e[1] !== null) readfile($e[1]); else echo $e[2]; flush(); }
  echo $dir . $end; exit;
}
function stepGet($n) {
  global $ROOT;
  list($L, $last, $gone) = goFiles();
  if ($n < 0 || $n > $last) jout(['error' => 'bad']);
  if ($n > 0) {
    $E = []; foreach ($L as $f) if ($f['part'] === $n) $E[$f['path']] = [$f['path'], $ROOT . $f['path']];
    zipOut(sprintf('charum-files-%02d.zip', $n), array_values($E));
  }
  $E = []; $put = function ($name, $str) use (&$E) { $E[] = [$name, null, gzdeflate($str, 6), strlen($str), hexdec(hash('crc32b', $str))]; };
  $buf = []; $no = 0; $np = 0; $nc = 0;
  $save = function () use (&$buf, &$no, $put) { if ($buf) $put(sprintf('posts/%03d.json', ++$no), "[\n" . implode(",\n", $buf) . "\n]"); $buf = []; };
  posts(function ($d) use (&$buf, &$np, &$nc, $save) { $buf[] = js($d); $np++; $nc += count($d['comments']); if (count($buf) >= 200) $save(); }); $save();
  $B = []; foreach (mods() as $m) if ($m['shut'] === '' && ($m['type'] === 'board' || $m['type'] === 'page')) $B[] = ['mid' => $m['mid'], 'type' => $m['type'], 'title' => $m['title']];
  $put('boards.json', js($B)); $put('files.json', "[\n" . implode(",\n", array_map('js', $L)) . "\n]");
  $put('info.json', js(['made' => date('c'), 'posts' => $np, 'comments' => $nc, 'files' => count($L), 'parts' => $last, 'gone' => $gone]));
  zipOut('charum-posts.zip', $E);
}

/* ---------- 모양: 누구나 보는 게시판·페이지의 꾸밈 설정만 ---------- */
function un($v) {   /* 라이믹스는 설정을 json이나 serialize로 담는다 */
  $v = (string)$v; if ($v === '') return [];
  $a = json_decode($v, true); if (!is_array($a)) { $a = @unserialize($v, ['allowed_classes' => ['stdClass', 'ArrayObject']]); $a = json_decode(js($a), true); }
  return is_array($a) ? $a : [];
}
function keep($a, $re) {   /* 이름이 정한 꼴인 칸만, 너무 긴 글은 자른다 */
  $o = [];
  foreach ($a as $k => $v) {
    if (!preg_match($re, (string)$k) || preg_match('/pass|secret|token|api_?key|mail|phone/i', (string)$k)) continue;
    if (is_string($v) && strlen($v) > 6000) $v = mb_strcut($v, 0, 6000, 'UTF-8');
    if ($v !== '' && $v !== null) $o[$k] = $v;
  }
  return $o;
}
function stepLook() {
  global $ROOT;
  $m = mods(); $B = []; $lay = []; $pics = []; $size = 0; $mid = [];
  $pic = function ($u) use (&$pics, &$size, $ROOT) {
    $rel = is_string($u) ? relPath($u) : ''; if (strncmp($rel, 'files/attach/', 13) !== 0 || isset($pics[$rel]) || !preg_match('/\.(jpe?g|png|gif|webp|svg)$/i', $rel) || !is_file($ROOT . $rel)) return;
    $n = (int)filesize($ROOT . $rel); if (count($pics) < 80 && $size + $n < 18000000) { $pics[$rel] = [$rel, $ROOT . $rel]; $size += $n; }
  };
  $look = []; if (has('module_skins')) foreach (rows('SELECT module_srl AS m, name AS k, value AS v FROM ' . t('module_skins')) as $r) if (isOpen((int)$r['m'])) $look[(int)$r['m']][$r['k']] = $r['v'];
  $var = []; if (has('module_extra_vars')) foreach (rows('SELECT module_srl AS m, name AS k, value AS v FROM ' . t('module_extra_vars')) as $r) if (isOpen((int)$r['m'])) $var[(int)$r['m']][$r['k']] = $r['v'];
  $list = []; if (has('module_part_config')) foreach (rows('SELECT module_srl AS m, config AS v FROM ' . t('module_part_config') . " WHERE module = 'board'") as $r) if (isOpen((int)$r['m'])) $list[(int)$r['m']] = un($r['v']);
  foreach (rows('SELECT m.module_srl AS id, ' . pick('modules', 'm', ['layout_srl' => 'layout', 'mlayout_srl' => 'mlayout', 'skin' => 'skin', 'mskin' => 'mskin', 'is_skin_fix' => 'fix', 'use_mobile' => 'mobile', 'header_text' => 'head', 'footer_text' => 'foot']) . ' FROM ' . t('modules') . ' m') as $r) {
    $id = (int)$r['id']; if (!isOpen($id) || !in_array($m[$id]['type'], ['board', 'page'], true)) continue;
    $mid[strtolower($m[$id]['mid'])] = 1; $lay[(int)$r['layout']] = 1; $lay[(int)$r['mlayout']] = 1; $sk = keep(isset($look[$id]) ? $look[$id] : [], '/./'); foreach ($sk as $v) $pic($v);
    unset($r['id']); $B[] = ['mid' => $m[$id]['mid'], 'type' => $m[$id]['type'], 'title' => $m[$id]['title']] + keep($r, '/./') + ['set' => keep(isset($var[$id]) ? $var[$id] : [], '/^(list_count|search_list_count|page_count|order_target|order_type|use_category|hide_category|except_notice|mobile_.*count|.*bottom_list.*)$/'), 'look' => $sk, 'list' => isset($list[$id]) ? $list[$id] : []];
  }
  $f = $ROOT . 'files/site_design/design_0.php'; $def = [];   /* 따로 정하지 않은 게시판이 따르는 기본 레이아웃과 스킨 */
  if (is_file($f) && filesize($f) < 50000 && preg_match_all('/designInfo->([\w>-]+)\s*=\s*[\'"]?([^\'";]*)[\'"]?;/', (string)file_get_contents($f), $x, PREG_SET_ORDER)) foreach ($x as $y) $def[$y[1]] = $y[2];
  if (isset($def['layout_srl'])) $lay[(int)$def['layout_srl']] = 1;
  $L = []; $menus = [];
  if (has('layouts')) foreach (rows('SELECT layout_srl AS id, layout, title, extra_vars AS v FROM ' . t('layouts')) as $r) {
    if (!isset($lay[(int)$r['id']])) continue;
    $v = keep(un($r['v']), '/^(site_|logo_|paper_|hero_|use_|title_|link_|code_|footer_|copyright_|gnb|main_menu|colorset)/'); foreach ($v as $k => $u) { $pic($u); if (preg_match('/gnb|menu/', $k) && is_numeric($u)) $menus[(int)$u] = $k; }
    $L[] = ['id' => (int)$r['id'], 'layout' => $r['layout'], 'title' => $r['title'], 'vars' => $v];
  }
  $M = []; $word = []; if (has('lang', 'lang_code')) foreach (rows('SELECT name AS k, value AS v FROM ' . t('lang') . " WHERE lang_code = 'ko'") as $r) $word[$r['k']] = $r['v'];
  if ($menus && has('menu_item')) foreach (rows('SELECT i.menu_item_srl AS id, i.menu_srl AS menu, ' . pick('menu_item', 'i', ['parent_srl' => 'up', 'name' => 'name', 'url' => 'url', 'open_window' => 'win', 'group_srls' => 'who', 'listorder' => 'ord']) . ' FROM ' . t('menu_item') . ' i') as $r) {
    $u = trim((string)$r['url']); $key = strtolower(trim($u, '/')); if (!isset($menus[(int)$r['menu']]) || trim((string)$r['who']) !== '' || !(isset($mid[$key]) || $u === '' || $u[0] === '#' || preg_match('~^https?://~i', $u))) continue;
    if (preg_match('/^\$user_lang->(\w+)$/', (string)$r['name'], $x)) $r['name'] = isset($word[$x[1]]) ? $word[$x[1]] : $r['name'];
    unset($r['who']); $M[] = $r;
  }
  $str = js(['made' => date('c'), 'default' => $def, 'boards' => $B, 'layouts' => $L, 'menu' => $M, 'pics' => array_keys($pics)]);
  zipOut('charum-look.zip', array_merge([['look.json', null, gzdeflate($str, 6), strlen($str), hexdec(hash('crc32b', $str))]], array_values($pics)));
}

/* ---------- 웹앱 기록 ---------- 한 줄에 하나씩. 새 홈의 home/apps/keep.js fill()이 읽는 꼴 */
function stepApps() {
  $rd = function ($f) { $j = @file_get_contents($f); $a = $j ? json_decode($j, true) : null; return is_array($a) ? $a : []; };
  $ls = function ($p) { return glob(__DIR__ . '/' . $p) ?: []; };
  $n = 0; $line = function ($a) use (&$n) { $s = js($a); if (!is_string($s)) return; echo $s, "\n"; $n++; };
  header('Content-Type: text/plain; charset=utf-8'); header('Cache-Control: no-store'); header('X-Content-Type-Options: nosniff');
  echo '{"charum":"apps","at":"' . gmdate('Y-m-d', time() + 32400) . "\"}\n";
  foreach ($ls('usage-data/????-??.json') as $f) {
    $L = []; foreach ($rd($f) as $day => $A) if (is_array($A)) foreach ($A as $app => $v) $L[] = ['day' => (string)$day, 'app' => str_pad((string)$app, 3, '0', STR_PAD_LEFT), 'src' => 'old', 'o' => (int)(isset($v['o']) ? $v['o'] : 0), 'd' => (int)(isset($v['d']) ? $v['d'] : 0)];
    foreach (array_chunk($L, 500) as $c) $line(['where' => 'keep', 'usage' => $c]);
  }
  foreach (['puzzle', 'seek'] as $g) {
    $L = []; foreach ($rd(__DIR__ . "/$g-rank-data/rank.json") as $lv => $B) if ($lv !== 'rate' && is_array($B)) foreach ($B as $e) if (is_array($e) && isset($e['n'], $e['ms'], $e['d'], $e['h'])) $L[] = ['game' => $g, 'lv' => (string)$lv, 'n' => $e['n'], 'ms' => (int)$e['ms'], 'd' => $e['d'], 'h' => $e['h']];
    foreach (array_chunk($L, 500) as $c) $line(['where' => 'keep', 'rank' => $c]);
  }
  $M = []; $s = $rd(__DIR__ . '/relay-data/settings.json'); if ($s) $M['relay-set'] = $s;
  foreach (['relay' => 'relay-data', 'file' => 'file-relay-data'] as $k => $d) foreach ($ls("$d/usage-????-??.json") as $f) {
    $u = $rd($f); foreach (['codes', 'origins', 'days'] as $x) if (isset($u[$x]) && !$u[$x]) $u[$x] = new stdClass();   /* 빈 묶음이 []가 되지 않게 */
    if ($u) $M[$k . '-use:' . substr(basename($f, '.json'), 6)] = $u;
  }
  if (isset($M['relay-set']['codes']) && !$M['relay-set']['codes']) $M['relay-set']['codes'] = new stdClass();
  if ($M) $line(['where' => 'bridge', 'meta' => $M]);
  $rec = function ($k, $r, $v, $big) use ($line) { $line(['where' => 'keep', 'rec' => [['k' => $k . ':' . $r['id'], 'dev' => (string)(isset($r['dev']) ? $r['dev'] : ''), 'st' => isset($r['st']) ? $r['st'] : 'wait', 'at' => (int)$r['t'] * 1000, 'v' => $v, 'big' => (object)$big]]]); };
  $of = function ($r, $L) { $o = []; foreach ($L as $k) $o[$k] = isset($r[$k]) ? $r[$k] : ''; return $o; };
  foreach ($ls('voice-req-data/r_*.json') as $f) if (($r = $rd($f)) && isset($r['id'], $r['t'])) $rec('voice', $r, $of($r, ['t', 'voice', 'lines']), $r['st'] === 'done' ? ['clip' => js((object)$r['clips'])] : []);
  foreach ($ls('photo-tidy-data/t_*.json') as $f) if (($r = $rd($f)) && isset($r['id'], $r['t'])) {
    $b = substr($f, 0, -5); $big = []; if ($r['st'] === 'wait' && is_file("$b.jpg")) $big['in'] = base64_encode((string)file_get_contents("$b.jpg")); if ($r['st'] === 'done' && is_file("$b.out")) $big['out'] = base64_encode((string)file_get_contents("$b.out"));
    if ($big || $r['st'] === 'no') $rec('tidy', $r, $of($r, ['t', 'pid', 'kind', 'name', 'type']), $big);
  }
  foreach ($ls('donate-data/d_*.json') as $f) if (($r = $rd($f)) && isset($r['id'], $r['t'], $r['img'])) $rec('photo', $r, ['shapes' => isset($r['shapes']) ? $r['shapes'] : [], 'meta' => isset($r['meta']) ? $r['meta'] : null] + $of($r, ['t', 'app', 'check', 'title']), ['img' => $r['img']] + (!empty($r['art']) ? ['art' => $r['art']] : []));
  foreach ($ls('donate-data/m_*.json') as $f) if (($r = $rd($f)) && isset($r['id'], $r['t'], $r['file'])) $rec('media', $r, $of($r, ['t', 'mime', 'ext', 'size', 'meta']), ['file' => $r['file']]);
  echo '{"end":' . $n . "}\n"; exit;
}

if (isset($_GET['a'])) {
  if (!$isAdmin) jout(['error' => 'login']);
  if (!isset($_SERVER['HTTP_X_CHARUM'])) jout(['error' => 'bad']);   /* 다른 사이트에서 몰래 부르지 못하게 */
  if (session_id() !== '') session_write_close();
  @set_time_limit(in_array($_GET['a'], ['plan', 'get', 'room'], true) ? 180 : 60);
  $after = max(0, (int)(isset($_GET['after']) ? $_GET['after'] : 0));
  try {
    switch ((string)$_GET['a']) {
      case 'base': stepBase(); break;
      case 'files': stepFiles($after); break;
      case 'scan': stepScan($after); break;
      case 'disk': stepDisk($after); break;
      case 'plan': stepPlan(); break;
      case 'get': stepGet($after); break;
      case 'look': stepLook(); break;
      case 'room': stepRoom($after); break;
      case 'apps': stepApps(); break;
    }
    jout(['error' => 'bad']);
  } catch (Throwable $e) {   /* DB 주소·비밀번호가 섞일 수 있어 오류 글은 그대로 내보내지 않는다 */
    jout(['error' => 'stop', 'at' => basename($e->getFile()) . ':' . $e->getLine(), 'code' => (string)$e->getCode() . ($e instanceof RuntimeException && !($e instanceof PDOException) || (string)$e->getCode() === '42S22' ? ' ' . $e->getMessage() : '')]);
  }
}

header('Content-Type: text/html; charset=utf-8');
header('Cache-Control: no-store');
header('X-Robots-Tag: noindex');
?><!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex">
<title>홈 세어 보기 - 차름</title>
<link href="https://fonts.googleapis.com/css2?family=Noto+Serif+KR:wght@600&family=Noto+Sans+KR:wght@400;600&display=swap" rel="stylesheet">
<style>
:root{--ink:#232220;--sub:#6f6a62;--line:#E8E3D6;--pri:#2F6E5D;--tint:#EAF1EE;--red:#B4432E}
*{box-sizing:border-box}
[hidden]{display:none!important}
body{margin:0;color:var(--ink);background:#fff;font:15.5px/1.7 'Noto Sans KR','Apple SD Gothic Neo','Malgun Gothic',sans-serif;word-break:keep-all}
main{max-width:860px;margin:0 auto;padding:36px 20px 70px}
h1{font:600 27px/1.4 'Noto Serif KR',serif;margin:0 0 10px}
h2{font:600 18px/1.4 'Noto Serif KR',serif;margin:40px 0 8px}
p{margin:0 0 12px}.sub{color:var(--sub);font-size:14px}
button,.btn{font:inherit;font-size:15px;border:1px solid #d6d0c2;background:#fff;border-radius:4px;padding:9px 18px;cursor:pointer;color:inherit;text-decoration:none;display:inline-block}
button.main,.btn.main{background:var(--pri);border-color:var(--pri);color:#fff;font-weight:600}
button:disabled{opacity:.5;cursor:default}
.wrap{overflow-x:auto}
table{width:100%;border-collapse:collapse;border-top:2px solid var(--ink);font-size:14.5px}
td,th{padding:8px 6px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}
th{font-weight:400;color:var(--sub);font-size:13px;white-space:nowrap}
.n{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}
td small{color:var(--sub);display:block;font-size:12.5px}
.sum{display:flex;flex-wrap:wrap;gap:6px 34px;border-top:2px solid var(--ink);border-bottom:1px solid var(--line);padding:16px 0;margin:26px 0 0}
.sum b{font:600 25px/1.3 'Noto Serif KR',serif;display:block}
.sum span{font-size:13.5px;color:var(--sub)}
.v{font-weight:600;white-space:nowrap;color:var(--pri)}.v.no{color:var(--red)}
#msg,#msg2,#msg3,#msg4{margin:14px 0;color:var(--pri)}#msg.err,#msg2.err,#msg3.err,#msg4.err{color:var(--red)}
td button{font-size:13.5px;padding:4px 12px}td a{color:var(--pri)}
.acts{display:flex;gap:8px;flex-wrap:wrap;margin-top:18px}
</style>
</head>
<body>
<main>
<h1>홈 세어 보기와 내보내기</h1>
<?php if (!$isAdmin): ?>
<p>관리자로 로그인해야 볼 수 있습니다.</p>
<a class="btn main" href="/index.php?act=dispMemberLoginForm&amp;success_return_url=<?php echo rawurlencode('/charum-api/home-count.php'); ?>">로그인</a>
<?php else: ?>
<p>새 홈으로 옮길 글과 파일이 몇 개이고 얼마나 큰지 셉니다. 세기만 하고 지금 홈은 바꾸지 않습니다.</p>
<p class="sub">누구나 볼 수 있는 글만 옮길 것으로 칩니다. 비밀글과 회원만 보는 게시판은 빼고 셉니다.</p>
<div class="acts"><button class="main" id="go">세어 보기</button><button id="cp" hidden>결과 복사</button></div>
<p id="msg" role="status"></p>
<div id="out"></div>
<h2 style="margin-top:52px">내보내기</h2>
<p>옮길 글과 파일을 zip 묶음으로 내려받습니다. 받은 묶음은 선생님 컴퓨터에만 저장되고 다른 곳으로 가지 않습니다.</p>
<p class="sub">비밀글, 닫힌 게시판, 상담 글은 넣지 않습니다. 이메일, IP, 비밀번호, 아이디도 넣지 않습니다. 글쓴이 별명은 지금 홈에 보이는 그대로 들어갑니다.</p>
<div class="acts"><button id="plan">묶음 만들기</button><button class="main" id="every" hidden>모두 받기</button></div>
<p id="msg2" role="status"></p>
<div id="out2"></div>
<h2 style="margin-top:52px">게시판 모양 받기</h2>
<p>게시판마다 정해 두신 위쪽 제목과 그림, 갤러리와 목록 모양, 메뉴를 새 홈에 그대로 옮기는 데 씁니다. 작은 파일 하나(charum-look.zip)를 받습니다.</p>
<p class="sub">누구나 볼 수 있는 게시판의 꾸밈 설정만 들어갑니다. 글과 댓글은 들어가지 않습니다.</p>
<div class="acts"><button class="main" id="look">모양 받기</button></div>
<p id="msg3" role="status"></p>
<h2 style="margin-top:52px">작업실과 내 비밀글 받기</h2>
<p>선생님만 보는 '작업실' 게시판의 글과, 다른 게시판에 비밀글로 두신 글을 붙은 사진과 파일까지 함께 받습니다. 새 홈의 작업실로 옮기는 데 씁니다.</p>
<p class="sub">다른 닫힌 게시판, 상담 글, 손님이 쓴 비밀글은 들어가지 않습니다. 이메일, IP, 비밀번호, 아이디도 넣지 않습니다.</p>
<div class="acts"><button class="main" id="room">작업실과 비밀글 받기</button></div>
<p id="msg4" role="status"></p>
<h2 style="margin-top:52px">웹앱 기록 받기</h2>
<p>웹앱의 사용 횟수, 순위표의 별명과 시간, 사진 다리의 연수 코드, 아직 처리하지 않은 소리와 사진 부탁을 파일 하나(charum-apps.txt)로 받습니다. 새 홈의 관리 → 웹앱에서 이 파일을 고르시면 됩니다.</p>
<p class="sub">클로드에게 붙이지 않으셔도 됩니다. 비밀번호나 열쇠, 학생 이름은 들어가지 않습니다.</p>
<div class="acts"><button class="main" id="apps">웹앱 기록 받기</button></div>
<p id="msg5" role="status"></p>
<script>
(function () {
'use strict';
var $ = function (i) { return document.getElementById(i); }, L1 = <?php echo LIMIT_FILES; ?>, L2 = <?php echo LIMIT_ONE; ?>, L3 = <?php echo LIMIT_ROW; ?>;
var esc = function (s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
var num = function (n) { return Number(n || 0).toLocaleString('ko-KR'); };
var mb = function (n) { return n >= 1073741824 ? (n / 1073741824).toFixed(2) + 'GB' : n >= 1048576 ? (n / 1048576).toFixed(1) + 'MB' : Math.ceil((n || 0) / 1024) + 'KB'; };
var report = '';
function say(t, bad) { $('msg').textContent = t; $('msg').className = bad ? 'err' : ''; }
function call(a, after) {
  return fetch('?a=' + a + '&after=' + (after || 0), { headers: { 'X-Charum': '1' }, credentials: 'same-origin' }).then(function (r) { return r.text(); }).then(function (t) {
    var j; try { j = JSON.parse(t); } catch (e) { throw new Error('서버가 답을 끝내지 못했습니다(' + a + ').'); }
    if (j.error === 'login') throw new Error('로그인이 풀렸습니다. 새로 고침한 뒤 다시 로그인해 주세요.');
    if (j.error) throw new Error('세다가 멈췄습니다(' + a + ' ' + (j.at || j.error) + ' ' + (j.code || '') + '). 이 글을 그대로 알려 주세요.');
    return j;
  });
}
function add(a, b) {   /* 나누어 센 것을 더한다 */
  Object.keys(b).forEach(function (k) {
    if (k === 'ok' || k === 'after' || k === 'done') return;
    var v = b[k];
    if (typeof v === 'number') a[k] = (a[k] || 0) + v;
    else if (k === 'big' || k === 'dirs') a[k] = (a[k] || []).concat(v);
    else if (v && typeof v === 'object') a[k] = add(a[k] || (Array.isArray(v) && v.length ? [] : {}), v);
  });
  return a;
}
function all(a, word) {
  var sum = {};
  var next = function (after) { return call(a, after).then(function (j) { add(sum, j); if (j.done) return sum; if (!(j.after > after)) throw new Error('같은 자리에서 멈췄습니다(' + a + ').'); say(word(sum)); return next(j.after); }); };
  say(word(sum)); return next(0);
}
function table(head, rows) { return '<div class="wrap"><table><tr>' + head.map(function (h, i) { return '<th' + (i ? ' class="n"' : '') + '>' + h + '</th>'; }).join('') + '</tr>' + rows.map(function (r) { return '<tr>' + r.map(function (c, i) { return '<td' + (i ? ' class="n"' : '') + '>' + c + '</td>'; }).join('') + '</tr>'; }).join('') + '</table></div>'; }
var top = function (o, n) { return Object.keys(o || {}).map(function (k) { return [k, o[k]]; }).sort(function (a, b) { return (b[1][0] || b[1]) - (a[1][0] || a[1]); }).slice(0, n); };

function show(b, f, s, d) {
  var go = 0, stay = 0, cmt = 0, bytes = 0;
  b.boards.forEach(function (x) { go += x.go; stay += x.stay; cmt += x.cmt; bytes += x.bytes; });
  var fn = f.go[0] + s.loose[0], fs = f.go[1] + s.loose[1], big = f.big || [], T = ['[차름 홈 세어 보기] ' + new Date().toLocaleDateString('ko-KR')];
  var checks = [
    ['파일 수', num(fn) + '개 / ' + num(L1) + '개', fn <= L1 * .9],
    ['25MB가 넘는 파일', num(big.length) + '개', !big.length],
    ['글과 댓글 크기', mb(bytes) + ' / 500MB', bytes < 4e8],
    ['가장 긴 글', mb(b.max) + ' / 2MB', b.max < L3]
  ];
  var h = '<div class="sum"><div><b>' + num(go) + '</b><span>옮길 글</span></div><div><b>' + num(cmt) + '</b><span>옮길 댓글</span></div><div><b>' + num(fn) + '</b><span>옮길 파일</span></div><div><b>' + mb(fs) + '</b><span>파일 크기</span></div></div>';
  h += '<h2>무료 한도에 들어가는지</h2>' + table(['', '지금 / 한도', ''], checks.map(function (c) { return [c[0], c[1], '<span class="v' + (c[2] ? '' : ' no') + '">' + (c[2] ? '들어갑니다' : '따로 봐야 합니다') + '</span>']; }));
  T.push('옮길 글 ' + go + ' · 댓글 ' + cmt + ' · 파일 ' + fn + ' (' + mb(fs) + ')', '글 크기 ' + mb(bytes) + ' · 가장 긴 글 ' + mb(b.max) + ' · 2MB 넘는 글 ' + b.big);
  if (big.length) { h += '<h2>25MB가 넘는 파일</h2>' + table(['글 번호', '종류', '크기'], big.map(function (x) { return [x[0], esc(x[1]), mb(x[2])]; })); T.push('25MB 넘는 파일: ' + big.map(function (x) { return x[0] + ' ' + x[1] + ' ' + mb(x[2]); }).join(', ')); }

  h += '<h2>게시판마다</h2>' + table(['게시판', '옮길 글', '댓글', '빼는 글'], b.boards.map(function (x) { return [esc(x.title) + '<small>' + esc(x.mid) + (x.shut ? (x.mid ? ' · ' : '') + x.shut : '') + '</small>', num(x.go), num(x.cmt), num(x.stay)]; }));
  if (b.lost) h += '<p class="sub" style="margin-top:8px">게시판이 없는 글(휴지통 등)이 ' + num(b.lost) + '개 있습니다. 옮기지 않습니다.</p>';
  h += '<p class="sub" style="margin-top:8px">옮길 글을 쓴 사람: 관리자 ' + num(b.who.admin) + '개, 회원 ' + num(b.who.member) + '개, 손님·탈퇴한 회원 ' + num(b.who.guest) + '개. 남아 있는 회원은 ' + num(b.members) + '명입니다.</p>';
  T.push('', '게시판(옮길 글/댓글/빼는 글)'); b.boards.forEach(function (x) { T.push('- ' + x.mid + ' ' + x.title + ': ' + x.go + '/' + x.cmt + '/' + x.stay + (x.shut ? ' (' + x.shut + ')' : '')); });
  T.push('게시판 없는 글 ' + b.lost + ' · 모든 댓글 ' + b.cmtAll, '쓴 사람: 관리자 ' + b.who.admin + ' · 회원 ' + b.who.member + ' · 손님/탈퇴 ' + b.who.guest + ' · 남은 회원 ' + b.members);

  var ext = top(f.ext, 12);
  h += '<h2>파일</h2>' + table(['종류', '개수', '크기'], ext.map(function (x) { return [esc(x[0]), num(x[1][0]), mb(x[1][1])]; })) + '<p class="sub" style="margin-top:8px">옮기지 않는 파일: 비밀글·닫힌 게시판에 붙은 것 ' + num(f.stay[0]) + '개(' + mb(f.stay[1]) + '), 글에 붙어 있지 않은 것 ' + num(f.lost[0]) + '개(' + mb(f.lost[1]) + '). 목록에는 있는데 서버에 없는 파일 ' + num(f.gone) + '개.</p>';
  T.push('', '파일 종류: ' + ext.map(function (x) { return x[0] + ' ' + x[1][0] + '(' + mb(x[1][1]) + ')'; }).join(', '), '빼는 파일 ' + f.stay[0] + '(' + mb(f.stay[1]) + ') · 주인 없는 파일 ' + f.lost[0] + '(' + mb(f.lost[1]) + ') · 서버에 없는 파일 ' + f.gone + ' · 주소가 다른 파일 ' + f.odd);

  var li = [['내 홈에 올린 그림', num(s.img.own) + '장'], ['그 밖의 내 홈 그림', num(s.img['else']) + '장'], ['글 속에 바로 들어 있는 그림', num(s.img.data) + '장'], ['다른 사이트에 걸린 그림', num(s.img.out) + '장'], ['이미 깨진 그림', num(s.gone) + '장<small>글 ' + num(s.goneDocs) + '개</small>'], ['첨부 목록에 없는 그림', num(s.loose[0]) + '장'], ['플래시(이제 안 열림)', num(s.flash) + '개'], ['옛 도메인(truespedu.org)을 쓰는 글', num(s.old) + '개'], ['첨부 내려받기 링크가 있는 글', num(s.down) + '개'], ['홈 안의 다른 글로 잇는 글', num(s.inner) + '개'], ['스크립트가 든 글', num(s.script) + '개']];
  h += '<h2>글 속 그림과 링크</h2>' + table(['', ''], li);
  T.push('', '글 속: ' + li.map(function (x) { return x[0] + ' ' + x[1].replace(/<small>/, ' (').replace(/<\/small>/, ')'); }).join(' · '));
  [['그림이 걸린 다른 사이트', s.hosts], ['동영상·끼워 넣은 화면', s.frames], ['라이믹스 전용 부품(새 홈에서는 따로 바꿔야 함)', s.comp]].forEach(function (g) { var l = top(g[1], 12); if (!l.length) return; h += '<h2>' + g[0] + '</h2>' + table(['', '글 수'], l.map(function (x) { return [esc(x[0]), num(x[1])]; })); T.push(g[0] + ': ' + l.map(function (x) { return x[0] + ' ' + x[1]; }).join(', ')); });

  var ds = (d.dirs || []).slice().sort(function (a, c) { return c.s - a.s; }).slice(0, 12);
  h += '<h2>서버를 많이 쓰는 폴더</h2>' + table(['폴더', '파일', '크기'], ds.map(function (x) { return [esc(x.d) + (x.cut ? '<small>너무 많아 세다 멈춤</small>' : ''), num(x.n), mb(x.s)]; }));
  h += '<h2>DB를 많이 쓰는 표</h2>' + table(['표', '크기'], b.tables.map(function (x) { return [esc(x.n), mb(x.s)]; })) + '<p class="sub" style="margin-top:8px">DB 전체 ' + mb(b.dbAll) + '. 라이믹스 ' + esc(b.ver.rhymix) + ', PHP ' + esc(b.ver.php) + ', DB ' + esc(b.ver.db) + '.</p>';
  T.push('', '폴더: ' + ds.map(function (x) { return x.d + ' ' + x.n + '개 ' + mb(x.s) + (x.cut ? '+' : ''); }).join(', '), 'DB ' + mb(b.dbAll) + ': ' + b.tables.map(function (x) { return x.n + ' ' + mb(x.s); }).join(', '), '라이믹스 ' + b.ver.rhymix + ' · PHP ' + b.ver.php + ' · DB ' + b.ver.db);
  if (b.pages.length) { h += '<h2>글이 아닌 페이지</h2><p>' + b.pages.map(function (x) { return esc(x.title) + ' (' + esc(x.mid) + ')'; }).join(', ') + '</p><p class="sub">소개 화면처럼 따로 만든 페이지입니다. 새 홈에서 하나씩 다시 만듭니다.</p>'; T.push('페이지: ' + b.pages.map(function (x) { return x.mid + ' ' + x.title; }).join(', ')); }
  $('out').innerHTML = h; report = T.join('\n');
}
$('go').onclick = function () {
  var b, f, s, btn = $('go'); btn.disabled = true; $('cp').hidden = true; $('out').innerHTML = ''; say('글과 댓글을 세고 있습니다.');
  call('base').then(function (j) { b = j; return all('files', function (x) { return '붙은 파일을 세고 있습니다. ' + (x.go ? num(x.go[0] + x.stay[0] + x.lost[0]) + '개째' : ''); }); })
    .then(function (j) { f = j; return all('scan', function (x) { return '글 속 그림을 보고 있습니다. ' + (x.seen ? num(x.seen) + '개째' : ''); }); })
    .then(function (j) { s = j; return all('disk', function () { return '서버 폴더 크기를 재고 있습니다.'; }); })
    .then(function (d) { show(b, f, s, d); say('다 세었습니다. "결과 복사"를 눌러 클로드에게 붙여 넣어 주세요. 숫자와 게시판 이름, 사이트 이름만 들어 있습니다.'); $('cp').hidden = false; })
    .catch(function (e) { say(e.message || '세다가 멈췄습니다.', true); })
    .then(function () { btn.disabled = false; btn.textContent = '다시 세어 보기'; });
};
/* 내보내기 */
var plan = null;
function say2(t, bad) { $('msg2').textContent = t; $('msg2').className = bad ? 'err' : ''; }
var nameOf = function (n) { return n ? 'charum-files-' + (n < 10 ? '0' : '') + n + '.zip' : 'charum-posts.zip'; };
function grab(q, name) {
  return fetch('?a=' + q, { headers: { 'X-Charum': '1' }, credentials: 'same-origin' }).then(function (r) {
    if ((r.headers.get('Content-Type') || '').indexOf('zip') < 0) return r.text().then(function (t) { var j = {}; try { j = JSON.parse(t); } catch (e) {} throw new Error(j.error === 'login' ? '로그인이 풀렸습니다. 새로 고침한 뒤 다시 로그인해 주세요.' : '서버가 묶음을 만들지 못했습니다(' + name + ' ' + (j.at || '') + ' ' + (j.code || '') + ').'); });
    return r.arrayBuffer();
  }).then(function (b) {
    var v = new Uint8Array(b), e = v.length - 22;   /* 끝 표시(PK 5 6)가 있어야 끝까지 온 것 */
    if (e < 0 || v[e] !== 80 || v[e + 1] !== 75 || v[e + 2] !== 5 || v[e + 3] !== 6) throw new Error(name + ' 묶음이 끝까지 오지 않았습니다. 다시 받아 주세요.');
    var a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([b], { type: 'application/zip' })); a.download = name; document.body.appendChild(a); a.click(); a.remove(); setTimeout(function () { URL.revokeObjectURL(a.href); }, 60000);
  });
}
function getOne(n) {
  var td = $('g' + n); td.textContent = '받는 중';
  return grab('get&after=' + n, nameOf(n)).then(function () {
    td.innerHTML = '<span class="v">받았습니다</span> <button data-g="' + n + '">다시</button>';
  }).catch(function (e) { td.innerHTML = '<button data-g="' + n + '">다시 받기</button>'; throw e; });
}
$('plan').onclick = function () {
  var btn = $('plan'); btn.disabled = true; $('every').hidden = true; $('out2').innerHTML = ''; say2('묶음을 나누고 있습니다. 잠깐 걸립니다.');
  call('plan').then(function (p) {
    plan = p; var R = [['글과 댓글<small>' + nameOf(0) + '</small>', num(p.posts) + '개, 댓글 ' + num(p.cmts) + '개', '', 0]].concat(p.parts.map(function (x) { return ['파일 ' + x.n + '<small>' + nameOf(x.n) + '</small>', num(x.count) + '개', mb(x.size), x.n]; }));
    var h = table(['묶음', '들어 있는 것', '크기', ''], R.map(function (x) { return [x[0], x[1], x[2], '<span id="g' + x[3] + '"><button data-g="' + x[3] + '">받기</button></span>']; }));
    if (p.check.length) h += '<h2>한 번 보실 글 ' + num(p.check.length) + '개</h2><p class="sub">누구나 볼 수 있는 글에 전화번호나 이메일처럼 보이는 것이 있습니다. 새 홈에 올리기 전에 지울지 보시면 됩니다.</p>' + table(['글', '있는 것'], p.check.map(function (x) { return ['<a href="/' + encodeURIComponent(x[0]) + '/' + x[1] + '" target="_blank" rel="noopener">' + esc(x[0]) + '/' + x[1] + '</a>', esc(x[2])]; }));
    $('out2').innerHTML = h; $('every').hidden = false; say2('묶음은 모두 ' + (p.parts.length + 1) + '개입니다. "모두 받기"를 누르면 차례로 받습니다. 여러 파일을 받겠냐고 물으면 허용해 주세요.');
  }).catch(function (e) { say2(e.message || '멈췄습니다.', true); }).then(function () { btn.disabled = false; });
};
$('every').onclick = function () {
  var L = [0].concat(plan.parts.map(function (x) { return x.n; })), i = 0, btn = $('every'); btn.disabled = true;
  (function next() {
    if (i >= L.length) { say2('다 받았습니다. 내려받기 폴더에 zip이 ' + L.length + '개 있는지 보시고 클로드에게 알려 주세요.'); btn.disabled = false; return; }
    say2((i + 1) + ' / ' + L.length + ' 받고 있습니다. 창을 닫지 마세요.');
    getOne(L[i++]).then(function () { setTimeout(next, 600); }, function (e) { say2(e.message, true); btn.disabled = false; });
  })();
};
$('out2').onclick = function (e) { var n = e.target.getAttribute && e.target.getAttribute('data-g'); if (n === null) return; say2(''); getOne(+n).catch(function (x) { say2(x.message, true); }); };
$('look').onclick = function () {
  var btn = $('look'), m = $('msg3'); btn.disabled = true; m.className = ''; m.textContent = '모으고 있습니다.';
  grab('look', 'charum-look.zip').then(function () { m.textContent = '받았습니다. 내려받기 폴더의 charum-look.zip을 클로드에게 붙여 주세요.'; }, function (e) { m.className = 'err'; m.textContent = e.message; }).then(function () { btn.disabled = false; });
};
$('room').onclick = function () {
  var btn = $('room'), m = $('msg4'), say4 = function (t, bad) { m.textContent = t; m.className = bad ? 'err' : ''; }; btn.disabled = true; say4('글과 파일을 모으고 있습니다.');
  call('room').then(function (p) {
    var i = 0;
    return (function next() {
      if (i >= p.parts) {
        say4('작업실 글 ' + num(p.posts) + '개, 비밀글 ' + num(p.one) + '개, 파일 ' + num(p.files) + '개를 받았습니다. 내려받기 폴더에서 charum-room으로 시작하는 zip ' + (p.parts > 1 ? p.parts + '개를 모두' : '하나를') + ' 클로드에게 붙여 주세요.' + (p.rest ? ' 손님이 쓴 비밀글 ' + num(p.rest) + '개는 넣지 않았습니다.' : '') + (p.big.length ? ' 25MB가 넘어 새 홈에 올릴 수 없는 파일은 뺐습니다: ' + p.big.map(function (x) { return x.name + '(' + mb(x.size) + ')'; }).join(', ') : ''));
        return;
      }
      i++; say4(i + ' / ' + p.parts + ' 받고 있습니다. 창을 닫지 마세요. 여러 파일을 받겠냐고 물으면 허용해 주세요.');
      return grab('room&after=' + i, 'charum-room-' + i + '.zip').then(function () { return new Promise(function (k) { setTimeout(k, 600); }); }).then(next);
    })();
  }).catch(function (e) { say4(e.message || '멈췄습니다.', true); }).then(function () { btn.disabled = false; });
};
$('apps').onclick = function () {
  var btn = $('apps'), m = $('msg5'); btn.disabled = true; m.className = ''; m.textContent = '모으고 있습니다.';
  fetch('?a=apps', { headers: { 'X-Charum': '1' }, credentials: 'same-origin' }).then(function (r) { return r.text(); }).then(function (t) {
    if (t.indexOf('{"charum":"apps"') !== 0) { var j = {}; try { j = JSON.parse(t); } catch (e) {} throw new Error(j.error === 'login' ? '로그인이 풀렸습니다. 새로 고침한 뒤 다시 로그인해 주세요.' : '서버가 파일을 만들지 못했습니다. 화면을 캡처해 클로드에게 보내 주세요.'); }
    var e = t.match(/\n\{"end":(\d+)\}\n$/); if (!e) throw new Error('파일이 끝까지 오지 않았습니다. 다시 받아 주세요.');
    var a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([t], { type: 'text/plain' })); a.download = 'charum-apps.txt'; document.body.appendChild(a); a.click(); a.remove(); setTimeout(function () { URL.revokeObjectURL(a.href); }, 60000);
    m.textContent = '받았습니다. 새 홈의 관리 → 웹앱에서 내려받기 폴더의 charum-apps.txt를 골라 주세요.';
  }).catch(function (e) { m.className = 'err'; m.textContent = e.message || '멈췄습니다.'; }).then(function () { btn.disabled = false; });
};
$('cp').onclick = function () {
  var ok = function () { $('cp').textContent = '복사했습니다'; setTimeout(function () { $('cp').textContent = '결과 복사'; }, 2000); };
  var old = function () { var t = document.createElement('textarea'); t.value = report; document.body.appendChild(t); t.select(); var r = document.execCommand('copy'); t.remove(); r ? ok() : say('복사하지 못했습니다. 화면을 캡처해 주세요.', true); };
  navigator.clipboard && navigator.clipboard.writeText ? navigator.clipboard.writeText(report).then(ok, old) : old();
};
})();
</script>
<?php endif; ?>
</main>
</body>
</html>
