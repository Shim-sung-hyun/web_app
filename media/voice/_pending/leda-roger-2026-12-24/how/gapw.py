from leda2 import *
def wgap(x,t,w):
    """낱말 w 안에서 가장 긴 조용한 곳(초)"""
    tt,V=stdph(t); s=re.sub('[^가-힣]','',t); ww=re.sub('[^가-힣]','',w); i0=s.index(ww); lp,v=vc.emit(to16(x),vc.MODELS[1]); L=vc.score(lp,v,[q for _,q in V]); std,S=V[int(np.argmax(L))]
    P=[n for n,(a,k) in enumerate(vc.phones([vc.dec(c) for c in std])) if i0<=k<i0+len(ww)]; al=vc.align(lp,[v[a] for a in S]); a=al[P[0]][0]*.02-.2; b=(al[P[-1]][1])*.02-.2
    y=x[int(max(0,a)*SR):int(b*SR)]; W=int(.005*SR); e=np.array([np.sqrt(np.mean(y[i*W:(i+1)*W]**2)) for i in range(len(y)//W)]); full=np.sqrt(np.mean(x[np.abs(x)>.01]**2)); q=e<full*.05; m=c=0
    for z in q: c=c+1 if z else 0; m=max(m,c)
    return round(m*.005,3)
def h(r):
    for c in r['c'][:7]:
        if len(c)==6: c.append(wgap(rd(c[5]),r['t'],r['w']))
    o=wgap(rd(MV+r['pk']+'/'+Hh(r['t'])+'.mp3'),r['t'],r['w']); 
    g=lambda c:-(f(c,r['old'])-25*max(0,(c[6] if len(c)>6 else .3)-.07)-(20 if '쑤웨' in c[0] or '수웨' in c[0] else 0)); r['c'].sort(key=g); r['og']=o; return r
if __name__=='__main__':
    R=json.load(open('leda2.json'))
    with ProcessPoolExecutor(4) as ex: Z=list(ex.map(h,[r for r in R if '억' not in r['t']],chunksize=3))
    json.dump(Z+[r for r in R if '억' in r['t']],open('leda3.json','w'),ensure_ascii=False); print('끝')
    for r in Z:
        c=r['c'][0]
        if c[6]>.07 or not good(c): print('  ',r['t'],r['old'],r['og'],c[:5],c[6])
