import json, urllib.request, urllib.parse, re, subprocess, os, base64, time
def get(u,h={}):
    with urllib.request.urlopen(urllib.request.Request(u, headers=dict({'User-Agent':'probe'},**h)), timeout=60) as r: return r.read().decode('utf-8','replace')
def J(u,h={}): return json.loads(get(u,h))
print('### KAGGLE')
for q in ['bangla tts','bengali tts','bangla audiobook','bangla speech male','bangla voice single speaker','bangladeshi speech','sust tts','bangla emotion speech']:
    r=subprocess.run(['kaggle','datasets','list','-s',q,'--csv'],capture_output=True,text=True)
    print('Q',q); print('\n'.join(l[:170] for l in (r.stdout or r.stderr).splitlines()[:11]))
print('### GITHUB')
H={'Authorization':'Bearer '+os.environ.get('GH_TOKEN',''),'Accept':'application/vnd.github+json'}
repos={}
for q in ['bangla tts dataset','bengali text to speech training','bangla speech corpus','বাংলা text to speech','bangla audiobook dataset','bangla vits piper','bangladeshi voice tts','SUST TTS corpus']:
    try:
        for r in J('https://api.github.com/search/repositories?per_page=15&q='+urllib.parse.quote(q+' in:name,description,readme'),H)['items']: repos[r['full_name']]=r
    except Exception as e: print(q,e)
    time.sleep(3)
print('repos',len(repos))
for n in list(repos)[:90]:
    try: t=get('https://api.github.com/repos/%s/readme'%n,dict(H,Accept='application/vnd.github.raw'))
    except Exception: continue
    if not re.search('bangla|bengali|বাংলা',t,re.I): continue
    links=sorted(set(re.findall(r'https?://(?:drive\.google|www\.kaggle\.com/datasets|kaggle\.com/datasets|huggingface\.co/datasets|zenodo\.org|data\.mendeley)[^\s)\]"<>]+',t)))[:4]
    hrs=[l.strip()[:120] for l in t.splitlines() if re.search(r'\d+\s*(\+\s*)?hours?|ঘণ্টা',l,re.I)][:2]
    if links or hrs: print('R',n,hrs,links)
print('### EMTIAZZ')
for i in ['EMTIAZZ/bangladeshi-bangla-tts-dataset-v1','EMTIAZZ/bangladeshi-bangla-tts-dataset-part01']:
    try:
        print(i,[s['rfilename'] for s in J('https://huggingface.co/api/datasets/'+i)['siblings']][:12])
        print(get('https://huggingface.co/datasets/%s/raw/main/README.md'%i)[:1200])
        fr=J('https://datasets-server.huggingface.co/first-rows?dataset=%s&config=default&split=train'%i)
        for row in fr['rows'][:4]: print({k:str(v)[:100] for k,v in row['row'].items()})
    except Exception as e: print('ERR',e)
