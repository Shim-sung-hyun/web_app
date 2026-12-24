from gapw import *; import importlib.util
sp0=importlib.util.spec_from_file_location('va','/home/user/web_app/tools/voice-add.py'); va=importlib.util.module_from_spec(sp0); sp0.loader.exec_module(va)
F='/tmp/claude-0/s/522333209701/scratchpad/pron/finalL/'
def lev(x): y=x[np.abs(x)>.01]; return 20*np.log10(np.sqrt(np.mean(y**2)))
def close(x,t,w,keep=.04):
    """낱말 w 안의 쉼을 keep초로 줄임"""
    tt,V=stdph(t); s=re.sub('[^가-힣]','',t); ww=re.sub('[^가-힣]','',w); i0=s.index(ww); lp,v=vc.emit(to16(x),vc.MODELS[1]); L=vc.score(lp,v,[q for _,q in V]); std,S=V[int(np.argmax(L))]
    P=[n for n,(a,k) in enumerate(vc.phones([vc.dec(c) for c in std])) if i0<=k<i0+len(ww)]; al=vc.align(lp,[v[a] for a in S]); a=int(max(0,al[P[0]][0]*.02-.2)*SR); b=int((al[P[-1]][1]*.02-.2)*SR)
    W=int(.005*SR); e=np.array([np.sqrt(np.mean(x[a+i*W:a+(i+1)*W]**2)) for i in range((b-a)//W)]); q=e<np.sqrt(np.mean(x[np.abs(x)>.01]**2))*.05; best=(0,0); c=0
    for i,z in enumerate(q):
        c=c+1 if z else 0
        if c>best[0]: best=(c,i+1)
    n,j=best; p0,p1=a+(j-n)*W,a+j*W; h=int(keep*SR/2); f=int(.003*SR)
    if p1-p0<=2*h: return x
    l=x[:p0+h].copy(); r=x[p1-h:].copy(); l[-f:]*=np.linspace(1,0,f); r[:f]*=np.linspace(0,1,f); return np.concatenate([l,r])
def fin(p,o,out,cl=None):
    x=rd(p); x=close(x,*cl) if cl else x; x=np.clip(x*10**((lev(o)-lev(x))/20),-.98,.98); on=np.where(np.abs(x)>.01)[0][0]; oo=np.where(np.abs(o)>.01)[0][0]; x=va.trim_tail(x[max(0,on-max(min(oo,int(.15*SR)),int(.03*SR))):]); va.to_mp3(x,out)
def do(r):
    os.makedirs(F+r['pk'],exist_ok=True); o=rd(MV+r['pk']+'/'+Hh(r['t'])+'.mp3'); q=F+r['pk']+'/'+Hh(r['t'])+'.mp3'; mm='문 하단 철판' in r['t']; A=[c for c in r['c'] if '문, 하단' in c[0]] if mm else r['c']; c=A[0]; cut=not mm and '억' not in r['t'] and (c[6] if len(c)>6 else 0)>.07; fin(c[5],o,q,(r['t'],r['w']) if cut else None); y=rd(q); e=em(y)
    if '문 하단 철판' in r['t']:
        b=[c for c in r['c'] if '문 하단, ' in c[0]]; b and fin(b[0][5],o,F+'B_'+Hh(r['t'])+'.mp3')
    return r['pk'],r['t'],r['w'],c[0]+(' (쉼 줄임)' if cut else ''),r['old'],(list(sc(e,r['t'],r['w'])) if '억' not in r['t'] else c[2:4])+[sp(y)]
if __name__=='__main__':
    R=json.load(open('leda3.json')); E={}
    for t,s,n,m,l,p in json.load(open('eok.json')):
        if s!='옛': E.setdefault(t,[]).append([s,n,m,m,l,p])
    for r in R:
        if r['t'] in E: r['c']=sorted(E[r['t']],key=lambda c:-sum(min(q,4) for q in c[2]))
    with ProcessPoolExecutor(4) as ex: o=list(ex.map(do,R))
    json.dump(o,open('finalL.json','w'),ensure_ascii=False); print('끝',len(o))
    B=lambda m:m[0]<0 and m[1]<0
    print('낱말 틀림',[(x[1],x[3],x[5]) for x in o if B(x[5][0])]); print('줄 전체가 옛것보다 나쁨',[(x[1],x[4],x[5]) for x in o if B(x[5][1]) and max(x[5][1])<max(x[4][1])-1]); print('길이 비',sorted(round(x[5][2]/x[4][2],2) for x in o)[::8])
