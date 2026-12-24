from dip import *; from gg import gs
O2='/tmp/claude-0/s/522333209701/scratchpad/pron/opt/'; os.makedirs(O2,exist_ok=True)
def envl(x,ms=3): W=int(ms/1000*SR); return np.array([np.sqrt(np.mean(x[i*W:(i+1)*W]**2))+1e-7 for i in range(len(x)//W)]),W
def rel(x,burst=.04,gain=.7,clo=(.05,.09)):
    """'…걱크'에서 ㅋ이 터지는 첫 burst초만 남기고 ㅡ는 버림. 막힘은 clo 범위로 맞춤"""
    e,W=envl(x); on=np.where(e>e.max()*.04)[0]; s,z=on[0],on[-1]; best=None;i=s
    while i<z:                                   # 가장 긴 조용한 곳(ㄱ+ㅋ 막힘)
        if e[i]<e.max()*.035:
            j=i
            while j<z and e[j]<e.max()*.035: j+=1
            if (best is None or j-i>best[1]-best[0]) and i-s>.15/.003: best=(i,j)
            i=j
        else: i+=1
    if not best: return None
    a,b=best[0]*W,best[1]*W; c=(b-a)/SR; k=min(max(c,clo[0]),clo[1]); head=x[:a+int(k*SR/2)] if c>=k else np.concatenate([x[:a],np.zeros(int(k*SR/2),np.float32)]); mid=x[b-int(k*SR/2):b] if c>=k else np.zeros(int(k*SR/2),np.float32)
    n=int(burst*SR); t=x[b:b+n].copy()*gain; t*=np.concatenate([np.ones(n//2),np.linspace(1,0,n-n//2)]); return np.concatenate([head,mid,t,np.zeros(int(.12*SR),np.float32)]).astype(np.float32),round(c,3)
def ph(s): return [p for _,p in stdph(s)[1]][0]
if __name__=='__main__':
    for t,w in (('오백억','오배걱'),('육백억','육배걱'),('칠백억','칠배걱'),('팔백억','팔배걱'),('삼억','사먹')):
        for n in range(3):
            x=rd(gs(w+'크.',.92,n)); r=rel(x)
            if r is None: print(t,n,'막힘 못 찾음'); continue
            y,c=r; m=[]
            for lp,v in em(y): q=vc.score(lp,v,[ph(w),ph(w[:-1]+{'걱':'거','먹':'머'}[w[-1]]),ph(w+'크')]); m.append((round(float(q[0]-q[1]),1),round(float(q[0]-q[2]),1)))
            sf.write(O2+f'{Hh(t)}_{n}.wav',y,SR); print(t,n,'원래 막힘',c,'말 길이',sp(y),'(ㄱ 빠진 꼴보다, 크 붙은 꼴보다)',m,flush=True)
