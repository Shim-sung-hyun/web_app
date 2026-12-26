#!/usr/bin/env node
/* 식단표에는 있는데 그림이 없는 음식 찾기 (016 오늘 뭐먹?, 2026-12-25 선생님: 오늘에서 가까운 날 메뉴부터, 다 찰 때까지)
   node tools/meal-missing.js              그림이 있는 정도와, 그림 없는 음식 — 오늘에서 앞뒤로 가까운 급식날부터(바로 앞날과 바로 다음날이 같은 첫째), 같은 째면 앞뒤 날에 많이 나온 차례. 이미 부탁한 것(next.json)은 뺌
   node tools/meal-missing.js --top 150    몇 가지까지 보일지 · --many  날에 상관없이 많이 나온 차례로
   node tools/meal-missing.js --try '정규식' [--try …]   그 규칙을 맨 위에 넣으면 어떤 이름이 걸리는지
   node tools/meal-missing.js --changed [커밋]   규칙(match.json)·그림(index.json·next.json)·앱을 고친 뒤 꼭: 앞 판(기본 HEAD)과 견주어 그림이 달라진 음식을 모두 보임 → 이름과 그림이 맞는지 한 줄씩 눈으로 봄(2026-12-25 선생님: 부추연겨자생채에 무생채가 붙어 있었음)
   node tools/meal-missing.js --read '발아현미밥 | 미역국 | …'   그 급식표를 앱이 어떻게 읽어 식판에 놓는지 · --blocked  규칙에는 걸렸지만 끝말 표(match.json ends)에 막혀 글씨로 나오는 음식
   node tools/meal-missing.js --who new [커밋]   --fetch로 새 급식을 받은 뒤 꼭: 앞 판(기본 HEAD)에 없던 음식 이름만 그림마다 모아 보임 → 이름과 그림이 맞는지, 글씨로 나온 것 가운데 오타(match.json spell에 넣을 것)는 없는지 읽음 · --who 그림id[,id]|all  그 그림에 붙는 이름 모두
   node tools/meal-missing.js --old [--top 44]   아직 가지런하고 꽉 찬 그림(반찬·밥은 옛것 모두, 국과 새로 받은 반찬은 index.json "stiff": 1인 것) — 오늘에서 가까운 날 메뉴부터. 날마다 부탁하는 것의 절반은 여기서(2026-12-25 선생님). 새 말로 받아 넣은 것은 index.json "nat": 1
   node tools/meal-missing.js --plan 13   다음 묶음 고르기: 없는 음식 13장(52가지)·바꾸기 13장(52가지)을 오늘에서 가까운 날부터(2026-12-26 선생님: 자주 나오는 것보다도). 안 받은 것과 새로 쓸 것(✎)을 섞어 보임 → 안 받은 것은 meal-prompt.py --list로 글을 다시 꺼냄
   node tools/meal-missing.js --wait   부탁해 두고 아직 안 받은 음식 — 오늘에서 가까운 날부터
   node tools/meal-missing.js --schools    학교 번호 목록 만들기(media/meal/schools.json, 이름은 안 적음). 나이스는 키가 없으면 한 번에 다섯 곳까지, 쪽 번호는 안 먹힘 → 이름 글자를 바꿔 가며 찾음
   node tools/meal-missing.js --fetch 60 20261228 [20261221 …]   갈래마다 학교 60곳씩 새로 골라 그 주(월요일) 점심을 받아 모음(같은 학교·같은 주는 한 번만)
   모은 것 media/meal/menu-names.json {날: {날짜: {음식: 몇 번}}, 이름: 두 달 지난 것을 합친 것} — 학교 이름은 적지 않음. NODE_USE_ENV_PROXY=1이 있어야 나이스에 닿음 */
const fs = require('fs'), path = require('path'), R = path.join(__dirname, '..'), P = f => path.join(R, f), J = f => JSON.parse(fs.readFileSync(P(f), 'utf8'));
const H = fs.readFileSync(P('016/today-meal.html'), 'utf8'), a = H.indexOf('const Meal = (() =>'), Meal = new Function(H.slice(a, H.indexOf('</script>', a)) + ';return Meal')();
const NF = 'media/meal/menu-names.json', N = fs.existsSync(P(NF)) ? J(NF) : { 끼: {}, 받은것: [], 날: {}, 이름: {} }, A = process.argv.slice(2), X = J('media/meal/index.json'), M = J('media/meal/match.json'), RU = M.rules;
const tidy = r => r.replace(/<[^>]*>/g, '').replace(/\(([\d\s.,·]+)\)?/g, '').replace(/\s+/g, ' ').trim().replace(/[,"]+$/, ''), day = n => new Date(Date.now() + 9 * 36e5 + n * 864e5).toISOString().slice(0, 10).replace(/-/g, ''), TODAY = day(0);
/* 오늘에서 앞뒤로 몇째 급식날인가(2026-12-26 선생님: 자주 나오는 것보다 오늘에서 앞뒤로 가까운 날부터) — 바로 앞 급식날과 바로 다음 급식날이 같은 첫째, 그다음 앞뒤가 둘째…. 주말·쉬는 날은 세지 않음.
   같은 째 안에서는 그날 모은 급식 가운데 얼마나 나왔는지(천 번에 몇 번)를 앞뒤 더해서 많은 것부터 — 학교를 많이 모은 날이 자리를 다 차지하지 않게 */
const SUM = {}, sum = d => SUM[d] ??= Object.values(N.날[d] || {}).reduce((x, y) => x + y, 0) || 1, MEALS = Object.keys(N.날).filter(d => sum(d) >= 500).sort(), NEAR = {}, near = d => d ? NEAR[d] ??= d === TODAY ? 0 : Math.max(1, MEALS.filter(x => d > TODAY ? x > TODAY && x <= d : x < TODAY && x >= d).length) : 9e9;
const part = (n, d) => n / Math.max(500, sum(d)) * 1000, dayName = d => { if (!d) return ''; if (d === TODAY) return '오늘'; const k = near(d), q = MEALS.filter(x => near(x) === k); return q.length ? `${k}째(${q.map(x => +x.slice(4, 6) + '/' + +x.slice(6)).join('·')})` : d; };
const add = (kind, ymd, dishes) => { N.끼[kind] = (N.끼[kind] || 0) + 1; const o = N.날[ymd] = N.날[ymd] || {}; new Set(dishes.map(tidy).filter(Boolean)).forEach(n => { o[n] = (o[n] || 0) + 1; }); };
const sorted = o => Object.fromEntries(Object.entries(o).sort((x, y) => y[1] - x[1] || (x[0] < y[0] ? -1 : 1)));
const save = () => { for (const d of Object.keys(N.날)) { if (d < day(-60)) { for (const [n, c] of Object.entries(N.날[d])) N.이름[n] = (N.이름[n] || 0) + c; delete N.날[d]; } else N.날[d] = sorted(N.날[d]); } N.이름 = sorted(N.이름); fs.writeFileSync(P(NF), JSON.stringify(N).replace(/(?<=["\d\]}]),"/g, ',\n"')); };
const U = 'https://open.neis.go.kr/hub/', get = async q => { for (let i = 0; i < 3; i++) try { return await (await fetch(U + q, { signal: AbortSignal.timeout(15000) })).json(); } catch (e) {} return {}; };
const REG = 'B10 C10 D10 E10 F10 G10 H10 I10 J10 K10 M10 N10 P10 Q10 R10 S10 T10'.split(' '), many = async (L, f) => { let i = 0; await Promise.all(Array.from({ length: 8 }, async () => { while (i < L.length) await f(L[i++]); })); };
const SF = 'media/meal/schools.json', KIND = ['특수학교', '초등학교', '중학교', '고등학교'];
async function schools() {
  const S = Object.fromEntries(KIND.map(k => [k, new Set()])), ch = [...'가고광구금남대동명문백부산상서성송신안양영용원은인일장전정중진창천평포풍하한해화']; let left = [];
  const ask = async ([k, o, c]) => { const d = await get(`schoolInfo?Type=json&pSize=5&pIndex=1&ATPT_OFCDC_SC_CODE=${o}&SCHUL_KND_SC_NM=${encodeURIComponent(k)}&SCHUL_NM=${encodeURIComponent(c)}`); (d.schoolInfo ? d.schoolInfo[1].row : []).forEach(x => S[k].add(x.ATPT_OFCDC_SC_CODE + x.SD_SCHUL_CODE)); };
  for (const k of KIND) for (const o of REG) for (const c of (k === '특수학교' ? ch : ch.filter((x, i) => i % 2 === KIND.indexOf(k) % 2))) left.push([k, o, c]);
  await many(left, ask); fs.writeFileSync(P(SF), JSON.stringify(Object.fromEntries(KIND.map(k => [k, [...S[k]].sort()]))).replace(/\],/g, '],\n')); console.log(KIND.map(k => k + ' ' + S[k].size).join(' · '));
}
async function fetchIn(count, mons) {
  const S = J(SF), had = new Set(N.받은것), h = (s, m) => [...s].reduce((q, c) => (q * 31 + c.charCodeAt(0)) % 1000003, m);
  for (const mon of mons) { const e = new Date(Date.UTC(+mon.slice(0, 4), mon.slice(4, 6) - 1, +mon.slice(6) + 6)).toISOString().slice(0, 10).replace(/-/g, '');
    for (const k of KIND) { const L = S[k].filter(x => !had.has(x + mon.slice(2))).sort((x, y) => h(x + mon, 7) - h(y + mon, 7)); let s = 0, n = 0, i = 0;
      await Promise.all(Array.from({ length: 8 }, async () => { while (s < count && i < L.length && i < count * 4) { const x = L[i++], d = await get(`mealServiceDietInfo?Type=json&pSize=5&ATPT_OFCDC_SC_CODE=${x.slice(0, 3)}&SD_SCHUL_CODE=${x.slice(3)}&MMEAL_SC_CODE=2&MLSV_FROM_YMD=${mon}&MLSV_TO_YMD=${e}`);
        if (!d.mealServiceDietInfo) continue; had.add(x + mon.slice(2)); N.받은것.push(x + mon.slice(2)); s++; d.mealServiceDietInfo[1].row.forEach(r => { n++; add(k, r.MLSV_YMD, r.DDISH_NM.split(/<br\s*\/?>/)); }); } }));
      save(); console.log(`${k} ${mon}: 학교 ${s}곳, ${n}끼 (물어본 학교 ${i})`); } }
}
/* 부탁해 둔 그림(next.json)까지 다 왔다고 치고 읽는 앱: 규칙은 부탁한 것 → match.json 차례 */
const mealOf = (html, m, x, nx) => { const i = html.indexOf('const Meal = (() =>'), L = new Function(html.slice(i, html.indexOf('</script>', i)) + ';return Meal')(), q = nx.sheets.flatMap(s => s.pieces.filter(p => p.rule).map(p => { x[p.id] = x[p.id] || { slot: p.kind || s.kind, name: p.name, ends: p.ends }; return [p.id, p.rule]; })); L.set({ ...m, rules: [...q, ...m.rules] }, x); return L; };
const FILES = ['016/today-meal.html', 'media/meal/match.json', 'media/meal/index.json', 'media/meal/next.json'], picOf = d => d.pic || '글씨' + (d.kind || '');
const counts = () => { const c = {}; for (const o of [...Object.values(N.날), N.이름]) for (const k in o) c[k] = (c[k] || 0) + o[k]; return c; };
function changed(ref) {
  const old = f => require('child_process').execFileSync('git', ['show', ref + ':' + f], { cwd: R, encoding: 'utf8', maxBuffer: 1 << 28 }), [a1, b1] = [old, f => fs.readFileSync(P(f), 'utf8')].map(g => { const [h, ...j] = FILES.map(g); return mealOf(h, ...j.map(t => JSON.parse(t))); });
  const by = {}; let n = 0; for (const [raw, c] of Object.entries(counts())) { const q = m => m.parse([raw]).flatMap(d => [d, ...(d.or || [])]).map(d => [d.name, picOf(d)]), o = Object.fromEntries(q(a1)); for (const [k, p] of q(b1)) { const was = o[k] || '(이름 달라짐: ' + Object.keys(o).join('+') + ')'; if (was === p) continue; const g = by[was.startsWith('(') ? '이름 읽기' : was + ' → ' + p] = by[was.startsWith('(') ? '이름 읽기' : was + ' → ' + p] || {}, w = was.startsWith('(') ? k + '{' + p + '}' + was : k; g[w] = (g[w] || 0) + c; n++; } }
  console.log(`${ref}과 견주어 달라진 줄 ${n}`); for (const [k, g] of Object.entries(by).sort((x, y) => Object.keys(y[1]).length - Object.keys(x[1]).length)) console.log(`■ ${k}: ` + Object.entries(g).sort((x, y) => y[1] - x[1]).map(x => x.join(' ')).join(', '));
}
function who(ids, ref) {
  const L = mealOf(H, M, X, J('media/meal/next.json')), all = raw => L.parse([raw]).flatMap(d => [d, ...(d.or || [])]), by = {};
  const old = ref && JSON.parse(require('child_process').execFileSync('git', ['show', ref + ':' + NF], { cwd: R, encoding: 'utf8', maxBuffer: 1 << 28 })), raws = old && new Set([...Object.values(old.날 || {}), old.이름 || {}].flatMap(o => Object.keys(o))), seen = old && new Set([...raws].flatMap(all).map(d => d.name));
  for (const [raw, c] of Object.entries(counts())) if (!old || !raws.has(raw)) for (const d of all(raw)) { const k = picOf(d); if (old ? seen.has(d.name) : ids && !ids.includes(k)) continue; const g = by[k] = by[k] || {}; g[d.name] = (g[d.name] || 0) + c; }
  for (const [k, g] of Object.entries(by).sort()) console.log(`■ ${X[k] ? X[k].name + '(' + k + ')' : k}: ` + Object.entries(g).sort((x, y) => y[1] - x[1]).map(x => x[1] > 1 ? x.join(' ') : x[0]).join(', '));
}
function read(line) {
  Meal.set(M, X); const L = Meal.parse(line.split(/\s*[|\n]\s*/).filter(Boolean)), P0 = Meal.plan(L), t = d => !d ? '(빔)' : `${d.name}{${picOf(d)}}` + (d.dip || []).map(q => ' + ' + (q.name || q)).join('') + (d.or || []).map(q => ' 또는 ' + t(q)).join('');
  console.log(`밥 ${t(P0.rice)}\n국 ${t(P0.soup)}\n반찬 ${P0.side.map(t).join(' · ')}\n식판 밖 ${P0.extra.map(t).join(' · ')}\n자율 ${P0.free.map(t).join(' · ')}\n대체식 ${P0.sub.map(t).join(' · ')}`);
}
function blocked() {
  const c = counts(), nx = J('media/meal/next.json'), ids = nx.sheets.flatMap(s => s.pieces.map(p => p.id)).concat(Object.keys(X)), run = free => { const x = { ...X }, m = free ? { ...M, ends: M.ends.map(e => [e[0], e[1], e[2], [e[3] || '', ...ids].join(' ')]) } : M, L = mealOf(H, m, x, nx), by = {}; for (const [raw, n] of Object.entries(c)) for (const d of L.parse([raw]).flatMap(d => [d, ...(d.or || [])])) if (d.pic) (by[d.pic] = by[d.pic] || {})[d.name] = ((by[d.pic] || {})[d.name] || 0) + n; return by; };
  const f = run(true), has = new Set(Object.values(run(false)).flatMap(o => Object.keys(o))), top = +(A[A.indexOf('--top') + 1] || 0) || 2; for (const id of Object.keys(f)) { const q = Object.entries(f[id]).filter(([k, n]) => n >= top && !has.has(k)).sort((x, y) => y[1] - x[1]); if (q.length) console.log(`${id}: ` + q.map(x => x.join(' ')).join(', ')); }
}
const byDay = (x, y) => near(x.d) - near(y.d) || (y.m || 0) - (x.m || 0) || y.n - x.n, PK = (() => { try { return J('media/meal/count.json').pick || {} } catch (e) { return {} } })(), HOW = { one: ' [하나만]', few: ' [서넛]', keep: ' [지금 갯수]' },   // 선생님이 고르신 갯수(tools/meal-count.html)
  line = x => `${dayName(x.d) || '날짜 없음'} ${(x.m || 0).toFixed(1)} ${x.n} ${x.id} ${x.name}${HOW[PK[x.id]] || ''}`, topN = d => +(A[A.indexOf('--top') + 1] || 0) || d;
function olds() {   // 자연스러운 그림으로 바꿀 차례: 새 말로 받지 않은 반찬·밥 그림(index.json "nat" 없음), 오늘에서 가까운 날 메뉴부터
  const wait = new Set(J('media/meal/next.json').sheets.flatMap(s => s.pieces.map(p => p.id))), at = report(RU).at, L = Object.entries(X).filter(([k, e]) => ['side', 'rice'].includes(e.slot) || e.stiff);   // 국은 건더기가 가지런한 것만, 새로 받은 반찬도 너무 규칙적이면 다시(index.json "stiff": 1, 2026-12-26 선생님)
  return { L, wait, left: L.filter(([k, e]) => (!e.nat || e.stiff) && !wait.has(k)).map(([k, e]) => ({ id: k, name: e.name, n: 0, d: '', ...at[k] })).sort(byDay) };
}
function old() {
  const { L, wait, left } = olds(); console.log(`반찬·밥 그림과 건더기가 가지런한 국 ${L.length}가지 가운데 새로 받은 것 ${L.filter(([k, e]) => e.nat && !e.stiff).length} · 부탁해 둔 것 ${L.filter(([k, e]) => (!e.nat || e.stiff) && wait.has(k)).length} · 바꿀 것 ${left.length}\n(오늘에서 앞뒤로 몇째 급식날 · 그 앞뒤 날 급식 천 번에 몇 번 · 모두 몇 번)`); console.log(left.slice(0, topN(44)).map(line).join('\n'));
}
function waits() {
  const nx = J('media/meal/next.json'), P1 = nx.sheets.flatMap(s => s.pieces.map(p => ({ ...p, s: s.n }))); P1.forEach(p => { X[p.id] = X[p.id] || { slot: p.kind, name: p.name, ends: p.ends }; });
  const at = report([...P1.filter(p => p.rule).map(p => [p.id, p.rule]), ...RU]).at; return P1.map(p => ({ id: p.id, name: p.name, again: p.again, s: p.s, n: 0, d: '', ...at[p.id] })).sort(byDay);
}
function waiting() { console.log('(오늘에서 앞뒤로 몇째 급식날 · 그 앞뒤 날 급식 천 번에 몇 번 · 모두 몇 번)\n' + waits().map(x => `${x.again ? '바꾸기' : '없는 음식'} ${line(x)} (${x.s}번)`).join('\n')); }
function plan(n) {   // 다음 묶음: 없는 음식 n장·바꾸기 n장, 오늘에서 가까운 날부터. ✎ = 글을 새로 써야 하는 것
  const bing = new Set(J('media/meal/next.json').sheets.filter(s => s.by).flatMap(s => s.pieces.map(p => p.id))), w = waits().filter(x => !bing.has(x.id)) /* 빙에 부탁한 것은 제미나이 묶음에 겹쳐 넣지 않음 */, P1 = J('media/meal/next.json').sheets.flatMap(s => s.pieces.filter(p => p.rule).map(p => [p.id, p.rule])), no = report([...P1, ...RU]).none.map(([k, v]) => ({ id: '✎', name: k + (v.k ? `[${v.k}]` : ''), n: v.n, d: v.d, m: v.m })), o = olds().left.map(x => ({ ...x, name: '✎ ' + x.name }));
  const a = [...w.filter(x => !x.again), ...no].sort(byDay), b = [...w.filter(x => x.again), ...o].sort(byDay), many = Math.max(n * 4, topN(0));
  console.log(`[없는 음식 — ${n}장 = ${n * 4}가지. ✎는 이름이 비슷한 것끼리 한 그림으로, 행사 이름은 건너뜀]\n` + a.slice(0, many * 2).map(line).join('\n') + `\n\n[바꾸기 — ${n}장 = ${n * 4}가지]\n` + b.slice(0, many).map(line).join('\n'));
}
function report(rules) {
  const T = rules.filter(r => r[0].startsWith('try')).map(r => ' ' + r[0]).join(''); Meal.set({ ...M, rules, ends: M.ends.map(e => [e[0], e[1], e[2], (e[3] || '') + T]) }, X); let t = 0, ok = 0, ask = 0; const c = {}, by = {}, at = {}, K = {}, wait = new Set(J('media/meal/next.json').sheets.flatMap(s => s.pieces.filter(p => !p.again).map(p => p.id)));
  const S = {}, one = (raw, n, ymd) => { for (const d of S[raw] ??= Meal.parse([raw]).flatMap(x => [x, ...(x.or || [])]).map(x => ({ slot: x.slot, name: x.name, pic: x.pic, kind: x.kind }))) { if (!d.slot) continue; const k = d.name.replace(/\s/g, ''); t += n; K[k] = d.pic ? (wait.has(d.pic) ? 'ask' : 'ok') : 'no'; if (d.pic) { if (wait.has(d.pic)) ask += n; else ok += n; (by[d.pic] = by[d.pic] || {})[d.name] = (by[d.pic][d.name] || 0) + n; const a = at[d.pic] = at[d.pic] || { n: 0, d: '', m: 0 }; a.n += n; if (ymd && near(ymd) < near(a.d)) { a.d = ymd; a.m = 0; } if (ymd && near(ymd) === near(a.d)) a.m += part(n, ymd); } else { const o = c[k] = c[k] || { n: 0, k: d.kind, d: '' }; o.n += n; if (ymd && near(ymd) < near(o.d)) { o.d = ymd; o.m = 0; } if (ymd && near(ymd) === near(o.d)) o.m = (o.m || 0) + part(n, ymd); } } };
  for (const [d, o] of Object.entries(N.날)) for (const [raw, n] of Object.entries(o)) one(raw, n, d); for (const [raw, n] of Object.entries(N.이름)) one(raw, n, '');
  const V = Object.values(K), q = v => near(v.d), m = A.includes('--many');
  return { t, ok, ask, by, at, all: V.length, has: V.filter(x => x === 'ok').length, asked: V.filter(x => x === 'ask').length, none: Object.entries(c).sort((x, y) => (m ? 0 : q(x[1]) - q(y[1]) || (y[1].m || 0) - (x[1].m || 0)) || y[1].n - x[1].n || (x[0] < y[0] ? -1 : 1)) };
}
if (require.main === module) (async () => {
  if (A[0] === '--schools') return schools();
  if (A[0] === '--fetch') return fetchIn(+A[1], A.slice(2));
  if (A[0] === '--changed') return changed(A[1] || 'HEAD');
  if (A[0] === '--who') return A[1] === 'new' ? who(null, A[2] || 'HEAD') : who(!A[1] || A[1] === 'all' ? null : A[1].split(','));
  if (A[0] === '--read') return A.slice(1).forEach(read);
  if (A[0] === '--blocked') return blocked();
  if (A[0] === '--old') return old();
  if (A[0] === '--wait') return waiting();
  if (A[0] === '--plan') return plan(+A[1] || 13);
  const tr = A.flatMap((x, i) => x === '--try' ? [A[i + 1]] : []), pend = J('media/meal/next.json').sheets.flatMap(s => s.pieces.filter(p => p.rule).map(p => { X[p.id] = X[p.id] || { slot: p.kind || s.kind, name: p.name, ends: p.ends }; return [p.id, p.rule]; }));
  if (tr.length) { const q = report([...tr.map((r, i) => ['try' + i, r]), ...pend, ...RU].map(r => (r[0].startsWith('try') && (X[r[0]] = { slot: 'side', name: '' }), r))); tr.forEach((r, i) => console.log(r, '→', Object.entries(q.by['try' + i] || {}).sort((x, y) => y[1] - x[1]).map(x => x.join(' ')).join(', '))); return; }
  const r = report([...pend, ...RU]), top = +(A[A.indexOf('--top') + 1] || 0) || 100, p = x => (x / r.t * 100).toFixed(2) + '%';
  console.log(`모은 점심 ${Object.values(N.끼).reduce((x, y) => x + y, 0)}끼 ${JSON.stringify(N.끼)}\n음식 이름으로: ${r.all}가지 가운데 그림 있음 ${r.has}가지(${(r.has / r.all * 100).toFixed(1)}%), 부탁해 둔 것 ${r.asked}가지, 없음 ${r.none.length}가지\n식단표에 나온 횟수로: ${r.t}번 가운데 ${r.ok}번 ${p(r.ok)} · 부탁해 둔 것까지 ${p(r.ok + r.ask)}`);
  let last = null; console.log(r.none.slice(0, top).map(([k, v]) => { const w = dayName(v.d), h = w !== last && !A.includes('--many') ? `\n[${w || '지난 것'}] ` : ''; last = w; return `${h}${k} ${v.n}${v.k ? `[${v.k}]` : ''}`; }).join(', '));
})();
