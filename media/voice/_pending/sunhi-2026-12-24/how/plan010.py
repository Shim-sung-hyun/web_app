import json,re
V=json.load(open('/home/user/web_app/010/voice-lines.json')); H='/tmp/claude-0/s/522333209701/scratchpad/pron/'
R=[('소화기','소 후아기',1),('좌변기','주와변기',0),('화분','후아분',0),('화면','후아면',0),('열쇠','열쑤웨',1),('받침대','받침때',None),('우유갑','우유깝',None),('디딤돌','디딤똘',None),('물병','물뼝',None),('그릇이','그르시',None),('담기','담끼',None),('신발장','신발짱',None),('돌하르방','돌 하르방',None)]
def say(t):
    """앱 말 → (읽힐 글, [줄일 ㅜ가 있는 글자 자리(읽힐 글의 한글 순서), 앱 말의 글자 자리])"""
    o='';g=[];i=0;n=lambda s:len(re.sub('[^가-힣]','',s))
    while i<len(t):
        for a,b,k in R:
            if t.startswith(a,i):
                if k is not None: g.append((n(o)+k,n(t[:i])+k))
                o+=b;i+=len(a);break
        else:
            if t[i]=='쇠': g.append((n(o),n(t[:i])));o+='수에'
            else:o+=t[i]
            i+=1
    return o,g
J=[]
for t in V:
    s,g=say(t)
    if s!=t: J.append((t,s,g))
if __name__=='__main__':
    json.dump(J,open(H+'plan010.json','w'),ensure_ascii=False); print(len(J),sum(len(x[1]) for x in J),sum(bool(x[2]) for x in J)); [print(x) for x in J[::23]]
