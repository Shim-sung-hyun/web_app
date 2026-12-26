// 그날 전국 급식을 통째로 받아 앱처럼 읽고, 그림이 다 찬 끼니와 아직 비어 있는 음식을 많이 나온 차례로 적음 (016 오늘 뭐먹?)
//   node tools/meal-day.js 20261228 20261229 … [--n 700] [--dir 폴더] [--all]
//   · 가까운 날부터 하루씩 다 채우려고 만든 도구(2026-12-26 선생님): 그날 안에서는 많이 나온 것부터, 한 학교에만 나온 것까지.
//   · 아침·점심·저녁 모두. 학교급마다 --n곳(특수·초·중·고, 700이면 모두 2,200곳쯤). 받은 급식은 --dir(없으면 /tmp/charum-meal)에 남아 다시 돌리면 받지 않음(학교 이름은 적지 않음).
//   · 빈 이름은 폴더의 빈것-날짜.tsv(이름 ⇥ 횟수 ⇥ 부탁해 둔 그림 ⇥ 여러 날 모두 합친 횟수). 부탁해 둔 것(next.json)은 '부탁'으로 따로 셈.
//   · 빈 이름을 읽고 ① 같은 음식인데 이름만 다르면 match.json의 same에 ② 나머지는 많은 차례로 meal-prompt.py 목록에.
const fs=require('fs'),path=require('path'),R=path.join(__dirname,'..')+'/',J=f=>JSON.parse(fs.readFileSync(f,'utf8')),A=process.argv.slice(2);
if(process.env.HTTPS_PROXY&&!process.env.NODE_USE_ENV_PROXY){const r=require('child_process').spawnSync(process.execPath,['--max-old-space-size=1500',__filename,...A],{stdio:'inherit',env:{...process.env,NODE_USE_ENV_PROXY:'1',NODE_NO_WARNINGS:'1'}});process.exit(r.status)}
const opt=(k,d)=>{const i=A.indexOf(k);return i<0?d:A.splice(i,2)[1]},N=+opt('--n',700),DIR=opt('--dir','/tmp/charum-meal'),days=A.filter(x=>/^\d{8}$/.test(x));fs.mkdirSync(DIR,{recursive:true});
if(!days.length){console.log(fs.readFileSync(__filename,'utf8').split('\n').filter(l=>l.startsWith('//')).join('\n'));process.exit()}
const get=async q=>{for(let i=0;i<3;i++)try{return await(await fetch('https://open.neis.go.kr/hub/'+q,{signal:AbortSignal.timeout(12000)})).json()}catch(e){}return null};
const mix=s=>s.split('').reduce((q,c)=>(q*33+c.charCodeAt(0))%1000003,5);
async function fetchDay(day){const f=`${DIR}/${day}-${N}.json`;if(fs.existsSync(f))return J(f);const SC=J(R+'media/meal/schools.json'),O=[];let lost=0;
 await Promise.all(Object.keys(SC).map(async k=>{const L=SC[k].slice().sort((a,b)=>mix(a+day)-mix(b+day));let i=0,n=0;await Promise.all(Array.from({length:6},async()=>{while(n<N&&i<L.length&&i<N*4){const x=L[i++],d=await get(`mealServiceDietInfo?Type=json&pSize=5&ATPT_OFCDC_SC_CODE=${x.slice(0,3)}&SD_SCHUL_CODE=${x.slice(3)}&MLSV_FROM_YMD=${day}&MLSV_TO_YMD=${day}`);if(!d)lost++;if(!d||!d.mealServiceDietInfo)continue;n++;for(const r of d.mealServiceDietInfo[1].row)O.push([k,r.MMEAL_SC_NM,r.DDISH_NM.split(/<br\s*\/?>/)])}}));console.log(day,k,'물어본 곳',i,'급식 있는 곳',n)}));
 if(lost)console.log(day,'대답이 없던 곳',lost);fs.writeFileSync(f,JSON.stringify(O));return O}
const H=fs.readFileSync(R+'016/today-meal.html','utf8'),a=H.indexOf('const Meal = (() =>'),Meal=new Function(H.slice(a,H.indexOf('</script>',a))+';return Meal'),M=J(R+'media/meal/match.json'),X=J(R+'media/meal/index.json'),asked=J(R+'media/meal/next.json').sheets.flatMap(s=>s.pieces).filter(p=>p.rule);
const L=Meal();L.set(M,{...X});const L2=Meal(),X2={...X};for(const p of asked)X2[p.id]=X2[p.id]||{slot:p.kind||'side',name:p.name,ends:p.ends};L2.set({...M,rules:[...asked.map(p=>[p.id,p.rule]),...M.rules]},X2);
(async()=>{const D=[];for(const d of days)D.push([d,await fetchDay(d)]);const all={},per=[];
 for(const [day,rows] of D){const c={},g={};let t=0,ok=0;for(const [k,m,dd] of rows){const q=L.plan(L.parse(dd)),B=[q.rice,q.soup,...q.side,...q.extra].filter(Boolean).flatMap(d=>[d,...(d.or||[])]),no=B.filter(d=>!d.pic&&d.name);t+=B.length;ok+=B.length-no.length;for(const w of m==='중식'?[k,'점심 모두']:['아침·저녁']){const e=g[w]=g[w]||[0,0,0];e[0]++;if(!no.length)e[1]++;if(no.length===1)e[2]++}for(const d of no){c[d.name]=(c[d.name]||0)+1;all[d.name]=(all[d.name]||0)+1}}
  const as=n=>{const k=L2.find(n);return k&&k[0]!=='-'?k:''},S=Object.entries(c).map(([n,v])=>[n,v,as(n)]),wait=S.filter(x=>x[2]).reduce((s,x)=>s+x[1],0);per.push([day,S]);
  console.log(`\n${day} 끼니 ${rows.length} · 음식 칸 ${t} 가운데 ${ok} = ${(ok/t*100).toFixed(1)}% (부탁해 둔 것까지 ${((ok+wait)/t*100).toFixed(1)}%) · 빈 이름 ${S.length}가지`);for(const [k,e] of Object.entries(g))console.log(`  ${k}: ${e[0]}끼 가운데 다 찬 것 ${(e[1]/e[0]*100).toFixed(0)}% · 한 칸만 빈 것 ${(e[2]/e[0]*100).toFixed(0)}%`)}
 for(const [day,S] of per)fs.writeFileSync(`${DIR}/빈것-${day}.tsv`,S.sort((x,y)=>y[1]-x[1]||all[y[0]]-all[x[0]]).map(x=>[...x,all[x[0]]].join('\t')).join('\n'));console.log('\n빈 이름:',DIR+'/빈것-날짜.tsv')})();
