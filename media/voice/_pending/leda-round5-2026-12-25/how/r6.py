from r5 import *
def track(x,v,z):
    """홀소리 안의 울림 자리(5밀리초마다): ㅔ답지 않은 값은 버리고 이어 그림"""
    T=np.arange(v,z,.005); f=np.array(F(x,v,z,.005),float)[:len(T)]; T=T[:len(f)]; o=[]
    for c,(lo,hi,d) in enumerate(((330,760,540),(1700,2750,2300),(2650,3500,3100))):
        ok=(f[:,c]>lo)&(f[:,c]<hi); o.append(np.interp(T,T[ok],f[ok,c]) if ok.sum()>2 else np.full(len(T),d))
    o=np.array(o); 
    for c in range(3): o[c]=np.convolve(np.pad(o[c],3,'edge'),np.ones(7)/7,'valid')
    return T,o
def oev(x,v,z,a=1.,tgt=(450,1780,2800),pre=.035,tail=.03,hf=.2):
    T,P=track(x,v,z); S,L=stft(x); E=env(S); q=np.arange(N//2+1)*SR/N; G=np.zeros_like(E); s,e_=fr(v-pre),fr(z)
    for i in range(s,min(e_+1,len(E))):
        t=i*HOP/SR; f=[np.interp(t,T,P[c]) for c in range(3)]; al=min(1,(i-s)/max(1,fr(pre)))*min(1,(e_-i)/max(1,fr(tail)))*a; g=[tgt[c]*al+(1-al)*f[c] for c in range(3)]; g[2]=max(g[2],g[1]+500)
        src=np.interp(q,[0,g[0],g[1],g[2],5000,SR/2],[0,f[0],f[1],max(f[2],f[1]+400),5000,SR/2]); w=np.interp(src,q,E[i])-E[i]-hf*al*np.clip((q-3000)/1500,0,1); w-=np.log(np.sum(np.exp(2*(E[i]+w)))/np.sum(np.exp(2*E[i])))/2; G[i]=w
    return istft(S*np.exp(np.clip(G,-3,2.2)),L)
def y7(a):
    t,k,am,wg,ext=a; x=base(t); v,z=span(x,t); z+=ext; y=roundit(x,v,sc=.3,lead=.05,amt=wg,pre=.025,out=.015,lvl=.3) if wg else x; y=oev(y,v,z,am); y=w5(y,x,Hh(t.replace('열쇠','열쐬'))+f'_{k}'); vv,zz=span(y,t); return t,k,D2(y),F(y,vv+.02,vv+.2,.02)[:7],round(rough(y,vv)),sp(y)
if __name__=='__main__':
    J=[(t,k,a,w,e) for t,e in (('열쇠를 찾아요.',0),('열쇠예요.',.03),('열쇠.',0)) for k,a,w in ((1,1,0),(2,.6,.3),(3,.6,0))]
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(y7,J): print(*r,flush=True)
        o=rd(V2+Hh('팔백억')+'.mp3'); y=rd('round5/'+Hh('팔백억')+'_c.mp3'); print('팔백억 앞',D2(np.concatenate([np.zeros(2400,np.float32),y])),D2(rd(f'round3/{Hh("팔백억")}_1.mp3')),D2(o))
