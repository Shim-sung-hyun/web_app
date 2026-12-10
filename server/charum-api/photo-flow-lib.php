<?php
/* =====================================================================
   차름 기증 사진 흐름 — 함께 쓰는 함수 (photo-flow-lib.php, 2026-12-10)
   donate.php · donate-admin.php · share-review.php · 애드온 charum_donate 가 불러 씀.
   흐름: 기증 → (받자마자) 비공개 charum-inbox inbox/ → Claude가 매일 검토해 pending/(대기함)에 넣음
         → 그림 당번이 대기함에서 만화풍 그림 → 선생님이 share-review.php에서 승인 → 공개 web_app에 바로 넣음.
   GitHub 열쇠는 같은 폴더의 donate-config.php 에만(저장소·채팅에 넣지 않음).
   열쇠 하나가 charum-inbox와 web_app 두 저장소 모두에 Contents 읽기·쓰기 권한이 있어야 한다.
   ===================================================================== */
/* 열쇠·저장소 이름은 함수 안에서 읽음(애드온처럼 함수 안에서 불러도 되게) */
function pf_cfg() {
  static $c = null;
  if ($c === null) {
    $GITHUB_TOKEN = ''; $INBOX_REPO = 'Shim-sung-hyun/charum-inbox'; $PUBLIC_REPO = 'Shim-sung-hyun/web_app';
    if (is_file(__DIR__ . '/donate-config.php')) include __DIR__ . '/donate-config.php';
    $c = ['token' => (string)$GITHUB_TOKEN, 'inbox' => (string)$INBOX_REPO, 'public' => (string)$PUBLIC_REPO];
  }
  return $c;
}
$INBOX_REPO = pf_cfg()['inbox']; $PUBLIC_REPO = pf_cfg()['public'];
function pf_ready() { return strlen(pf_cfg()['token']) > 20 && function_exists('curl_init'); }

/* GitHub API 한 번 부르기. $path는 /repos/<저장소>/ 뒤 부분 */
function pf_gh($repo, $method, $path, $body = null, $raw = false, $timeout = 60) {
  $h = ['Authorization: Bearer ' . pf_cfg()['token'], 'Accept: ' . ($raw ? 'application/vnd.github.raw' : 'application/vnd.github+json'),
        'User-Agent: charum-photo-flow', 'X-GitHub-Api-Version: 2022-11-28', 'Content-Type: application/json'];
  $ch = curl_init('https://api.github.com/repos/' . $repo . '/' . $path);
  curl_setopt_array($ch, [CURLOPT_CUSTOMREQUEST => $method, CURLOPT_RETURNTRANSFER => true, CURLOPT_HTTPHEADER => $h, CURLOPT_TIMEOUT => $timeout, CURLOPT_CONNECTTIMEOUT => 10]);
  if ($body !== null) curl_setopt($ch, CURLOPT_POSTFIELDS, json_encode($body, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES));
  $r = curl_exec($ch); $code = (int)curl_getinfo($ch, CURLINFO_HTTP_CODE); curl_close($ch);
  return [$code, $raw ? $r : json_decode((string)$r, true)];
}
function pf_path($p) { return implode('/', array_map('rawurlencode', explode('/', $p))); }
/* 파일 읽기(없으면 null) */
function pf_get($repo, $p) { [$c, $b] = pf_gh($repo, 'GET', 'contents/' . pf_path($p), null, true); return $c === 200 ? $b : null; }
/* 파일 하나 올리기(있으면 덮어씀) */
function pf_put($repo, $p, $b64, $msg) {
  [$c] = pf_gh($repo, 'PUT', 'contents/' . pf_path($p), ['message' => $msg, 'content' => $b64]);
  if ($c === 422 || $c === 409) { [$c2, $old] = pf_gh($repo, 'GET', 'contents/' . pf_path($p)); if ($c2 === 200 && !empty($old['sha'])) [$c] = pf_gh($repo, 'PUT', 'contents/' . pf_path($p), ['message' => $msg, 'content' => $b64, 'sha' => $old['sha']]); }
  return $c === 200 || $c === 201;
}

/* 여러 파일을 커밋 하나로 바꾸기. $files: 경로 => 내용(바이트) 또는 null(지움). 성공하면 true
   $build는 (선택) 최신 main을 받은 뒤 $files를 만드는 함수 — 다른 사람이 먼저 올렸으면 한 번 더 만들어 다시 시도 */
function pf_commit($repo, $msg, $build) {
  for ($try = 0; $try < 3; $try++) {
    [$c, $ref] = pf_gh($repo, 'GET', 'git/ref/heads/main'); if ($c !== 200) return 'ref' . $c;
    $head = $ref['object']['sha'];
    [$c, $cm] = pf_gh($repo, 'GET', 'git/commits/' . $head); if ($c !== 200) return 'commit' . $c;
    $files = $build();
    if (is_string($files)) return $files;
    if (!$files) return true;
    $tree = [];
    foreach ($files as $p => $bin) {
      if ($bin === null) { $tree[] = ['path' => $p, 'mode' => '100644', 'type' => 'blob', 'sha' => null]; continue; }
      [$c, $bl] = pf_gh($repo, 'POST', 'git/blobs', ['content' => base64_encode($bin), 'encoding' => 'base64'], false, 120);
      if ($c !== 201) return 'blob' . $c;
      $tree[] = ['path' => $p, 'mode' => '100644', 'type' => 'blob', 'sha' => $bl['sha']];
    }
    [$c, $tr] = pf_gh($repo, 'POST', 'git/trees', ['base_tree' => $cm['tree']['sha'], 'tree' => $tree]); if ($c !== 201) return 'tree' . $c;
    [$c, $nc] = pf_gh($repo, 'POST', 'git/commits', ['message' => $msg, 'tree' => $tr['sha'], 'parents' => [$head]]); if ($c !== 201) return 'newcommit' . $c;
    [$c] = pf_gh($repo, 'PATCH', 'git/refs/heads/main', ['sha' => $nc['sha'], 'force' => false]);
    if ($c === 200) return true;
    if ($c !== 422 && $c !== 409) return 'push' . $c;
    usleep(800000);   /* 그사이 누가 올렸음 → 최신으로 다시 */
  }
  return 'busy';
}

/* json을 Python json.dump(indent=1)과 같은 꼴로 */
function pf_json($v) {
  $s = json_encode($v, JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
  return preg_replace_callback('/^( {4})+/m', function ($m) { return str_repeat(' ', strlen($m[0]) / 4); }, $s) . "\n";
}

/* ---------- 기증 사진을 받자마자 비공개 저장소 inbox/로 ---------- */
function pf_send_donation($DIR, $id) {
  $INBOX_REPO = pf_cfg()['inbox'];
  $f = $DIR . '/d_' . $id . '.json';
  if (!pf_ready() || !is_file($f)) return false;
  $d = json_decode((string)file_get_contents($f), true); if (!$d) return false;
  $sid = 'd' . $id; $msg = '기증 사진 ' . $sid . ' (' . ($d['title'] ?? '') . ')';
  $meta = $d; unset($meta['img'], $meta['art']);
  $meta['app'] = $meta['app'] ?? '001'; $meta['check'] = $meta['check'] ?? 'gemini';
  $meta['sent'] = gmdate('Y-m-d\TH:i:s\Z'); $meta['sid'] = $sid;
  $files = ['inbox/' . $sid . '/photo.jpg' => base64_decode($d['img']),
            'inbox/' . $sid . '/meta.json' => json_encode($meta, JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT)];
  if (!empty($d['art'])) $files['inbox/' . $sid . '/art.jpg'] = base64_decode($d['art']);
  $ok = pf_commit($INBOX_REPO, $msg, function () use ($files) { return $files; });
  if ($ok === true) { @unlink($f); return true; }
  return false;
}
/* 보내지 못하고 서버에 남은 것 다시 보내기(관리 화면을 열 때) */
function pf_flush_donations($DIR, $max = 10) {
  $n = 0;
  foreach (glob($DIR . '/d_*.json') ?: [] as $f) {
    if ($n >= $max) break;
    if (preg_match('/d_([a-z0-9]+)\.json$/', $f, $m) && pf_send_donation($DIR, $m[1])) $n++;
  }
  return $n;
}

/* ---------- 대기함(승인 기다리는 사진) 수 — 회원 메뉴 숫자, 10분 캐시 ---------- */
function pf_pending_count($DIR, $fresh = false) {
  $INBOX_REPO = pf_cfg()['inbox'];
  $cache = $DIR . '/pending-cache.json';
  $c = is_file($cache) ? json_decode((string)@file_get_contents($cache), true) : null;
  if (!$fresh && is_array($c) && time() - (int)($c['t'] ?? 0) < 600) return (int)($c['n'] ?? 0);
  if (!pf_ready()) return 0;
  $raw = pf_get($INBOX_REPO, 'pending/pending.json');
  $n = 0;
  if ($raw !== null) { $j = json_decode($raw, true); $n = count($j['items'] ?? []); }
  @file_put_contents($cache, json_encode(['t' => time(), 'n' => $n]));
  return $n;
}
function pf_pending_forget($DIR) { @unlink($DIR . '/pending-cache.json'); }
