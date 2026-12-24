from bis3 import *; from bis import b1
def tail(p,t):
    x=rd(p); return x,quiet(x,t,'비스듬히',0)
if __name__=='__main__':
    R={os.path.basename(r[1])[:8]:r for r in json.load(open('bis3.json'))[18:]}; O=[e for e in json.load(open('opt.json')) if e[0]!='비스듬히']; V2=MV+'leda-0.92/'
    for t in ('창문은 비스듬히 찍혔어요.','액자는 비스듬히 찍혔어요.'):
        old=rd(V2+Hh(t)+'.mp3'); i=quiet(old,t,'비스듬히',0); q=[]
        for n,k in enumerate(('80ff04bc','3beae450','26d69e69')):
            r=R[k]; x,j=tail(r[1],r[0]); L=lambda z:np.sqrt(np.mean(z[np.abs(z)>.01]**2)); z=jo(old[:i],x[j:]*L(old)/L(x)); w=OP+hashlib.sha1((t+k).encode()).hexdigest()[:12]; sf.write(w+'.wav',z,SR); a=b1((t,w+'.wav')); c=acc((t,w+'.wav',0,0,0,sp(z))); print(t[:4],k,'ㅎ',a[2],'길이',a[3],'줄',a[4],'높이·세기',c[4:6],'이은 자리',rough(z,i/SR),sp(z),sp(old),flush=True); q.append((k,out(z,old,os.path.basename(w))))
        O.append(['비스듬히',t,V2+Hh(t)+'.mp3',q])
    json.dump(O,open('opt.json','w'),ensure_ascii=False)
