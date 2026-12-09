/* 014 다음 말 그림판(학습)·내 말판(사용) — 인터넷 없이 쓰기. 2026-12-03, 두 앱이 캐시를 함께 씀
   앱이 "이 기기에 저장"으로 그림·목소리를 캐시(charum-014)에 넣어 두면, 여기서 그 캐시를 먼저 꺼내 줌.
   앱 파일(html)·목록(index.json)은 인터넷 먼저(안 되면 캐시). 그림·소리는 캐시를 먼저 보여 주고 뒤에서 새로 받아 둠. */
const CACHE='charum-014';   /* sw 판: 2026-12-09 */
self.addEventListener('install',e=>{ self.skipWaiting(); e.waitUntil(caches.open(CACHE).then(c=>c.addAll(['next-word.html','next-word.webmanifest','icon-192.png','icon-512.png','my-board.html','my-board.webmanifest','my-icon-192.png','my-icon-512.png']).catch(()=>{}))); });
self.addEventListener('activate',e=>{ e.waitUntil(self.clients.claim()); });
const keepable=u=>u.origin===location.origin||/fonts\.(googleapis|gstatic)\.com$/.test(u.hostname);
self.addEventListener('fetch',e=>{
  const r=e.request; if(r.method!=='GET') return;
  const u=new URL(r.url); if(!keepable(u)) return;
  if(r.mode==='navigate'||/\.html$/.test(u.pathname)||/index\.json$/.test(u.pathname)||/\.webmanifest$/.test(u.pathname)){
    /* 앱·목록: 인터넷 먼저, 안 되면 캐시 */
    /* 2026-12-04: 브라우저 캐시를 건너뛰고 늘 새 판을 물어봄(휴대폰에서 옛 판이 남던 일) */
    e.respondWith(fetch(r.url,{cache:'no-cache',credentials:'same-origin'}).then(res=>{ if(res.ok){ const c=res.clone(); caches.open(CACHE).then(k=>k.put(r.url.split('?')[0],c)); } return res; })
      .catch(()=>caches.match(r.url.split('?')[0]).then(m=>m||caches.match(/my-board/.test(u.pathname)?'my-board.html':'next-word.html'))));
    return;
  }
  /* 그림·소리·글꼴: 저장된 것을 먼저 보여 주고, 뒤에서 새로 받아 갈아 둠(다음에 열 때 새 그림) — 2026-12-03 선생님: 와이파이가 되는 곳이 대부분 */
  const fresh=fetch(r).then(res=>{ if(res.ok||res.type==='opaque'){ const c=res.clone(); caches.open(CACHE).then(k=>k.put(r,c)); } return res; });
  e.respondWith(caches.match(r).then(m=>{ if(m){ e.waitUntil(fresh.catch(()=>{})); return m; } return fresh; }));
});
