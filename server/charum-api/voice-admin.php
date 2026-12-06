<?php
/* =====================================================================
   차름 학생 목소리 부탁 — 관리자 화면 (voice-admin.php) — 2026-12-06 판
   charum.org에 "관리자"로 로그인한 사람만 열린다.
   014 차름 말길에서 등록한 말(좋아하는 음식·곳·가족)의 문장이 여기로 온다(학생 이름 없음).
   - 문장마다 '읽는 법'을 고칠 수 있고(예: 떡볶이 먹어요. → 떡뽀끼 먹어요.), 빼고 싶은 문장은 체크를 끈다.
   - "만들기" → ElevenLabs(차름 말길 학생 목소리 Hope·MyungIn, v3)로 만들어 두면 학생 기기가 다음에 켤 때 받아 가고, 서버에서 지워진다.
   - "거절" → 학생 기기는 기기 목소리를 계속 씀.
   - 열쇠: voice-config.php 의 $ELEVEN_KEY·$ELEVEN_VOICE_F·$ELEVEN_VOICE_M (서버에만).
   - 주소: https://www.charum.org/charum-api/voice-admin.php
   ===================================================================== */
require dirname(__DIR__) . '/common/autoload.php';   /* 라이믹스는 한 칸 위(서버 맨 위 폴더) */
Context::init();
$isAdmin = Rhymix\Framework\Session::isAdmin();
require __DIR__ . '/voice-lib.php';
function jout($a) { header('Content-Type: application/json; charset=utf-8'); header('Cache-Control: no-store'); echo json_encode($a, JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE); exit; }

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
  if (!$isAdmin) jout(['error' => 'login']);
  $o = $_SERVER['HTTP_ORIGIN'] ?? ''; $host = $_SERVER['HTTP_HOST'] ?? '';
  if (!$o || parse_url($o, PHP_URL_HOST) !== preg_replace('/:\d+$/', '', $host)) jout(['error' => 'origin']);
  $in = json_decode((string)file_get_contents('php://input'), true); if (!is_array($in)) jout(['error' => 'bad']);
  $a = $in['a'] ?? '';
  $lock = vr_lock(); vr_sweep();
  if ($a === 'list') {
    $L = vr_all(); usort($L, fn($x, $y) => $y['t'] <=> $x['t']);
    foreach ($L as &$r) { $r['clips'] = (array)$r['clips']; unset($r['dev']); } unset($r);
    jout(['ok' => true, 'reqs' => $L, 'key' => vr_conf()['ok']]);
  }
  $id = $in['id'] ?? ''; if (!vr_id_ok($id)) jout(['error' => 'id']);
  $r = vr_read(vr_path($id), null); if (!$r) jout(['error' => 'gone']);
  if ($a === 'reject') { $r['st'] = 'no'; $r['clips'] = new stdClass(); vr_write(vr_path($id), $r); jout(['ok' => true]); }
  if ($a === 'make') {
    $conf = vr_conf(); if (!$conf['ok']) jout(['error' => 'key']);
    @set_time_limit(300);   /* 문장마다 ElevenLabs를 차례로 부름 */
    $read = (array)($in['read'] ?? []); $keep = (array)($in['keep'] ?? []);
    $clips = [];
    foreach ($r['lines'] as $s) {
      if (!in_array($s, $keep, true)) continue;
      $say = trim((string)($read[$s] ?? '')); if ($say === '' || mb_strlen($say) > 60) $say = $s;
      [$b64, $why] = vr_tts($say, $r['voice'], $conf);
      if (!$b64) jout(['error' => 'tts', 'why' => $why, 'line' => $s]);
      $clips[$s] = $b64;
    }
    if (!$clips) jout(['error' => 'none']);
    $r['clips'] = $clips; $r['st'] = 'done'; vr_write(vr_path($id), $r);
    jout(['ok' => true, 'n' => count($clips)]);
  }
  jout(['error' => 'a']);
}

if (!$isAdmin) {
  $login = '/index.php?act=dispMemberLoginForm&success_return_url=' . rawurlencode('/charum-api/voice-admin.php');
  echo '<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>학생 목소리 부탁</title>'
     . '<body style="font-family:\'Noto Sans KR\',sans-serif;background:#EEF2F5;color:#1C2A31;display:grid;place-items:center;min-height:90vh;margin:0">'
     . '<div style="background:#fff;border:1px solid #CFD9DF;border-radius:16px;padding:28px 30px;text-align:center;max-width:420px">'
     . '<h1 style="font-size:20px;margin:0 0 10px">학생 목소리 부탁</h1><p style="color:#5A6A72;line-height:1.6;margin:0 0 18px">charum.org 관리자로 로그인해야 열려요.</p>'
     . '<a href="' . htmlspecialchars($login) . '" style="display:inline-block;background:#2F8F78;color:#fff;text-decoration:none;padding:10px 20px;border-radius:10px">로그인</a></div>';
  exit;
}
?><!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">
<title>학생 목소리 부탁</title>
<style>
:root{--bg:#F3F1EC;--card:#fff;--ink:#1F2A30;--sub:#66737B;--line:#DCD8CF;--acc:#2F8F78;--warn:#A2432F}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 'Noto Sans KR','Apple SD Gothic Neo',sans-serif}
.wrap{max-width:820px;margin:0 auto;padding:24px 16px 60px}
h1{font-size:24px;margin:0 0 4px}.lead{color:var(--sub);margin:0 0 18px;font-size:14.5px}
.req{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px 16px;margin:0 0 12px}
.req h2{font-size:15px;margin:0 0 8px;color:var(--sub);font-weight:500}
.req h2 b{color:var(--ink)}
.ln{display:grid;grid-template-columns:auto 1fr 1fr auto;gap:8px;align-items:center;padding:4px 0;border-top:1px dashed #ECE8E0}
.ln input[type=text]{font:inherit;padding:5px 8px;border:1px solid var(--line);border-radius:8px;min-width:0}
.row{display:flex;gap:8px;margin-top:10px;flex-wrap:wrap}
button{font:inherit;border:0;border-radius:10px;padding:8px 16px;cursor:pointer}
.go{background:var(--acc);color:#fff}.no{background:#F1E3DF;color:var(--warn)}
.st{font-size:13px;padding:2px 8px;border-radius:99px;background:#EEE;margin-left:6px}
.st.done{background:#DDEFE8;color:#1E6B57}.st.no{background:#F4E0DA;color:var(--warn)}
.empty{color:var(--sub);text-align:center;padding:40px 0}
.warn{background:#FBEFD9;border-radius:10px;padding:10px 12px;color:#7A5A12;font-size:14px;margin:0 0 14px}
audio{height:30px;max-width:180px}
</style></head><body><div class="wrap">
<h1>학생 목소리 부탁</h1>
<p class="lead">014 차름 말길에서 등록한 말(좋아하는 음식·곳·가족)의 문장이에요. 학생 이름은 오지 않아요. 확인하고 <b>만들기</b>를 누르면, 학생 기기가 다음에 켤 때 받아 가고 여기서 지워져요. 이상한 말은 체크를 끄거나 <b>거절</b>하세요. 발음이 이상하면 '읽는 법'에 소리 나는 대로 적어요.</p>
<div id="warn"></div><div id="list"><div class="empty">불러오는 중…</div></div>
</div>
<script>
const $=id=>document.getElementById(id), esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const api=async b=>{ const r=await fetch(location.pathname,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)}); return r.json(); };
const V={kore:'여학생 목소리(Hope)',orus:'남학생 목소리(MyungIn)'}, ST={wait:'확인 기다림',done:'만듦 — 학생 기기가 받아 가기를 기다림',no:'거절함'};
async function load(){
  const j=await api({a:'list'}); if(j.error) return $('list').innerHTML='<div class="empty">'+(j.error==='login'?'다시 로그인해 주세요.':'불러오지 못했어요: '+esc(j.error))+'</div>';
  $('warn').innerHTML=j.key?'':'<div class="warn">voice-config.php에 ElevenLabs 키와 목소리 ID 두 개가 아직 다 들어 있지 않아요. 만들기가 되지 않아요 — voice-config.sample.php를 보고 넣어 주세요.</div>';
  if(!j.reqs.length) return $('list').innerHTML='<div class="empty">새 부탁이 없어요.</div>';
  $('list').innerHTML=j.reqs.map(r=>`<div class="req" data-id="${r.id}"><h2><b>${V[r.voice]||r.voice}</b> · ${new Date(r.t*1000).toLocaleString('ko-KR')} <span class="st ${r.st}">${ST[r.st]}</span></h2>
    ${r.lines.map(s=>`<div class="ln"><input type="checkbox" ${r.st==='wait'?'checked':''} data-s="${esc(s)}" ${r.st!=='wait'?'disabled':''}><span>${esc(s)}</span>
      ${r.st==='wait'?`<input type="text" placeholder="읽는 법(그대로면 비움)" data-r="${esc(s)}">`:'<span></span>'}
      ${r.clips&&r.clips[s]?`<audio controls src="data:audio/mpeg;base64,${r.clips[s]}"></audio>`:'<span></span>'}</div>`).join('')}
    ${r.st==='wait'?'<div class="row"><button class="go" data-a="make">만들기</button><button class="no" data-a="reject">거절</button></div>':''}</div>`).join('');
}
$('list').addEventListener('click',async e=>{ const b=e.target.closest('[data-a]'); if(!b) return; const box=b.closest('.req'), id=box.dataset.id;
  if(b.dataset.a==='reject'){ if(!confirm('이 부탁을 거절할까요? 학생 기기는 기기 목소리를 계속 써요.')) return; await api({a:'reject',id}); return load(); }
  const keep=[...box.querySelectorAll('[data-s]')].filter(x=>x.checked).map(x=>x.dataset.s), read={};
  box.querySelectorAll('[data-r]').forEach(x=>{ if(x.value.trim()) read[x.dataset.r]=x.value.trim(); });
  if(!keep.length) return alert('만들 문장을 하나 이상 골라 주세요.');
  b.disabled=true; b.textContent='만드는 중…'; const j=await api({a:'make',id,keep,read});
  if(j.error) alert(j.error==='key'?'voice-config.php에 ElevenLabs 키·목소리 ID가 없어요.':j.error==='tts'?'ElevenLabs가 만들지 못했어요: '+j.why+' ('+j.line+')':'만들지 못했어요: '+j.error);
  load(); });
load();
</script></body></html>
