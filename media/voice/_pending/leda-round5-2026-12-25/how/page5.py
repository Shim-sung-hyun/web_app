import base64,json,hashlib,re
R='/home/user/web_app/media/voice/'; H=lambda t:hashlib.sha1(t.encode()).hexdigest()[:16]
b=lambda p:'data:audio/mpeg;base64,'+base64.b64encode(open(p,'rb').read()).decode()
T=json.load(open(R+'texts.json',encoding='utf-8'))['texts']
W=[{'w':'문 아래쪽 철판','tip':'말씀하신 대로 "문 아래쪽 철판"으로 바꿔 새로 받았습니다. "비스듬히"는 지난번에 고르신 소리를 이었습니다. 바르다고 하시면 앱의 글자와 소리를 함께 바꾸겠습니다.','lines':[{'t':'문 아래쪽 철판'+r,'o':'새 소리','a':[b(f'round5/{H("문 아래쪽 철판"+r)}.mp3')]} for r in ('은 네모 모양이에요.','은 사각형 모양이에요.','에 직각이 있어요.','은 비스듬히 찍혔어요.')]}]
W.append({'w':'열쇠','tip':'이번에는 모두 "열쐬"로 만들었습니다. 1번은 레다가 프랑스어로 말한 진짜 ㅚ 소리를 이은 것, 2번은 지금 소리의 "쇠"를 ㅚ로 고친 것, 3번은 ㅚ로 시작해 끝이 살짝 풀리는 것입니다. 높낮이와 빠르기는 지금 소리 그대로입니다.','lines':[{'t':t,'o':'지금 소리','a':[b(R+f'leda-0.90/{H(t.replace("열쇠","열쐬"))}.mp3')]+[b(f'round5/{H(t.replace("열쇠","열쐬"))}_{k}.mp3') for k in ('f1','m2','m3')]} for t in ('열쇠.','열쇠예요.','열쇠를 찾아요.')]})
W.append({'w':'○백억','tip':'1번은 지난번 1번에서 끝의 지직거림을 지운 것, 2번은 이번에 고르신 1번입니다.','lines':[{'t':t,'o':'지금 소리','a':[b(R+f'leda-0.92/{H(t)}.mp3'),b(f'round5/{H(t)}_c.mp3'),b(f'round4/{H(t)}_1.mp3')]} for t in ('오백억','육백억','칠백억','팔백억','삼억')]})
P=[]
for w in ('컴퓨터 모니터 화면','좌측 수납장 문'):
    c=sorted((t for h,t in T.items() if t.startswith(w)),key=len); c=[t for t in c if t.endswith('모양이에요.')]; P.append(c[0]) if c else print('없음',w)
W.append({'w':'화면 · 좌측','tip':'지금 앱에서 나는 소리입니다. 기계는 "화면"을 "하면", "좌측"을 "자측"으로 들었습니다. 바른지만 들어 봐 주시면 됩니다.','lines':[{'t':t,'o':'지금 소리','a':[b(R+f'leda-0.92/{H(t)}.mp3')]} for t in P]})
s=open('out/레다_소리_고르기_2.html',encoding='utf-8').read(); i=s.index('const W='); e=s.index('\n',i); s=s[:i]+'const W='+json.dumps(W,ensure_ascii=False)+';'+s[e:]
s=s.replace('레다 소리 고르기 2','레다 소리 고르기 3'); q="[l.o,...l.a.slice(1).map((_,k)=>k+1+'번'),'모두 이상함']"; assert q in s; s=s.replace(q,"(l.a.length>1?[l.o,...l.a.slice(1).map((_,k)=>k+1+'번'),'모두 이상함']:['바름','이상함'])")
s=re.sub(r'<p class="lead">.*?</p>','<p class="lead">줄마다 들어 보시고 가장 바른 것을 고르시면 됩니다. 소리가 하나뿐인 줄은 <b>바름</b>이나 <b>이상함</b>만 고르시면 됩니다. 어떻게 들리는지는 낱말마다 있는 <b>메모</b>에 적으시고, 다 고르신 뒤 아래 <b>결과 복사</b>를 눌러 Claude에게 붙여 보내 주세요.</p>',s,flags=re.S)
open('out/레다_소리_고르기_3.html','w',encoding='utf-8').write(s); print(len(s),[(w['w'],len(w['lines'])) for w in W],P)
