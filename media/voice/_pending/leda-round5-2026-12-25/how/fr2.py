from r6 import *; from ggl import gl; from parselmouth.praat import call
def f0c(x):
    p=parselmouth.Sound(x.astype(np.float64),SR).to_pitch(time_step=.005,pitch_floor=130,pitch_ceiling=450); f=p.selected_array['frequency']; return p.xs(),f
def sib(x,v):
    """v초 앞 ㅅ 마찰의 시작(초): 높은 소리(4kHz 위)가 커지는 곳"""
    b=np.append(0,np.diff(np.diff(x,prepend=0),prepend=0))[1:]; W=int(.004*SR); i=int(v*SR)//W; h=np.array([np.sqrt(np.mean(b[k*W:(k+1)*W]**2)) for k in range(i)]); lo=max(0,i-60); m=h[lo:i].max(); k=lo+int(np.argmax(h[lo:i]))
    while k>lo and h[k]>m*.12: k-=1
    return (k+1)*W/SR
def fit(y,tv,te,x,v,z,dur):
    """프랑스어 조각 y[tv~te] 홀소리를 옛 소리 x[v~z]의 높낮이와 길이로"""
    s=parselmouth.Sound(y.astype(np.float64),SR); m=call(s,'To Manipulation',.005,130,450); pt=call(m,'Extract pitch tier'); call(pt,'Remove points between',0,s.duration); T,f=f0c(x); ok=(T>=v)&(T<=z)&(f>0); 
    if ok.sum()<3: return None
    for t in np.arange(tv,te+.001,.01): call(pt,'Add point',float(t),float(np.interp(v+(t-tv)/(te-tv)*(z-v),T[ok],f[ok])))
    d=call(m,'Extract duration tier'); r=dur/(te-tv)
    for t,k in ((tv-.004,1),(tv,r),(te,r),(te+.004,1)): call(d,'Add point',float(t),float(k))
    call([pt,m],'Replace pitch tier'); call([d,m],'Replace duration tier'); return call(m,'Get resynthesis (overlap-add)').values[0].astype(np.float32)
FR={'열쇠.':[('Ceux.',.7,0),('Ceux.',.7,1),('Ceux…',.7,1)],'열쇠예요.':[('Ceux hier.',.7,1),('Ceux hier.',.92,0),('Ceux.',.7,0)],'열쇠를 찾아요.':[('Ceux-là.',.92,1),('Ceux-là.',.7,0),('Ceux.',.92,1)]}
def go(a):
    t,k=a; txt,r,n=FR[t][k]; x=base(t); v,z=span(x,t); y=rd(gl(txt,'fr-FR',r,n)); T,f=f0c(y); i=[i for i in range(len(f)-4) if (f[i:i+5]>0).all() and T[i]>.05][0]; tv=float(T[i]); 
    j=i
    while j<len(f) and f[j]>0: j+=1
    te=float(T[j-1]); 
    if 'là' in txt or 'hier' in txt: te=min(te,tv+(.13 if 'là' in txt else .17))
    sy,sx=sib(y,tv),sib(x,v); w=fit(y,tv,te,x,v,min(z,v+.33),min(z-v,.3)); 
    if w is None: return t,k,'높낮이 없음'
    dur=min(z-v,.3); g=np.sqrt(np.mean(x[int((v+.02)*SR):int((v+min(.09,z-v))*SR)]**2)/np.mean(w[int((tv+.02)*SR):int((tv+min(.09,dur))*SR)]**2)); w=w*g
    if t=='열쇠.': o=jo(x[:int(sx*SR)],w[int(sy*SR):int((tv+dur+.06)*SR)]); q=int((dur*.55+.06)*SR); o[-q:]*=np.cos(np.linspace(0,1,q)*np.pi/2)**1.5; o=np.concatenate([o,np.zeros(int(.2*SR),np.float32)])
    else:
        head=jo(x[:int(sx*SR)],w[int(sy*SR):int((tv+dur+.02)*SR)]); ta=sx-.0+(tv+dur-sy)-.006; o=graft(head,ta,x,z,f=.018)
    nv=sx+tv-sy-.006; return t,k,D2(o),marg(o,t,'열쇠'),F(o,nv+.02,nv+dur,.03)[:5],round(rough(o,nv+dur)),[round(q,2) for q in (v,z,tv,te,v-sx,tv-sy)],w5(o,x,Hh(t.replace('열쇠','열쐬'))+f'_f{k}').size
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(go,[(t,k) for t in FR for k in range(3)]): print(*r[:-1],flush=True)
