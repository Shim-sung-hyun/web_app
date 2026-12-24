from graft import *; from hwe import quiet, jo, rough
import importlib.util
sp0=importlib.util.spec_from_file_location('va','/home/user/web_app/tools/voice-add.py'); va=importlib.util.module_from_spec(sp0); sp0.loader.exec_module(va)
R4='/tmp/claude-0/s/522333209701/scratchpad/pron/r4/'; V2=MV+'leda-0.92/'; lv=lambda z:float(np.sqrt(np.mean(z[np.abs(z)>.01]**2)))
def D2(z): return [dec(*vc.emit(to16(z),m)) for m in vc.MODELS]
def save(x,nm):
    x=np.clip(x,-.98,.98); on=np.where(np.abs(x)>.0025)[0][0]; x=va.trim_tail(np.concatenate([np.zeros(int(.02*SR),np.float32),x[max(0,on-int(.14*SR)):]]).astype(np.float32)); va.to_mp3(x,R4+nm+'.mp3'); return rd(R4+nm+'.mp3')
def bis(t):
    tl,tt='/x','x'; r=[r for r in json.load(open('bis3.json')) if os.path.basename(r[1])[:8]=='80ff04bc'][0]; x=rd(r[1]); j=quiet(x,r[0],'비스듬히',0); o=rd(V2+Hh(t)+'.mp3'); i=quiet(o,t,'비스듬히',0); z=jo(o[:i],x[j:]*lv(o)/lv(x)); rg=rough(z,i/SR); fa,fb=f0at(o,i/SR-.07,.05),f0at(x,j/SR+.07,.05); oa,ob=fa,f0at(o,i/SR+.07,.05); y=save(z,Hh(t)); st=lambda a,b: round(12*np.log2((b+1e-3)/(a+1e-3)),1); return t,D2(y),D2(o),round(rg),st(fa,fb),st(oa,ob),sp(y),sp(o)
def head(a):
    w,src,tt,k,V,key=a   # src(고르신 줄)의 'w를'까지 + 옛 줄의 뒤
    x=rd(src[0]); t=w+'를 '+tt; o=rd(V+Hh(key+'를 '+tt)+'.mp3'); i=quiet(x,src[1],w+'를'+src[1][len(w)+2],3 if len(w)==2 else 5); j=quiet(o,t,w+'를'+tt[0],3 if len(w)==2 else 5); z=jo(x[:i]*lv(o)/lv(x),o[j:]); y=save(z,Hh(key+'를 '+tt)); return t,D2(y),D2(o),round(rough(z,i/SR)),sp(y),sp(o)
if __name__=='__main__':
    T=json.load(open('/home/user/web_app/media/voice/texts.json'))['texts']; V9=MV+'leda-0.90/'
    B=[t for h,t in T.items() if '비스듬히' in t and os.path.exists(V2+h+'.mp3') and '문 하단' not in t]
    H=[(w,(f'round3/{Hh(k+"를 찾아요.")}_{n}.mp3',w+'를 찾아요.'),tt,0,V9,k) for w,k,n in (('참외','참외',2),('열쇠','열쐬',1)) for tt in ('바구니에 담았어요.','찾아 눌러요.','터뜨려요.')]
    with ProcessPoolExecutor(4) as ex:
        A=ex.map(head,H); C=ex.map(bis,B); o=[]
        for r in A: print(*r,flush=True); o.append(r)
        for r in C: print(r[0],r[1],*r[3:],flush=True); o.append(r); json.dump(o,open('r4a.json','w'),ensure_ascii=False,default=float)
    print('끝')
