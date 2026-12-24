import json,re
n=lambda s:len(re.sub('[^가-힣]','',s)); J=[]
R=json.load(open('sh014.json'))
alt=lambda t,*L: J.extend([(t,s,g) for s,g in L])
alt('열쇠예요.',('열쐬예요.',[]),('열쑤에예요.',[(1,1)]),('열쑤에에요.',[(1,1)]),('열쒜예요.',[]))
alt('열쇠.',('열쑤에.',[(1,1)]),('열쐬.',[]),('열쒜.',[]),('열쑤에, ',[(1,1)]))
alt('신발장이에요.',('신발쨩이에요.',[]),('신발짜앙이에요.',[]),('신발, 짱이에요.',[]))
alt('신발장.',('신발쨩.',[]),('신발 짱.',[]))
alt('소화기.',('소후아기.',[(1,1)]),('소 화기.',[]))
S=[]
for r in R:
    t=r['text']
    if r['bad'] and 'azure' in r['path']: S.append(t)
M=[('춤춰','춤추어',1),('춤췄','춤추얻',1),('멈춰','멈추어',1),('줬','주얻',0),('화나','후아나',0),('화났','후아낟',0),('쉴래','수일래',0),('추워요','추우워요',None),('추웠','추우웓',None),('교과서','교꾸아서',1),('일할래','일 할래',None),('설거지해','설거지 해',None),('가만히','가만 히',None),('천천히','천천 히',None),('피곤해','피곤 해',None),('속상해','속쌍 해',None)]
for t in S:
    for a,b,k in M:
        if a in t:
            i=t.index(a); s=t.replace(a,b); s=s.replace('얻어요','어써요').replace('낟어요','나써요').replace('웓어요','워써요'); 
            J.append((t,s,[] if k is None else [(n(t[:i])+k,n(t[:i])+k)])); break
    else: print('빼 둠:',t)
json.dump(J,open('plan2.json','w'),ensure_ascii=False); print(len(J)); [print(j) for j in J[14:]]
