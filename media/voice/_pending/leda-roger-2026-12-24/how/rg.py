import sys,importlib.util,json,os,numpy as np
from fit import *
from concurrent.futures import ProcessPoolExecutor
sp=importlib.util.spec_from_file_location('ec','/home/user/web_app/tools/el-cut.py'); ec=importlib.util.module_from_spec(sp); sp.loader.exec_module(ec)
W='/home/user/web_app/'; PK=W+'media/voice/elevenlabs-roger/'; Hh=lambda t:hashlib.sha1(t.encode()).hexdigest()[:16]
M=json.load(open(PK+'pron-plan.json'))['map']; L=ec.read_list(W+'media/prompts/VOICE-pron-roger.txt')['01']
def pieces():
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','roger/01/a.mp3','-ac','1','-ar','44100','-f','f32le','-'],capture_output=True).stdout,np.float32).copy(); s=ec.segments(a,len(L)); return a,(s[0] if isinstance(s,tuple) and isinstance(s[0],list) else s)
def real(k): return vc.unfix(k)
def full(x,t): return [(round(a,1),b[:9],c) for a,b,c,_ in marg(em(x),t)]
def lv(x): y=x[np.abs(x)>.02]; return round(float(20*np.log10(np.sqrt(np.mean(y**2)))),1)
def g(i):
    l=L[i]; k=M[l]['keys'][0]; f=PK+Hh(k)+'.mp3'; n=rd(f'roger/p/{i:02d}.wav'); o=rd(f) if os.path.exists(f) else None; t=k
    return i,l,t,full(o,t) if o is not None else None,full(n,t),lv(o) if o is not None else None,lv(n),round(len(o)/SR,2),round(len(n)/SR,2)
if __name__=='__main__':
    a,s=pieces(); os.makedirs('roger/p',exist_ok=True); print(len(s))
    for i,(b,e) in enumerate(s): sf.write(f'roger/p/{i:02d}.wav',a[max(0,b-int(.08*44100)):e+int(.15*44100)],44100)
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(g,range(len(L))): print(*r,flush=True)
