from leda import *
E={'오백억':('오배걱','오배거'),'육백억':('육배걱','육배거'),'삼억':('사먹','사머'),'팔백억':('팔배걱','팔배거'),'칠백억':('칠배걱','칠배거')}
def ph(s): return [p for _,p in stdph(s)[1]][0]
def m(x,t):
    o=[]
    for lp,v in em(x): q=vc.score(lp,v,[ph(E[t][0]),ph(E[t][1])]); o.append(round(float(q[0]-q[1]),1))
    return o
def g(a): t,s,n,p=a; x=rd(p); return t,s,n,m(x,t),sp(x),p
if __name__=='__main__':
    L=[]
    for t,S in EOK.items():
        L.append((t,'옛',0,MV+'leda-0.92/'+Hh(t)+'.mp3'))
        for s in S+[t,E[t][0]+'.']:
            for n in (0,1):
                p=gs(s,.92,n); p and L.append((t,s,n,p))
    with ProcessPoolExecutor(3) as ex: R=list(ex.map(g,L))
    json.dump(R,open('eok.json','w'),ensure_ascii=False)
    for t in E:
        z=[r for r in R if r[0]==t]; print(t,'옛',z[0][3:5]); [print('    ',r[1:5]) for r in sorted(z[1:],key=lambda r:-sum(min(q,4) for q in r[3]))[:3]]
