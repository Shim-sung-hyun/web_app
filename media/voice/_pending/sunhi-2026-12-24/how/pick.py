from fit import *
W=['신발장','소화기','좌변기','화분','화면','열쇠','받침대','우유갑','디딤돌','물병','그릇이','담기','돌하르방','쇠']
V='/home/user/web_app/media/voice/azure-sunhi-0.92/'; H=lambda t: hashlib.sha1(t.encode()).hexdigest()[:16]
def tw(emx,t):
    """문제 낱말 자리의 차이만: 모델마다 가장 나쁜 값"""
    tt,Vv=stdph(t); s=re.sub('[^가-힣]','',t); idx={i for w in W for k in re.finditer(w,s) for i in range(k.start(),k.end())}; r=[]
    for lp,v in emx:
        L=vc.score(lp,v,[p for _,p in Vv]); std,S=Vv[int(np.argmax(L))]; w=[x for x in vc.wrongs(tt,std) if x[0] in idx and '통째' not in x[1]]
        q=vc.score(lp,v,[S]+[x[2] for x in w]) if w else [0]; r.append(round(float(min([q[0]-a for a in q[1:]] or [9])),1))
    return r
def lev(x): y=x[np.abs(x)>.01]; return round(float(20*np.log10(np.sqrt(np.mean(y**2)))),1)
def dur(x): e=np.where(np.abs(x)>.01)[0]; return round((e[-1]-e[0])/SR,2)
def f(t):
    a=rd(V+H(t)+'.mp3'); b=rd(OUT+H(t)+'.wav'); return t,tw(em(a),t),tw(em(b),t),lev(a),lev(b),dur(a),dur(b)
if __name__=='__main__':
    L=[j[0] for j in json.load(open('plan010.json'))]; o=[]
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(f,L,chunksize=4): o.append(r); json.dump(o,open('pick.json','w'),ensure_ascii=False)
    print('끝',len(o),flush=True)
