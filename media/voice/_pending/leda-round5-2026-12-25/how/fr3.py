from fr2 import *
def mix(a):
    """ㅚ로 시작해 끝으로 갈수록 옛 ㅔ로 조금 풀림(tl = 풀리는 몫), wg = 첫머리 입 오므림"""
    t,k,am,tl,wg=a; x=base(t); v,z=span(x,t); L=z-v; y=roundit(x,v,sc=.3,lead=.05,amt=wg,pre=.025,out=.02,lvl=.3) if wg else x; y=oev(y,v,z,am,tgt=(440,1700,2750),tail=max(.02,L*tl)); y=w5(y,x,Hh(t.replace('열쇠','열쐬'))+f'_m{k}'); return t,k,D2(y),marg(y,t,'열쇠'),F(y,span(y,t)[0]+.02,span(y,t)[0]+L,.03)[:7],sp(y)
def ek(t):
    """지난번 1번 그대로 두고 꼬리의 지직거림만 지움"""
    x=rd(f'round3/{Hh(t)}_1.mp3'); W=int(.0025*SR); e=np.array([20*np.log10(np.sqrt(np.mean(x[max(0,i*W-W):(i+1)*W+W]**2))+1e-7) for i in range(len(x)//W)]); j=[i for i in range(len(e)) if e[i]>e.max()-14][-1]
    while e[j]>e.max()-21: j+=1
    a=j*W; f=int(.03*SR); y=x[:a+f].copy(); r=np.linspace(0,1,f); y[a:]*=np.exp(-5*r)*(1-r)**.5; y=np.concatenate([y,np.zeros(int(.2*SR),np.float32)]).astype(np.float32); p='round5/'+Hh(t)+'_c.mp3'; va.to_mp3(y,p); y=rd(p); E=[20*np.log10(np.sqrt(np.mean(y[i*W*2:(i+1)*W*2]**2))+1e-6)-e.max() for i in range(a//W//2-3,a//W//2+16)]; return t,D2(y),round(a/SR,2),' '.join(f'{q:.0f}' for q in E)
if __name__=='__main__':
    J=[(t,)+c for t in ('열쇠.','열쇠예요.','열쇠를 찾아요.') for c in ((1,1,.6,0),(2,1,.6,.4),(3,.8,.85,.55))]
    with ProcessPoolExecutor(4) as ex:
        for z in (ex.map(ek,('오백억','육백억','칠백억','팔백억','삼억')),ex.map(mix,J)):
            for r in z: print(*r,flush=True)
