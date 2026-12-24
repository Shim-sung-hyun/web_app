from ye import *
def a3(a):
    k,p,said,oa,ob=a; t='열쇠예요.'; x=rd(p); y=rd(path(t)); va=onset(x,said,'열쇠'); vb=onset(y,t,'열쇠'); ta,tb=va+oa,vb+ob; fa,fb=f0at(x,ta-.01,.02),f0at(y,tb+.01,.02); z=graft(x*rms(y,tb)/rms(x,ta),ta,y,tb); z=glideF0(z,ta,fa/fb) if fa and fb else z; q=f'g9/yk{k}_{int(oa*1000)}_{int(ob*1000)}.wav'; sf.write(q,z,SR); return k,oa,ob,D2(z),marg(z,t,'열쇠'),[round(fa),round(fb)],sp(z),q
def a4(t):
    y=rd(V2+Hh(t)+'.mp3'); w=t.replace('백억','배걱').replace('삼배','삼배'); m=[]
    for lp,v in em(y): q=vc.score(lp,v,[ph(w),ph(w.replace('걱','거'))]); m.append(round(float(q[0]-q[1]),1))
    return t,D2(y),m,sp(y)
if __name__=='__main__':
    P='g9/la41f4d_3_35.wav'; Q='g9/lab59fb_2_35.wav'
    with ProcessPoolExecutor(4) as ex:
        a=ex.map(a3,[(k,p,s,oa,ob) for k,p,s in (('i',P,'열쇠이에요.'),('c',Q,'열쇠예요.')) for oa in (.07,.1) for ob in (.07,.1)]); b=ex.map(a4,('백억','이백억','삼백억','사백억','구백억'))
        for z in (a,b):
            for r in z: print(*r,flush=True)
