import final as Fi; from final import *
F4=D0+'final014/'; os.makedirs(F4,exist_ok=True)
def h(a):
    i,(t,s,_,_)=a; o=rd(V+H(t)+'.mp3'); x=rd(D0+f'n2/{i}/{H(t)}.wav'); x=x*10**((lev(o)-lev(x))/20); x=np.clip(x,-.98,.98); on=np.where(np.abs(x)>.01)[0][0]; oo=np.where(np.abs(o)>.01)[0][0]
    x=va.trim_tail(x[max(0,on-max(oo,int(.03*SR))):]); va.to_mp3(x,F4+H(t)+'.mp3'); z=lambda q:[(round(a,1),b[:8],c) for a,b,c,_ in marg(em(q),t)]; return t,s,z(o),z(rd(F4+H(t)+'.mp3')),dur(o),dur(x)
if __name__=='__main__':
    L=[(i,r) for i,r in N2.items() if '쇠' not in r[0] and '신발장' not in r[0] and '소화기' not in r[0] and '춤' not in r[0] and '멈' not in r[0]]; R={}
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(h,L): R[r[0]]=r; json.dump(R,open('final014.json','w'),ensure_ascii=False)
    print('끝',len(R),flush=True)
