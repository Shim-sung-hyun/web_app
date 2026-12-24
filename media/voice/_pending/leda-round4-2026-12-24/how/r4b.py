from r4a import *
def b2(t):
    r=[r for r in json.load(open('bis3.json')) if os.path.basename(r[1])[:8]=='80ff04bc'][0]; x=rd(r[1]); j=quiet(x,r[0],'비스듬히',0); o=rd(V2+Hh(t)+'.mp3'); i=quiet(o,t,'비스듬히',0); z=jo(o[:i],x[j:]*lv(o)/lv(x)); y=save(z,Hh(t)); F=any(w in t for w in ('버스 창문','본체','노란 정리함','키보드','책상','도어락','타이머')); return t,D2(y) if F else None,D2(o) if F else None,sp(y),round(len(y)/SR,2),round(float(np.abs(y).max()),2)
if __name__=='__main__':
    T=json.load(open('/home/user/web_app/media/voice/texts.json'))['texts']; B=[t for h,t in T.items() if '비스듬히' in t and os.path.exists(V2+h+'.mp3') and '문 하단' not in t]; V9=MV+'leda-0.90/'
    H=[(w,(f'round3/{Hh(k+"를 찾아요.")}_{n}.mp3',w+'를 찾아요.'),tt,0,V9,k) for w,k,n in (('참외','참외',2),('열쇠','열쐬',1)) for tt in ('바구니에 담았어요.','찾아 눌러요.','터뜨려요.')]
    with ProcessPoolExecutor(4) as ex:
        A=ex.map(b2,B); C=ex.map(head,H); n=0
        for r in A:
            n+=1
            if r[1]: print(*r,flush=True)
        for r in C: print(r[0],r[1],r[4:],flush=True)
    print('끝',n)
