import json, io, urllib.request, subprocess, os, collections, numpy as np, librosa, soundfile as sf
import pyarrow.parquet as pq
def get(u):
    with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent':'probe'}), timeout=600) as r: return r.read()
D='sulabhkatiyar/indic-tts-mini-24k'
info=json.loads(get('https://huggingface.co/api/datasets/'+D)); files=[s['rfilename'] for s in info['siblings']]
print('gated',info.get('gated'),'files',len(files))
bn=[f for f in files if 'bn' in f.lower() and f.endswith('.parquet')]; print(bn[:20], files[:8])
male=[f for f in bn if 'bn_m' in f.lower()] or bn or [f for f in files if f.endswith('.parquet')]
open('/tmp/a.parquet','wb').write(get('https://huggingface.co/datasets/%s/resolve/main/%s'%(D,male[0])))
pf=pq.ParquetFile('/tmp/a.parquet'); print(male[0], pf.schema_arrow.names, pf.metadata.num_rows)
meta=[n for n in pf.schema_arrow.names if n!='audio']
rows=pf.read(columns=meta).to_pylist()
print('SAMPLE',rows[:3])
for c in meta:
    cnt=collections.Counter(str(r[c]) for r in rows)
    if len(cnt)<40: print('COL',c,cnt.most_common(40))
os.makedirs('tts-voice-search/samples',exist_ok=True)
for st,name in [('CONV','rasa_kotha'),('BOOK','rasa_golpo')]:
    c=[r for r in rows if r['style_raw']==st and 3<r['duration_s']<15]
    c.sort(key=lambda r:(not any(x in r['text'] for x in '!?'), r['rank']))
    out=[]; tot=0
    for r in c:
        a=r['member_offset']; b=a+r['member_size']-1
        q=urllib.request.Request('https://huggingface.co/datasets/%s/resolve/main/%s'%(D,r['shard']),headers={'Range':'bytes=%d-%d'%(a,b),'User-Agent':'probe'})
        raw=urllib.request.urlopen(q,timeout=300).read(r['member_size'])
        open('/tmp/c.bin','wb').write(raw)
        subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/c.bin','-ar','24000','-ac','1','/tmp/c.wav'],check=True)
        y,_=librosa.load('/tmp/c.wav',sr=24000)
        out+=[y,np.zeros(9600,dtype=np.float32)]; tot+=len(y)/24000
        if tot>=40: break
    y=np.concatenate(out); sf.write('/tmp/a.wav',y,24000)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/a.wav','-b:a','128k','tts-voice-search/samples/%s.mp3'%name],check=True)
    f0,_,_=librosa.pyin(librosa.resample(y,orig_sr=24000,target_sr=16000),fmin=60,fmax=400,sr=16000)
    print(name,'sec',round(tot,1),'pitch_Hz',round(float(np.nanmedian(f0))))
print('RASA_mirrors',[(d['id'],d.get('gated')) for d in json.loads(get('https://huggingface.co/api/datasets?search=rasa&limit=100&full=true')) if any(k in d['id'].lower() for k in ('indic','beng','bn','ai4b','emo','express'))])
