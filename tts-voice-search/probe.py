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
def isbn(r): return any(str(v)=='bn_M' for v in r.values()) or ('bn_m' in male[0].lower())
emo=['happy','sad','angry','surprise','fear','neutral']
pick={}
for i,r in enumerate(rows):
    if not isbn(r): continue
    blob=' '.join(str(r[c]) for c in meta if c not in ('text',)).lower()
    for e in emo:
        if e in blob: pick.setdefault(e,[]).append(i)
labelled=bool(pick)
if not labelled:
    pick={'expressive':[i for i,r in enumerate(rows) if isbn(r) and ('!' in str(r.get('text','')))][:200]}
print('labelled',labelled,{k:len(v) for k,v in pick.items()})
audio=pf.read(columns=['audio']).column('audio')
os.makedirs('tts-voice-search/samples',exist_ok=True)
for e,ix in pick.items():
    out=[]; tot=0
    for i in ix:
        a=audio[i].as_py(); y,sr=sf.read(io.BytesIO(a['bytes']),dtype='float32')
        y=librosa.resample(y,orig_sr=sr,target_sr=24000)
        out+=[y,np.zeros(9600,dtype=np.float32)]; tot+=len(y)/24000
        if tot>=(12 if labelled else 45): break
    if not out: continue
    sf.write('/tmp/a.wav',np.concatenate(out),24000)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/a.wav','-b:a','128k','tts-voice-search/samples/rasa_%s.mp3'%e],check=True)
    print(e,round(tot,1))
