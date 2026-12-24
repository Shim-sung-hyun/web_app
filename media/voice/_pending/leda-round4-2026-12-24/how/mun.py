from r4a import *
def ph_(x,t,ch):
    p=pos(x,t); s=re.sub('[^가-힣]','',t); return p
def gaps(x,t):
    """글자 사이의 조용한 틈(앞뒤 글자 번호, 시작, 길이)"""
    p=pos(x,t); W=int(.004*SR); e=np.array([np.sqrt(np.mean(x[i*W:(i+1)*W]**2)) for i in range(len(x)//W)]); th=lv(x)*.06; o=[]
    for k in (1,3):
        n=[m for m,q in enumerate(p) if q[1]==k][0]; a=int((p[n-1][2]-.03)/.004); b=int((p[n][2]+.09)/.004); m=a+int(np.argmin(e[a:b])); l=r=m
        while e[l-1]<th: l-=1
        while r+1<len(e) and e[r+1]<th: r+=1
        o.append((k,round(l*.004,3),round((r+1-l)*.004,3) if e[m]<th else 0.0,round(20*np.log10(e[m]/lv(x)))))
    return o,[(q[0],q[1],round(q[2],2)) for q in p[:11]]
if __name__=='__main__':
    for r in ('은 네모 모양이에요.','은 사각형 모양이에요.','에 직각이 있어요.','은 비스듬히 찍혔어요.'):
        t='문 하단 철판'+r; print(r,*gaps(rd(V2+Hh(t)+'.mp3'),t),flush=True)
