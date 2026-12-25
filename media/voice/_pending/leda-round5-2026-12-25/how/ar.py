from r4a import *
RS=('은 네모 모양이에요.','은 사각형 모양이에요.','에 직각이 있어요.','은 비스듬히 찍혔어요.')
def g(a):
    t,n,p=a; x=rd(p); q=pos(x,t); s=re.sub('[^가-힣]','',t); W=int(.005*SR); e=np.array([np.sqrt(np.mean(x[i*W:(i+1)*W]**2)) for i in range(len(x)//W)]); th=lv(x)*.06; on=np.where(e>th)[0]; gap=[]; i=on[0]
    while i<on[-1]:
        if e[i]<th:
            j=i
            while e[j]<th: j+=1
            if (j-i)*.005>=.05: c=[z[1] for z in q if z[2]<=j*.005+.03]; gap.append((s[max(0,(c[-1] if c else 0)-1):(c[-1] if c else 0)+1],round((j-i)*.005,2)))
            i=j
        else: i+=1
    return t,n,D2(x),[round(z,1) for z in sc(em(x),t,'철판')[0]],[round(z,1) for z in sc(em(x),t,'철판')[1]],gap,sp(x),p
if __name__=='__main__':
    L=[('문 아래쪽 철판'+r,.92,n) for r in RS for n in range(4)]
    with ThreadPoolExecutor(3) as ex: G=list(ex.map(lambda a:gs(*a),L))
    S={}; [S.setdefault(hashlib.md5(open(p,'rb').read()).hexdigest(),(a[0],a[2],p)) for a,p in zip(L,G)]; R=[]
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(g,S.values()): R.append(r); print(*r[:-1],flush=True)
    json.dump(R,open('ar.json','w'),ensure_ascii=False,default=float); print('끝')
