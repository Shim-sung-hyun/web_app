from f2 import *; from gg import gs
O2='/tmp/claude-0/s/522333209701/scratchpad/pron/opt/'; os.makedirs(O2,exist_ok=True)
def voiced(x):
    """목청이 울리기 시작하는 곳(초): 되풀이가 뚜렷해지는 첫 자리"""
    p=parselmouth.Sound(x.astype(np.float64),SR).to_pitch(time_step=.005,pitch_floor=130,pitch_ceiling=400); f=p.selected_array['frequency']; t=p.xs()
    for i in range(len(f)-4):
        if (f[i:i+4]>0).all(): return t[i]
def soft(x,asp=.05,g=.55):
    """첫 ㅋ의 터짐을 버리고 ㅎ 바람 asp초만 부드럽게 남김"""
    v=voiced(x); a=max(0,int((v-asp)*SR)); y=x[a:].copy(); n=int((v*SR)-a); r=np.linspace(0,1,n)**1.0; y[:n]*=g*np.sin(r*np.pi/2)+ (1-g)*np.clip((r-.75)*4,0,1); return np.concatenate([np.zeros(int(.04*SR),np.float32),y]).astype(np.float32),round(v,3)
def quiet(x,t,w,k):
    """w의 k번째 글자 첫소리(ㄷ)의 가장 조용한 곳"""
    p=pos(x,t); s=re.sub('[^가-힣]','',vc.unfix(t)); i=s.index(w)+k; j=[n for n,q in enumerate(p) if q[1]==i][0]; a,b=p[j][2]-.03,p[j+1][2]+.02; W=int(.004*SR); e=[np.sqrt(np.mean(x[q:q+W]**2)) for q in range(int(a*SR),int(b*SR),W//2)]; return int(a*SR)+int(np.argmin(e))*(W//2)+W//2
def jo(l,r,f=.006): n=int(f*SR); q=np.linspace(0,1,n); return np.concatenate([l[:-n],l[-n:]*(1-q)+r[:n]*q,r[n:]]).astype(np.float32)
def chk(y,t):
    o=[]
    for lp,v in em(y):
        P=lambda s:max(vc.score(lp,v,[p for _,p in stdph(s)[1]])); r=t.replace('횡단보도',''); a=P('휑단보도'+r); q={b:P(b+'단보도'+r) for b in ('퀭','행','훵','홍','왱')}; m=max(q,key=q.get); o.append((round(float(a-q[m]),1),m))
    return o
if __name__=='__main__':
    V9=MV+'leda-0.90/'
    for n in (0,1):
        t='횡단보도를 찾아요.'; x=rd(gs('퀭단보도를 찾아요.',.9,n))
        for asp in (.045,.07):
            y,v=soft(x,asp); sf.write(O2+f'hwe{n}_{int(asp*1000)}.wav',y,SR); print(n,asp,'울림 시작',v,chk(y,t),rise(y,t,'횡단보도',0),sp(y),flush=True)
    y=rd(O2+'hwe0_70.wav'); i=quiet(y,'횡단보도를 찾아요.','횡단보도',1)
    for r in ('예요.','.'):
        o=rd(V9+Hh('횡단보도'+r)+'.mp3'); j=quiet(o,'횡단보도'+r,'횡단보도',1); L=lambda z:np.sqrt(np.mean(z[np.abs(z)>.01]**2)); z=jo(y[:i]*(L(o)/L(y)),o[j:]); sf.write(O2+f'hwe_{Hh("횡단보도"+r)}.wav',z,SR); print(r,chk(z,'횡단보도'+r),rise(z,'횡단보도'+r,'횡단보도',0),sp(z),sp(o),flush=True)
