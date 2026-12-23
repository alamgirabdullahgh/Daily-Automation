import json, urllib.request, subprocess, os, re, zipfile, numpy as np, librosa, soundfile as sf
def get(u):
    with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent':'probe'}), timeout=900) as r: return r.read()
for u in ['https://huggingface.co/datasets/EMTIAZZ/bangladeshi-bangla-tts-dataset-v1/raw/main/README.md',
          'https://huggingface.co/datasets/EMTIAZZ/bangladeshi-bangla-tts-dataset-part01/raw/main/README.md',
          'https://raw.githubusercontent.com/mizba-grad/BanglaKontho/main/README.md']:
    try: print('\n==',u,'\n',get(u).decode('utf-8','replace')[:1500])
    except Exception as e: print(u,'ERR',e)
os.makedirs('tts-voice-search/samples',exist_ok=True)
subprocess.run('curl -sSL --retry 10 -C - -o /tmp/s.zip "https://zenodo.org/records/4526477/files/SUBESCO.zip?download=1"',shell=True,check=True)
z=zipfile.ZipFile('/tmp/s.zip'); W={}
for n in z.namelist():
    m=re.match(r'M_(\d+)_[^_]+_S_(\d+)_([A-Z]+)_(\d+)\.wav$', n.split('/')[-1])
    if m: W[(int(m[1]),int(m[2]),m[3],int(m[4]))]=n
def load(k): return librosa.load(z.extract(W[k],'/tmp/x'),sr=48000)[0]
def pitch(y):
    f0,_,_=librosa.pyin(librosa.resample(y,orig_sr=48000,target_sr=16000),fmin=60,fmax=400,sr=16000); return float(np.nanmedian(f0))
P={s:pitch(np.concatenate([load(k) for k in sorted(W) if k[0]==s and k[2]=='NEUTRAL' and k[3]==1][:5])) for s in sorted({k[0] for k in W})}
print('PITCH',{s:round(v) for s,v in P.items()})
for rank,s in enumerate(sorted(P,key=P.get)[:2],1):
    out=[]
    for e in ['NEUTRAL','HAPPY','SAD','ANGRY','SURPRISE']:
        for sent in (1,2):
            ks=[k for k in sorted(W) if k[:3]==(s,sent,e)]
            if ks:
                y,_=librosa.effects.trim(load(ks[0]),top_db=40); out+=[y,np.zeros(14400,dtype=np.float32)]
        out.append(np.zeros(48000,dtype=np.float32))
    sf.write('/tmp/a.wav',np.concatenate(out),48000)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/a.wav','-b:a','128k','tts-voice-search/samples/bd_abeg_%d.mp3'%rank],check=True)
    print('speaker',s,'pitch',round(P[s]))
