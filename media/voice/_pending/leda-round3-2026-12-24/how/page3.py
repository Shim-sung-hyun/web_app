from graft import *; from eok2 import rel
import base64
V2=MV+'leda-0.92/'
def D2(z): return [dec(*vc.emit(to16(z),m)) for m in vc.MODELS]
O={(e[0],e[1]):e for e in json.load(open('opt.json'))}; fin={(r[0],r[1],r[2],r[3]):r[-1] for r in json.load(open('m6.json'))}
g=lambda b,f,n,k,e,w: rd(f"g9/{w}{Hh(b+f)}_{n}_{k}_{e}.wav")
def L(w,t,old,xs): return (w,t,old,xs)
A=[L('참외','참외를 찾아요.',V9,[g('차무웨','를 찾아요.',1,12,0,'참'),rd(fin[('참외','참웨','를 찾아요.',0)])]),
 L('참외','참외예요.',V9,[rd(fin[('참외','참웨','예요.',0)]),rd(fin[('참외','참외','예요.',2)])]),
 L('참외','참외.',V9,[g('차무웨','.',1,25,20,'참'),g('차무웨','.',1,12,0,'참')]),
 L('열쇠','열쇠를 찾아요.',V9,[g('열쑤웨','를 찾아요.',1,30,0,'열'),g('열쑤에','를 찾아요.',0,15,0,'열'),rd(OP+O[('열쇠','열쇠를 찾아요.')][3][0][1]+'.mp3')]),
 L('열쇠','열쇠예요.',V9,[g('열쑤웨','예요.',1,30,30,'열'),rd('g9/G예_B0_A2_45_0.1.wav'),g('열쑤웨','예요.',0,45,0,'열')]),
 L('열쇠','열쇠.',V9,[g('열쑤웨','.',0,30,0,'열'),g('열쑤에','.',2,0,0,'열')]),
 L('횡단보도','횡단보도를 찾아요.',V9,[rd(OP+'h_a0.wav')]),L('횡단보도','횡단보도예요.',V9,[rd(OP+'h_a3.wav')]),L('횡단보도','횡단보도.',V9,[rd(OP+'h_a1.wav')])]
E1=lambda w,n,b,q: rel(rd(gs(w,.92,n)),b,q)[0]
A+=[L('열다섯','열다섯 개.',V2,[rd('g9/Y_1e0_1_0_75.wav'),rd('g9/Y_1e0_1_1_75.wav')]),L('열다섯','열다섯 가지 색.',V2,[rd('g9/Y_2ea_1_0_75.wav'),rd('g9/Y_2ea_0_1_75.wav')]),
 L('○백억·삼억','오백억',V2,[E1('오배걱크.',0,.025,.3),E1('오배걱크.',1,.035,.6)]),L('○백억·삼억','육백억',V2,[E1('육배걱크.',1,.025,.3),E1('육배걱크.',0,.035,.6)]),
 L('○백억·삼억','칠백억',V2,[E1('칠배걱크.',0,.025,.3),E1('칠배걱크.',1,.025,.45)]),L('○백억·삼억','팔백억',V2,[E1('팔배걱크.',2,.025,.25),E1('팔배걱크.',2,.035,.7)]),L('○백억·삼억','삼억',V2,[E1('삼-억크.',0,.025,.3),rd(gs('삼억.',.92,0))])]
for r in ('은 네모 모양이에요.','은 사각형 모양이에요.','에 직각이 있어요.'): t='문 하단 철판'+r; A.append(L('문 하단 철판',t,V2,[rd(OP+q[1]+'.mp3') for q in O[('문 하단 철판',t)][3]]))
for t in ('창문은 비스듬히 찍혔어요.','액자는 비스듬히 찍혔어요.'): A.append(L('비스듬히',t,V2,[rd(OP+q[1]+'.mp3') for q in O[('비스듬히',t)][3]]))
spec=__import__('importlib.util').util.spec_from_file_location('va','/home/user/web_app/tools/voice-add.py'); va=__import__('importlib.util').util.module_from_spec(spec); spec.loader.exec_module(va); lev=lambda y:20*np.log10(np.sqrt(np.mean(y[np.abs(y)>.01]**2)))
R3=D+'/round3/' if 'D' in globals() and isinstance(globals().get('D'),str) else '/tmp/claude-0/s/522333209701/scratchpad/pron/round3/'; os.makedirs(R3,exist_ok=True)
def mk(a):
    w,t,V,xs=a; key=t.replace('열쇠','열쐬'); op=V+Hh(key)+'.mp3'; o=rd(op); q=[]
    for n,x in enumerate(xs,1):
        x=np.clip(x*10**((lev(o)-lev(x))/20),-.98,.98); on=np.where(np.abs(x)>.0025)[0][0]; x=np.concatenate([np.zeros(int(.03*SR),np.float32),x[max(0,on-int(.03*SR)):]]).astype(np.float32); x=va.trim_tail(x); p=R3+Hh(key)+f'_{n}.mp3'; va.to_mp3(x,p); y=rd(p); q.append((n,p,D2(y),sp(y),round(float(np.abs(y).max()),2)))
    return w,t,op,sp(o),q
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex: Q=list(ex.map(mk,A))
    json.dump(Q,open('round3.json','w'),ensure_ascii=False,default=float)
    for w,t,op,l,q in Q: print(t,l,[z[2:] for z in q])
