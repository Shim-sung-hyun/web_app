/* 차름 홈 베타 — 화면과 저장. 저장은 아래 store 한 곳만 거치므로, 정식판에서는 이 부분만 서버(Cloudflare)로 바꾸면 된다. */
(() => {
'use strict';
const S = window.CHARUM_SEED, E = window.CharumEditor, app = document.getElementById('app');
const $ = (q, el = document) => el.querySelector(q), $$ = (q, el = document) => [...el.querySelectorAll(q)];
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const OLD = 'https://www.charum.org/';

/* ---------- 저장(IndexedDB) ---------- */
const store = {
  db: null,
  open() {
    return new Promise((ok, no) => {
      const r = indexedDB.open('charum-home-beta', 1);
      r.onupgradeneeded = () => { for (const n of ['posts', 'comments', 'meta']) r.result.createObjectStore(n, { keyPath: 'id' }); };
      r.onsuccess = () => { store.db = r.result; ok(); }; r.onerror = () => no(r.error);
    });
  },
  run(name, mode, f) {
    return new Promise((ok, no) => { const t = store.db.transaction(name, mode), q = f(t.objectStore(name)); t.oncomplete = () => ok(q && q.result); t.onerror = t.onabort = () => no(t.error); });
  },
  all: n => store.run(n, 'readonly', s => s.getAll()),
  get: (n, id) => store.run(n, 'readonly', s => s.get(id)),
  put: (n, v) => store.run(n, 'readwrite', s => s.put(v)),
  del: (n, id) => store.run(n, 'readwrite', s => s.delete(id)),
};

let boards = [], posts = [], comments = [], me = '영구만세', books = [];
const board = id => boards.find(b => b.id === id);
const post = id => posts.find(p => p.id === id);
const day = t => t ? new Date(t).toLocaleDateString('ko-KR', { year: 'numeric', month: 'long', day: 'numeric' }) : '';
const short = t => { if (!t) return ''; const d = new Date(t); return `${d.getFullYear()}.${String(d.getMonth() + 1).padStart(2, '0')}.${String(d.getDate()).padStart(2, '0')}`; };
const josa = n => { const c = n.charCodeAt(n.length - 1) - 0xAC00; return c >= 0 && c < 11172 && c % 28 ? '이' : '가'; };
const parse = h => new DOMParser().parseFromString(h || '', 'text/html');
const plain = h => parse(h).body.textContent.replace(/\s+/g, ' ').trim();
const firstImg = h => parse(h).querySelector('img')?.getAttribute('src') || '';
const size = n => n > 1048576 ? (n / 1048576).toFixed(1) + 'MB' : Math.max(1, Math.round(n / 1024)) + 'KB';

/* 올린 글 안에서 스크립트가 돌지 않게 한다(다른 곳에서 복사한 소스에 섞여 들어올 수 있음) */
function clean(html) {
  const d = parse(html);
  d.querySelectorAll('script,object,embed,base,meta,link,form').forEach(x => x.remove());
  d.querySelectorAll('*').forEach(x => [...x.attributes].forEach(a => {
    if (/^on/i.test(a.name) || a.name === 'srcdoc' || (/^(href|src|action|xlink:href)$/i.test(a.name) && /^\s*(javascript|vbscript|data:text)/i.test(a.value))) x.removeAttribute(a.name);
  }));
  d.querySelectorAll('iframe').forEach(x => { if (!/^https:\/\//.test(x.src)) x.remove(); });
  d.querySelectorAll('a[target=_blank]').forEach(x => x.rel = 'noopener');
  return d.body.innerHTML;
}

async function load() {
  await store.open();
  const m = await store.get('meta', 'boards');
  boards = m ? m.list : S.boards.map(b => ({ ...b, cats: [] }));
  me = (await store.get('meta', 'me'))?.name || me;
  books = (await store.get('meta', 'books'))?.list || S.books.map(b => ({ ...b }));
  const seed = [
    ...S.apps.map(([id, path, title]) => ({ id, board: 'webapp', title, by: me, manual: `../${path}_manual.html`, thumb: `../${path}-promo.jpg`, app: `https://www.charum.org/study/${path === '007/word-learn' ? '007/word-learn-1' : path}.html`, old: /^\d/.test(id) ? OLD + 'webapp/' + id : OLD + 'webapp', seed: 1 })),
    ...S.posts.map(([b, id, title]) => ({ id, board: b, title, by: '', old: OLD + b + '/' + id, seed: 1 })),
  ];
  const mine = await store.all('posts'), over = new Set(mine.map(p => p.id));
  posts = [...mine.filter(p => !p.gone).sort((a, b) => b.at - a.at), ...seed.filter(p => !over.has(p.id))];
  comments = (await store.all('comments')).sort((a, b) => a.at - b.at);
  menu();
}

/* ---------- 머리 ---------- */
function menu() {
  const groups = [...new Set(boards.map(b => b.group))];
  const items = groups.filter(g => boards.some(b => b.group === g && !b.hide)).map(g => {
    const list = boards.filter(b => b.group === g && !b.hide);
    return `<li data-g="${esc(g)}"><a href="#/${esc(list[0].id)}">${esc(g)}</a>${list.length > 1 ? `<ul>${list.map(b => `<li><a href="#/${esc(b.id)}">${esc(b.name)}</a></li>`).join('')}</ul>` : ''}</li>`;
  });
  items.splice(3, 0, `<li data-g="책"><a href="#/books">책</a></li>`);
  $('#gnb').innerHTML = `<ul>${items.join('')}</ul>`;
}
$('#burger').onclick = () => $('#burger').setAttribute('aria-expanded', $('#hd').classList.toggle('open'));
$('#b-find').onclick = () => { const f = $('#find'); f.hidden = !f.hidden; if (!f.hidden) $('#findq').focus(); };
$('#findf').onsubmit = e => { e.preventDefault(); const q = $('#findq').value.trim(); if (q) location.hash = '#/find/' + encodeURIComponent(q); };

/* ---------- 조각 ---------- */
const link = p => `#/${p.board}/${p.id}`;
const lock = p => p.secret ? '<span class="lock">비공개</span>' : '';
const cn = p => { const n = comments.filter(c => c.post === p.id).length; return n ? `<em>${n}</em>` : ''; };
const thumb = p => p.thumb || firstImg(p.html);
const summary = p => p.html ? plain(p.html).slice(0, 110) : (p.manual ? '설명서를 열어 봅니다.' : '본문은 글을 옮길 때 들어옵니다.');

function tableList(list, withBoard) {
  if (!list.length) return '<p class="none">아직 글이 없습니다.</p>';
  return `<table class="list"><tbody>${list.map(p => `<tr><td><a href="${link(p)}">${p.cat ? `<span class="lock" style="margin:0 6px 0 0">${esc(p.cat)}</span>` : ''}${esc(p.title)}</a>${lock(p)}${cn(p)}</td><td>${withBoard ? esc(board(p.board)?.name || '') : esc(p.by || '')}</td><td>${short(p.at)}</td></tr>`).join('')}</tbody></table>`;
}
function gridList(list) {
  if (!list.length) return '<p class="none">아직 글이 없습니다.</p>';
  return `<ul class="grid${list.some(p => p.app) ? ' apps' : ''}">${list.map(p => {
    const t = thumb(p), pic = `<span class="thumb">${t ? `<img src="${esc(t)}" alt="" loading="lazy">` : '그림은 글을 옮길 때 나옵니다'}</span>`;
    return p.app
      ? `<li class="is-app"><div class="app-row"><a href="${link(p)}">${esc(p.title)}</a><a class="run" href="${esc(p.app)}" target="_blank" rel="noopener">앱 실행</a></div><a href="${link(p)}" tabindex="-1" aria-hidden="true">${pic}</a></li>`
      : `<li><a href="${link(p)}">${pic}<span class="t">${esc(p.title)}${lock(p)}${cn(p)}</span></a></li>`;
  }).join('')}</ul>`;
}

/* ---------- 첫 화면 ---------- */
let slideTimer;
function home() {
  const of = g => posts.filter(p => board(p.board)?.group === g && !board(p.board).hide && !p.secret).slice(0, 3);
  const three = g => `<div class="three">${of(g).map(p => `<a href="${link(p)}"><div class="cat">${esc(board(p.board).name)}</div><h3>${esc(p.title)}</h3><p>${esc(summary(p))}</p></a>`).join('')}</div>`;
  const first = g => boards.find(b => b.group === g && !b.hide)?.id || '';
  const pics = posts.filter(p => !p.secret && thumb(p) && board(p.board) && !board(p.board).hide).slice(0, 5);
  const recent = posts.filter(p => !p.secret && board(p.board) && !board(p.board).hide).slice(0, 5);
  app.innerHTML = `
  <section class="hero"><div class="wrap">
    <div><div class="eyebrow">차름 — 처음이라는 뜻</div><h1>심승현이 쓰고 만드는 것들을<br>담는 곳입니다.</h1>
    <p>한국경진학교에서 아이들을 가르치고, 인문학과 특수교육에 대해 쓰고, 배움을 돕는 웹앱을 만듭니다.</p></div>
    <div class="slides">${pics.map((p, i) => `<a href="${link(p)}" class="${i ? '' : 'on'}" ${i ? 'tabindex="-1"' : ''}><img ${i ? 'data-' : ''}src="${esc(thumb(p))}" alt="${esc(p.title)}"></a>`).join('')}</div>
  </div></section>
  <section class="block"><div class="wrap"><div class="bh"><h2>이야기</h2><a href="#/${first('이야기')}">전체 보기 →</a></div>${three('이야기')}</div></section>
  <section class="block"><div class="wrap"><div class="bh"><h2>교육</h2><a href="#/${first('교육')}">전체 보기 →</a></div>${three('교육')}</div></section>
  <section class="block"><div class="wrap"><div class="bh"><h2>책</h2><a href="#/books">전체 보기 →</a></div>
    <div class="books">${books.slice(0, 2).map(bookCard).join('')}
    </div></div></section>
  <section class="block"><div class="wrap"><div class="bh"><h2>자료실</h2></div><div class="strip">
    <a href="#/webapp">학습용 웹앱 <span>→</span></a><a href="#/store">자료 창고 <span>→</span></a><a href="${OLD}consultation" target="_blank" rel="noopener">특수교육 상담실 <span>→</span></a></div></div></section>
  <section class="block" style="border:0"><div class="wrap two">
    <div><h2>최근 글</h2><ul>${recent.map(p => `<li><a href="${link(p)}">${esc(p.title)}</a><span>${short(p.at)}</span></li>`).join('')}</ul></div>
    <div><h2>최근 댓글</h2>${comments.length ? `<ul>${comments.slice(-5).reverse().filter(c => post(c.post)).map(c => `<li><a href="${link(post(c.post))}">${esc(c.text)}</a><span>${esc(c.name)}</span></li>`).join('')}</ul>` : '<p class="none" style="padding:10px 0;text-align:left">아직 댓글이 없습니다.</p>'}</div>
  </div></section>`;
  const s = $$('.slides a'); let i = 0;
  if (s.length > 1) slideTimer = setInterval(() => {
    s[i].classList.remove('on'); s[i].tabIndex = -1; i = (i + 1) % s.length;
    const im = $('img[data-src]', s[i]); if (im) { im.src = im.dataset.src; im.removeAttribute('data-src'); }
    s[i].classList.add('on'); s[i].tabIndex = 0;
  }, 9000);
}

/* ---------- 게시판 ---------- */
function boardView(b, cat = '') {
  const mine = posts.filter(p => p.board === b.id), cats = [...new Set([...(b.cats || []), ...mine.map(p => p.cat).filter(Boolean)])];
  const list = cat ? mine.filter(p => p.cat === cat) : mine;
  app.innerHTML = `<div class="wrap page"><div class="ptitle"><h1>${esc(b.name)}${b.count ? `<small>지금 홈의 공개 글 ${b.count}개를 옮길 자리입니다.</small>` : ''}</h1><a class="btn main" href="#/write?b=${esc(b.id)}">글쓰기</a></div>
  ${cats.length ? `<div class="cats"><button class="${cat ? '' : 'on'}" data-c="">전체</button>${cats.map(c => `<button class="${c === cat ? 'on' : ''}" data-c="${esc(c)}">${esc(c)}</button>`).join('')}</div>` : ''}
  ${b.type === 'gallery' ? gridList(list) : tableList(list)}</div>`;
  $$('.cats button').forEach(x => x.onclick = () => boardView(b, x.dataset.c));
}
function findView(q) {
  const k = q.toLowerCase(), hit = posts.filter(p => (p.title + ' ' + (p.html ? plain(p.html) : '')).toLowerCase().includes(k));
  const inBooks = books.filter(b => [b.title, b.sub, b.intro].join(' ').toLowerCase().includes(k));
  app.innerHTML = `<div class="wrap page"><div class="ptitle"><h1>“${esc(q)}” 찾기<small>${hit.length + inBooks.length}개를 찾았습니다.</small></h1></div>${inBooks.length ? `<div class="books" style="margin-bottom:34px">${inBooks.map(bookCard).join('')}</div>` : ''}${hit.length || !inBooks.length ? tableList(hit, true) : ''}</div>`;
}

/* ---------- 글 보기 ---------- */
let fontStep = +(localStorage.getItem('charum_font_step') || 0);
const setFont = () => document.documentElement.style.setProperty('--body-size', 16.5 + fontStep * 1.5 + 'px');
setFont();
async function postView(p) {
  const b = board(p.board), sib = posts.filter(x => x.board === p.board), i = sib.indexOf(p), cs = comments.filter(c => c.post === p.id);
  const meta = [p.at && day(p.at), p.by && `<b>${esc(p.by)}</b>${josa(p.by)} 쓰다`].filter(Boolean).join(' · ');
  app.innerHTML = `<div class="wrap page"><article class="post">
    <a class="crumb" href="#/${esc(p.board)}">${esc(b?.name || '')}${p.cat ? ' · ' + esc(p.cat) : ''}</a>
    <h1>${esc(p.title)}${lock(p)}</h1>
    <div class="meta"><span>${meta}</span><span class="size" role="group" aria-label="글자 크기"><button data-f="-1" title="글자 작게">가−</button><button data-f="1" title="글자 크게">가+</button></span></div>
    ${p.app ? `<p class="run-big"><a class="run" href="${esc(p.app)}" target="_blank" rel="noopener">앱 실행</a></p>` : ''}
    <div class="post-body${p.raw || p.manual ? ' raw' : ''}" id="body"></div>
    ${p.board === 'webapp' && books.length ? `<p class="mybook">이 앱을 만든 사람의 책 ${books.map(k => `<a href="#/books/${esc(k.id)}">${esc(k.title)}</a>`).join('')}</p>` : ''}
    ${p.files?.length ? `<div class="files">${p.files.map((f, n) => `<div><a href="#" data-dl="${n}">${esc(f.name)}</a> ${size(f.size)}</div>`).join('')}</div>` : ''}
    <div class="tools"><div>${sib[i - 1] ? `<a class="btn" href="${link(sib[i - 1])}">다음 글</a>` : ''}${sib[i + 1] ? `<a class="btn" href="${link(sib[i + 1])}">이전 글</a>` : ''}<a class="btn" href="#/${esc(p.board)}">목록</a></div>
    ${p.seed ? '' : `<div><a class="btn" href="#/write?id=${esc(p.id)}">고치기</a><button class="btn del" id="del">지우기</button></div>`}</div>
    <section class="cmts"><h2>댓글 ${cs.length || ''}</h2>
      ${cs.map(c => `<div class="cmt"><b>${esc(c.name)}</b><time>${day(c.at)}</time><button data-cd="${esc(c.id)}">지우기</button><p>${esc(c.text)}</p></div>`).join('')}
      <form class="cform" id="cf"><input class="in" id="cn" placeholder="이름" maxlength="20" required aria-label="이름"><textarea class="in" id="ct" placeholder="댓글을 남겨 주세요" maxlength="2000" required aria-label="댓글"></textarea><button class="btn main">올리기</button></form>
    </section></article></div>`;
  const body = $('#body');
  if (p.html != null) body.innerHTML = clean(p.html);
  else if (p.manual) fetch(p.manual).then(r => r.ok ? r.text() : Promise.reject()).then(t => { if (body.isConnected) body.innerHTML = clean(t); }).catch(() => body.innerHTML = `<p>설명서를 불러오지 못했습니다. <a href="${p.old}" target="_blank" rel="noopener">지금 홈에서 보기</a></p>`);
  else body.innerHTML = `<p>아직 본문을 옮기지 않은 글입니다. <a href="${p.old}" target="_blank" rel="noopener">지금 홈에서 보기</a></p>`;
  const lim = () => { $('[data-f="-1"]').disabled = fontStep <= -1; $('[data-f="1"]').disabled = fontStep >= 4; }; lim();
  $$('[data-f]').forEach(x => x.onclick = () => { fontStep = Math.max(-1, Math.min(4, fontStep + +x.dataset.f)); localStorage.setItem('charum_font_step', fontStep); setFont(); lim(); });
  $$('[data-dl]').forEach(x => x.onclick = e => { e.preventDefault(); const f = p.files[x.dataset.dl], a = document.createElement('a'); a.href = URL.createObjectURL(f.blob); a.download = f.name; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 5000); });
  if ($('#del')) $('#del').onclick = async () => { if (!confirm(`"${p.title}" 글을 지울까요?`)) return; await store.del('posts', p.id); await load(); location.hash = '#/' + p.board; };
  $$('[data-cd]').forEach(x => x.onclick = async () => { if (!confirm('이 댓글을 지울까요?')) return; await store.del('comments', x.dataset.cd); await load(); postView(post(p.id)); });
  $('#cf').onsubmit = async e => {
    e.preventDefault(); const name = $('#cn').value.trim(), text = $('#ct').value.trim(); if (!name || !text) return;
    await store.put('comments', { id: 'c' + Date.now(), post: p.id, name, text, at: Date.now() }); await load(); postView(post(p.id));
  };
}

/* ---------- 책 ---------- */
const book = id => books.find(b => b.id === id);
const saveBooks = () => store.put('meta', { id: 'books', list: books });
const cover = b => `<span class="cover">${b.cover ? `<img src="${esc(b.cover)}" alt="${esc(b.title)} 표지">` : esc(b.title)}</span>`;
const bookCard = b => `<a class="book" href="#/books/${esc(b.id)}">${cover(b)}<span><strong>${esc(b.title)}</strong>${b.sub ? `<span class="s">${esc(b.sub)}</span>` : ''}</span></a>`;
function booksView() {
  app.innerHTML = `<div class="wrap page"><div class="ptitle"><h1>책</h1><a class="btn" href="${OLD}charumpublisher" target="_blank" rel="noopener">출판사 소개</a></div>${books.length ? `<div class="books">${books.map(bookCard).join('')}</div>` : '<p class="none">아직 책이 없습니다.</p>'}</div>`;
}
async function bookView(b) {
  const pages = (await store.get('meta', 'pages-' + b.id))?.list || [], links = (b.links || []).filter(l => l.url);
  app.innerHTML = `<div class="wrap page"><article class="bookpage"><div>${cover(b)}${pages.length ? '<button class="btn" id="b-see">미리보기</button>' : ''}</div><div>
    <a class="crumb" href="#/books">책</a><h1>${esc(b.title)}</h1>${b.sub ? `<p class="s">${esc(b.sub)}</p>` : ''}${b.info ? `<p class="i">${esc(b.info)}</p>` : ''}
    <div class="post-body">${(b.intro || '').split(/\n\s*\n/).filter(t => t.trim()).map(t => `<p>${esc(t.trim()).replace(/\n/g, '<br>')}</p>`).join('')}</div>
    ${links.length ? `<div class="buy"><h2>사는 곳</h2>${links.map(l => `<a class="btn" href="${esc(l.url)}" target="_blank" rel="noopener">${esc(l.name)}</a>`).join('')}</div>` : ''}
    ${b.cover && links.length && b.intro ? '' : `<p class="todo">아직 비어 있는 것: ${[!b.cover && '표지', !b.intro && '소개', !links.length && '서점 주소', !pages.length && '미리보기'].filter(Boolean).join(', ')}</p>`}
    <p class="edit"><a class="btn sm" href="#/book-edit/${esc(b.id)}">책 고치기</a></p></div></article></div>`;
  if (pages.length) $('#b-see').onclick = () => flip(pages, b.title);
}
/* 책장 넘겨 보기: 표지는 한 면, 안쪽은 두 면씩. 좁은 화면은 한 면씩 */
function flip(pages, title) {
  const one = matchMedia('(max-width:768px)').matches, spreads = [];
  if (one) pages.forEach(p => spreads.push([p])); else { spreads.push([pages[0]]); for (let i = 1; i < pages.length; i += 2) spreads.push(pages.slice(i, i + 2)); }
  const d = document.createElement('dialog'); d.className = 'flip'; d.setAttribute('aria-label', title + ' 미리보기');
  d.innerHTML = '<div class="sheet"></div><div class="fbar"><button data-m="-1">이전</button><span aria-live="polite"></span><button data-m="1">다음</button><button data-x>닫기</button></div>';
  let at = 0, x0 = null; const sheet = $('.sheet', d);
  const show = n => { at = Math.max(0, Math.min(spreads.length - 1, n)); sheet.className = 'sheet' + (spreads[at].length === 2 ? ' two-up' : ''); sheet.innerHTML = spreads[at].map(u => `<img src="${esc(u)}" alt="" draggable="false">`).join(''); $('span', d).textContent = `${at + 1} / ${spreads.length}`; $('[data-m="-1"]', d).disabled = !at; $('[data-m="1"]', d).disabled = at === spreads.length - 1; };
  $$('[data-m]', d).forEach(b => b.onclick = () => show(at + +b.dataset.m)); $('[data-x]', d).onclick = () => d.close();
  d.onkeydown = e => { const m = { ArrowLeft: -1, ArrowRight: 1 }[e.key]; if (m) { e.preventDefault(); show(at + m); } };
  sheet.onclick = e => { if (matchMedia('(hover:hover)').matches) show(at + (e.clientX < innerWidth / 2 ? -1 : 1)); };
  d.ontouchstart = e => { x0 = e.touches.length === 1 && !(visualViewport?.scale > 1.05) ? e.touches[0].clientX : null; };
  d.ontouchend = e => { if (x0 == null) return; const m = e.changedTouches[0].clientX - x0; if (Math.abs(m) > 45) show(at + (m < 0 ? 1 : -1)); x0 = null; };
  d.onclose = () => d.remove(); document.body.append(d); show(0); d.showModal();
}
async function bookEdit(b) {
  const isNew = !b; b = b ? { ...b } : { id: 'k' + Date.now(), title: '', links: [] };
  let pages = isNew ? [] : (await store.get('meta', 'pages-' + b.id))?.list || [];
  const shops = ['교보문고', '알라딘', '예스24'], etc = (b.links || []).find(l => !shops.includes(l.name)) || {}, url = n => (b.links || []).find(l => l.name === n)?.url || '';
  app.innerHTML = `<div class="wrap page"><form class="bform" id="bf"><h1>${isNew ? '책 더하기' : '책 고치기'}</h1>
    <label>제목<input class="in" id="k-title" value="${esc(b.title)}" maxlength="100" required></label>
    <label>작은 제목<input class="in" id="k-sub" value="${esc(b.sub || '')}" maxlength="150"></label>
    <label>펴낸 정보<input class="in" id="k-info" value="${esc(b.info || '')}" maxlength="150" placeholder="지은이, 펴낸 날, 쪽수, 값"></label>
    <label>소개<textarea class="in" id="k-intro" rows="8">${esc(b.intro || '')}</textarea></label>
    <div class="f"><b>표지</b><div id="k-cover"></div><button type="button" class="btn sm" id="c-pick">표지 고르기</button><input type="file" id="c-file" accept="image/*" hidden></div>
    <div class="f"><b>미리보기</b><p>표지부터 차례대로 보여 줄 쪽 그림을 한꺼번에 고르면 파일 이름 순서로 들어갑니다.</p><div class="pgs" id="k-pages"></div><button type="button" class="btn sm" id="p-pick">쪽 그림 더하기</button><input type="file" id="p-file" accept="image/*" multiple hidden></div>
    <div class="f"><b>서점 주소</b><p>넣은 서점만 책 화면에 단추로 나옵니다.</p>${shops.map((n, i) => `<label class="row"><span>${n}</span><input class="in" type="url" id="s-${i}" value="${esc(url(n))}" placeholder="https://"></label>`).join('')}
    <div class="row"><input class="in" id="e-name" value="${esc(etc.name || '')}" placeholder="다른 곳" aria-label="다른 서점 이름" maxlength="20"><input class="in" type="url" id="e-url" value="${esc(etc.url || '')}" placeholder="https://" aria-label="다른 서점 주소"></div></div>
    <div class="tools"><div><button class="btn main">저장</button><a class="btn" href="${isNew ? '#/admin' : '#/books/' + esc(b.id)}">그만두기</a></div></div></form></div>`;
  const draw = () => {
    $('#k-cover').innerHTML = b.cover ? `<img src="${esc(b.cover)}" alt="표지" style="height:136px;display:block;margin-bottom:8px">` : '';
    $('#k-pages').innerHTML = pages.map((u, i) => `<span><img src="${esc(u)}" alt="${i + 1}번째 쪽"><button type="button" data-l="${i}" ${i ? '' : 'disabled'}>앞으로</button><button type="button" data-x="${i}">빼기</button></span>`).join('');
    $$('#k-pages [data-l]').forEach(x => x.onclick = () => { const i = +x.dataset.l; [pages[i - 1], pages[i]] = [pages[i], pages[i - 1]]; draw(); });
    $$('#k-pages [data-x]').forEach(x => x.onclick = () => { pages.splice(+x.dataset.x, 1); draw(); });
  }; draw();
  const take = async (list, max) => { const ok = [], bad = []; for (const f of list) { const u = await E.shrinkPhoto(f, max).catch(() => null); u ? ok.push(u) : bad.push(f.name); } if (bad.length) alert('이 브라우저가 열지 못하는 그림입니다.\n' + bad.join('\n')); return ok; };
  $('#c-pick').onclick = () => $('#c-file').click(); $('#p-pick').onclick = () => $('#p-file').click();
  $('#c-file').onchange = async e => { const [u] = await take([...e.target.files], 900); if (u) b.cover = u; e.target.value = ''; draw(); };
  $('#p-file').onchange = async e => { const l = [...e.target.files].sort((a, c) => a.name.localeCompare(c.name, 'ko', { numeric: true })); e.target.value = ''; pages.push(...await take(l, 1600)); draw(); };
  $('#bf').onsubmit = async e => {
    e.preventDefault(); const v = id => $('#' + id).value.trim(); if (!v('k-title')) return $('#k-title').focus();
    const links = [...shops.map((n, i) => ({ name: n, url: v('s-' + i) })), { name: v('e-name') || '다른 서점', url: v('e-url') }].filter(l => l.url);
    if (links.some(l => !/^https?:\/\//i.test(l.url))) return alert('서점 주소는 https://로 시작해야 합니다.');
    Object.assign(b, { title: v('k-title'), sub: v('k-sub'), info: v('k-info'), intro: v('k-intro'), links });
    const i = books.findIndex(x => x.id === b.id); i < 0 ? books.push(b) : books[i] = b;
    try { await store.put('meta', { id: 'pages-' + b.id, list: pages }); await saveBooks(); } catch (_) { return alert('저장하지 못했습니다. 브라우저의 저장 공간이 모자랄 수 있습니다.'); }
    location.hash = '#/books/' + b.id;
  };
}

/* ---------- 글쓰기 ---------- */
const I = {
  ul: '<path d="M9 6h11M9 12h11M9 18h11"/><circle cx="4.5" cy="6" r="1"/><circle cx="4.5" cy="12" r="1"/><circle cx="4.5" cy="18" r="1"/>',
  ol: '<path d="M10 6h10M10 12h10M10 18h10M4 4.5l1.5-.8V8M3.6 14.2c.2-1.6 2.6-1.5 2.4 0-.1.9-2.4 2.2-2.4 2.8H6"/>',
  left: '<path d="M4 6h16M4 12h10M4 18h13"/>', center: '<path d="M4 6h16M7 12h10M5.500 18h13"/>', right: '<path d="M4 6h16M10 12h10M7 18h13"/>',
  quote: '<path d="M5 5v14M10 8h10M10 12h10M10 16h7"/>',
  link: '<path d="M10 14a4 4 0 0 0 6 .4l3-3a4 4 0 0 0-5.700-5.700l-1.500 1.500M14 10a4 4 0 0 0-6-.4l-3 3a4 4 0 0 0 5.700 5.700l1.500-1.500"/>',
  table: '<path d="M4 5h16v14H4zM4 10h16M4 14.500h16M10 5v14"/>', hr: '<path d="M4 12h16"/>',
  undo: '<path d="M8 5L4 9l4 4M4 9h10a5 5 0 0 1 0 10h-3"/>', redo: '<path d="M16 5l4 4-4 4M20 9H10a5 5 0 0 0 0 10h3"/>',
};
const ic = k => `<svg viewBox="0 0 24 24" aria-hidden="true">${I[k]}</svg>`;
let ed = null, leave = null;

async function writeView(q) {
  const old = q.get('id') ? post(q.get('id')) : null, draftId = 'draft-' + (old ? old.id : 'new');
  let cur = old ? { ...old, files: [...(old.files || [])] } : { board: q.get('b') || boards.find(b => !b.hide).id, title: '', html: '', cat: '', app: '', files: [], secret: false, raw: false };
  const draft = await store.get('meta', draftId);
  const hold = draft && (draft.v.title || draft.v.html) ? draft : null;

  app.innerHTML = `<div class="wrap page"><div class="writer">
    <div class="note" id="dn" ${hold ? '' : 'hidden'}><span>쓰다 만 글이 있습니다. ${hold ? `“${esc(hold.v.title || '제목 없음')}” · ${new Date(hold.at).toLocaleString('ko-KR', { month: 'long', day: 'numeric', hour: 'numeric', minute: '2-digit' })}` : ''}</span><span><button class="btn sm main" id="d-go">이어 쓰기</button> <button class="btn sm" id="d-no">버리기</button></span></div>
    <div class="wrow">
      <select class="in" id="w-board" aria-label="게시판">${[...new Set(boards.map(b => b.group))].map(g => `<optgroup label="${esc(g)}">${boards.filter(b => b.group === g).map(b => `<option value="${esc(b.id)}">${esc(b.name)}</option>`).join('')}</optgroup>`).join('')}</select>
      <input class="in" id="w-cat" list="catl" placeholder="분류(없어도 됩니다)" aria-label="분류" style="width:170px"><datalist id="catl"></datalist>
      <label><input type="checkbox" id="w-secret"> 비공개</label>
    </div>
    <div class="wrow" id="w-appr"><input class="in" id="w-app" placeholder="앱 주소 (https://로 시작)" aria-label="앱 주소" style="flex:1"></div>
    <input id="w-title" placeholder="제목" maxlength="150" aria-label="제목">
    <div class="bar" id="bar" role="toolbar" aria-label="글 꾸미기"></div>
    <div class="bar sub" id="sub" hidden></div>
    <div class="paper" id="paper"></div>
    <textarea id="w-src" hidden spellcheck="false" aria-label="소스"></textarea>
    <div id="w-files"></div>
    <div class="wend"><span class="st" id="st"></span><div><button class="btn" id="w-pre">미리 보기</button><button class="btn main" id="w-ok">${old ? '고친 글 올리기' : '올리기'}</button></div></div>
    <input type="file" id="f-img" accept="image/*" multiple hidden><input type="file" id="f-any" multiple hidden>
  </div></div>`;

  let src = false, dirty = false, timer;
  const paper = $('#paper'), srcBox = $('#w-src'), bar = $('#bar'), sub = $('#sub');
  const html = () => src ? srcBox.value : (ed.isEmpty ? '' : ed.getHTML());
  const read = () => ({ ...cur, board: $('#w-board').value, cat: $('#w-cat').value.trim(), secret: $('#w-secret').checked, app: $('#w-board').value === 'webapp' ? $('#w-app').value.trim() : '', title: $('#w-title').value.trim(), html: html(), raw: src });
  const saveDraft = async () => { clearTimeout(timer); if (!dirty) return; const v = read(); try { await store.put('meta', { id: draftId, v, at: Date.now() }); dirty = false; if ($('#st')) $('#st').textContent = '임시 저장했습니다 ' + new Date().toLocaleTimeString('ko-KR', { hour: 'numeric', minute: '2-digit' }); } catch (e) { $('#st').textContent = '임시 저장을 하지 못했습니다. 저장 공간을 확인해 주세요.'; } };
  const touch = () => { dirty = true; clearTimeout(timer); timer = setTimeout(saveDraft, 900); };
  leave = saveDraft;

  function fields() {
    $('#w-board').value = cur.board; $('#w-cat').value = cur.cat || ''; $('#w-secret').checked = !!cur.secret; $('#w-app').value = cur.app || ''; $('#w-title').value = cur.title; cats(); files();
  }
  function cats() { const b = board($('#w-board').value); $('#catl').innerHTML = [...new Set([...(b?.cats || []), ...posts.filter(p => p.board === b?.id && p.cat).map(p => p.cat)])].map(c => `<option value="${esc(c)}">`).join(''); $('#w-appr').hidden = $('#w-board').value !== 'webapp'; }
  function files() {
    $('#w-files').innerHTML = cur.files.map((f, i) => `<div class="wfile"><span>${esc(f.name)}</span><span style="color:var(--ink-soft)">${size(f.size)}${f.size > 25 * 1048576 ? ' · 25MB가 넘어 새 홈에는 따로 두어야 합니다' : ''}</span><button data-x="${i}">빼기</button></div>`).join('');
    $$('#w-files [data-x]').forEach(x => x.onclick = () => { cur.files.splice(+x.dataset.x, 1); files(); touch(); });
  }
  async function photos(list, pos) {
    const bad = [];
    for (const f of list) {
      const u = await E.shrinkPhoto(f).catch(() => null);
      if (!u) { bad.push(f.name); continue; }
      const node = { type: 'image', attrs: { src: u, alt: f.name.replace(/\.\w+$/, '') } };
      if (pos != null) { ed.chain().insertContentAt(pos, node).run(); pos = null; } else ed.chain().focus().insertContent(node).run();
      ed.commands.setTextSelection(ed.state.selection.to); ed.commands.createParagraphNear();
    }
    if (bad.length) alert('이 브라우저가 열지 못하는 사진입니다.\n' + bad.join('\n') + '\n\n아이폰 사진(HEIC)이면 JPG로 바꾸어 넣어 주세요.');
  }
  function start() {
    ed?.destroy(); paper.innerHTML = '';
    ed = E.createEditor({ element: paper, content: src ? '' : cur.html, placeholder: '여기에 글을 씁니다. 사진은 끌어다 놓거나 붙여 넣어도 됩니다.', onUpdate: touch, onSelection: paint, onPhotos: photos });
    srcBox.value = src ? cur.html : ''; srcBox.hidden = !src; paper.hidden = src; paint(ed);
  }

  const c = () => ed.chain().focus();
  const T = [
    ['sel'], ['굵게', '<b>가</b>', () => c().toggleBold().run(), () => ed.isActive('bold')], ['기울임', '<i>가</i>', () => c().toggleItalic().run(), () => ed.isActive('italic')], ['밑줄', '<u>가</u>', () => c().toggleUnderline().run(), () => ed.isActive('underline')],
    ...[['검정', null, '#232220'], ['빨강', '#B4432E'], ['초록', '#2F6E5D'], ['파랑', '#2B5C94']].map(([n, v, s]) => [n + ' 글자', `<span class="dot" style="background:${s || v}"></span>`, () => v ? c().setColor(v).run() : c().unsetColor().run(), () => !!v && ed.isActive('textStyle', { color: v })]), ['|'],
    ...['left', 'center', 'right'].map((a, i) => [['왼쪽', '가운데', '오른쪽'][i] + ' 맞춤', ic(a), () => c().setTextAlign(a).run(), () => a !== 'left' && ed.isActive({ textAlign: a })]),
    ['점 목록', ic('ul'), () => c().toggleBulletList().run(), () => ed.isActive('bulletList')], ['번호 목록', ic('ol'), () => c().toggleOrderedList().run(), () => ed.isActive('orderedList')], ['인용', ic('quote'), () => c().toggleBlockquote().run(), () => ed.isActive('blockquote')], ['|'],
    ['링크', ic('link'), addLink, () => ed.isActive('link')], ['사진 넣기', '사진', () => $('#f-img').click()], ['파일 붙이기', '파일', () => $('#f-any').click()], ['유튜브 넣기', '동영상', addVideo],
    ['표 넣기', ic('table'), () => c().insertTable({ rows: 3, cols: 3, withHeaderRow: true }).run(), () => ed.isActive('table')], ['가로줄', ic('hr'), () => c().setHorizontalRule().run()], ['|'],
    ['되돌리기', ic('undo'), () => c().undo().run()], ['다시 하기', ic('redo'), () => c().redo().run()], ['소스로 쓰기', '소스', toggleSrc, () => src],
  ];
  bar.innerHTML = T.map(([n, h], i) => n === '|' ? '<i class="sep"></i>' : n === 'sel' ? '<select id="w-h" aria-label="글 크기"><option value="p">본문</option><option value="2">큰 제목</option><option value="3">작은 제목</option></select>' : `<button type="button" data-i="${i}" title="${n}" aria-label="${n}">${h}</button>`).join('');
  $$('button', bar).forEach(x => { x.onmousedown = e => e.preventDefault(); x.onclick = () => { const t = T[x.dataset.i]; if (src && t[2] !== toggleSrc && t[0] !== '파일 붙이기') return; t[2](); }; });
  $('#w-h').onchange = e => { const v = e.target.value; v === 'p' ? c().setParagraph().run() : c().setHeading({ level: +v }).run(); };

  let subKind = '';
  function paint(x) {
    if (!x || !bar.isConnected) return; ed = x;
    $$('button', bar).forEach(b => { const f = T[b.dataset.i][3], on = !!(f && f()); b.classList.toggle('on', on); if (f) b.setAttribute('aria-pressed', on); b.disabled = src && T[b.dataset.i][2] !== toggleSrc && T[b.dataset.i][0] !== '파일 붙이기'; b.style.opacity = b.disabled ? .35 : ''; });
    $('#w-h').value = ed.isActive('heading', { level: 2 }) ? '2' : ed.isActive('heading', { level: 3 }) ? '3' : 'p';
    const k = src ? '' : ed.isActive('image') ? 'img' : ed.isActive('table') ? 'tbl' : '';
    if (k === subKind) return; subKind = k; sub.hidden = !k;
    const set = k === 'img' ? [['작게', () => c().updateAttributes('image', { size: 'small' }).run()], ['보통', () => c().updateAttributes('image', { size: 'mid' }).run()], ['꽉 차게', () => c().updateAttributes('image', { size: 'full' }).run()], ['사진 설명', () => { const t = prompt('사진을 볼 수 없는 분께 읽어 줄 설명입니다.', ed.getAttributes('image').alt || ''); if (t != null) c().updateAttributes('image', { alt: t }).run(); }], ['사진 빼기', () => c().deleteSelection().run()]]
      : k === 'tbl' ? [['줄 더하기', () => c().addRowAfter().run()], ['줄 빼기', () => c().deleteRow().run()], ['칸 더하기', () => c().addColumnAfter().run()], ['칸 빼기', () => c().deleteColumn().run()], ['합치기·나누기', () => c().mergeOrSplit().run()], ['표 지우기', () => c().deleteTable().run()]] : [];
    sub.innerHTML = set.map(([n], i) => `<button type="button" data-s="${i}">${n}</button>`).join('');
    $$('button', sub).forEach(b => { b.onmousedown = e => e.preventDefault(); b.onclick = () => set[b.dataset.s][1](); });
  }
  function addLink() {
    const now = ed.getAttributes('link').href || ''; let u = prompt('이을 주소를 넣어 주세요. 비우면 링크를 없앱니다.', now); if (u == null) return; u = u.trim();
    if (!u) return void c().extendMarkRange('link').unsetLink().run();
    if (!/^(https?:|mailto:|tel:)/i.test(u)) u = 'https://' + u;
    ed.state.selection.empty && !now ? c().insertContent([{ type: 'text', text: u, marks: [{ type: 'link', attrs: { href: u } }] }, { type: 'text', text: ' ' }]).run() : c().extendMarkRange('link').setLink({ href: u }).run();
  }
  function addVideo() { const u = prompt('유튜브 주소를 넣어 주세요.'); if (!u) return; const s = E.youtubeEmbed(u); if (!s) return alert('유튜브 주소가 아닙니다.'); c().insertContent({ type: 'video', attrs: { src: s } }).run(); }
  function toggleSrc() {
    if (!src) { cur.html = html(); src = true; }
    else { if (E.losesStyle(srcBox.value) && !confirm('이 글에는 보통 화면에서 다룰 수 없는 꾸밈이 있습니다.\n바꾸면 그 꾸밈이 사라집니다. 그래도 바꿀까요?')) return; cur.html = srcBox.value; src = false; }
    start(); touch();
  }

  $('#w-board').onchange = () => { cats(); touch(); };
  for (const id of ['w-cat', 'w-app', 'w-title', 'w-src']) $('#' + id).addEventListener('input', touch);
  $('#w-secret').onchange = touch;
  $('#w-title').onkeydown = e => { if (e.key === 'Enter' && !e.isComposing) { e.preventDefault(); src ? srcBox.focus() : ed.commands.focus('start'); } };
  $('#f-img').onchange = e => { photos([...e.target.files]); e.target.value = ''; };
  $('#f-any').onchange = e => { for (const f of e.target.files) cur.files.push({ name: f.name, size: f.size, blob: f }); e.target.value = ''; files(); touch(); };
  $('#d-go').onclick = () => { cur = { ...cur, ...hold.v }; src = !!cur.raw; fields(); start(); $('#dn').hidden = true; };
  $('#d-no').onclick = async () => { await store.del('meta', draftId); $('#dn').hidden = true; };
  $('#w-pre').onclick = () => {
    const v = read(), w = window.open('', '_blank'); if (!w) return alert('미리 보기 창이 막혔습니다. 팝업을 허용해 주세요.');
    w.document.write(`<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>미리 보기</title>${$$('link[rel=stylesheet]').map(l => `<link rel="stylesheet" href="${l.href}">`).join('')}</head><body><div class="beta"><div class="wrap">미리 보기입니다. 아직 올리지 않았습니다.</div></div><div class="wrap page"><article class="post"><h1>${esc(v.title || '제목 없음')}</h1><div class="post-body${v.raw ? ' raw' : ''}">${clean(v.html)}</div></article></div></body></html>`); w.document.close();
  };
  $('#w-ok').onclick = async () => {
    const v = read();
    if (!v.title) { alert('제목을 넣어 주세요.'); return $('#w-title').focus(); }
    if (!plain(v.html) && !/<(img|iframe|table)/i.test(v.html) && !v.files.length) return alert('글이 비어 있습니다.');
    if (v.app && !/^https:\/\//.test(v.app)) { alert('앱 주소는 https://로 시작해야 합니다.'); return $('#w-app').focus(); }
    const now = Date.now(), p = { ...v, id: old ? old.id : 'n' + now, by: v.by || me, at: old ? old.at : now, edited: old ? now : 0 };
    clearTimeout(timer); dirty = false;
    try { await store.put('posts', p); } catch (e) { dirty = true; return alert('저장하지 못했습니다. 브라우저의 저장 공간이 모자랄 수 있습니다. 글은 화면에 그대로 있습니다.'); }
    await store.del('meta', draftId); leave = null; await load(); location.hash = link(p);
  };
  src = !!cur.raw; fields(); start(); if (!old) $('#w-title').focus();
}

/* ---------- 관리 ---------- */
function adminView() {
  const saveBoards = async () => { await store.put('meta', { id: 'boards', list: boards }); menu(); };
  const mine = posts.filter(p => !p.seed);
  app.innerHTML = `<div class="wrap page"><div class="ptitle"><h1>관리</h1><a class="btn main" href="#/write">글쓰기</a></div><div class="adm">
  <section><h2>게시판</h2><p>이름을 고치고, 순서를 바꾸고, 잠시 숨길 수 있습니다.</p><table><tbody>${boards.map((b, i) => `<tr>
    <td><input class="in" data-n="${i}" value="${esc(b.name)}" aria-label="게시판 이름"></td><td style="width:110px"><input class="in" data-g="${i}" value="${esc(b.group)}" aria-label="메뉴 묶음"></td>
    <td style="width:120px"><select class="in" data-t="${i}" aria-label="모양"><option value="list">목록형</option><option value="gallery" ${b.type === 'gallery' ? 'selected' : ''}>그림형</option></select></td>
    <td><button class="btn sm" data-u="${i}" ${i ? '' : 'disabled'}>위로</button> <button class="btn sm" data-d="${i}" ${i < boards.length - 1 ? '' : 'disabled'}>아래로</button> <button class="btn sm" data-h="${i}">${b.hide ? '보이기' : '숨기기'}</button></td></tr>`).join('')}</tbody></table>
    <p style="margin-top:14px"><button class="btn" id="b-add">게시판 더하기</button></p></section>
  <section><h2>책</h2><p>표지, 소개, 미리보기, 서점 주소를 넣습니다. 맨 앞의 두 권이 첫 화면에 나옵니다.</p><table><tbody>${books.map((b, i) => `<tr><td><a href="#/books/${esc(b.id)}">${esc(b.title)}</a></td><td><button class="btn sm" data-ku="${i}" ${i ? '' : 'disabled'}>위로</button> <a class="btn sm" href="#/book-edit/${esc(b.id)}">고치기</a> <button class="btn sm del" data-kx="${i}">지우기</button></td></tr>`).join('')}</tbody></table><p style="margin-top:14px"><a class="btn" href="#/book-edit">책 더하기</a></p></section>
  <section><h2>글쓴이 이름</h2><p>새로 쓰는 글에 이 이름이 붙습니다.</p><input class="in" id="me" value="${esc(me)}" maxlength="20" aria-label="글쓴이 이름" style="max-width:220px"></section>
  <section><h2>내가 쓴 글 ${mine.length}개</h2>${tableList(mine, true)}</section>
  <section><h2>백업</h2><p>여기서 쓴 글, 사진, 파일, 댓글, 책을 파일 하나로 내려받습니다. 다른 컴퓨터에서 되돌릴 수 있습니다.</p><button class="btn" id="bk">전체 내려받기</button> <button class="btn" id="rs">백업에서 되돌리기</button><input type="file" id="rsf" accept=".json" hidden></section></div></div>`;
  const redo = async () => { await saveBoards(); adminView(); };
  const each = (a, f) => $$(`[data-${a}]`, app).forEach(x => f(x, +x.dataset[a]));
  each('n', (x, i) => x.onchange = () => { if (x.value.trim()) boards[i].name = x.value.trim(); redo(); });
  each('g', (x, i) => x.onchange = () => { if (x.value.trim()) boards[i].group = x.value.trim(); redo(); });
  each('t', (x, i) => x.onchange = () => { boards[i].type = x.value; saveBoards(); });
  each('u', (x, i) => x.onclick = () => { [boards[i - 1], boards[i]] = [boards[i], boards[i - 1]]; redo(); });
  each('d', (x, i) => x.onclick = () => { [boards[i + 1], boards[i]] = [boards[i], boards[i + 1]]; redo(); });
  each('h', (x, i) => x.onclick = () => { boards[i].hide = !boards[i].hide; redo(); });
  each('ku', (x, i) => x.onclick = async () => { [books[i - 1], books[i]] = [books[i], books[i - 1]]; await saveBooks(); adminView(); });
  each('kx', (x, i) => x.onclick = async () => { if (!confirm(`"${books[i].title}" 책을 지울까요?`)) return; const [k] = books.splice(i, 1); await saveBooks(); await store.del('meta', 'pages-' + k.id); adminView(); });
  $('#me').onchange = async e => { const n = e.target.value.trim(); if (n) { await store.put('meta', { id: 'me', name: n }); await load(); } adminView(); };
  $('#b-add').onclick = () => { const n = prompt('새 게시판 이름을 넣어 주세요.'); if (!n?.trim()) return; boards.push({ id: 'b' + Date.now(), group: '이야기', name: n.trim(), type: 'list', cats: [] }); redo(); };
  $('#bk').onclick = async () => {
    const b64 = b => new Promise(ok => { const r = new FileReader(); r.onload = () => ok(r.result); r.readAsDataURL(b); });
    const ps = await Promise.all((await store.all('posts')).map(async p => ({ ...p, files: await Promise.all((p.files || []).map(async f => ({ name: f.name, size: f.size, data: await b64(f.blob) }))) })));
    const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([JSON.stringify({ kind: 'charum-home', v: 1, at: Date.now(), me, boards, posts: ps, comments, books, pages: (await store.all('meta')).filter(m => m.id.startsWith('pages-')) })], { type: 'application/json' }));
    a.download = `charum-home-${short(Date.now()).replace(/\./g, '')}.json`; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 5000);
  };
  $('#rs').onclick = () => $('#rsf').click();
  $('#rsf').onchange = async e => {
    let d; try { d = JSON.parse(await e.target.files[0].text()); } catch (_) {} e.target.value = '';
    if (d?.kind !== 'charum-home') return alert('차름 홈 백업 파일이 아닙니다.');
    if (!confirm(`글 ${d.posts.length}개와 댓글 ${d.comments.length}개를 되돌립니다.\n같은 글은 백업의 내용으로 바뀝니다.`)) return;
    for (const p of d.posts) { p.files = await Promise.all((p.files || []).map(async f => ({ name: f.name, size: f.size, blob: await (await fetch(f.data)).blob() }))); await store.put('posts', p); }
    for (const c of d.comments) await store.put('comments', c);
    await store.put('meta', { id: 'boards', list: d.boards }); if (d.me) await store.put('meta', { id: 'me', name: d.me }); if (d.books) await store.put('meta', { id: 'books', list: d.books }); for (const g of d.pages || []) await store.put('meta', g); await load(); adminView();
  };
}

/* ---------- 길 찾기 ---------- */
let turn = 0;
async function route() {
  const my = ++turn; clearInterval(slideTimer);
  if (leave) { const f = leave; leave = null; await f(); }
  if (my !== turn) return;
  ed?.destroy(); ed = null; $$('dialog.flip').forEach(d => d.close());
  $('#hd').classList.remove('open'); $('#burger').setAttribute('aria-expanded', 'false'); $('#find').hidden = true;
  const [path, qs] = location.hash.slice(2).split('?'), [a, b] = path.split('/').map(decodeURIComponent);
  window.scrollTo(0, 0);
  const g = a === 'books' ? '책' : board(a)?.group; $$('#gnb>ul>li').forEach(x => x.classList.toggle('on', !!g && x.dataset.g === g));
  if (!a) home(); else if (a === 'write') await writeView(new URLSearchParams(qs)); else if (a === 'admin') adminView(); else if (a === 'find') findView(b || '');
  else if (a === 'book-edit') await bookEdit(book(b)); else if (a === 'books' && !b) booksView(); else if (a === 'books' && book(b)) await bookView(book(b));
  else if (b && post(b)) await postView(post(b)); else if (board(a)) boardView(board(a)); else app.innerHTML = '<div class="wrap page"><p class="none">찾는 글이 없습니다. <a href="#/" style="text-decoration:underline">첫 화면으로</a></p></div>';
  document.title = ($('#app h1')?.childNodes[0]?.textContent.trim() || '차름') + ' · 차름 홈 베타';
}
window.addEventListener('hashchange', route);
window.addEventListener('pagehide', () => leave && leave());
load().then(route).catch(() => { app.innerHTML = '<div class="wrap page"><p class="none">이 브라우저에서는 저장 공간을 열 수 없습니다. 사생활 보호 창이 아닌 보통 창에서 열어 주세요.</p></div>'; });
})();
