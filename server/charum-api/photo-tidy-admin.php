<?php
/* =====================================================================
   차름 음식·곳 사진 다듬기 — 관리자 화면 (photo-tidy-admin.php) — 2026-12-09 판
   charum.org에 "관리자"로 로그인한 사람만 열린다.
   014 차름 말길에서 좋아하는 음식·곳에 넣은 사진이 여기로 온다(학생 이름 없음).
   - 배경 지우기는 이 화면을 연 컴퓨터의 브라우저가 한다(모델 BiRefNet lite 512, MIT. 처음 한 번 약 100~190MB를 받아 브라우저에 저장).
     서버는 사진을 맡아 두기만 한다.
   - 옆에 다른 물건이 함께 남으면 남길 것 둘레를 네모로 잡으면 그 안에서 다시 지운다.
   - "물건만 보내기"(배경 지운 png) · "네모로만 보내기"(잡은 네모 그대로 jpg) · "거절" → 학생 기기가 다음에 켤 때 받아 가고 서버에서 지워진다.
   - 주소: https://www.charum.org/charum-api/photo-tidy-admin.php
   ===================================================================== */
require dirname(__DIR__) . '/common/autoload.php';   /* 라이믹스는 한 칸 위(서버 맨 위 폴더) */
Context::init();
$isAdmin = Rhymix\Framework\Session::isAdmin();
require __DIR__ . '/photo-tidy-lib.php';
function jout($a) { header('Content-Type: application/json; charset=utf-8'); header('Cache-Control: no-store'); echo json_encode($a, JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE); exit; }

if (isset($_GET['img'])) {   /* 보낸 사진 보기(관리자만) */
  $id = (string)$_GET['img'];
  if (!$isAdmin || !pt_id_ok($id) || !is_file(pt_path($id, 'jpg'))) { http_response_code(404); exit; }
  header('Content-Type: image/jpeg'); header('Cache-Control: private, no-store'); readfile(pt_path($id, 'jpg')); exit;
}
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
  if (!$isAdmin) jout(['error' => 'login']);
  $o = $_SERVER['HTTP_ORIGIN'] ?? ''; $host = $_SERVER['HTTP_HOST'] ?? '';
  if (!$o || parse_url($o, PHP_URL_HOST) !== preg_replace('/:\d+$/', '', $host)) jout(['error' => 'origin']);
  $in = json_decode((string)file_get_contents('php://input', false, null, 0, 5000000), true); if (!is_array($in)) jout(['error' => 'bad']);
  $a = $in['a'] ?? '';
  $lock = pt_lock(); pt_sweep();
  if ($a === 'list') {
    $L = pt_all(); usort($L, fn($x, $y) => ($x['st'] === 'wait' ? 0 : 1) <=> ($y['st'] === 'wait' ? 0 : 1) ?: $y['t'] <=> $x['t']);
    foreach ($L as &$r) unset($r['dev'], $r['pid']); unset($r);
    jout(['ok' => true, 'reqs' => $L]);
  }
  $id = $in['id'] ?? ''; if (!pt_id_ok($id)) jout(['error' => 'id']);
  $r = pt_read(pt_path($id), null); if (!$r) jout(['error' => 'gone']);
  if ($a === 'reject') { $r['st'] = 'no'; $r['type'] = ''; @unlink(pt_path($id, 'out')); @unlink(pt_path($id, 'jpg')); pt_write(pt_path($id), $r); jout(['ok' => true]); }
  if ($a === 'done') {
    [$img, $type] = pt_img($in['img'] ?? '', PT_MAX_OUT); if (!$img) jout(['error' => 'img']);
    file_put_contents(pt_path($id, 'out'), $img, LOCK_EX); @unlink(pt_path($id, 'jpg'));
    $r['st'] = 'done'; $r['type'] = $type; pt_write(pt_path($id), $r);
    jout(['ok' => true]);
  }
  jout(['error' => 'a']);
}

if (!$isAdmin) {
  $login = '/index.php?act=dispMemberLoginForm&success_return_url=' . rawurlencode('/charum-api/photo-tidy-admin.php');
  echo '<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>사진 다듬기</title>'
     . '<body style="font-family:\'Noto Sans KR\',sans-serif;background:#EEF2F5;color:#1C2A31;display:grid;place-items:center;min-height:90vh;margin:0">'
     . '<div style="background:#fff;border:1px solid #CFD9DF;border-radius:16px;padding:28px 30px;text-align:center;max-width:420px">'
     . '<h1 style="font-size:20px;margin:0 0 10px">사진 다듬기</h1><p style="color:#5A6A72;line-height:1.6;margin:0 0 18px">charum.org 관리자로 로그인해야 열려요.</p>'
     . '<a href="' . htmlspecialchars($login) . '" style="display:inline-block;background:#2F8F78;color:#fff;text-decoration:none;padding:10px 20px;border-radius:10px">로그인</a></div>';
  exit;
}
header('Cross-Origin-Opener-Policy: same-origin'); header('Cross-Origin-Embedder-Policy: credentialless');   /* 배경 지우기가 CPU 여러 개를 함께 쓰게 */
?><!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">
<title>사진 다듬기</title>
<style>
:root{--bg:#F3F1EC;--card:#fff;--ink:#1F2A30;--sub:#66737B;--line:#DCD8CF;--acc:#2F8F78;--warn:#A2432F}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 'Noto Sans KR','Apple SD Gothic Neo',sans-serif}
.wrap{max-width:900px;margin:0 auto;padding:24px 16px 60px}
h1{font-size:24px;margin:0 0 4px}.lead{color:var(--sub);margin:0 0 14px;font-size:14.5px}
#model{background:#fff;border:1px solid var(--line);border-radius:10px;padding:8px 12px;font-size:14px;color:var(--sub);margin:0 0 14px}
#model progress{width:160px;vertical-align:middle;margin-left:6px}
.req{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px 16px;margin:0 0 14px}
.req h2{font-size:15px;margin:0 0 10px;color:var(--sub);font-weight:500}
.req h2 b{color:var(--ink);font-size:17px;margin-right:4px}
.two{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.pane small{display:block;color:var(--sub);font-size:13px;margin:0 0 4px}
.src{position:relative;touch-action:none;cursor:crosshair;user-select:none;line-height:0;width:fit-content;max-width:100%;overflow:hidden;border-radius:8px}
.src img{max-width:100%;max-height:420px;border-radius:8px;display:block}
.src i{position:absolute;border:2px solid #E2A33B;box-shadow:0 0 0 9999px rgba(0,0,0,.28);border-radius:3px;pointer-events:none}
.src i:empty{}
.out{aspect-ratio:1;border-radius:8px;display:grid;place-items:center;color:var(--sub);font-size:14px;line-height:1.4;text-align:center;
  background:#fff linear-gradient(45deg,#E9E6DF 25%,transparent 25%,transparent 75%,#E9E6DF 75%) 0 0/20px 20px,
             linear-gradient(45deg,#E9E6DF 25%,transparent 25%,transparent 75%,#E9E6DF 75%) 10px 10px/20px 20px}
.out img{max-width:92%;max-height:92%}
.row{display:flex;gap:8px;margin-top:12px;flex-wrap:wrap;align-items:center}
button{font:inherit;border:0;border-radius:10px;padding:8px 16px;cursor:pointer}
button:disabled{opacity:.45;cursor:default}
.go{background:var(--acc);color:#fff}.sq{background:#E4EEEA;color:#1E5E4E}.no{background:#F1E3DF;color:var(--warn)}.re{background:none;color:var(--sub);text-decoration:underline;padding:8px 4px}
.st{font-size:13px;padding:2px 8px;border-radius:99px;background:#EEE;margin-left:6px}
.st.done{background:#DDEFE8;color:#1E6B57}.st.no{background:#F4E0DA;color:var(--warn)}
.empty{color:var(--sub);text-align:center;padding:40px 0}
@media (max-width:620px){.two{grid-template-columns:1fr}}
</style></head><body><div class="wrap">
<h1>사진 다듬기</h1>
<p class="lead">차름 말길에서 좋아하는 음식·곳에 넣은 사진이에요. 학생 이름은 오지 않아요. 오른쪽에 배경을 지운 모습이 저절로 나와요. 옆에 다른 물건이 같이 남았으면 왼쪽 사진에서 남길 것 둘레를 끌어 네모로 잡아요. 보낸 사진은 학생 기기가 다음에 켤 때 받아 가고 여기서 지워져요.</p>
<div id="model">배경 지우기 준비 중…</div>
<div id="list"><div class="empty">불러오는 중…</div></div>
</div>
<script type="module">
let RawImage=null;   /* 배경 지우기 도구는 따로 불러옴 — 받는 동안에도 목록은 바로 나오게 */
/* BiRefNet lite(MIT). 그래픽 카드가 있으면 1024판(fp16, 약 110MB) — 가장 고름.
   없으면 512판(fp32, 약 190MB) — 1024판은 메모리가 모자라 돌지 않음. 512판은 가끔 아무것도 못 남기는 사진이 있어 그때는 네모를 잡거나 "네모로만". */
const MID_GPU='onnx-community/BiRefNet_lite-ONNX', MID_CPU='studioludens/birefnet-lite-512';
const $=id=>document.getElementById(id), esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const api=async b=>{ const r=await fetch(location.pathname,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)}); return r.json(); };
const KIND={food:'좋아하는 음식',place:'좋아하는 곳'}, ST={done:'보냄 — 학생 기기가 받아 가기를 기다림',no:'거절함'};
const C={};   /* id → {bmp, rect:[x,y,w,h]|null, png:Blob|null} */

/* ── 모델: 처음 한 번 받아 브라우저에 저장(다음부터는 바로) ── */
let M=null; const ready=(async()=>{
  let gpu=false; try{ gpu=!!(navigator.gpu&&await navigator.gpu.requestAdapter()); }catch(e){} const files={};
  const prog=p=>{ if(p.status!=='progress'||!p.total) return; files[p.file]=[p.loaded,p.total];
    const v=Object.values(files), a=v.reduce((s,x)=>s+x[0],0), t=v.reduce((s,x)=>s+x[1],0);
    $('model').innerHTML=`배경 지우기 모델 받는 중(처음 한 번만) — ${Math.round(a/1e6)} / ${Math.round(t/1e6)}MB <progress max="${t}" value="${a}"></progress>`; };
  try{
    const T=await import('https://cdn.jsdelivr.net/npm/@huggingface/transformers@4.3.2'), {AutoModel,AutoProcessor}=T; RawImage=T.RawImage;
        let model=null, mid=MID_GPU; if(gpu) try{ model=await AutoModel.from_pretrained(mid,{device:'webgpu',dtype:'fp16',progress_callback:prog}); }catch(e){}
    if(!model){ mid=MID_CPU; model=await AutoModel.from_pretrained(mid,{device:'wasm',dtype:'fp32',progress_callback:prog}); }
    M={model,proc:await AutoProcessor.from_pretrained(mid)}; $('model').textContent='배경 지우기 준비됐어요.';
  }catch(e){ $('model').textContent='배경 지우기를 준비하지 못했어요. 새로 고침해 보세요. 그동안은 "네모로만 보내기"를 쓸 수 있어요.'; }
})();

/* 네모(없으면 사진 전체)를 잘라 긴 변 1024 캔버스로 — 작은 네모도 키워서 넣어야 물건을 잘 찾음 */
function cut(c){ const [x,y,w,h]=c.rect||[0,0,c.bmp.width,c.bmp.height], k=1024/Math.max(w,h);
  const cv=document.createElement('canvas'); cv.width=Math.round(w*k); cv.height=Math.round(h*k);
  const g=cv.getContext('2d'); g.imageSmoothingQuality='high'; g.drawImage(c.bmp,x,y,w,h,0,0,cv.width,cv.height); return cv; }
/* 배경 지우기 → 물건 둘레만 남겨 정사각 png(640) */
async function tidy(c){
  const cv=cut(c), W=cv.width, H=cv.height, img=await RawImage.fromCanvas(cv);
  const {pixel_values}=await M.proc(img), o=await M.model({input_image:pixel_values}), t=Object.values(o)[0];
  const m=await RawImage.fromTensor(t[0].sigmoid().mul(255).to('uint8')).resize(W,H);
  const g=cv.getContext('2d'), d=g.getImageData(0,0,W,H); let x0=W,y0=H,x1=-1,y1=-1;
  for(let i=0;i<W*H;i++){ const a=m.data[i]; d.data[i*4+3]=a; if(a>24){ const x=i%W,y=(i/W)|0; if(x<x0)x0=x; if(x>x1)x1=x; if(y<y0)y0=y; if(y>y1)y1=y; } }
  if(x1<0) return null; g.putImageData(d,0,0);
  const bw=x1-x0+1, bh=y1-y0+1, side=Math.round(Math.max(bw,bh)*1.12), S=640, k=S/side;
  const out=document.createElement('canvas'); out.width=out.height=S;
  out.getContext('2d').drawImage(cv,x0,y0,bw,bh,(S-bw*k)/2,(S-bh*k)/2,bw*k,bh*k);
  return new Promise(r=>out.toBlob(r,'image/png')); }
const b64=b=>new Promise(r=>{ const f=new FileReader(); f.onload=()=>r(f.result.split(',')[1]); f.readAsDataURL(b); });

let busy=Promise.resolve();
function run(id){ const box=document.querySelector(`.req[data-id="${id}"]`), c=C[id]; if(!box||!c) return;
  const out=box.querySelector('.out'), go=box.querySelector('[data-a=go]'); go.disabled=true; c.png=null; out.textContent=M?'지우는 중…':'모델을 받으면 저절로 지워요';
  busy=busy.then(async()=>{ await ready; if(!M){ out.textContent='배경 지우기를 쓸 수 없어요'; return; } out.textContent='지우는 중…';
    try{ const b=await tidy(c); if(!b){ out.textContent='남길 물건을 찾지 못했어요. 네모를 잡아 보세요.'; return; }
      c.png=b; out.innerHTML=`<img alt="" src="${URL.createObjectURL(b)}">`; go.disabled=false; }
    catch(e){ out.textContent='지우지 못했어요: '+e.message; } }); }

async function load(){
  const j=await api({a:'list'}); if(j.error) return $('list').innerHTML='<div class="empty">'+(j.error==='login'?'다시 로그인해 주세요.':'불러오지 못했어요: '+esc(j.error))+'</div>';
  if(!j.reqs.length) return $('list').innerHTML='<div class="empty">새 사진이 없어요.</div>';
  $('list').innerHTML=j.reqs.map(r=>`<div class="req" data-id="${r.id}"><h2><b>${esc(r.name)}</b>${KIND[r.kind]||''} · ${new Date(r.t*1000).toLocaleString('ko-KR')}${r.st!=='wait'?` <span class="st ${r.st}">${ST[r.st]}</span>`:''}</h2>
    ${r.st==='wait'?`<div class="two"><div class="pane"><small>보낸 사진 — 끌어서 네모 잡기</small><div class="src"><img alt="" src="?img=${r.id}"><i hidden></i></div></div>
      <div class="pane"><small>학생 기기에 갈 모습</small><div class="out">불러오는 중…</div></div></div>
      <div class="row"><button class="go" data-a="go" disabled>물건만 보내기</button><button class="sq" data-a="sq">네모로만 보내기</button><button class="no" data-a="no">거절</button><button class="re" data-a="re" hidden>네모 풀기</button></div>`:''}</div>`).join('');
  for(const r of j.reqs) if(r.st==='wait'){ const box=document.querySelector(`.req[data-id="${r.id}"]`), im=box.querySelector('.src img');
    im.onload=async()=>{ C[r.id]={bmp:await createImageBitmap(im),rect:null,png:null}; frame(box,r.id); run(r.id); };
    im.onerror=()=>{ box.querySelector('.out').textContent='사진을 불러오지 못했어요'; }; }
}
/* 왼쪽 사진에서 끌어 네모 잡기 */
function frame(box,id){ const src=box.querySelector('.src'), im=src.querySelector('img'), mk=src.querySelector('i'), re=box.querySelector('[data-a=re]'); let st=null;
  const pt=e=>{ const b=im.getBoundingClientRect(); return [Math.min(b.width,Math.max(0,e.clientX-b.left)),Math.min(b.height,Math.max(0,e.clientY-b.top))]; };
  const show=(a,b)=>{ const x=Math.min(a[0],b[0]),y=Math.min(a[1],b[1]); Object.assign(mk.style,{left:x+'px',top:y+'px',width:Math.abs(a[0]-b[0])+'px',height:Math.abs(a[1]-b[1])+'px'}); mk.hidden=false; };
  src.onpointerdown=e=>{ st=pt(e); src.setPointerCapture(e.pointerId); };
  src.onpointermove=e=>{ if(st) show(st,pt(e)); };
  src.onpointerup=e=>{ if(!st) return; const a=st, b=pt(e); st=null; const s=C[id].bmp.width/im.getBoundingClientRect().width;
    const w=Math.abs(a[0]-b[0])*s, h=Math.abs(a[1]-b[1])*s; if(w<24||h<24){ mk.hidden=!C[id].rect; return; }
    C[id].rect=[Math.min(a[0],b[0])*s,Math.min(a[1],b[1])*s,w,h]; re.hidden=false; run(id); };
  re.onclick=()=>{ C[id].rect=null; mk.hidden=true; re.hidden=true; run(id); }; }

$('list').addEventListener('click',async e=>{ const b=e.target.closest('[data-a]'); if(!b||b.dataset.a==='re') return; const box=b.closest('.req'), id=box.dataset.id, c=C[id];
  if(b.dataset.a==='no'){ if(!confirm('이 사진을 거절할까요? 학생 기기는 넣은 사진을 그대로 써요.')) return; await api({a:'reject',id}); return load(); }
  if(!c) return; let blob;
  if(b.dataset.a==='go'){ blob=c.png; if(!blob) return; }
  else { const cv=cut(c), k=Math.min(1,720/Math.max(cv.width,cv.height)), o=document.createElement('canvas'); o.width=Math.round(cv.width*k); o.height=Math.round(cv.height*k);
    const g=o.getContext('2d'); g.fillStyle='#fff'; g.fillRect(0,0,o.width,o.height); g.drawImage(cv,0,0,o.width,o.height); blob=await new Promise(r=>o.toBlob(r,'image/jpeg',.88)); }
  box.querySelectorAll('button').forEach(x=>x.disabled=true);
  const j=await api({a:'done',id,img:await b64(blob)}); if(j.error) alert('보내지 못했어요: '+j.error); load(); });
load();
</script></body></html>
