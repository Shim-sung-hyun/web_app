from dec8 import *; import glide
def go(a):
    w,b,f,n,p=a; x=rd(p); out=[]
    try: t0,t1=glide.seg(x,b+f,1)
    except Exception as e: return []
    for k in (.0,.012,.025,.04,.06):
        for e in (0,.02):
            try: y=glide.shorten(x,t0,t1+e,k+.008)
            except Exception: continue
            r=[dec(*vc.emit(to16(y),m)) for m in vc.MODELS]; q=f'g9/{w[0]}{Hh(b+f)}_{n}_{int(k*1000)}_{int(e*1000)}.wav'; sf.write(q,y,SR)
            try: dd=dip(y,w+f,w,1)
            except Exception: dd=None
            out.append((w,b,f,n,k,e,r,dd,sp(y),round(t1-t0,3),q))
    return out
if __name__=='__main__':
    J=[(r[0],r[1],r[2],r[3],r[-1]) for r in json.load(open('m6.json')) if (r[0],r[1]) in(('참외','차무웨'),('참외','차무에'),('열쇠','열쑤에'),('열쇠','열쑤웨'))]
    S={}; [S.setdefault(hashlib.md5(open(j[-1],'rb').read()).hexdigest(),j) for j in J]; o=[]
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(go,S.values()): o+=r; json.dump(o,open('gl9.json','w'),ensure_ascii=False,default=float)
    print('끝',len(o))
