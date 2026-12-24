from last2 import *; from mun3 import mv, yd; from eokn import qk
RD=R4+'../round4/'
def w(x,t,n,o):
    x=np.clip(x*lv(o)/lv(x),-.98,.98); on=np.where(np.abs(x)>.0025)[0][0]; x=va.trim_tail(np.concatenate([np.zeros(int(.02*SR),np.float32),x[max(0,on-int(.12*SR)):]]).astype(np.float32)); p=RD+Hh(t)+f'_{n}.mp3'; va.to_mp3(x,p); y=rd(p); return t,n,p,D2(y),sp(y),round(float(np.abs(y).max()),2)
def eo(a):
    t,don=a; o=rd(V2+Hh(t)+'.mp3'); d_=rd(V2+Hh(don)+'.mp3')
    if t!='삼억': i=qk(o,t,1); j=qk(d_,don,len(don)-2); z=jo(o[:i],d_[j:]*lv(o)/lv(d_))
    else:
        v=[q for q in pos(o,t) if q[1]==1][0][2]; u=[q for q in pos(d_,don) if q[1]==len(don)-1 and q[0] in vc.VOWEL][0][2]; ta,tb=v+.035,u+.03; f1,f2=f0at(o,ta-.01,.02),f0at(d_,tb+.01,.02); z=glideF0(graft(o*rms(d_,tb)/rms(o,ta),ta,d_,tb),ta,f1/f2,.12)
    return w(z,t,1,o)
def one(a):
    k=a[0]
    if k=='억': return [eo(a[1:]),w(rd(R4+Hh(a[1])+'_2.mp3'),a[1],2,rd(V2+Hh(a[1])+'.mp3'))]
    if k=='문': return [w(rd(R4+Hh(a[1])+f'_{n}.mp3'),a[1],n,rd(V2+Hh(a[1])+'.mp3')) for n in (1,2)]
    if k=='열': return [w(rd(R4+Hh(a[1])+f'_{m}.mp3'),a[1],n,rd(V2+Hh(a[1])+'.mp3')) for n,m in ((1,1),(2,15))]
    if k=='횡':
        t='횡단보도'+a[1]; o=rd(path(t)); y=roundit(o,voiced(o),sc=.35,lead=.03,amt=a[2],pre=.05); return [w(y,t,1,o)]
    return [w(rd(p),a[1],n,rd(path(a[1]))) for n,p in enumerate(a[2],1)]
if __name__=='__main__':
    mv(('은 네모 모양이에요.',1,.03,.05))
    J=[('문','문 하단 철판'+r) for r in ('은 네모 모양이에요.','은 사각형 모양이에요.','에 직각이 있어요.','은 비스듬히 찍혔어요.')]+[('기타','참외.',[gs('참웨.',.9,1),gs('참웨,',.9,3)]),('기타','열쇠예요.',['g9/lab59fb_2_35.wav','g9/ys4a86_60_40.wav']),('기타','열쇠.',[gs('열쉐,',.9,5),gs('열쉐.',.9,0)])]
    J+=[('횡',f,.6 if f in(',','를 찾아 눌러요.') else .75) for f in ('를 찾아요.','예요.','.','','를 찾아 눌러요.','를 바구니에 담았어요.','를 터뜨려요.',',')]+[('열','열다섯 개.'),('열','열다섯 가지 색.')]+[('억',t,d) for t,d in (('오백억','구백억'),('육백억','구백억'),('칠백억','삼백억'),('팔백억','구백억'),('삼억','삼백억'))]
    R=[]
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(one,J):
            R+=r; [print(z[0],z[1],*z[3:],flush=True) for z in r]
    json.dump(R,open('round4.json','w'),ensure_ascii=False,default=float); print('끝')
