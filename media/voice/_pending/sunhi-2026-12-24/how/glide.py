import sys,re; sys.path.insert(0,'/tmp/claude-0/s/522333209701/scratchpad/pron'); from hear2 import *
import subprocess
SR=24000
def rd(p): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
def to16(x):
    y=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-ar','16000','-f','f32le','-'],input=x.astype(np.float32).tobytes(),capture_output=True).stdout,np.float32); z=np.zeros(3200,np.float32); return np.concatenate([z,y,z])
def seg(x,said,syl):
    """said(읽힌 글)의 syl번째 음절 홀소리가 나는 때(초)"""
    lp,v=vc.emit(to16(x),vc.MODELS[1]); t=re.sub('[^가-힣]','',said); vs={h:p for h,p in vc.variants(t)[0].items()}; std=max(vs,key=lambda h:vc.score(lp,v,[[a for a,_ in vs[h]]])[0]); ph=vs[std]
    al=vc.align(lp,[v[a] for a,_ in ph]); j=[n for n,(a,i) in enumerate(ph) if i==syl and a in vc.VOWEL][0]; return al[j][0]*.02-.2,al[j+1][0]*.02-.2
def shorten(x,t0,t1,keep):
    """t0~t1의 홀소리를 keep초만 남김: 물결이 맞는 자리로 0.008초 겹쳐 이음"""
    f=int(.008*SR); a=int((t0+keep)*SR); b0=int(t1*SR); w=x[a-f:a]; r=.5-.5*np.cos(np.linspace(0,np.pi,f))
    q=max(range(-int(.006*SR),int(.006*SR),2),key=lambda q: float(np.dot(w,x[b0+q-f:b0+q])/(np.linalg.norm(w)*np.linalg.norm(x[b0+q-f:b0+q])+1e-9))); b=b0+q
    return np.concatenate([x[:a-f],w*(1-r)+x[b-f:b]*r,x[b:]])
def rate(x,text):
    r=[]
    for m in vc.MODELS:
        lp,v=vc.emit(to16(x),m); g,o=margin(lp,v,text); r.append((g,o))
    return r
