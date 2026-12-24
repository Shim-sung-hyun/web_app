from opt import *; from hear2 import dec
def setp(x,t,w,ks,want=.15):
    """w의 ks번째 글자 앞마다 쉼을 want초로"""
    info=[]
    for k in ks[::-1]:
        p=pos(x,t); s=re.sub('[^가-힣]','',t); i=s.index(w)+k; n=[m for m,q in enumerate(p) if q[1]==i][0]; a=int((p[n-1][2]-.01)*SR); b=int((p[n][2]+.04)*SR); W=int(.004*SR)
        e=np.array([np.sqrt(np.mean(x[q:q+W]**2)) for q in range(a,b,W)]); th=np.sqrt(np.mean(x[np.abs(x)>.01]**2))*.06; m=int(np.argmin(e)); l=r=m
        while l>0 and e[l-1]<th: l-=1
        while r<len(e)-1 and e[r+1]<th: r+=1
        q0,q1=a+l*W,a+(r+1)*W; have=(q1-q0)/SR if e[m]<th else 0; info.append(round(have,2)); f=int(.008*SR)
        if have==0: q0=q1=a+m*W
        L=x[:q0].copy(); R=x[q1:].copy(); L[-f:]*=np.linspace(1,0,f); R[:f]*=np.linspace(0,1,f); x=np.concatenate([L,np.zeros(int(want*SR),np.float32),R]).astype(np.float32)
    return x,info[::-1]
if __name__=='__main__':
    O=json.load(open('opt.json')); V2=MV+'leda-0.92/'; V9=MV+'leda-0.90/'
    st=rd('/home/user/web_app/media/voice/_pending/leda-roger-2026-12-24/leda-0.90/'+Hh('열쐬를 바구니에 담았어요.')+'.mp3'); o=rd(V9+Hh('열쐬를 찾아요.')+'.mp3'); print([(q[0],q[1],q[2]) for q in pos(st,'열쇠를 바구니에 담았어요.')][:12]); print([(q[0],q[1],q[2]) for q in pos(o,'열쇠를 찾아요.')],len(o)/SR)
    for e in O:
        if e[0]=='열쇠' and '찾아' in e[1]: y=rd(OP+e[3][0][1]+'.mp3'); print(e[3][0],[dec(*vc.emit(to16(y),m)) for m in vc.MODELS],sp(y))
    O=[e for e in O if e[0]!='문 하단 철판']
    for r in ('은 네모 모양이에요.','은 사각형 모양이에요.','에 직각이 있어요.'):
        t='문 하단 철판'+r; q=[]; old=rd(V2+Hh(t)+'.mp3')
        for n in (0,1): z,p=setp(rd(gs('문, 하단, 철판'+r,.92,n)),t,'문하단철판',(1,3)); print(r,n,'원래 쉼',p,sp(z),sc(em(z),t,'문하단철판')); q.append((str(n),out(z,old,hashlib.sha1((t+str(n)).encode()).hexdigest()[:12])))
        O.append(['문 하단 철판',t,V2+Hh(t)+'.mp3',q])
    json.dump(O,open('opt.json','w'),ensure_ascii=False)
