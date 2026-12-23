// 014 학습 앱 점검: node 014/tools/learn-check.js — 새 그림을 넣거나 낱말·짝(learn-list.py)을 고친 뒤 돌려 봄(5초)
// 다섯 편 × 다섯 단계 × 묶음 × 카드 꼴을 화면에 여러 번 그려 보고 알려 줌:
//   --write 를 붙이면 앱에서 녹음할 말을 뽑아 014/voice-lines-learn.json(목소리 도구용)·014/학습-목소리-목록.txt(읽어 볼 것)를 다시 씀. 안 붙이면 그 목록이 지금 앱과 같은지 봄
//   앱이 하는 말이 모두 목록에 있는지(놀이는 빠르게 돌려 아무 데나 눌러 봄) ·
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
        const LINES = new Set(__voiceLines().flatMap(x => x[1])), hear = t => [].concat(t).forEach(x => { x = dot(x); (LINES.has(x) ? o.said : o.bad)[LINES.has(x) ? x : '목록에 없는 말: ' + x] = 1; }); o.said = {};
        const ba = window._ba = window._ba || bindAsk;
        window.bindAsk = (it, need, prompt) => { hear(prompt); hear(sentence(it)); if (lv === 4) hear(obj(it.obj.w) + ' ' + it.p.hae); need.forEach(n => document.querySelectorAll('#rows .row')[n.row].querySelectorAll('.cardx').forEach(c => hear(n.say(c.dataset.id)))); ba(it, need, prompt); };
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
  /* 놀이: 시간을 줄여 돌리며 아무 데나 누르고, 하는 말을 모음 */
  const play = async bk => {
    const p = await b.newPage(), err = []; p.on('pageerror', x => err.push(x.message));
    await p.route('https://shim-sung-hyun.github.io/web_app/media/**', r => r.abort()); await p.goto('file://' + R + '/014/next-word.html');
    const r = await p.evaluate(async bk => {
      const said = {}, LINES = new Set(__voiceLines().flatMap(x => x[1])), wait = ms => new Promise(r => setTimeout(r, ms)); let ends = 0;
      window.say = (t, d) => { [].concat(t).forEach(x => said[dot(x)] = 1); if (d) setTimeout(d, 1); }; window.flip = () => {}; window.playScene = () => 0;
      const lt = later; window.later = (f, ms) => ms > 7000 ? 0 : lt(f, ms / 60); const ea = endAll; window.endAll = () => { ends++; ea(); };
      Object.assign(opt, { book: bk, lv: 4, show: '0', snd: '0', face: 'both', part: 'all' }); fixOpt(); document.body.classList.remove('setup');
      for (const pl of ['copy', 'care', 'slot', 'sort']) for (const lv of pl === 'slot' ? [2, 3, 4, 5] : [4]) {
        opt.lv = lv; fixOpt(); opt.play = pl; newLesson(); clearTimers(); startPlay(); const e0 = ends;
        for (let t = 0; t < 250 && ends === e0; t++) { const E = [...document.querySelectorAll('#play .cardx, #play .bin, #play button')], e = E[Math.floor(Math.random() * E.length)]; if (e) for (const k of ['pointerdown', 'pointerup']) e.dispatchEvent(new PointerEvent(k, { clientX: 5, clientY: 5 })); await wait(8); } }
      return { ends, bad: Object.keys(said).filter(x => !LINES.has(x)), n: Object.keys(said).length };
    }, bk);
    await p.close(); return [bk, r, err];
  };
  const plays = Promise.all([1, 2, 3, 4, 5].map(play));
  await Promise.all([1, 2, 3, 4].map(worker));
  const said = new Set(out.flatMap(x => Object.keys(x[1].said))), PL = await plays;
  const pg = await b.newPage(); await pg.route('https://shim-sung-hyun.github.io/**', r => r.abort()); await pg.goto('file://' + R + '/014/next-word.html'); const V = await pg.evaluate(() => __voiceLines()); await b.close();
  const all = V.flatMap(x => x[1]), js = JSON.stringify(all, null, 0).replace(/","/g, '",\n"') + '\n', JF = R + '/014/voice-lines-learn.json';
  if (process.argv.includes('--write')) {
    fs.writeFileSync(JF, js);
    fs.writeFileSync(R + '/014/학습-목소리-목록.txt', '014 다음 말 그림판(학습) — 녹음할 말 ' + all.length + '줄. 앱에서 뽑음(node 014/tools/learn-check.js --write), 손으로 고치지 않음\n앱은 이 말만 함. 문장은 통째로 만듦(이어 붙이지 않음).\n' + V.map(([g, L]) => '\n[' + g + ' ' + L.length + ']\n' + L.join('\n') + '\n').join(''));
  }
  const F = new Set(); let n = 0, bad = 0;
  for (const [bk, r, e] of PL) { bad += r.bad.length + e.length; console.log(bk + '편 놀이 · 끝까지 간 판 ' + r.ends + '/7 · 한 말 ' + r.n, r.bad.concat(e).slice(0, 8).join(' | ')); }
  for (const [j, r, e] of out.sort((a, c) => a[0][0] - c[0][0] || a[0][1] - c[0][1])) {
    n += r.n; Object.keys(r.files).forEach(f => F.add(f)); const B = Object.keys(r.bad).concat([...new Set(e)].map(x => '오류 ' + x)); bad += B.length;
    if (r.n) console.log(j[0] + '편 ' + j[1] + '단계', r.n + '문항 · 맞는 자리', Object.values(r.seat).map(s => s.filter(Boolean).join('/')).join(' · '), (r.see ? '· 보고 만들기 ' + r.see + ' ' : '') + (r.opp[1] ? '· 뜻이 맞서는 짝 ' + r.opp.join('/') : ''));
    B.slice(0, 8).forEach(x => console.log('   ✗ ' + x)); const sm = Object.keys(r.small); if (sm.length) console.log('   (말이 모자라 함께 나옴) ' + sm.slice(0, 4).join(' | '));
  }
  console.log('녹음할 말 ' + all.length + '줄 · ' + all.join('').length + '자 · 수업에서 들은 것 ' + said.size + (fs.existsSync(JF) && fs.readFileSync(JF, 'utf8') === js ? ' · 목록 파일과 같음' : ' · ✗ 목록 파일이 낡음: --write 로 다시'));
  { const h = x => require('crypto').createHash('sha1').update(x).digest('hex').slice(0, 16), no = all.filter(x => !fs.existsSync(R + '/media/voice/azure-sunhi-0.92/' + h(x) + '.mp3'));
    console.log('목소리(선희) 없는 말 ' + no.length, no.slice(0, 10).join(' | ')); }
  const miss = [...F].filter(f => !fs.existsSync(R + '/media/' + f));
  console.log(`모두 ${n}문항 · 이상 ${bad} · 쓰는 그림 ${F.size}장 · 없는 파일 ${miss.length}`, miss.slice(0, 10).join(' '));
})();
