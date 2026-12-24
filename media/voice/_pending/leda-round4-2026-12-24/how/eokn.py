from ye import *
def qk(x,t,i):
    """i번째 글자 첫소리의 가장 조용한 곳(표본)"""
    p=pos(x,t); j=[n for n,q in enumerate(p) if q[1]==i][0]; a,b=p[j][2]-.035,p[j+1][2]+.01; W=int(.004*SR); e=[np.sqrt(np.mean(x[q:q+W]**2)) for q in range(int(a*SR),int(b*SR),W//2)]; return int(a*SR)+int(np.argmin(e))*(W//2)+W//2
def en(a):
    t,don=a; o=rd(V2+Hh(t)+'.mp3'); d_=rd(V2+Hh(don)+'.mp3'); w=ph(t.replace('백억','배걱')); m=[]
    if t!='삼억':
        i=qk(o,t,1); j=qk(d_,don,len(don)-2); l=o[:i]; r=d_[j:]*lv(o)/lv(d_); z=jo(l,r); f1,f2=f0at(o,i/SR-.05,.04),f0at(d_,j/SR+.08,.04); g=f0at(o,i/SR+.08,.04); at=i/SR
    else:
        v=[q for q in pos(o,t) if q[1]==1][-0 if False else 0][2]; u=[q for q in pos(d_,don) if q[1]==len(don)-1 and q[0] in vc.VOWEL][0][2]; ta,tb=v+.035,u+.03; f1,f2=f0at(o,ta-.01,.02),f0at(d_,tb+.01,.02); g=f0at(o,ta+.02,.02); z=graft(o*rms(d_,tb)/rms(o,ta),ta,d_,tb); z=glideF0(z,ta,f1/f2,.12) if f1 and f2 else z; at=ta
    y=save(z*lv(o)/lv(z),Hh(t)+'_N'+Hh(don)[:3]); a_,b_=(w,ph(t.replace('백억','배거'))) if t!='삼억' else (ph('사먹'),ph('사머'))
    for lp,v_ in em(y): q=vc.score(lp,v_,[a_,b_]); m.append(round(float(q[0]-q[1]),1))
    return t,don,D2(y),m,[round(f1),round(f2),round(g)],round(rough(z,at)),sp(y),sp(o)
if __name__=='__main__':
    J=[(t,d) for t in ('오백억','칠백억','팔백억') for d in ('이백억','사백억','구백억','삼백억')]+[('육백억',d) for d in ('백억','구백억','삼백억')]+[('삼억',d) for d in ('백억','이백억','삼백억')]
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(en,J): print(*r,flush=True)
