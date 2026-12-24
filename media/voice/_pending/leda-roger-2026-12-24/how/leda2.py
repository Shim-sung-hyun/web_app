from leda import *
neg=lambda m: max(m) if m[0]<0 and m[1]<0 else 0     # 두 모델 모두 틀린 꼴을 고를 때만 벌점
def f(c,old):
    l=abs(np.log(c[4]/old[2])); return sum(max(-6,min(y,2.5)) for y in c[2])+2.5*max(-6,neg(c[3]))+.2*sum(max(-6,min(y,1)) for y in c[3])-3*max(0,l-.25)
good=lambda c: not(c[2][0]<0 and c[2][1]<0) and neg(c[3])>-.5
def more(a):
    t,w,s,r,n=a; p=gs(s,r,n)
    if not p: return t,None
    x=rd(p); u,v=sc(em(x),t,w); return t,[s,n,u,v,sp(x),p]
if __name__=='__main__':
    R=json.load(open('leda.json')); n0=int(sys.argv[1]); P='leda2.json'; R=json.load(open(P)) if os.path.exists(P) else R
    for r in R: r['c'].sort(key=lambda c:-f(c,r['old']))
    B=[r for r in R if '억' not in r['t'] and not good(r['c'][0])]; print('모자란 줄',len(B),flush=True); J=[]
    for r in B:
        S=list(dict.fromkeys(c[0] for c in r['c']))[:2]
        if '비스듬히' in r['t']: S.append(r['t'].replace('비스듬히','비스듬, 히').replace('받침대','받침때'))
        if '열쐬' in r['t']: S=[r['t'].replace('열쐬',x) for x in ('열 쒜','열수웨','열 쑤웨')]
        if '열다섯' in r['t']: S=[r['t'].replace('열다섯',x) for x in ('열 따섯','열-따섯','열, 따섯')]
        J+=[(r['t'],r['w'],s,.9 if r['pk'].endswith('90') else .92,n) for s in S for n in (n0,n0+1)]
    with ThreadPoolExecutor(3) as ex: list(ex.map(lambda j:gs(j[2],j[3],j[4]),J))
    D={r['t']:r for r in R}
    with ProcessPoolExecutor(4) as ex:
        for t,c in ex.map(more,J): c and D[t]['c'].append(c)
    for r in R: r['c'].sort(key=lambda c:-f(c,r['old']))
    json.dump(R,open(P,'w'),ensure_ascii=False); B=[r for r in R if '억' not in r['t'] and not good(r['c'][0])]; print('끝, 아직 모자란 줄',len(B)); [print('  ',r['t'],r['old'],r['c'][0][:5]) for r in B]
