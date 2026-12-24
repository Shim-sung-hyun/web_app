from fit import *; from pick import tw,H,V
S='/tmp/claude-0/s/522333209701/scratchpad/pron/shoe/'; os.makedirs(S,exist_ok=True)
def gap(x,want):
    """'신발, 짱'의 쉼을 want초로 줄임"""
    W=int(.005*SR); e=np.array([np.abs(x[i*W:(i+1)*W]).max() for i in range(len(x)//W)]); q=e<.012; best=(0,0); i=0; on=np.where(~q)[0]
    lim=on[0]+int(1.1/.005)
    while i<len(q):
        if q[i] and i>on[0]:
            j=i
            while j<len(q) and q[j]: j+=1
            if j<len(q) and i<lim and j-i>best[1]-best[0]: best=(i,j)
            i=j
        else: i+=1
    a,b=best[0]*W,best[1]*W; n=int(want*SR); h=n//2; f=int(.003*SR)
    if b-a<=n: return x,(b-a)/SR
    l=x[:a+h].copy(); r=x[b-(n-h):].copy(); l[-f:]*=np.linspace(1,0,f); r[:f]*=np.linspace(0,1,f); return np.concatenate([l,r]),(b-a)/SR
def g(t):
    x=rd(src(t.replace('신발장','신발, 짱'))); o=[]
    for w in (.05,.08):
        y,p=gap(x,w); m=tw(em(y),t); o.append((m,w,round(p,2),y))
    o.sort(key=lambda z:-(min(z[0][0],2)+min(z[0][1],2))); sf.write(S+H(t)+'.wav',o[0][3],SR); return t,[z[:3] for z in o]
if __name__=='__main__':
    L=[j[0] for j in json.load(open('plan010.json')) if '신발장' in j[0]]
    with ProcessPoolExecutor(2) as ex:
        for r in ex.map(g,L): print(*r,flush=True)
