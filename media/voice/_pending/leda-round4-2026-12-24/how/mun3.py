from mun2 import *
def loop(x,t,add):
    """t초 자리의 한 물결(0.004~0.009초)을 되풀이해 add초쯤 늘임 — 말소리가 다시 나오지 않게"""
    a=int(t*SR); lo,hi=int(.0032*SR),int(.0075*SR); w=x[a-hi:a]; P=max(range(lo,hi),key=lambda s:float(np.dot(w,x[a-s-hi:a-s])/(np.linalg.norm(w)*np.linalg.norm(x[a-s-hi:a-s])+1e-9))); P2=P*2; n=max(1,int(round(add*SR/P2))); seg=x[a-P2:a]; f=P//2; r=.5-.5*np.cos(np.linspace(0,np.pi,f)); y=x[:a].copy()
    for _ in range(n): y[-f:]=y[-f:]*(1-r)+x[a-P2-f:a-P2]*r; y=np.concatenate([y,seg])
    y[-f:]=y[-f:]*(1-r)+x[a-f:a]*r; return np.concatenate([y,x[a:]]).astype(np.float32),n*P2/SR
def mv(a):
    r,k,add,sil=a; t='문 하단 철판'+r; x=rd(V2+Hh(t)+'.mp3'); p=pos(x,t); m=[i for i,q in enumerate(p) if q[1]==3][0]; tc=p[m][2]; W=int(.003*SR)
    hf=lambda q:np.log(np.sum(np.abs(np.fft.rfft(x[q:q+240]*np.hanning(240),1024))[110:470]**2)+1e-7); g=range(int((tc-.06)*SR),int((tc+.07)*SR),48); h=np.array([hf(q) for q in g]); d=h[4:]-h[:-4]; b=g[int(np.argmax(d))+2]   # ㅊ이 터지는 곳
    e=[np.sqrt(np.mean(x[q:q+W]**2)) for q in range(b-int(.035*SR),b-W//2,W//2)]; q=b-int(.035*SR)+int(np.argmin(e))*(W//2)+W//2
    y,ad=loop(x,q/SR-.022,add); q2=q+len(y)-len(x); l=y[:q2].copy(); rr=y[q2:].copy(); f=int(.012*SR); l[-f:]*=np.linspace(1,0,f); rr[:24]*=np.linspace(0,1,24); z=np.concatenate([l,np.zeros(int(sil*SR),np.float32),rr]).astype(np.float32)
    if '비스듬히' in t:
        R=[r_ for r_ in json.load(open('bis3.json')) if os.path.basename(r_[1])[:8]=='80ff04bc'][0]; w=rd(R[1]); j=quiet(w,R[0],'비스듬히',0); i=quiet(z,t,'비스듬히',0); z=jo(z[:i],w[j:]*lv(z)/lv(w))
    y=save(z,Hh(t)+f'_{k}'); return t,k,round(ad,3),sil,D2(y),sp(y),sp(x),[round(tc,3),round(q/SR,3),round(b/SR,3)]
if __name__=='__main__':
    M=[(r,k,a,s) for r in ('은 네모 모양이에요.','은 사각형 모양이에요.','에 직각이 있어요.','은 비스듬히 찍혔어요.') for k,a,s in ((1,.03,.05),(2,.045,.10))]
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(mv,M): print(*r,flush=True)
