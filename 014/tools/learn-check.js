// 014 학습 앱 점검: node 014/tools/learn-check.js — 새 그림을 넣거나 낱말·짝(learn-list.py)을 고친 뒤 돌려 봄(5초)
// 다섯 편 × 다섯 단계 × 묶음 × 카드 꼴을 화면에 여러 번 그려 보고 알려 줌:
//   문장의 '무엇을'과 그림이 다른 것 · 답 카드가 없거나 같은 카드가 둘인 것 · 함께 나오면 안 되는 짝(APART) · 너무 일찍 맞댄 짝(OPP) · 맞는 카드 자리가 쏠렸는지 · 없는 그림 파일
const fs = require('fs'), path = require('path'), { chromium } = require('playwright');
const R = path.resolve(__dirname, '../..');
(async () => {
  const b = await chromium.launch(), jobs = [], out = [];
  for (const bk of [1, 2, 3, 4, 5]) for (const lv of [1, 2, 3, 4, 5]) jobs.push([bk, lv]);
  const worker = async () => {
    const p = await b.newPage({ viewport: { width: 1000, height: 700 } }), err = []; p.on('pageerror', x => err.push(x.message));
    await p.route('https://shim-sung-hyun.github.io/web_app/media/**', r => r.abort());
    await p.goto('file://' + R + '/014/next-word.html');
    for (let j; (j = jobs.shift());) {
      const r = await p.evaluate(([bk, lv]) => {
        const o = { n: 0, bad: {}, files: {}, seat: {}, small: {}, opp: [0, 0] };
        window.say = () => {}; window.later = () => 0; window.preload = () => {}; window.flip = () => {};
        Object.assign(opt, { book: bk, lv, show: '0', snd: '0' });
        const two = (L, a, c, ob) => [a + ' ' + c, c + ' ' + a].some(k => L.includes(k) || (ob && L.includes(k + ':' + ob)));
        for (const g of Object.keys(grps())) { opt.grp = g; if (!grpOk(g)) continue;
          for (const face of ['pic', 'both', 'text']) for (let t = 0; t < (g === 'mix' ? 14 : 9); t++) { opt.face = face; opt.how = ['mix', 'hear', 'see'][t % 3]; opt.rep = t % 4 ? '2' : '1'; opt.part = ['0', '1', 'all'][t % 3]; MIX = {}; newLesson();
            S.items.forEach((it, k) => { S.k = k; if (k) ask(); o.n++;
              const at = bk + '편 ' + g + ' ' + lv + '단계 ' + it.p.hae + ': ', last = [...[...document.querySelectorAll('#rows .row')].pop().querySelectorAll('.cardx')].map(c => c.dataset.id);
              const ans = lv <= 4 ? it.p.id : it.type === 'mim' ? it.p.mim : FORM[it.when], i = last.indexOf(ans), v = look(it), ob = it.obj && it.obj.id;
              if (i < 0 || new Set(last).size !== last.length) o.bad[at + '답 카드가 이상함 ' + last] = 1;
              (o.seat[last.length] = o.seat[last.length] || [0, 0, 0])[i]++;
              if (lv <= 4) { const pool = groupPreds().map(q => q.id).filter(q => q !== ans), free = pool.filter(q => !two(APART, ans, q, ob)), calm = free.filter(q => !two(OPP, ans, q));
                last.filter(x => x !== ans).forEach(x => {
                  if (two(APART, ans, x, ob)) (free.length >= last.length - 1 ? o.bad : o.small)[at + '헷갈리는 짝 ' + x] = 1;
                  if ((lv < 3 || k < 3) && two(OPP, ans, x) && calm.length >= last.length - 1) o.bad[at + '너무 이른 짝 ' + x] = 1; });
                if (lv > 2 && last.length === 3 && free.some(q => two(OPP, ans, q))) { o.opp[1]++; if (last.some(x => two(OPP, ans, x))) o.opp[0]++; } }
              if (it.see) { o.see = (o.see || 0) + 1; if (!it.p.ts && it.who.id !== 'na') o.bad[at + '보고 만들기인데 ' + it.who.w] = 1;
                if ([...document.querySelectorAll('#rows .row')].pop().querySelector('img')) o.bad[at + '보고 만들기 서술어 카드에 그림이 있음'] = 1; if (!document.querySelector('#pic')) o.bad[at + '그림 없음'] = 1; }
              if (k && S.items[k - 1].p === it.p) o.bad[at + '같은 말이 잇달아'] = 1;
              if (ob && it.who && it.who.w === it.obj.w) o.bad[at + it.who.w + ' → ' + it.obj.w] = 1;
              if (ob && it.p.bo) { const a = (it.p.alt || []).find(a => a.img === v.img); if ((a ? a.o || it.p.bo : it.p.bo) !== ob) o.bad[at + ob + ' ≠ ' + v.img] = 1; }
              document.querySelectorAll('#ask img').forEach(m => { const s = m.getAttribute('src'); if (s) o.files[s.split('/media/')[1]] = 1; });
              [pimg(v), ...pframes(v), ...(it.obj ? [it.obj.img] : [])].forEach(f => o.files[f] = 1); }); } }
        return o; }, j);
      out.push([j, r, err.splice(0)]);
    }
  };
  await Promise.all([1, 2, 3, 4].map(worker)); await b.close();
  const F = new Set(); let n = 0, bad = 0;
  for (const [j, r, e] of out.sort((a, c) => a[0][0] - c[0][0] || a[0][1] - c[0][1])) {
    n += r.n; Object.keys(r.files).forEach(f => F.add(f)); const B = Object.keys(r.bad).concat([...new Set(e)].map(x => '오류 ' + x)); bad += B.length;
    if (r.n) console.log(j[0] + '편 ' + j[1] + '단계', r.n + '문항 · 맞는 자리', Object.values(r.seat).map(s => s.filter(Boolean).join('/')).join(' · '), (r.see ? '· 보고 만들기 ' + r.see + ' ' : '') + (r.opp[1] ? '· 뜻이 맞서는 짝 ' + r.opp.join('/') : ''));
    B.slice(0, 8).forEach(x => console.log('   ✗ ' + x)); const sm = Object.keys(r.small); if (sm.length) console.log('   (말이 모자라 함께 나옴) ' + sm.slice(0, 4).join(' | '));
  }
  const miss = [...F].filter(f => !fs.existsSync(R + '/media/' + f));
  console.log(`모두 ${n}문항 · 이상 ${bad} · 쓰는 그림 ${F.size}장 · 없는 파일 ${miss.length}`, miss.slice(0, 10).join(' '));
})();
