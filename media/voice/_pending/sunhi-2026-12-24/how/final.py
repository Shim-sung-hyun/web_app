from fit import *; from pick import tw,H,V,lev,dur; from shoe import S as SH; import importlib.util
F='/tmp/claude-0/s/522333209701/scratchpad/pron/final010/'; os.makedirs(F,exist_ok=True)
sp=importlib.util.spec_from_file_location('va','/home/user/web_app/tools/voice-add.py'); va=importlib.util.module_from_spec(sp)
try: sp.loader.exec_module(va)
except SystemExit: pass
P={r[0]:r for r in json.load(open('pick.json'))}; N2=json.load(open('n2/r.json')); D0='/tmp/claude-0/s/522333209701/scratchpad/pron/'
Sc=lambda m: sum(max(-6,min(x,2.5)) for x in m)
def g(t):
    old,new=P[t][1],P[t][2]; c=[(new,OUT+H(t)+'.wav','한 번에')]
    for p,n in ((SH+H(t)+'.wav','쉼 줄임'),(D0+'fine/'+H(t)+'.wav','촘촘히')):
        if os.path.exists(p): c.append((tw(em(rd(p)),t),p,n))
    for i,(tt,s,_,_) in N2.items():
        if tt==t: c.append((tw(em(rd(D0+f'n2/{i}/{H(t)}.wav')),t),D0+f'n2/{i}/{H(t)}.wav',s))
    m,p,n=max(c,key=lambda z:Sc(z[0]))
    bad=old[0]<0 and old[1]<0; go=Sc(m)>Sc(old)+(1 if bad else 3)
    if not go: return t,False,old,m,n,None
    x=rd(p); x=x*10**((P[t][3]-lev(x))/20); x=np.clip(x,-.98,.98); W=SR//100; on=np.where(np.abs(x)>.01)[0][0]; o=rd(V+H(t)+'.mp3'); oo=np.where(np.abs(o)>.01)[0][0]
    x=x[max(0,on-max(oo,int(.03*SR))):]; assert SR==24000; x=va.trim_tail(x); va.to_mp3(x,F+H(t)+'.mp3'); y=rd(F+H(t)+'.mp3'); m2=tw(em(y),t); al=marg(em(y),t)
    return t,True,old,m2,n,[(round(a,1),b[:8],c) for a,b,c,_ in al]
if __name__=='__main__':
    ts=[t for t in P if os.path.exists(OUT+H(t)+'.wav')]; R=json.load(open('final010.json')) if os.path.exists('final010.json') else {}
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(g,[t for t in ts if t not in R]): R[r[0]]=r; json.dump(R,open('final010.json','w'),ensure_ascii=False)
    print('끝',len(R),sum(r[1] for r in R.values()),flush=True)
