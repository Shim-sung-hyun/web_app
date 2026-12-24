from opt2 import *; from concurrent.futures import ThreadPoolExecutor as TP
def d(a): k,p=a; x=rd(p); return k,p,[dec(*vc.emit(to16(x),m)) for m in vc.MODELS],sp(x)
if __name__=='__main__':
    L=[(('횡',r[0],r[1],r[2]),r[-1]) for r in json.load(open('r7.json'))]+[((r[0][:1],r[1],r[2],r[3]),r[-1]) for r in json.load(open('m6.json')) if r[0] in('횡단보도','참외')]
    T=[(t,r,n) for t,r in (('따섯 개.',.92),('따섯 가지 색.',.92),('사먹크.',.92),('삼억.',.92),('삼-억크.',.92)) for n in range(3)]
    with TP(3) as ex: G=list(ex.map(lambda a:gs(*a),T))
    L+=[((t,'','',n),g) for (t,_,n),g in zip(T,G)]
    S={}; [S.setdefault(hashlib.md5(open(p,'rb').read()).hexdigest(),(k,p)) for k,p in L]; L=list(S.values()); print(len(L),flush=True)
    with ProcessPoolExecutor(4) as ex: R=list(ex.map(d,L,chunksize=6))
    json.dump(R,open('dec8.json','w'),ensure_ascii=False); print('끝')
