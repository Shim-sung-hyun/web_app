from oe import *
AR='/home/user/web_app/media/archive/replaced/voice/leda-0.90/'
def base(t):
    h=Hh(t.replace('열쇠','열쐬')); return rd(AR+h+'.mp3') if t.startswith('열쇠를') and os.path.exists(AR+h+'.mp3') else rd(path(t))
def span(x,t):
    """'쇠' 홀소리의 시작·끝(초)"""
    v=onset(x,t,'열쇠'); p=pos(x,t); nx=[z for z in p if z[1]>1]
    if nx: return v,nx[0][2]-(.0 if nx[0][0]!='E' else .01)
    W=int(.005*SR); e=np.array([np.sqrt(np.mean(x[i*W:(i+1)*W]**2)) for i in range(len(x)//W)]); k=int(v/.005); m=e[k:k+40].max(); z=np.where(e[k:]>m*.06)[0][-1]; return v,min(v+.4,v+z*.005)
def oeu(x,v,z,a=1.0,pre=.035,tail=.025,f2=None,f3=None,hf=.25):
    """v~z초의 ㅔ를 단모음 ㅚ[ø] 울림으로: 울림 자리를 450·1750·2820Hz로 옮김"""
    fm=np.array(F(x,v+.015,max(v+.03,min(z-.01,v+.12)),.008)); f1=np.median(fm[:,0]); g2=[q for q in fm[:,1] if 1800<q<2700]; g3=[q for q in fm[:,2] if 2700<q<3500]; f2=f2 or (np.median(g2) if g2 else 2250); f3=f3 or (np.median(g3) if g3 else 3150)
    T=[450+(1-a)*(f1-450),1750+(1-a)*(f2-1750),2820+(1-a)*(f3-2820)]; S,L=stft(x); E=env(S); fr_=np.arange(N//2+1)*SR/N; src=np.interp(fr_,[0,T[0],T[1],T[2],4800,SR/2],[0,min(max(f1,380),700),f2,f3,4800,SR/2]); G=np.zeros_like(E); s,e_=fr(v-pre),fr(z)
    for i in range(s,min(e_+1,len(E))):
        al=min(1,(i-s)/max(1,fr(pre)))*min(1,(e_-i)/max(1,fr(tail))); w=np.interp(src,fr_,E[i])-E[i]; w-=hf*a*np.clip((fr_-3000)/1500,0,1); dc=np.log(np.sum(np.exp(2*(E[i]+w)))/np.sum(np.exp(2*E[i])))/2; G[i]=al*(w-dc)
    return istft(S*np.exp(np.clip(G,-3,2.2)),L),(round(float(f1)),round(float(f2)),round(float(f3)))
def g8(a):
    t,k=a; x=base(t); v,z=span(x,t); y=x
    if k==3: y=roundit(x,v,sc=.35,lead=.045,amt=.45,pre=.025,out=.015,lvl=.4)
    y,f=oeu(y,v,z,a={1:1.0,2:.6,3:.9}[k]); q=f'g9/oe{Hh(t)[:5]}_{k}.wav'; sf.write(q,y,SR); return t,k,D2(x)if k==1 else '',D2(y),marg(y,t,'열쇠'),(round(v,2),round(z,2)),f,F(y,v+.02,z-.01,.02)[:5],round(rough(y,v)),q
if __name__=='__main__':
    J=[(t,k) for t in ('열쇠.','열쇠예요.','열쇠를 찾아요.') for k in (1,2,3)]
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(g8,J): print(*r,flush=True)
