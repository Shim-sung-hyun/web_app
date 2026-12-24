from rs1 import *
import sys
BADS={'횡단보도':['행단보도','훵단보도','홍단보도','힝단보도','왱단보도'],'참외':['차메','차머','차모','차무','차미'],'열쇠':['열쎄','열써','열쏘','열쑤','열세','열씨']}; GD={'횡단보도':'휑단보도','참외':'차뭬','열쇠':'열쒜'}
def onset(x,t,w):
    """ㅚ 홀소리가 시작하는 초"""
    if w=='횡단보도': return voiced(x)
    p=pos(x,t); v=[z for z in p if z[1]==1][-1][2]
    if w=='열쇠':   # ㅆ 뒤 목청이 울리기 시작하는 곳
        F=parselmouth.Sound(x.astype(np.float64),SR).to_pitch(time_step=.004,pitch_floor=130,pitch_ceiling=450); T=F.xs(); f=F.selected_array['frequency']; c=[T[i] for i in range(len(T)-3) if v-.07<T[i]<v+.08 and (f[i:i+3]>0).all() and f[i-1]==0]; return float(c[0]) if c else v
    W=int(.004*SR); from numpy.fft import rfft   # ㅁ 뒤 1kHz 위 힘이 가장 가파르게 커지는 곳
    e=[]; ts=np.arange(v-.06,v+.05,.004)
    for z in ts: y=x[int((z-.006)*SR):int((z+.006)*SR)]; s=np.abs(rfft(y*np.hanning(len(y)),1024))**2; e.append(np.log(s[43:170].sum()+1e-9))
    d=np.diff(np.convolve(e,np.ones(3)/3,'same')); return float(ts[int(np.argmax(d[1:-1]))+1])
def marg(x,t,w):
    o=[]; f=t[len(w):]
    for lp,v in em(x):
        P=lambda s:max(vc.score(lp,v,[p for _,p in stdph(s+f)[1]])); a=P(GD[w]); q={b:P(b) for b in BADS[w]}; m=max(q,key=q.get); o.append((round(float(a-q[m]),1),m))
    return o
def path(t): return V9+Hh(t.replace('열쇠','열쐬'))+'.mp3'
def make(t,w,s,l,am,ad):
    o=rd(path(t)); v=onset(o,t,w); x=stretch(o,v+.06,ad) if ad else o; return roundit(x,v,sc=s,lead=l,amt=am,pre=.05 if w=='횡단보도' else .025 if w=='열쇠' else .012,out=.03 if w=='횡단보도' else .015,lvl=1 if w=='횡단보도' else .4),v
def g2(a): w,f,s,l,am,ad=a; t=w+f; y,v=make(t,w,s,l,am,ad); return a,D2(y),marg(y,t,w),round(v,3)
if __name__=='__main__':
    W=sys.argv[1]; F=sys.argv[2].split('|'); J=[(W,f,*c) for f in F for c in eval(sys.argv[3])]; R=[]
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(g2,J): R.append(r); json.dump(R,open(f'rs2_{sys.argv[4]}.json','w'),ensure_ascii=False,default=float)
    print('끝',len(R))
