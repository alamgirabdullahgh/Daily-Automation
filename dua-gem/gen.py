import os, json, base64, wave, subprocess, urllib.request, urllib.error
KEYS=[os.environ.get(n,'').strip() for n in ('GEMINI_API_KEY','DAILY_REPLY_GEMINI_API_KEY')]
KEYS=[k for k in KEYS if k]
log=open('dua-gem/result.txt','w')
def P(*a):
    s=' '.join(str(x) for x in a)
    for k in KEYS: s=s.replace(k,'***')
    print(s); log.write(s+'\n'); log.flush()
def call(method,url,key,body=None):
    r=urllib.request.Request(url,method=method,data=json.dumps(body).encode() if body is not None else None,
        headers={'x-goog-api-key':key,'Content-Type':'application/json'})
    try:
        with urllib.request.urlopen(r,timeout=180) as x: return x.status,json.loads(x.read())
    except urllib.error.HTTPError as e: return e.code,e.read()[:400].decode('utf8','ignore')
    except Exception as e: return 0,str(e)[:200]
LINE="এই শরীরে থাকা জিন ও মানুষের বদ নজরের গিঁটগুলো, খাদেম জিন সহ জ্বালিয়ে পুড়িয়ে ছাই বানিয়ে দাও আল্লাহ!"
PROMPT=("Speak in Bangladeshi Bengali. A deep, full-throated, resonant male voice, furious and enraged, "
        "cursing in a loud forceful tone, fast and continuous with no slow pauses, strong emphasis on the words "
        "জ্বালিয়ে, পুড়িয়ে, ছাই. Natural human anger, not robotic. Say: " + LINE)
done=0
for ki,key in enumerate(KEYS):
    c,d=call('GET','https://generativelanguage.googleapis.com/v1beta/models?pageSize=200',key)
    if c!=200: P('কী',ki+1,'models',c,d); continue
    models=[m['name'].split('/')[-1] for m in d.get('models',[]) if 'tts' in m['name']]
    P('কী',ki+1,'TTS মডেল:',models)
    for model in models[:2]:
        for voice in ('Algenib','Orus'):
            body={"contents":[{"parts":[{"text":PROMPT}]}],
                  "generationConfig":{"responseModalities":["AUDIO"],
                  "speechConfig":{"voiceConfig":{"prebuiltVoiceConfig":{"voiceName":voice}}}}}
            c,r=call('POST',f'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent',key,body)
            if c!=200: P(model,voice,c,r); continue
            try:
                pcm=base64.b64decode(r['candidates'][0]['content']['parts'][0]['inlineData']['data'])
            except Exception as e:
                P(model,voice,'অডিও নেই',str(r)[:200]); continue
            w=f'dua-gem/{voice}.wav'
            with wave.open(w,'wb') as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(24000); f.writeframes(pcm)
            subprocess.run(['ffmpeg','-y','-loglevel','error','-i',w,'-b:a','128k',f'dua-gem/dua_gemini_{voice}.mp3'])
            os.remove(w); P(model,voice,'সফল',len(pcm)/48000,'সেকেন্ড'); done+=1
        if done: break
    if done: break
P('মোট টেক',done)
