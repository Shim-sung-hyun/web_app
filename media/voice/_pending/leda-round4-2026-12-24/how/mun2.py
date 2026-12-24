from mun import *; from rs1 import stretch
def mu(a):
    r,k,add,sil=a; t='문 하단 철판'+r; x=rd(V2+Hh(t)+'.mp3'); p=pos(x,t); m=[i for i,q in enumerate(p) if q[1]==3][0]; tn=p[m-1][2]; tc=p[m][2]; W=int(.003*SR); a0=int((tc-.05)*SR); b0=int((tc+.05)*SR); e=[np.sqrt(np.mean(x[q:q+W]**2)) for q in range(a0,b0,W)]; q=a0+int(np.argmin(e))*W+W//2
    y=stretch(x,q/SR-.035,add); q2=q+len(y)-len(x); f=int(.006*SR); l=y[:q2].copy(); rr=y[q2:].copy(); l[-f:]*=np.linspace(1,0,f); rr[:f//2]*=np.linspace(0,1,f//2); z=np.concatenate([l,np.zeros(int(sil*SR),np.float32),rr]).astype(np.float32)
    if '비스듬히' in t:
        R=[r_ for r_ in json.load(open('bis3.json')) if os.path.basename(r_[1])[:8]=='80ff04bc'][0]; w=rd(R[1]); j=quiet(w,R[0],'비스듬히',0); i=quiet(z,t,'비스듬히',0); z=jo(z[:i],w[j:]*lv(z)/lv(w))
    y=save(z,Hh(t)+f'_{k}'); return t,k,D2(y),round(rough(z,q/SR-.035)),sp(y),sp(x)
def yd(a):
    f,k,cl,cut=a; t='열다섯 '+f; x=rd(V2+Hh(t)+'.mp3'); p=pos(x,t); m=[i for i,q in enumerate(p) if q[1]==1][0]; td=p[m][2]; ta=p[m+1][2]; W=int(.003*SR); a0=int((td-.05)*SR); b0=int((ta+.01)*SR); e=np.array([np.sqrt(np.mean(x[q:q+W]**2)) for q in range(a0,b0,W)]); n=int(np.argmin(e)); q=a0+n*W+W//2
    # ㄹ 끝을 0.012초로 닫고, 막힘 cl초, 터짐부터 다시(cut: 터짐 앞의 웅웅거림을 버리는 초)
    d=np.abs(np.diff(x[q:q+int(.06*SR)],2)); g=q+max(0,int(np.argmax(d>d.max()*.35))-int(.002*SR)); l=x[:q].copy(); h=int(.012*SR); l[-h:]*=np.linspace(1,0,h); r=x[g+int(cut*SR):].copy(); r[:24]*=np.linspace(0,1,24); z=np.concatenate([l,np.zeros(int(cl*SR),np.float32),r]).astype(np.float32); y=save(z,Hh(t)+f'_{k}'); return t,k,cl,cut,D2(y),sc(em(y),t,'열다섯')[0],dip(y,t,'열다섯',1),sp(y),sp(x),[round(q/SR,3),round(g/SR,3)]
if __name__=='__main__':
    M=[(r,k,a,s) for r in ('은 네모 모양이에요.','은 사각형 모양이에요.','에 직각이 있어요.','은 비스듬히 찍혔어요.') for k,a,s in ((1,.03,.04),(2,.045,.09))]
    Y=[(f,10+i,cl,c) for f in ('개.','가지 색.') for i,(cl,c) in enumerate(((.03,0),(.045,0),(.06,0),(.08,0),(.045,.004),(.06,.008)))]
    with ProcessPoolExecutor(3) as ex:
        A=ex.map(mu,M); B=ex.map(yd,Y)
        for r in A: print(*r,flush=True)
        for r in B: print(*r,flush=True)
    print('끝')
