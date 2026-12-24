from opt2 import *
def acc(a):
    t,p,h,d,s,l=a; x=rd(p); P=pos(x,t); q=re.sub('[^가-힣]','',t); i=q.index('비스듬히'); f=parselmouth.Sound(x.astype(np.float64),SR).to_pitch(time_step=.005,pitch_floor=130,pitch_ceiling=450); F=f.selected_array['frequency']; T=f.xs()
    def v(k,c):
        z=[r for r in P if r[1]==i+k][c]; a,b=z[2]-.03,z[2]+.05; g=F[(T>=a)&(T<=b)]; g=g[g>0]; y=x[int(a*SR):int(b*SR)]; return (12*np.log2(np.median(g)/200) if len(g) else np.nan), 20*np.log10(np.sqrt(np.mean(y**2))+1e-7)
    A,B=v(2,1),v(3,-1); return t,p,h,d,round(float(B[0]-A[0]),1),round(float(B[1]-A[1]),1),l
if __name__=='__main__':
    A=json.load(open('bis2.json'))
    with ProcessPoolExecutor(4) as ex: R=list(ex.map(acc,A,chunksize=4))
    json.dump(R,open('bis3.json','w'),ensure_ascii=False)
    m=lambda L,k: round(float(np.nanmedian([r[k] for r in L])),1)
    for n,L in (('옛',R[:6]),('강하다',R[6:18]),('후보',R[18:])): print(n,'높이(반음)',m(L,4),'세기(dB)',m(L,5))
    for r in sorted(R[18:],key=lambda r:abs(r[4] if r[4]==r[4] else 9)+abs(r[5])/2+max(0,r[3][1]-.19)*40)[:12]: print(r[0][:16],r[2:],os.path.basename(r[1])[:8])
