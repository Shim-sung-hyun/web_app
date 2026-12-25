import json,base64,hashlib,os,sys,subprocess
from concurrent.futures import ThreadPoolExecutor
D='/tmp/claude-0/s/522333209701/scratchpad/pron/gg/'
def gl(text,lang,rate=.9,n=0,voice='Leda'):
    """다른 나라 말 레다(ㅚ의 입모양 울림을 얻으려고) — 열쇠는 다리(proxy)가 넣음"""
    p=D+hashlib.sha1(f'{lang}|{voice}|{text}|{rate}|{n}'.encode()).hexdigest()[:16]+'.wav'
    if os.path.exists(p): return p
    b=json.dumps({'input':{'text':text},'voice':{'languageCode':lang,'name':f'{lang}-Chirp3-HD-{voice}'},'audioConfig':{'audioEncoding':'LINEAR16','sampleRateHertz':24000,'speakingRate':rate}})
    r=subprocess.run(['curl','-s','-X','POST','-H','Content-Type: application/json','-d',b,'https://texttospeech.googleapis.com/v1/text:synthesize'],capture_output=True,text=True); j=json.loads(r.stdout)
    if 'audioContent' not in j: print(text,str(j)[:200]); return None
    open(p,'wb').write(base64.b64decode(j['audioContent'])); return p
if __name__=='__main__':
    L=[('ceux.','fr-FR'),('Ceux.','fr-FR'),('deux.','fr-FR'),('peu.','fr-FR'),('Bö.','de-DE'),('schön.','de-DE'),('Söhne.','de-DE'),('Il y a ceux.','fr-FR')]
    with ThreadPoolExecutor(3) as ex:
        for a,p in zip(L,ex.map(lambda a:gl(*a),L)): print(a,p)
