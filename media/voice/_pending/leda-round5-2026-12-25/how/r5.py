from oe2 import *; from ye import ph
RD=R4+'../round5/'; V2=MV+'leda-0.92/'
def w5(x,o,nm,lead=.12):
    x=np.clip(x*lv(o)/lv(x),-.98,.98); on=np.where(np.abs(x)>.0025)[0][0]; x=va.trim_tail(np.concatenate([np.zeros(int(.02*SR),np.float32),x[max(0,on-int(lead*SR)):]]).astype(np.float32)); va.to_mp3(x,RD+nm+'.mp3'); return rd(RD+nm+'.mp3')
SRC={'오백억':('오배걱크.',0),'육백억':('육배걱크.',1),'칠백억':('칠배걱크.',0),'팔백억':('팔배걱크.',2),'삼억':('삼-억크.',0)}
def clean(t):
    """지난번 1번에서 찌꺼기 없애기: '어'가 -22dB로 잦아든 뒤 0.03초 만에 조용히 닫음"""
    o=rd(V2+Hh(t)+'.mp3'); x=rd(gs(SRC[t][0],.92,SRC[t][1])); W=int(.0025*SR); e=np.array([20*np.log10(np.sqrt(np.mean(x[max(0,i*W-W):(i+1)*W+W]**2))+1e-7) for i in range(len(x)//W)]); L=rd(f'round3/{Hh(t)}_1.mp3'); 
    from eok2 import rel
    n=len(rel(x,.025,.3)[0])-int(.12*SR)-int(.025*SR); m=e.max(); k=[i for i in range(n//W) if e[i]>m-14][-1]   # 마지막 '어'가 큰 끝
    j=k
    while e[j]>m-21: j+=1
    a=j*W; f=int(.032*SR); y=x[:a+f].copy(); y[a:]*=np.exp(-np.linspace(0,1,f)*5.2)*np.linspace(1,0,f)**.5; y=np.concatenate([y,np.zeros(int(.1*SR),np.float32)]); y=w5(y,o,Hh(t)+'_c'); m_=[]
    w=SRC[t][0].replace('크',''); 
    for lp,v in em(y): q=vc.score(lp,v,[ph(w),ph(w.replace('걱','거').replace('억','어').replace('-',''))]); m_.append(round(float(q[0]-q[1]),1))
    return t,D2(y),m_,sp(y),round(len(y)/SR,2)
def yo(a):
    t,k,am,f2,f3,wg=a; x=base(t); v,z=span(x,t); y=x
    if wg: y=roundit(x,v,sc=.3,lead=.05,amt=wg,pre=.025,out=.015,lvl=.3)
    y,f=oeu(y,v,z,a=am,f2=f2,f3=f3,tail=.02 if t!='열쇠.' else .03); y=w5(y,x,Hh(t.replace('열쇠','열쐬'))+f'_{k}'); vv,zz=span(y,t); return t,k,D2(y),F(y,vv+.02,zz-.005,.02)[:6],round(rough(y,vv)),sp(y)
if __name__=='__main__':
    J=[('열쇠를 찾아요.',1,1,None,None,0),('열쇠를 찾아요.',2,.55,None,None,.35),('열쇠예요.',1,1,2420,3180,0),('열쇠예요.',2,.6,2420,3180,.35),('열쇠.',1,1,2350,3120,0),('열쇠.',2,.6,2350,3120,.35)]
    with ProcessPoolExecutor(4) as ex:
        A=ex.map(clean,SRC); B=ex.map(yo,J)
        for z in (A,B):
            for r in z: print(*r,flush=True)
    print('끝')
