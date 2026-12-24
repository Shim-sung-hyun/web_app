from hwe import *; from eok2 import rel
import importlib.util
sp0=importlib.util.spec_from_file_location('va','/home/user/web_app/tools/voice-add.py'); va=importlib.util.module_from_spec(sp0); sp0.loader.exec_module(va)
OP='/tmp/claude-0/s/522333209701/scratchpad/pron/optm/'; os.makedirs(OP,exist_ok=True); lev=lambda y:20*np.log10(np.sqrt(np.mean(y[np.abs(y)>.01]**2)))
def out(x,old,name):
    x=np.clip(x*10**((lev(old)-lev(x))/20),-.98,.98); on=np.where(np.abs(x)>.01)[0][0]; x=va.trim_tail(x[max(0,on-int(.04*SR)):].astype(np.float32)); va.to_mp3(x,OP+name+'.mp3'); return name
def pauses(x,want=.16,floor=.05):
    """문장 안 긴 쉼(0.09초 넘는 것)을 want초로 맞춤(마지막 쉼 둘까지)"""
    W=int(.005*SR); e=np.array([np.sqrt(np.mean(x[i*W:(i+1)*W]**2)) for i in range(len(x)//W)]); q=e<np.sqrt(np.mean(x[np.abs(x)>.01]**2))*floor; on=np.where(~q)[0]; R=[];i=on[0]
    while i<on[-1]:
        if q[i]:
            j=i
            while q[j]: j+=1
            if (j-i)*.005>=.09: R.append((i,j))
            i=j
        else: i+=1
    y=x
    for i,j in R[::-1]:
        a,b=i*W,j*W; h=int(want*SR/2); f=int(.003*SR)
        if b-a>2*h: l=y[:a+h].copy(); r=y[b-h:].copy(); l[-f:]*=np.linspace(1,0,f); r[:f]*=np.linspace(0,1,f); y=np.concatenate([l,r])
        else: y=np.concatenate([y[:(a+b)//2],np.zeros(2*h-(b-a),np.float32),y[(a+b)//2:]])
    return y,[round((j-i)*.005,2) for i,j in R]
if __name__=='__main__':
    V9=MV+'leda-0.90/'; V2=MV+'leda-0.92/'; G=lambda w,b,f,n: rd(gs(b+f,.9,n)); O=[]
    def add(word,show,oldp,items): o=rd(oldp); O.append([word,show,oldp,[(lab,out(x,o,hashlib.sha1((word+show+lab+str(k)).encode()).hexdigest()[:12])) for k,(lab,x) in enumerate(items)]])
    C={'를 찾아요.':[('참웨',0),('참외',0),('차뭬에',1)],'예요.':[('참웨',1),('참외',2),('차뫼',1)],'.':[('참외',2),('참웨',2),('참웨',1)]}
    for f,L in C.items(): add('참외','참외'+f,V9+Hh('참외'+f)+'.mp3',[(b,G(0,b,f,n)) for b,n in L])
    st=rd('/home/user/web_app/media/voice/_pending/leda-roger-2026-12-24/leda-0.90/'+Hh('열쐬를 바구니에 담았어요.')+'.mp3'); i=quiet(st,'열쇠를 바구니에 담았어요.','열쇠를바',3); o=rd(V9+Hh('열쐬를 찾아요.')+'.mp3'); j=quiet(o,'열쇠를 찾아요.','열쇠를찾',3); z=jo(st[:i]*10**((lev(o)-lev(st))/20),o[j:]); print('이은 자리',i/SR,j/SR,rough(z,i/SR))
    add('열쇠','열쇠를 찾아요.',V9+Hh('열쐬를 찾아요.')+'.mp3',[('바르다고 하신 "열쇠를"을 이은 것',z),('열쐬',G(0,'열쐬','를 찾아요.',0)),('열쐬b',G(0,'열쐬','를 찾아요.',1))])
    add('열쇠','열쇠예요.',V9+Hh('열쐬예요.')+'.mp3',[('열쐬',G(0,'열쐬','예요.',1)),('열쐬b',G(0,'열쐬','예요.',2)),('열쒜',G(0,'열쒜','예요.',3))])
    add('열쇠','열쇠.',V9+Hh('열쐬.')+'.mp3',[('열쐬',G(0,'열쐬','.',3)),('열쐬b',G(0,'열쐬','.',0)),('열쑤에',G(0,'열쑤에','.',2))])
    y=rd(O2+'hwe1_45.wav'); i=quiet(y,'횡단보도를 찾아요.','횡단보도',1); Z=[('퀭에서 ㅋ을 깎음',y),('훼 엥',G(0,'훼 엥단보도','를 찾아요.',0))]
    add('횡단보도','횡단보도를 찾아요.',V9+Hh('횡단보도를 찾아요.')+'.mp3',Z)
    for r,b,n in (('예요.','훼 엥단보도',1),('.','회엥단보도',1)):
        o=rd(V9+Hh('횡단보도'+r)+'.mp3'); j=quiet(o,'횡단보도'+r,'횡단보도',1); z=jo(y[:i]*10**((lev(o)-lev(y))/20),o[j:]); add('횡단보도','횡단보도'+r,V9+Hh('횡단보도'+r)+'.mp3',[('퀭 이은 것',z),(b,G(0,b,r,n))])
    add('열다섯','열다섯 개.',V2+Hh('열다섯 개.')+'.mp3',[(str(n),rd(gs('열따섯 개.',.92,n))) for n in (2,0,3)]); add('열다섯','열다섯 가지 색.',V2+Hh('열다섯 가지 색.')+'.mp3',[(b+str(n),rd(gs(b,.92,n))) for b,n in (('열따섯 가지 색.',4),('열따섣 까지 색.',0),('열따섯 가지 색.',2))])
    for t,w,n in (('오백억','오배걱',0),('육백억','육배걱',1),('칠백억','칠배걱',0),('팔백억','팔배걱',0),('삼억','사먹',1)): x=rd(gs(w+'크.',.92,n)); add('억',t,V2+Hh(t)+'.mp3',[('살짝',rel(x,.025,.3)[0]),('뚜렷',rel(x,.045,.7)[0])])
    for r in ('은 네모 모양이에요.','은 사각형 모양이에요.','에 직각이 있어요.'):
        q=[]
        for n in (0,1): z,p=pauses(rd(gs('문, 하단, 철판'+r,.92,n))); print(r,n,p); q.append((str(n),z))
        add('문 하단 철판','문 하단 철판'+r,V2+Hh('문 하단 철판'+r)+'.mp3',q)
    json.dump(O,open('opt.json','w'),ensure_ascii=False); print('끝',len(O),sum(len(q[3]) for q in O))
