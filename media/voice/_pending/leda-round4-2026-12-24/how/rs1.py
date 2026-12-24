from rnd import *; from hwe import voiced, chk
import itertools
V9=MV+'leda-0.90/'
def stretch(x,t,add):
    """t초 자리의 홀소리를 add초만큼 늘임: 물결이 맞는 앞자리로 되돌아가 겹쳐 이음"""
    if add<=0: return x
    n=int(.01*SR); a=int(t*SR); w=x[a-n:a]; c=range(int(add*SR)-int(.004*SR),int(add*SR)+int(.004*SR),1); s=max(c,key=lambda s:float(np.dot(w,x[a-s-n:a-s])/(np.linalg.norm(w)*np.linalg.norm(x[a-s-n:a-s])+1e-9))); r=.5-.5*np.cos(np.linspace(0,np.pi,n)); return np.concatenate([x[:a-n],w*(1-r)+x[a-s-n:a-s]*r,x[a-s:]]).astype(np.float32)
def go(a):
    f,sc_,lead,amt,pre,add=a; t='횡단보도'+f; o=rd(V9+Hh(t)+'.mp3'); v=voiced(o); x=stretch(o,v+.07,add) if add else o; y=roundit(x,v,sc=sc_,lead=lead,amt=amt,pre=pre); return a,D2(y),chk(y,t)
if __name__=='__main__':
    J=[(f,s,l,am,.05,ad) for f in ('를 찾아요.','예요.','.') for s,l in ((.35,.0),(.35,.03),(.5,.0),(.5,.03),(.7,.03)) for am in (.75,1) for ad in (0,.035)]; R=[]
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(go,J): R.append(r); json.dump(R,open('rs1.json','w'),ensure_ascii=False,default=float)
    print('끝',len(R))
