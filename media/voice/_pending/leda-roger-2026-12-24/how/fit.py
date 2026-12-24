import sys; from glide import *; from az import O; import hashlib,os,soundfile as sf
from concurrent.futures import ProcessPoolExecutor
src=lambda s,r='-8%': O+hashlib.sha1((s+r).encode()).hexdigest()[:16]+'.wav'
_c={}
def stdph(t):
    t=re.sub('[^가-힣]','',vc.unfix(t))
    if t not in _c: _c[t]=[(h,[a for a,_ in p]) for h,p in vc.variants(t)[0].items()]
    return t,_c[t]
def marg(em,t,syl=None):
    """syl번째 글자의 홀소리가 풀렸는지만(syl None이면 모든 틀린 꼴) — 모델마다 (가장 나쁜 차이, 무엇)"""
    t,V=stdph(t); r=[]
    for lp,v in em:
        L=vc.score(lp,v,[p for _,p in V]); std,S=V[int(np.argmax(L))]; w=vc.wrongs(t,std)
        if syl is not None: w=[x for x in w if x[0]==syl and x[1].startswith('ㅘ')]
        q=vc.score(lp,v,[S]+[x[2] for x in w]) if w else [0]; r.append(min([(q[0]-a,x[1],std[max(0,x[0]-1):x[0]+2]) for a,x in zip(q[1:],w)] or [(9,'','')])+(max(L)/len(S),))
    return r
em=lambda x:[vc.emit(to16(x),m) for m in vc.MODELS]
def rough(x,at):
    """이은 자리 둘레에서 높은 소리가 튀는 크기(dB)"""
    d=np.abs(np.diff(x,2)); W=48; e=np.array([d[i:i+W].max() for i in range(max(0,int((at-.05)*SR)),int((at+.05)*SR),W)]); return float(20*np.log10(e.max()/(np.median(e)+1e-6)))
def fit(a):
    t,s,g=a; x=rd(src(s)); info=[]
    for ss,ts in g[::-1]:   # 뒤에서부터 줄여야 앞자리가 안 밀림
        a0,b0=seg(x,s if len(g)==1 else s,ss); best=None
        for K in (.015,.03,.045):
            for e in (0,.02,.04):
                if b0+e-a0-K<.012: continue
                y=shorten(x,a0,b0+e,K); m=marg(em(y),t,ts); z=min(q[0] for q in m); f=min(z,2.5)+.4*min(0,z)-.12*max(0,rough(y,a0+K)-14)-(K==.045)*.2
                if best is None or f>best[0]: best=(f,round(z,1),K,e,round(rough(y,a0+K)),y)
        info.append(best[1:5]); x=best[5]
    m=marg(em(x),t); sf.write(OUT+hashlib.sha1(t.encode()).hexdigest()[:16]+'.wav',x,SR); return t,info,[(round(a,1),b[:9],c,round(d,2)) for a,b,c,d in m]
OUT='/tmp/claude-0/s/522333209701/scratchpad/pron/n010/'
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True); J=json.load(open('plan010.json')); P=OUT+'r.json'; R=json.load(open(P)) if os.path.exists(P) else {}
    J=[j for j in J if j[0] not in R and os.path.exists(src(j[1])) and os.path.getsize(src(j[1]))>3000]
    if len(sys.argv)>1: J=J[:int(sys.argv[1])]
    with ProcessPoolExecutor(4) as ex:
        for t,i,m in ex.map(fit,J): R[t]=[i,m]; print(t,i,m,flush=True); json.dump(R,open(P,'w'),ensure_ascii=False)
