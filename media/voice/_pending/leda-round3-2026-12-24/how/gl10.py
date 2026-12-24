from dec8 import *; import glide
def segu(x,said,syl):
    """glide.seg와 같되 '를→ㄹ' 등 표준 꼴이 어긋나도 음절 번호로 찾음"""
    p=[z for z in pos(x,said) if z[1]==syl]; nx=[z for z in pos(x,said) if z[1]==syl+1]; return p[-1][2]-.01,nx[0][2]
def go(a):
    b,f,n,p=a; x=rd(p); out=[]
    try: t0,t1=segu(x,b+f,1)
    except Exception as e: return [str(e)]
    for k in (.0,.015,.03,.045):
        for e in (0,.03):
            y=glide.shorten(x,t0,t1+e,k+.008); r=[dec(*vc.emit(to16(y),m)) for m in vc.MODELS]; q=f'g9/열{Hh(b+f)}_{n}_{int(k*1000)}_{int(e*1000)}.wav'; sf.write(q,y,SR); out.append((b,f,n,k,e,r,round(t0,2),round(t1,2),sp(y),q))
    return out
if __name__=='__main__':
    J=[(r[1],r[2],r[3],r[-1]) for r in json.load(open('m6.json')) if r[0]=='열쇠' and r[1] in('열쑤에','열쑤웨')]
    S={}; [S.setdefault(hashlib.md5(open(j[-1],'rb').read()).hexdigest(),j) for j in J]; print(len(S),flush=True); o=[]
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(go,S.values()): o+=r; json.dump(o,open('gl10.json','w'),ensure_ascii=False,default=float)
    print('끝',len(o))
