import json,base64,subprocess,hashlib,os,sys,time
O='/tmp/claude-0/s/522333209701/scratchpad/pron/gg/'
def gs(text,rate=.9,n=0,voice='Leda'):
    """레다로 읽기(키는 프록시가 붙임, 여기 없음). n은 같은 글을 다시 받을 때 번호"""
    f=O+hashlib.sha1(f'{voice}|{text}|{rate}|{n}'.encode()).hexdigest()[:16]+'.wav'
    if os.path.exists(f): return f
    b=json.dumps({'input':{'text':text},'voice':{'languageCode':'ko-KR','name':'ko-KR-Chirp3-HD-'+voice},'audioConfig':{'audioEncoding':'LINEAR16','sampleRateHertz':24000,'speakingRate':rate}})
    for k in range(4):
        d=json.loads(subprocess.run(['curl','-s','--max-time','30','-X','POST','-H','Content-Type: application/json','--data-binary','@-','https://texttospeech.googleapis.com/v1/text:synthesize'],input=b.encode(),capture_output=True).stdout or b'{}')
        if 'audioContent' in d: open(f,'wb').write(base64.b64decode(d['audioContent'])); return f
        e=d.get('error',{}); print('실패',e.get('code'),e.get('message','')[:120],file=sys.stderr)
        if e.get('code') not in (429,503,None): return None
        time.sleep(15)
