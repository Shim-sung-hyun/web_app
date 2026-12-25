#!/usr/bin/env node
/* 식단표에는 있는데 그림이 없는 음식 찾기 (016 오늘 뭐먹?, 2026-12-25 선생님: 하루 50가지씩, 다 찰 때까지)
   node tools/meal-missing.js              그림이 있는 정도와, 그림 없는 음식(많이 나온 차례). 이미 부탁한 것(next.json)은 뺌
   node tools/meal-missing.js --top 150    몇 가지까지 보일지
   node tools/meal-missing.js --try '정규식' [--try …]   그 규칙을 맨 위에 넣으면 어떤 이름이 걸리는지
   node tools/meal-missing.js --fetch 특수학교 40 20261214   그 갈래 학교를 그만큼 골라 그 주(월요일) 급식을 나이스에서 받아 모음(초등학교·중학교·고등학교·특수학교)
   모은 이름은 media/meal/menu-names.json {음식 이름: 몇 번} — 학교 이름은 적지 않음. NODE_USE_ENV_PROXY=1이 있어야 나이스에 닿음 */
const fs = require('fs'), path = require('path'), R = path.join(__dirname, '..'), P = f => path.join(R, f), J = f => JSON.parse(fs.readFileSync(P(f), 'utf8'));
const H = fs.readFileSync(P('016/today-meal.html'), 'utf8'), a = H.indexOf('const Meal = (() =>'), Meal = new Function(H.slice(a, H.indexOf('</script>', a)) + ';return Meal')();
const NF = 'media/meal/menu-names.json', N = fs.existsSync(P(NF)) ? J(NF) : { 끼: {}, 받은것: [], 이름: {} }, A = process.argv.slice(2), X = J('media/meal/index.json'), RU = J('media/meal/match.json').rules;
const tidy = r => r.replace(/<[^>]*>/g, '').replace(/\(([\d\s.,·]+)\)?/g, '').replace(/\s+/g, ' ').trim();
const add = (kind, dishes) => { N.끼[kind] = (N.끼[kind] || 0) + 1; dishes.map(tidy).filter(Boolean).forEach(n => { N.이름[n] = (N.이름[n] || 0) + 1; }); };
const save = () => { N.이름 = Object.fromEntries(Object.entries(N.이름).sort((x, y) => y[1] - x[1] || (x[0] < y[0] ? -1 : 1))); fs.writeFileSync(P(NF), JSON.stringify(N, null, 0).replace(/,"/g, ',\n"')); };
module.exports = { add, save };
async function fetchIn(kind, count, mon) {
  const U = 'https://open.neis.go.kr/hub/', get = async q => { for (let i = 0; i < 3; i++) try { return await (await fetch(U + q, { signal: AbortSignal.timeout(15000) })).json(); } catch (e) {} return {}; };
  const REG = 'B10 C10 D10 E10 F10 G10 H10 I10 J10 K10 M10 N10 P10 Q10 R10 S10 T10'.split(' '), many = async (L, f) => { let i = 0; await Promise.all([0, 1, 2, 3, 4, 5].map(async () => { while (i < L.length) await f(L[i++]); })); };
  const pages = Math.max(1, Math.ceil(count / 17 / 5) + (kind === '특수학교' ? 1 : 0)), skip = kind === '특수학교' ? 0 : [...mon].reduce((s, c) => s * 7 + +c, 0) % 9, jobs = REG.flatMap(o => Array.from({ length: pages }, (_, i) => [o, i + 1 + skip])), S = [];
  await many(jobs, async ([o, p]) => { const d = await get(`schoolInfo?Type=json&pSize=5&pIndex=${p}&ATPT_OFCDC_SC_CODE=${o}&SCHUL_KND_SC_NM=${encodeURIComponent(kind)}`); if (d.schoolInfo) S.push(...d.schoolInfo[1].row); });
  S.sort((x, y) => (x.SD_SCHUL_CODE * 7919 % 10007) - (y.SD_SCHUL_CODE * 7919 % 10007)); const e = new Date(Date.UTC(+mon.slice(0, 4), mon.slice(4, 6) - 1, +mon.slice(6) + 4)).toISOString().slice(0, 10).replace(/-/g, ''); let n = 0, s = 0;
  await many(S.slice(0, count), async x => {
    const key = x.SD_SCHUL_CODE + mon, k = [...key].reduce((q, c) => (q * 31 + +c) % 1e9, 7).toString(36); if (N.받은것.includes(k)) return;
    const d = await get(`mealServiceDietInfo?Type=json&pSize=5&ATPT_OFCDC_SC_CODE=${x.ATPT_OFCDC_SC_CODE}&SD_SCHUL_CODE=${x.SD_SCHUL_CODE}&MMEAL_SC_CODE=2&MLSV_FROM_YMD=${mon}&MLSV_TO_YMD=${e}`);
    if (!d.mealServiceDietInfo) return; N.받은것.push(k); s++; d.mealServiceDietInfo[1].row.forEach(r => { n++; add(kind, r.DDISH_NM.split(/<br\s*\/?>/)); });
  });
  save(); console.log(`${kind} ${mon}: 학교 ${s}곳, ${n}끼 모음`);
}
function report(rules, quiet) {
  Meal.set(rules, X); let t = 0, ok = 0, ask = 0; const c = {}, by = {}, wait = new Set(J('media/meal/next.json').sheets.flatMap(s => s.pieces.map(p => p.id)));
  for (const [raw, n] of Object.entries(N.이름)) for (const d of Meal.parse([raw])) { if (!d.slot) continue; t += n; if (d.pic) { if (wait.has(d.pic)) ask += n; else ok += n; (by[d.pic] = by[d.pic] || {})[d.name] = (by[d.pic][d.name] || 0) + n; } else { const k = d.name.replace(/\s/g, ''); (c[k] = c[k] || { n: 0, k: d.kind }).n += n; } }
  return { t, ok, ask, by, none: Object.entries(c).sort((x, y) => y[1].n - x[1].n || (x[0] < y[0] ? -1 : 1)) };
}
if (require.main === module) (async () => {
  if (A[0] === '--fetch') return fetchIn(A[1], +A[2], A[3]);
  const tr = A.flatMap((x, i) => x === '--try' ? [A[i + 1]] : []), pend = J('media/meal/next.json').sheets.flatMap(s => s.pieces.filter(p => p.rule).map(p => { X[p.id] = X[p.id] || { slot: p.kind || s.kind, name: p.name }; return [p.id, p.rule]; }));
  if (tr.length) { const q = report([...tr.map((r, i) => ['try' + i, r]), ...pend, ...RU].map(r => (r[0].startsWith('try') && (X[r[0]] = { slot: 'side', name: '' }), r))); tr.forEach((r, i) => console.log(r, '→', Object.entries(q.by['try' + i] || {}).sort((x, y) => y[1] - x[1]).map(x => x.join(' ')).join(', '))); return; }
  const r = report([...pend, ...RU]), top = +(A[A.indexOf('--top') + 1] || 0) || 100, p = x => (x / r.t * 100).toFixed(2) + '%';
  console.log(`모은 급식 ${JSON.stringify(N.끼)} · 음식 ${r.t}번\n그림 있음 ${p(r.ok)} · 부탁해 둔 것까지 ${p(r.ok + r.ask)} · 그림 없는 이름 ${r.none.length}가지`);
  console.log(r.none.slice(0, top).map(([k, v]) => `${k} ${v.n}${v.k ? `[${v.k}]` : ''}`).join(', '));
})();
