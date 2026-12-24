from ys import *; from mun3 import loop; from eok2 import rel, ph
def y5(a):
    k,p,oa,ob=a; t='열쇠예요.'; x=rd(p); y=rd(path(t)); f=['.',',',''][0]; va=onset(x,'열쇠.','열쇠'); vb=onset(y,t,'열쇠'); ta,tb=va+oa,vb+ob; fa,fb=f0at(x,ta-.01,.02),f0at(y,tb+.01,.02); z=graft(x*rms(y,tb)/rms(x,ta),ta,y,tb); z=glideF0(z,ta,fa/fb) if fa and fb else z; q=f'g9/ye{k}_{int(oa*1000)}_{int(ob*1000)}.wav'; sf.write(q,z,SR); return k,oa,ob,D2(z),marg(z,t,'열쇠'),[round(va,2),round(vb,2),round(fa),round(fb)],sp(z),round(rough(z,ta)),q
def ho(f):
    t='횡단보도'+f; y,v=make(t,'횡단보도',.35,.03,.75,0); o=rd(path(t)); y=save(y,Hh(t)); return t,D2(y),D2(o),marg(y,t,'횡단보도'),sp(y),sp(o)
def y6(a):   # 열다섯: 고르신 1번을 부드럽게 / 옛 소리의 ㄷ만 고침
    f,k,cl,g=a; t='열다섯 '+f; H=rd(V2+Hh(t)+'.mp3'); y=rd(gs('따섯 '+f,.92,0 if f=='개.' else 1)); i=quiet(H,t,'열다섯',1); on=np.where(np.abs(y)>.012)[0][0]; r=lv(H); W=int(.004*SR); j=i
    while j>W and np.sqrt(np.mean(H[j-W:j]**2))<r*.08: j-=W
    l=H[:j].copy(); m=int(.012*SR); l[-m:]*=np.linspace(1,0,m); y=y[on:]*r/lv(y); n=int(.09*SR); e=np.ones(len(y),np.float32)*1; e[:n]=np.linspace(g,1,n); z=np.concatenate([l,np.zeros(int(cl*SR),np.float32),y*e]).astype(np.float32); z=save(z,Hh(t)+f'_{k}'); return t,k,D2(z),sc(em(z),t,'열다섯')[0],dip(z,t,'열다섯',1),sp(z),sp(H)
def e6(a):   # 억: k를 더 작고 짧게(1), 아예 터뜨리지 않고 닫기만(2)
    t,w,n,k=a; x=rd(gs(w,.92,n)); y=rel(x,.014,.12)[0] if k==1 else rel(x,.004,0)[0]; o=rd(V2+Hh(t)+'.mp3'); y=save(y*lv(o)/lv(y),Hh(t)+f'_{k}'); m=[]
    for lp,v in em(y): q=vc.score(lp,v,[ph(w.replace('크','')),ph(w.replace('크','').replace('걱','거').replace('억','어').replace('-',''))]); m.append(round(float(q[0]-q[1]),1))
    return t,k,D2(y),m,sp(y),sp(o)
if __name__=='__main__':
    A={'a':gs('열쉐,',.9,5),'b':gs('열쉐',.9,2),'c':gs('열쉐.',.9,0)}
    with ProcessPoolExecutor(4) as ex:
        a=ex.map(ho,('를 찾아요.','예요.','.',',','','를 찾아 눌러요.','를 바구니에 담았어요.','를 터뜨려요.'))
        b=ex.map(y5,[(k,p,oa,ob) for k,p in A.items() for oa in (.06,.085,.11) for ob in (.09,.12)])
        c=ex.map(y6,[(f,k,cl,g) for f in ('개.','가지 색.') for k,cl,g in ((1,.045,.5),(2,.055,.7))])
        d=ex.map(e6,[(t,w,n,k) for t,w,n in (('오백억','오배걱크.',0),('육백억','육배걱크.',1),('칠백억','칠배걱크.',0),('팔백억','팔배걱크.',2),('삼억','삼-억크.',0)) for k in (1,2)])
        for z in (a,b,c,d):
            for r in z: print(*r,flush=True)
    print('끝')
