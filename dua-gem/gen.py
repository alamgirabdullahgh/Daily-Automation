import os, json, base64, wave, urllib.request, urllib.error
KEYS=[os.environ.get(n,'').strip() for n in ('GEMINI_API_KEY','DAILY_REPLY_GEMINI_API_KEY')]
KEYS=[k for k in KEYS if k]
log=open('dua-gem/result.txt','w')
def P(*a):
    s=' '.join(str(x) for x in a)
    for k in KEYS: s=s.replace(k,'***')
    print(s); log.write(s+'\n'); log.flush()
PROMPT=("বাংলাদেশি বাংলা উচ্চারণে, গভীর ভরাট পুরুষ কণ্ঠে, প্রচণ্ড রাগান্বিত অবস্থায়, দ্রুত গতিতে, থেমে থেমে নয় একটানা জোরালো গলায় বদদোয়া করছে এমনভাবে বলো:\n"
        "এই শরীরে থাকা জিন ও মানুষের বদ নজরের গিঁটগুলো, খাদেম জিন সহ জ্বালিয়ে পুড়িয়ে ছাই বানিয়ে দাও আল্লাহ!")
MODELS=['gemini-2.5-flash-preview-tts','gemini-2.5-pro-preview-tts']
VOICES=['Charon','Fenrir']
made=0
for key in KEYS:
    for model in MODELS:
        for voice in VOICES:
            body={'contents':[{'parts':[{'text':PROMPT}]}],
                  'generationConfig':{'responseModalities':['AUDIO'],'speechConfig':{'voiceConfig':{'prebuiltVoiceConfig':{'voiceName':voice}}}}}
            r=urllib.request.Request(f'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent',data=json.dumps(body).encode(),
                headers={'x-goog-api-key':key,'Content-Type':'application/json'})
            try:
                j=json.loads(urllib.request.urlopen(r,timeout=180).read())
                pcm=base64.b64decode(j['candidates'][0]['content']['parts'][0]['inlineData']['data'])
                fn=f'dua-gem/dua_{voice}_{model.split("-")[1]}.wav'
                with wave.open(fn,'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(pcm)
                P('সফল',model,voice,len(pcm)/48000,'সেকেন্ড'); made+=1
            except urllib.error.HTTPError as e:
                P('ব্যর্থ',model,voice,e.code,e.read()[:200].decode('utf8','ignore'))
            except Exception as e:
                P('ব্যর্থ',model,voice,str(e)[:200])
    if made: break
