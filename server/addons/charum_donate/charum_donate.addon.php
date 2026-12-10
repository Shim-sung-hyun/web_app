<?php
/* 차름 기증 사진 탭 (2026-10-25)
   관리자로 로그인했을 때만, 회원 메뉴 목록(회원정보 보기 · 스크랩 보기 · 저장함 보기 …)이 있는 곳에
   "기증 사진 N" 탭을 붙인다. 누르면 서버 루트의 donate-admin.php(관리자만 열림)로 간다.
   기다리는 장 수는 donate.php가 쌓는 donate-data/ 의 파일 수.
   (2026-10-25 더함) 그 옆에 "사진 다리" 탭 → charum-api/relay-admin.php. 이달 전송량이 안전판의 80%를 넘으면 빨간 %를 붙임.
   (2026-12-07 더함) "사진 나눔" 탭 → charum-api/share-review.php(자료실에 올릴 사진 승인, 관리자만). 지난 승인(share.json photosApproved)
   뒤에 사진 모음에 들어온 장 수를 빨간 숫자로 — 브라우저가 GitHub의 photos.json·share.json을 읽어 셈(서버는 하는 일 없음).
   (2026-12-10 바꿈) "사진 나눔 N" — N은 승인 기다리는 사진(charum-inbox pending/, photo-flow-lib.php). "기증 사진 N"은 서버에 남은 것(보내지 못한 사진·새 자료)만.
   (2026-12-09 더함) "사진 다듬기 N" 탭 → charum-api/photo-tidy-admin.php(014 차름 말길 음식·곳 사진). N = photo-tidy-data/ 에서 기다리는 사진 수. */
if (!defined('__XE__') && !defined('RX_VERSION')) exit();
if ($called_position !== 'before_display_content') return;
if (Context::getResponseMethod() !== 'HTML' || !is_string($output)) return;
if (!Rhymix\Framework\Session::isAdmin()) return;

/* 기증 관리: 서버에 남은 기증 사진(보내지 못한 것) + 새로 온 자료(그림·소리) */
$charum_n = count(glob(RX_BASEDIR . 'charum-api/donate-data/d_*.json') ?: []) + count(glob(RX_BASEDIR . 'charum-api/donate-data/m_*.json') ?: []);
/* 사진 나눔: 승인 기다리는 사진(비공개 charum-inbox pending/) — 10분마다 한 번만 GitHub에 물어봄(2026-12-10) */
$charum_sp = 0;
if (is_file(RX_BASEDIR . 'charum-api/photo-flow-lib.php')) { require_once RX_BASEDIR . 'charum-api/photo-flow-lib.php'; $charum_sp = (int)@pf_pending_count(RX_BASEDIR . 'charum-api/donate-data'); }
/* 사진 다리 이달 사용량(%) — relay-data/ 의 settings.json·usage-YYYY-MM.json 을 읽기만 함 */
$charum_rp = 0;
$charum_rs = json_decode((string)@file_get_contents(RX_BASEDIR . 'charum-api/relay-data/settings.json'), true);
$charum_ru = json_decode((string)@file_get_contents(RX_BASEDIR . 'charum-api/relay-data/usage-' . gmdate('Y-m', time() + 32400) . '.json'), true);
$charum_cap = (float)(is_array($charum_rs) && !empty($charum_rs['monthGB']) ? $charum_rs['monthGB'] : 60) * 1e9;
if (is_array($charum_ru) && $charum_cap > 0) $charum_rp = (int)floor(100 * (float)($charum_ru['bytes'] ?? 0) / $charum_cap);
/* 사진 다듬기: 기다리는 사진 수 */
$charum_pt = 0;
foreach (glob(RX_BASEDIR . 'charum-api/photo-tidy-data/t_*.json') ?: [] as $charum_f2) { $charum_r2 = json_decode((string)@file_get_contents($charum_f2), true); if (($charum_r2['st'] ?? '') === 'wait') $charum_pt++; }
$charum_js = <<<'JS'
<script>
(function(){
  var N=__N__, RP=__RP__, PT=__PT__, SP=__SP__;
  var TABS=[{url:'/charum-api/donate-admin.php',label:'기증 사진',badge:N>0?String(N):''},
            {url:'/charum-api/relay-admin.php',label:'사진 다리',badge:RP>=80?RP+'%':''},
            {url:'/charum-api/share-review.php',label:'사진 나눔',badge:SP>0?String(SP):''},
            {url:'/charum-api/photo-tidy-admin.php',label:'사진 다듬기',badge:PT>0?String(PT):''}];
  function run(){
    var seen=[];
    var links=document.querySelectorAll('a[href*="dispMemberSavedDocument"],a[href*="dispMemberScrappedDocument"],a[href*="dispMemberInfo"],a[href*="dispMemberOwnDocument"]');
    for(var i=0;i<links.length;i++){
      var li=links[i].closest('li'); if(!li||!li.parentNode) continue;
      var ul=li.parentNode; if(seen.indexOf(ul)>=0||ul.querySelector('a[data-charum-donate]')) continue; seen.push(ul);
      /* 지금 고른 탭이 아닌 칸의 모양을 본떠 새 칸을 만듦 */
      var base=null, kids=ul.children;
      for(var k=0;k<kids.length;k++){ var c=kids[k]; if(c.tagName==='LI'&&c.querySelector('a')&&!/\b(active|on|selected|current|cur)\b/.test(c.className+' '+c.querySelector('a').className)){ base=c; break; } }
      base=base||li;
      for(var t=0;t<TABS.length;t++){ var T=TABS[t];
        var nli=document.createElement('li'); nli.className=(base.className||'').replace(/\b(active|on|selected|current|cur)\b/g,'').trim();
        var a=document.createElement('a'); var ba=base.querySelector('a');
        a.className=((ba&&ba.className)||'').replace(/\b(active|on|selected|current|cur)\b/g,'').trim();
        a.href=T.url; a.setAttribute('data-charum-donate','1'); a.textContent=T.label;
        if(T.badge){ var b=document.createElement('span'); b.textContent=T.badge;
          b.style.cssText='display:inline-block;min-width:18px;margin-left:6px;padding:0 6px;border-radius:9px;background:#c62828;color:#fff;font-size:12px;line-height:18px;text-align:center;font-weight:700;vertical-align:1px';
          a.appendChild(b); }
        nli.appendChild(a); ul.appendChild(nli);
      }
    }
  }
  function go(){ run(); }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',go); else go();
})();
</script>
JS;
$charum_js = str_replace(['__N__', '__RP__', '__PT__', '__SP__'], [(string)$charum_n, (string)$charum_rp, (string)$charum_pt, (string)$charum_sp], $charum_js);
$charum_p = strripos($output, '</body>');
$output = ($charum_p !== false) ? substr_replace($output, $charum_js, $charum_p, 0) : $output . $charum_js;
