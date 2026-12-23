import json, urllib.request, urllib.parse, subprocess, os, zipfile, numpy as np, librosa, soundfile as sf
def get(u):
    with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent':'probe'}), timeout=300) as r: return r.read()
os.makedirs('tts-voice-search/samples', exist_ok=True)
def save(name, paths):
    out=[]; tot=0
    for p in paths:
        y,_=librosa.load(p, sr=48000); y,_=librosa.effects.trim(y, top_db=40)
        out += [y, np.zeros(14400, dtype=np.float32)]; tot+=len(y)/48000
        if tot>=30: break
    y=np.concatenate(out); sf.write('/tmp/a.wav', y, 48000)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/a.wav','-b:a','128k','tts-voice-search/samples/%s.mp3'%name], check=True)
    f0,_,_=librosa.pyin(librosa.resample(y, orig_sr=48000, target_sr=16000), fmin=60, fmax=400, sr=16000)
    print(name,'sec',round(tot,1),'pitch_Hz',round(float(np.nanmedian(f0))))
try:
    rows=json.loads(get('https://datasets-server.huggingface.co/first-rows?dataset=SPRINGLab/IndicTTS_Bengali&config=default&split=train'))['rows']
    ps=[]
    for n,r in enumerate(rows[:14]):
        if r['row']['gender']!='male': continue
        p='/tmp/i%d.wav'%n; open(p,'wb').write(get(r['row']['audio'][0]['src'])); ps.append(p)
    save('indictts_purush', ps)
except Exception as e: print('indic ERR',e)
try:
    open('/tmp/f.zip','wb').write(get('https://huggingface.co/datasets/SYSPIN/LIMMITS24_target_speaker_fewshot_samples/resolve/main/fewshot_finetuning_dataset.zip'))
    z=zipfile.ZipFile('/tmp/f.zip'); names=z.namelist()
    print('ZIP', len(names), sorted({'/'.join(n.split('/')[:-1]) for n in names}))
    bn=[n for n in names if n.lower().endswith('.wav') and ('bn' in n.lower() or 'beng' in n.lower())]
    print('BN', bn[:10])
    if bn: save('limmits_bangla', [z.extract(n,'/tmp/z') for n in bn[:12]])
except Exception as e: print('fewshot ERR',e)
