from dec8 import *
V9=MV+'leda-0.90/'
def f0at(x,t,w=.03):
    f=parselmouth.Sound(x.astype(np.float64),SR).to_pitch(time_step=.005,pitch_floor=130,pitch_ceiling=450); F=f.selected_array['frequency']; T=f.xs(); g=F[(T>=t-w)&(T<=t+w)]; g=g[g>0]; return float(np.median(g)) if len(g) else 0
def rms(x,t,w=.02): y=x[int((t-w)*SR):int((t+w)*SR)]; return float(np.sqrt(np.mean(y**2))+1e-6)
def graft(a,ta,b,tb,f=.012):
    n=int(f*SR); i=int(ta*SR); j=int(tb*SR); w=a[i-n:i]; R=range(-int(.006*SR),int(.006*SR),2)
    q=max(R,key=lambda q:float(np.dot(w,b[j+q-n:j+q])/(np.linalg.norm(w)*np.linalg.norm(b[j+q-n:j+q])+1e-9))); r=.5-.5*np.cos(np.linspace(0,np.pi,n)); return np.concatenate([a[:i-n],w*(1-r)+b[j+q-n:j+q]*r,b[j+q:]]).astype(np.float32)
def Eof(x,t,syl):
    """syl번째 음절의 홀소리 시작·다음 소리 시작(초)"""
    p=pos(x,t); v=[z for z in p if z[1]==syl][-1][2]; nx=[z for z in p if z[1]>syl]; return v,(nx[0][2] if nx else v+.2)
def ev(a):
    A,ta,Bp,tb,t,nm=a; x=rd(A); y=rd(Bp); g=rms(y,tb)/rms(x,ta); z=graft(x*g,ta,y,tb); q=f'g9/{nm}.wav'; sf.write(q,z,SR); return nm,[dec(*vc.emit(to16(z),m)) for m in vc.MODELS],sp(z),q
if __name__=='__main__':
    As=['열5a10321121497df9_0_15_0','열5a10321121497df9_1_30_0','열a29c587e6df6ed90_0_15_0','열a29c587e6df6ed90_1_30_0']; Z=[]
    for k,a in enumerate(As):
        x=rd(f'g9/{a}.wav'); v,e=Eof(x,'열쇠를 찾아요.',1); on=np.where(np.abs(x)>.004)[0][0]/SR; Z.append((f'g9/{a}.wav',v+.03,f0at(x,v+.03))); print(k,a,round(v,2),round(e,2),round(Z[-1][2]))
    J=[]
    for f in ('예요.','.'):
        B=[V9+Hh('열쐬'+f)+'.mp3']+[gs('열쐬'+f,.9,n) for n in ((0,1,2,3) if f!='.' else (0,2,3))]
        for m,b in enumerate(B):
            y=rd(b); v,e=Eof(y,'열쇠'+f,1)
            for o in (.02,.045):
                h=f0at(y,v+o); c=sorted(range(4),key=lambda k:abs(12*np.log2((Z[k][2]+1e-3)/(h+1e-3))))[:2]
                for k in c: J.append((Z[k][0],Z[k][1],b,v+o,'열쇠'+f,f"G{'예' if f!='.' else '끝'}_B{m}_A{k}_{int(o*1000)}_{round(12*np.log2((Z[k][2]+1e-3)/(h+1e-3)),1)}"))
    print(len(J),flush=True)
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(ev,J): print(*r,flush=True)
    print('끝')
