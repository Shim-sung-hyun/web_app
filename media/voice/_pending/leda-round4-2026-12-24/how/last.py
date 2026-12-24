from rs2 import *; from gl10 import segu; import glide
def a1(a):
    b,n,p,k=a; x=rd(p); t0,t1=segu(x,b,1); y=glide.shorten(x,t0,t1,k+.008); q=f'g9/la{Hh(b)[:5]}_{n}_{int(k*1000)}.wav'; sf.write(q,y,SR); return b,n,k,D2(y),marg(y,'열쇠예요.','열쇠'),sp(y),q
def a2(a): f,s,l,am,pre=a; t='횡단보도'+f; o=rd(path(t)); v=voiced(o); y=roundit(o,v,sc=s,lead=l,amt=am,pre=pre); q=f'g9/lh{Hh(t)[:4]}_{int(s*100)}_{int(l*1000)}_{int(am*100)}_{int(pre*1000)}.wav'; sf.write(q,y,SR); return f,s,l,am,pre,D2(y),marg(y,t,'횡단보도'),round(v,3),q
if __name__=='__main__':
    T=[(b,.9,n) for b in ('열쑤웨에요.','열쑤웨, 예요.','열쑤에에요.','열쑤웨이에요.') for n in range(4)]
    with ThreadPoolExecutor(3) as ex: G=list(ex.map(lambda a:gs(*a),T))
    S={}; [S.setdefault(hashlib.md5(open(p,'rb').read()).hexdigest(),(t[0],t[2],p)) for t,p in zip(T,G)]; J=[(b,n,p,k) for b,n,p in S.values() for k in (.02,.035)]
    H=[(f,s,l,a,p) for f in (',','를 찾아 눌러요.') for s in (.25,.35) for l in (.03,.045) for a,p in ((.6,.05),(.6,.02),(.45,.03))]; print(len(J),len(H),flush=True)
    with ProcessPoolExecutor(4) as ex:
        A=ex.map(a1,J); B=ex.map(a2,H)
        for z in (A,B):
            for r in z: print(*r,flush=True)
    print('끝')
