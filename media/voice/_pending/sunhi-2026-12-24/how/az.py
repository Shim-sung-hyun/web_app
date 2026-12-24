import json,sys,os,time,subprocess,hashlib
O='/tmp/claude-0/s/522333209701/scratchpad/pron/az/'
def synth(text,rate='-8%',raw=False):
    f=O+hashlib.sha1((text+rate).encode()).hexdigest()[:16]+'.wav'
    if os.path.exists(f) and os.path.getsize(f)>3000: return f
    s='<speak version="1.0" xml:lang="ko-KR"><voice name="ko-KR-SunHiNeural"><prosody rate="'+rate+'">'+(text if raw else text.replace('&','&amp;').replace('<','&lt;'))+'</prosody></voice></speak>'
    for k in range(4):
        r=subprocess.run(['curl','-s','-o',f,'-w','%{http_code}','--max-time','30','-X','POST','-H','Content-Type: application/ssml+xml','-H','X-Microsoft-OutputFormat: riff-24khz-16bit-mono-pcm','-H','User-Agent: curl','--data-binary','@-','https://koreacentral.tts.speech.microsoft.com/cognitiveservices/v1'],input=s.encode(),capture_output=True)
        c=r.stdout.decode()[-3:]
        if c=='200': time.sleep(3.05); return f
        msg=open(f,'rb').read()[:200] if os.path.exists(f) else b''; os.path.exists(f) and os.remove(f)
        if c!='429': print('실패',c,msg,file=sys.stderr); return None
        time.sleep(15)
if __name__=='__main__': print(synth('받침때를 찾아 눌러요.'))
