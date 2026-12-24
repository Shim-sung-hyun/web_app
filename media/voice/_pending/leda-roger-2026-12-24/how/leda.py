import re,sys; from fit import *; from gg import gs
from concurrent.futures import ProcessPoolExecutor,ThreadPoolExecutor
MV='/home/user/web_app/media/voice/'; T=json.load(open(MV+'texts.json'))['texts']; Hh=lambda t:hashlib.sha1(t.encode()).hexdigest()[:16]
OL='/tmp/claude-0/s/522333209701/scratchpad/pron/leda/'
R92=[('비스듬히',['비스듬 히','비스듬-히']),('칠해요',['칠 해요','칠-해요']),('받침대',['받침때']),('문 하단 철판',['문, 하단 철판','문 하단, 철판']),('열다섯',['열따섯'])]
EOK={'오백억':['오배걱','오백 억'],'육백억':['육배걱','육백 억'],'삼억':['사먹','삼 억'],'팔백억':['팔배걱','팔백 억'],'칠백억':['칠배걱','칠백 억']}
R90=[('무릎을',['무르플']),('참외',['참 웨','참-웨']),('열쐬',['열 쒜','열-쒜','열쒜']),('횡단보도',['휑단보도','훼엥단보도','횡 단보도'])]
def jobs():
    o=[]
    for f in sorted(os.listdir(MV+'leda-0.92')):
        t=T.get(f[:16],'')
        if not f.endswith('.mp3') or '열쇠' in t: continue
        if t in EOK: o.append(('leda-0.92',t,.92,EOK[t],t)); continue
        s=[t]; w=None
        for a,b in R92:
            if a in t: s=[x.replace(a,y) for x in s for y in b]; w=w or a
        if w: o.append(('leda-0.92',t,.92,s,w))
    for f in sorted(os.listdir(MV+'leda-0.90')):
        t=T.get(f[:16],'')
        if '터뜨려' in t or not f.endswith('.mp3'): continue
        for a,b in R90:
            if a in t: o.append(('leda-0.90',t,.9,[t.replace(a,y) for y in b],a))
    return o
def sp(x):
    W=240; e=np.array([np.sqrt(np.mean(x[i*W:(i+1)*W]**2)) for i in range(len(x)//W)]); on=np.where(e>e.max()*.03)[0]; return round(float((on[-1]+1-on[0])*.01),2)
def sc(e,t,w):
    """낱말 w 자리의 차이, 줄 전체의 차이"""
    tt,V=stdph(t); s=re.sub('[^가-힣]','',t); ww=w.replace(' ',''); i0=s.index(ww); idx=set(range(i0,i0+len(ww))); a=[];b=[]
    for lp,v in e:
        L=vc.score(lp,v,[p for _,p in V]); std,S=V[int(np.argmax(L))]; q=[x for x in vc.wrongs(tt,std)]; z=vc.score(lp,v,[S]+[x[2] for x in q]) if q else [0]
        d=[z[0]-y for y in z[1:]]; a.append(round(float(min([y for y,x in zip(d,q) if x[0] in idx and '통째' not in x[1]] or [9])),1)); b.append(round(float(min(d or [9])),1))
    return a,b
def one(j):
    pk,t,r,S,w=j; o=rd(MV+pk+'/'+Hh(t)+'.mp3'); a,b=sc(em(o),t,w); res={'pk':pk,'t':t,'w':w,'old':[a,b,sp(o)],'c':[]}
    for s in S:
        for n in (0,1):
            p=gs(s,r,n)
            if not p: continue
            x=rd(p); a,b=sc(em(x),t,w); res['c'].append([s,n,a,b,sp(x),p])
    f=lambda c: sum(max(-6,min(y,2.5)) for y in c[2])+.4*sum(max(-6,min(y,1)) for y in c[3])-2*max(0,abs(np.log(c[4]/res['old'][2]))-.2)
    res['c'].sort(key=lambda c:-f(c)); return res
if __name__=='__main__':
    J=jobs(); print(len(J),sum(len(j[3]) for j in J)*2,flush=True); os.makedirs(OL,exist_ok=True)
    with ThreadPoolExecutor(4) as ex: ok=list(ex.map(lambda a:gs(*a),[(s,j[2],n) for j in J for s in j[3] for n in (0,1)]))
    print('받음',sum(bool(x) for x in ok),len(ok),flush=True); R=[]
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(one,J): R.append(r); json.dump(R,open('leda.json','w'),ensure_ascii=False)
    print('끝',len(R),flush=True)
