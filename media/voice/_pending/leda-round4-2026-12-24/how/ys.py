from rs2 import *
from parselmouth.praat import call
AP=R4+'../round3/'+Hh('열쐬를 찾아요.')+'_1.mp3'
def glideF0(z,tj,ratio,over=.16):
    """tj초 뒤의 목소리 높이를 ratio배에서 시작해 over초에 걸쳐 제 높이로 돌아오게(PSOLA)"""
    if abs(12*np.log2(ratio))<.3: return z
    s=parselmouth.Sound(z.astype(np.float64),SR); m=call(s,'To Manipulation',.005,130,450); pt=call(m,'Extract pitch tier'); n=call(pt,'Get number of points'); P=[(call(pt,'Get time from index',i),call(pt,'Get value at index',i)) for i in range(1,n+1)]
    call(pt,'Remove points between',0,s.duration); 
    for t,f in P:
        k=1 if t<tj else ratio**max(0,1-(t-tj)/over); call(pt,'Add point',t,f*k)
    call([pt,m],'Replace pitch tier'); y=call(m,'Get resynthesis (overlap-add)').values[0].astype(np.float32); y=y[:len(z)]; y=np.pad(y,(0,len(z)-len(y))); a=int((tj-.03)*SR); n=int(.01*SR); r=np.linspace(0,1,n); y[:a]=z[:a]; y[a:a+n]=z[a:a+n]*(1-r)+y[a:a+n]*r; return y
def g3(a):
    f,oa,ob=a; t='열쇠'+f; x=rd(AP); y=rd(path(t)); va=onset(x,'열쇠를 찾아요.','열쇠'); vb=onset(y,t,'열쇠'); ta,tb=va+oa,vb+ob; fa,fb=f0at(x,ta-.01,.02),f0at(y,tb+.01,.02); z=graft(x*rms(y,tb)/rms(x,ta),ta,y,tb); z=glideF0(z,ta,fa/fb) if fa and fb else z; q=f'g9/ys{Hh(t)[:4]}_{int(oa*1000)}_{int(ob*1000)}.wav'; sf.write(q,z,SR); return a,D2(z),marg(z,t,'열쇠'),[round(va,3),round(vb,3),round(fa),round(fb)],sp(z),round(rough(z,ta)),q
if __name__=='__main__':
    x=rd(AP); print('고르신 것',D2(x),marg(x,'열쇠를 찾아요.','열쇠'),pos(x,'열쇠를 찾아요.')[2:6],flush=True)
    J=[(f,a,b) for f in ('예요.','.',',','') for a in (.045,.06,.075) for b in (.04,.07)]; R=[]
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(g3,J): R.append(r); print(*r,flush=True)
    json.dump(R,open('ys.json','w'),ensure_ascii=False,default=float); print('끝')
