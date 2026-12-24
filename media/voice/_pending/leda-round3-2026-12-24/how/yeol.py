from graft import *; from hwe import quiet; from eok2 import rel
V2=MV+'leda-0.92/'
def D2(z): return [dec(*vc.emit(to16(z),m)) for m in vc.MODELS]
def clos(x,a,b):
    W=int(.004*SR); e=np.array([np.sqrt(np.mean(x[q:q+W]**2)) for q in range(int(a*SR),int(b*SR),W)]); return e
def yl(a):
    f,h,k,n,cl=a; t='열다섯 '+f; H=rd(h); y=rd(gs('따섯 '+f,.92,n)); i=quiet(H,t,'열다섯',1); on=np.where(np.abs(y)>.012)[0][0]
    # 열 뒤 막힘을 cl초로: 열이 끝나는 곳(소리가 6%로 떨어지는 자리)
    r=np.sqrt(np.mean(H[np.abs(H)>.01]**2)); W=int(.004*SR); j=i
    while j>W and np.sqrt(np.mean(H[j-W:j]**2))<r*.08: j-=W
    l=H[:j].copy(); m=int(.01*SR); l[-m:]*=np.linspace(1,0,m); y=y[on:]*r/np.sqrt(np.mean(y[np.abs(y)>.01]**2)); z=np.concatenate([l,np.zeros(int(cl*SR),np.float32),y]).astype(np.float32); q=f'g9/Y_{Hh(f)[:3]}_{k}_{n}_{int(cl*1000)}.wav'; sf.write(q,z,SR); return q,D2(z),sc(em(z),t,'열다섯')[0],dip(z,t,'열다섯',1),sp(z)
def ek(a):
    t,w,r,n=a; x=rd(gs(w,r,n)); o=rel(x,.03,.4) if '크' in w else None; z=o[0] if o else x; q=f'g9/E_{Hh(w)[:4]}_{n}.wav'; sf.write(q,z,SR); return t,w,n,q,D2(z),sp(z)
if __name__=='__main__':
    J=[]
    for f in ('개.','가지 색.'):
        hs=[V2+Hh('열다섯 '+f)+'.mp3',gs('열따섯 '+f,.92,2 if f=='개.' else 4)]
        J+=[(f,h,k,n,.075) for k,h in enumerate(hs) for n in ((0,1,2) if f=='개.' else (0,1))]
    E_=[('삼억','삼억.',.92,0),('삼억','삼억.',.92,1),('삼억','삼-억크.',.92,0),('삼억','삼-억크.',.92,1),('팔백억','팔배걱크.',.92,2),('팔백억','팔배걱크.',.92,1),('칠백억','칠배걱크.',.92,1),('오백억','오배걱크.',.92,1),('육백억','육배걱크.',.92,0)]
    with ProcessPoolExecutor(4) as ex:
        A=ex.map(yl,J); B=ex.map(ek,E_)
        for r in A: print(*r,flush=True)
        for r in B: print(*r,flush=True)
    print('끝')
