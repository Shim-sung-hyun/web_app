from r4a import *
N=1024; HOP=48; WL=480; win=np.hanning(WL+1)[:WL].astype(np.float64)
def stft(x):
    pad=np.concatenate([np.zeros(WL//2),x.astype(np.float64),np.zeros(WL)]); n=(len(pad)-WL)//HOP+1; return np.array([np.fft.rfft(pad[i*HOP:i*HOP+WL]*win,N) for i in range(n)]),len(x)
def istft(S,L):
    y=np.zeros(len(S)*HOP+N+WL); w=np.zeros_like(y)
    for i,s in enumerate(S): y[i*HOP:i*HOP+WL]+=np.fft.irfft(s,N)[:WL]*win; w[i*HOP:i*HOP+WL]+=win**2
    return (y/np.maximum(w,1e-6))[WL//2:WL//2+L].astype(np.float32)
def env(S,c=56,it=12):
    """켑스트럼으로 다듬은 울림(배음 골을 메운 참 덮개)"""
    L=np.log(np.abs(S)+1e-7); T=L.copy(); E=L
    for _ in range(it):
        q=np.fft.irfft(T,N,axis=1); q[:,c:N-c]=0; E=np.fft.rfft(q,N,axis=1).real; T=np.maximum(L,E)
    return E
fr=lambda t:int(round(t*SR/HOP))
_src=None
def wsrc():
    """레다 '웽단보도를 찾아요.'의 '웨' 앞머리 덮개와 F2"""
    global _src
    if _src is None:
        x=rd(gs('웽단보도를 찾아요.',.9,0)); from hwe import voiced; S,L=stft(x); _src=(env(S),voiced(x),x)
    return _src
def roundit(x,v0,sc=1.0,pre=.05,amt=1.0,hold=.0,out=.03,lead=.02,dur=.10,lvl=1.0):
    """x의 v0초(ㅔ 홀소리 시작)부터 '웨'의 울림을 입힘. dur: 웨에서 가져올 길이, sc: 그 길이를 줄이는 비율, pre: 앞 바람(ㅎ·ㅆ)에도 둥근 울림을 거는 초"""
    Es,vs,xs=wsrc(); S,L=stft(x); E=env(S); a=fr(v0); n=fr(dur*sc); m=E[a+n:a+n+fr(.03)].mean(0); ms=Es[fr(vs+lead+dur):fr(vs+lead+dur)+fr(.03)].mean(0); off=(m[8:150].mean()-ms[8:150].mean())
    G=np.zeros_like(E); o=fr(out)
    for i in range(n+o):
        k=min(fr(vs+lead)+int(i/sc),fr(vs+lead+dur)+o); al=amt*(1 if i<n-o else max(0,1-(i-(n-o))/(2*o))); d=Es[k]+off-E[a+i]; dc=d[8:150].mean(); G[a+i]=al*(d-dc*(1-lvl))
    p=fr(pre)
    for i in range(p):
        z=a-1-i
        if z<0: break
        d=Es[fr(vs+lead)]-E[z]; d-=np.log(np.sum(np.exp(E[z]+d))/np.sum(np.exp(E[z]))); G[z]=amt*(1-i/p)*d
    G=np.clip(G,-3.2,1.6); y=istft(S*np.exp(G),L); return y
if __name__=='__main__':
    from hwe import voiced
    Es,vs,xs=wsrc(); print('웨 시작',round(vs,3),[int(v) if v==v else 0 for v in [parselmouth.Sound(xs.astype(np.float64),SR).to_formant_burg(time_step=.005,max_number_of_formants=5,maximum_formant=5500,window_length=.02).get_value_at_time(2,vs+.01*i) for i in range(18)]])
    t='횡단보도를 찾아요.'; o=rd(V9+Hh(t)+'.mp3') if 'V9' in globals() else rd(MV+'leda-0.90/'+Hh(t)+'.mp3'); print(voiced(o),pos(o,t)[:5],D2(o),rise(o,t,'횡단보도',0))
    y=roundit(o,voiced(o)); print(np.sqrt(np.mean((istft(*stft(o))-o)**2))/np.sqrt(np.mean(o**2)),D2(y),rise(y,t,'횡단보도',0))
