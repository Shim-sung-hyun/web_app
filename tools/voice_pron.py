# 글 → 표준 발음(소리 기호) — tools/voice-check.py가 씀(2026-12-23)
# 표준 발음법 규칙(apply) + 규칙만으로는 알 수 없는 낱말(LEX: 된소리·ㄴ 첨가). LEX는 표준국어대사전(국립국어원, CC BY-SA)의 발음과 견주어 바로잡음.
# 새 낱말에서 "틀림"이 잘못 나오면 먼저 LEX에 한 줄 더할 것(표기=읽는 꼴, 허용 발음은 |로).
import re,itertools
CHO='ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ'
JUNG='ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ'
JONG=['','ㄱ','ㄲ','ㄳ','ㄴ','ㄵ','ㄶ','ㄷ','ㄹ','ㄺ','ㄻ','ㄼ','ㄽ','ㄾ','ㄿ','ㅀ','ㅁ','ㅂ','ㅄ','ㅅ','ㅆ','ㅇ','ㅈ','ㅊ','ㅋ','ㅌ','ㅍ','ㅎ']
TENSE=dict(zip('ㄱㄷㅂㅅㅈ','ㄲㄸㅃㅆㅉ')); ASP=dict(zip('ㄱㄷㅂㅈ','ㅋㅌㅍㅊ'))
NEUT={}
for k,v in {'ㄱ':'ㄱㄲㅋㄳㄺ','ㄴ':'ㄴㄵㄶ','ㄷ':'ㄷㅅㅆㅈㅊㅌㅎ','ㄹ':'ㄹㄼㄽㄾㅀ','ㅁ':'ㅁㄻ','ㅂ':'ㅂㅍㅄㄿ','ㅇ':'ㅇ'}.items():
    for c in v: NEUT[c]=k
SPLIT={'ㄳ':'ㄱㅆ','ㄵ':'ㄴㅈ','ㄶ':'ㄴ','ㄺ':'ㄹㄱ','ㄻ':'ㄹㅁ','ㄼ':'ㄹㅂ','ㄽ':'ㄹㅆ','ㄾ':'ㄹㅌ','ㄿ':'ㄹㅍ','ㅀ':'ㄹ','ㅄ':'ㅂㅆ'}
def dec(ch):
    n=ord(ch)-0xAC00; return [CHO[n//588],JUNG[(n//28)%21],JONG[n%28]]
def comp(s):
    return ''.join(chr(0xAC00+CHO.index(a)*588+JUNG.index(b)*28+JONG.index(c)) for a,b,c in s)
# 사전: 표기 → 읽는 꼴(뒤에 규칙이 또 걸림). |로 허용 발음 여럿
LEX={}
def L(s):
    for x in s.split():
        a,b=x.split('='); LEX[a]=b.split('|')
L('''물병=물뼝 빨대=빨때 물질=물찔 활동=활똥 발바닥=발빠닥 글자=글짜 갈대=갈때 물고기=물꼬기 물소=물쏘 물새=물쌔 물속=물쏙 물개=물깨 산새=산쌔 들새=들쌔 발소리=발쏘리 울음소리=우름쏘리
땅속=땅쏙 꿀단지=꿀딴지 숨구멍=숨꾸멍 열쇠구멍=열쐬꾸멍 열쇠=열쐬 경찰서=경찰써 신발장=신발짱 빵집=빵찝 김밥=김밥|김빱 비빔밥=비빔빱 눈사람=눈싸람 밀가루=밀까루 알림장=알림짱 신발주머니=신발쭈머니 치과=치꽈
줄넘기=줄럼끼 받침대=받침때 손바닥=손빠닥 손가락=손까락 발가락=발까락 겨울잠=겨울짬 인기=인끼 몸집=몸찝 금빛=금삧 불빛=불삧 별빛=별삧 갈색=갈쌕 하늘색=하늘쌕 풀색=풀쌕 코뿔소=코뿔쏘 들소=들쏘 땅강아지=땅깡아지
열다섯=열따섯 칠십=칠씹 팔십=팔씹 일조=일쪼 칠조=칠쪼 팔조=팔쪼 물감=물깜 발등=발뜽 손등=손뜽 철사=철싸 열심히=열씸히 출석=출썩 길가=길까 물방개=물방개 줄감개=줄감개 풀숲=풀숲 북극여우=북끙녀우 사막여우=사망녀우|사마겨우 우유갑=우유깝 옮겨=옴겨 옮기=옴기 교과서=교과서|교꽈서
나뭇잎=나문닢 꽃잎=꼰닢 단풍잎=단풍닢 배춧잎=배춘닢 깻잎=깬닢 색연필=생년필 옛이야기=옌니야기 앞유리=암뉴리 담요=담뇨 웬일=웬닐 솜이불=솜니불 식용유=시굥뉴 두통약=두통냑 한여름=한녀름
맛있=마딨|마싰 멋있=머딨|머싰 맛없=마덦 멋없=머덦 갯우렁이=개두렁이|갣우렁이 둥글넓적=둥글럽쩍 넓적=넙쩍 넓죽=넙쭉 음료=음뇨 정류=정뉴 정리=정니 압력=암녁 생산량=생산냥
담기=담끼 담고=담꼬 담지=담찌 신게=신께 신고=신꼬 신기=신끼 신겨=신겨 품기=품끼 품고=품꼬 안고=안꼬 감고=감꼬 숨고=숨꼬 숨기=숨기 볼게요=볼께요 할게요=할께요 갈게요=갈께요 줄게요=줄께요
찻잔=찯짠|차짠 잠자리=잠자리 탈의실=타릐실|타리실 여덟=여덟 진열대=지녈때 문고리=문꼬리 물주머니=물쭈머니 방바닥=방빠닥 창가=창까 눈동자=눈똥자 손수건=손쑤건 밤길=밤낄 발자국=발짜국 보름달=보름딸 초승달=초승딸 물기=물끼 불고기=불고기 용돈=용똔 술병=술뼝 물집=물찝 장바구니=장빠구니 콩국수=콩국쑤 비상약=비상냑 알약=알략 물약=물략 볼일=볼릴 할일=할릴 들일=들릴 집안일=지반닐
김용택=기묭택|김용택 십육=심뉵 십이=시비 냠냠=냠냠 꼭짓점=꼭찌쩜|꼭찓쩜 디딤돌=디딤똘 발굽=발꿉 벌집=벌찝 물방울=물빵울 솔방울=솔빵울 손거울=손꺼울 장난감=장난깜 땅바닥=땅빠닥 길바닥=길빠닥 눈금=눈끔 발걸음=발꺼름
열여섯=열려섯 열여덟=열려덟 열일곱=열릴곱 스물여섯=스물려섯 서른여섯=서른녀섯 찬장=찬짱 숨은=숨은 하늘소=하늘쏘''')
# ㄹ 뒤에서 된소리가 되는 꾸미는 꼴(-(으)ㄹ)
ADN=set('할 볼 갈 될 쓸 숨길 마실 태어날 돌릴 먹을 입을 살 놀 만들 탈 올 줄 잘 읽을 찾을 앉을 씻을 넣을 버릴 바꿀 접었을 있을 없을 들 날 열 열여덟 여덟'.split())
def lex_variants(w):
    """어절 하나를 사전으로 바꾼 꼴들"""
    keys=sorted(LEX,key=len,reverse=True); out=[('',0)]; i=0; parts=[]
    while i<len(w):
        for k in keys:
            if w.startswith(k,i): parts.append(LEX[k]); i+=len(k); break
        else: parts.append([w[i]]); i+=1
    return [''.join(p) for p in itertools.product(*parts)]
YI='ㅣㅑㅕㅛㅠㅒㅖ'
def apply(sy,brk,nins=()):
    """sy=[[초,중,종]..], brk[i]= i와 i+1 사이: 0 붙음 1 띄어 이어 말함 2 쉼. nins=ㄴ 첨가할 자리"""
    s=[x[:] for x in sy]; n=len(s); res=[]
    for i in range(n):
        a=s[i]; c=a[2]
        if i==n-1 or brk[i]==2:
            a[2]=NEUT.get(c,''); continue
        b=s[i+1]; o=b[0]; sp=brk[i]==1
        if i in nins and o=='ㅇ' and b[1] in YI and c: b[0]=o='ㄴ'
        if o=='ㅇ':
            if not c: continue
            if sp or False:   # 낱말 사이: 대표음으로 바뀌어 이어짐
                k=NEUT[c]
                if c in 'ㄶ': k='ㄴ'
                if k=='ㅇ': a[2]='ㅇ'; continue
                a[2]=''; b[0]=k if k!='ㄷ' else 'ㄷ'
                continue
            if c=='ㅇ': continue
            if c=='ㅎ': a[2]=''; continue
            pal=b[1] in 'ㅣㅕ'
            if c in SPLIT:
                sp2=SPLIT[c]
                if len(sp2)==1: a[2]=''; b[0]=sp2; continue
                a[2]=sp2[0]; b[0]=sp2[1]
                if pal and sp2[1]=='ㅌ': b[0]='ㅊ'
                continue
            a[2]=''; b[0]=c
            if pal and c=='ㄷ': b[0]='ㅈ'
            if pal and c=='ㅌ': b[0]='ㅊ'
            continue
        # ㅎ 받침
        if c in ('ㅎ','ㄶ','ㅀ'):
            r={'ㅎ':'','ㄶ':'ㄴ','ㅀ':'ㄹ'}[c]
            if o in ASP: a[2]=r; b[0]=ASP[o]; continue
            if o=='ㅅ': a[2]=r; b[0]='ㅆ'; continue
            if o=='ㄴ': a[2]=r or 'ㄴ'; b[0]='ㄴ' if r!='ㄹ' else 'ㄹ'; continue
            a[2]=r; c=r
            if not r: continue
        if o=='ㅎ' and c:
            k=NEUT[c]
            if c in 'ㄺㄼ': pass
            if k in 'ㄱㄷㅂ':
                if c in 'ㅈㄵ' and not sp: b[0]='ㅊ'; a[2]='ㄴ' if c=='ㄵ' else ''; continue
                if c=='ㄷ' and b[1] in 'ㅣㅕ' and not sp: b[0]='ㅊ'; a[2]=''; continue
                if c=='ㄺ': a[2]='ㄹ'; b[0]='ㅋ'; continue
                a[2]=''; b[0]=ASP[k]; continue
        if c=='ㄺ' and o=='ㄱ' and a[3:]!=['명']: a[2]='ㄹ'; b[0]='ㄲ'; continue
        if c in 'ㄼㄾ' and o in TENSE and c:
            a[2]='ㅂ' if comp([a[:3]])=='밟' else 'ㄹ'; b[0]=TENSE[o]; continue
        if c=='ㄼ' and comp([a[:3]])=='밟': c='ㅂ'
        if c in ('ㄵ','ㄻ') and o in TENSE: a[2]=NEUT[c]; b[0]=TENSE[o]; continue
        k=NEUT.get(c,'')
        if k in ('ㄱ','ㄷ','ㅂ'):
            if o in TENSE: b[0]=TENSE[o]
            if o=='ㄹ': b[0]=o='ㄴ'
            if o in 'ㄴㅁ': k={'ㄱ':'ㅇ','ㄷ':'ㄴ','ㅂ':'ㅁ'}[k]
        elif k in ('ㅁ','ㅇ') and o=='ㄹ': b[0]='ㄴ'
        elif k=='ㄴ' and o=='ㄹ': k='ㄹ'
        elif k=='ㄹ' and o=='ㄴ': b[0]='ㄹ'
        a[2]=k
    return s
ON=dict(zip(CHO,'G GG N D DD R M B BB S SS _ J JJ CHh Kh Th Ph H'.split()))
VO=dict(zip(JUNG,'A E iA iE EO E iEO iE O oA oE oE iO U uEO oE uI iU EU euI I'.split()))
CD={'ㄱ':'k','ㄴ':'N','ㄷ':'t','ㄹ':'L','ㅁ':'M','ㅂ':'p','ㅇ':'NG','':''}
def phones(s):
    """소리 꼴 → 모델 기호. 돌려줌 [(기호, 음절 번호)]"""
    out=[]
    for i,(a,b,c) in enumerate(s):
        o=ON[a]
        if a=='ㄹ' and i and s[i-1][2]=='ㄹ': o='L2'
        if o not in('_',):
            if o!='L2': out.append((o,i))
            else: out.append(('R',i))
        v=VO[b]
        if a in 'ㅈㅉㅊ' and v in('iEO','iA','iO','iU','iE'): v=v[1:]
        out.append((v,i))
        if c: out.append((CD[c],i))
    return out
SAYFIX={'나문닙':'나뭇잎','빵찝':'빵집','열쐬':'열쇠','치꽈':'치과','물꼬기':'물고기','밀까루':'밀가루','눈싸람':'눈사람','알림짱':'알림장','신발쭈머니':'신발주머니','경찰써':'경찰서','줄럼끼':'줄넘기','비빔빱':'비빔밥','김빱':'김밥','빨때':'빨대','생년필':'색연필','담뇨':'담요'}
def unfix(t):
    for a,b in SAYFIX.items(): t=t.replace(a,b)
    return t
def variants(text,maxn=600):
    """허용되는 표준 발음 꼴들: [(소리꼴 한글, [(기호,음절)])]"""
    text=unfix(text)
    toks=re.findall(r'[가-힣]+|[^가-힣\s]+',text); words=[];pun=[]
    for t in toks:
        if re.match('[가-힣]',t): words.append(t); pun.append(False)
        elif words: pun[-1]=True
    W=[lex_variants(w) for w in words]
    out={}
    nb=len(words)-1
    for combo in itertools.product(*W):
        for br in itertools.product((1,2),repeat=nb):
            if any(pun[i] and br[i]==1 for i in range(nb)): continue
            sy=[];b=[];first=[]
            for i,w in enumerate(combo):
                d=[dec(c) for c in w]
                if i and br[i-1]==1 and words[i-1] in ADN and d[0][0] in TENSE and sy[-1][2] in('ㄹ','ㄼ'): d[0][0]=TENSE[d[0][0]]
                first+= [True]+[False]*(len(d)-1)
                sy+=d; b+=[0]*(len(d)-1)+[br[i] if i<nb else 2]
            cand=[i for i in range(len(sy)-1) if b[i]==1 and sy[i][2] and sy[i+1][0]=='ㅇ' and sy[i+1][1] in YI]
            for r in range(len(cand)+1):
                for ni in itertools.combinations(cand,r):
                    s=apply(sy,b,set(ni))
                    # ㅢ, ㅖ
                    opts=[]
                    for i,x in enumerate(s):
                        o=[x]
                        if x[1]=='ㅢ':
                            if x[0]!='ㅇ' and sy[i][0]!='ㅇ': o=[[x[0],'ㅣ',x[2]]]
                            elif not first[i]:
                                o=[x,[x[0],'ㅣ',x[2]]]
                                if (i+1==len(s) or first[i+1]) : o.append([x[0],'ㅔ',x[2]])
                        elif x[1]=='ㅖ' and not(first[i] and x[0]=='ㅇ'): o=[x,[x[0],'ㅔ',x[2]]]
                        opts.append(o)
                    for c in itertools.product(*opts):
                        h=comp(c)
                        if h not in out: out[h]=phones(c)
                        if len(out)>=maxn: return out,words
    return out,words
