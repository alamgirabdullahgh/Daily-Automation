# SUST/OpenSLR বাংলাদেশি পড়া (১৮৯১ ক্লিপ) -> কণ্ঠ ১ (kNN-VC), Kaggle GPU
import os, glob, zipfile, base64, subprocess, io
os.environ['CUDA_VISIBLE_DEVICES'] = '0'
import numpy as np, soundfile as sf, librosa, torch
W = '/kaggle/working'
tsv = glob.glob('/kaggle/input/**/line_index.tsv', recursive=True)[0]
src = {os.path.basename(p)[:-4]: p for p in glob.glob(os.path.dirname(tsv) + '/**/*.wav', recursive=True)}
rows = [l.split('\t') for l in open(tsv, encoding='utf-8').read().splitlines() if '\t' in l]
rows = [(r[0].strip(), r[-1].strip()) for r in rows if r[0].strip() in src and r[-1].strip()]
print('উৎস', len(rows), flush=True); assert len(rows) > 1500
def load(p): return torch.from_numpy(librosa.load(p, sr=16000, mono=True)[0])[None]
open('/tmp/voice1.mp3', 'wb').write(base64.b64decode(REF_B64))
zipfile.ZipFile(glob.glob('/kaggle/input/**/dataset.zip', recursive=True)[0]).extractall('/tmp/ref')
refs = ['/tmp/voice1.mp3'] + sorted(glob.glob('/tmp/ref/**/*.wav', recursive=True))
refs = [load(r) for r in refs]; refs = [r for r in refs if r.shape[1] > 8000]
print('কণ্ঠ ১ রেফারেন্স', len(refs), flush=True)
vc = torch.hub.load('bshall/knn-vc', 'knn_vc', prematched=True, trust_repo=True, device='cuda')
pool = vc.get_matching_set(refs, vad_trigger_level=0)
os.makedirs('/tmp/out/wavs', exist_ok=True); meta = []; bad = 0
for n, (i, t) in enumerate(rows, 1):
    try:
        x = load(src[i]); assert x.shape[1] > 8000
        y = vc.match(vc.get_features(x), pool, topk=4).cpu().numpy()
        y = librosa.resample(y, orig_sr=16000, target_sr=22050)
        y = y / max(1.0, float(np.abs(y).max()) / 0.95)
        sf.write(f'/tmp/out/wavs/{i}.wav', y, 22050, subtype='PCM_16'); meta.append(f'{i}|{t}')
    except Exception as e:
        bad += 1; print(i, 'বাদ', repr(e)[:150], flush=True)
        assert bad < 50, 'অনেক বেশি ব্যর্থ'
    if n % 100 == 0: print('অগ্রগতি', n, flush=True)
open('/tmp/out/metadata.csv', 'w', encoding='utf-8').write('\n'.join(meta) + '\n')
with zipfile.ZipFile(W + '/dataset.zip', 'w') as z:
    z.write('/tmp/out/metadata.csv', 'metadata.csv')
    for p in glob.glob('/tmp/out/wavs/*.wav'): z.write(p, 'wavs/' + os.path.basename(p))
print('DONE', len(meta), 'বাদ', bad, flush=True)
