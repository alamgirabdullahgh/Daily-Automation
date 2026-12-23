# স্বয়ংক্রিয় মূল্যায়ন: ছোট মডেল বনাম কণ্ঠ ১ (শিক্ষক) — একই বাক্যে। কানে শোনা লাগে না।
import sys, os, glob, json, subprocess, zipfile, random, numpy as np, librosa, torch
from transformers import WavLMForXVector, AutoFeatureExtractor
SR = 16000; N = int(os.environ.get('N_SENT', 30))
fe = AutoFeatureExtractor.from_pretrained('microsoft/wavlm-base-plus-sv'); sv = WavLMForXVector.from_pretrained('microsoft/wavlm-base-plus-sv').eval()
def load(p): return librosa.load(p, sr=SR)[0]
def emb(x):
    with torch.no_grad(): e = sv(**fe(x, sampling_rate=SR, return_tensors='pt')).embeddings
    return torch.nn.functional.normalize(e, dim=-1)[0]
def mcd(a, b):  # MFCC-ভিত্তিক দূরত্ব (DTW সহ); ছোট = কাছাকাছি। শুধু তুলনার জন্য, প্রমিত dB নয়
    ma = librosa.feature.mfcc(y=a, sr=SR, n_mfcc=25, n_fft=512, hop_length=160)[1:]
    mb = librosa.feature.mfcc(y=b, sr=SR, n_mfcc=25, n_fft=512, hop_length=160)[1:]
    _, wp = librosa.sequence.dtw(X=ma, Y=mb, metric='euclidean')
    return float(np.mean([np.linalg.norm(ma[:, i] - mb[:, j]) for i, j in wp]))
def f0stats(x):
    f0, vf, _ = librosa.pyin(x, fmin=70, fmax=400, sr=SR, frame_length=1024)
    v = f0[vf & ~np.isnan(f0)]
    if len(v) < 20: return None
    cents = 1200 * np.log2(v)
    rough = float(np.median(np.abs(np.diff(cents))))   # পাশাপাশি ফ্রেমের সুর-লাফ (সেন্ট): বেশি = কাঁপা
    return rough, float(np.std(cents) / 100)            # সুরের ওঠানামা (সেমিটোন)
zipfile.ZipFile(os.environ.get('EVAL_ZIP', 'ds.zip')).extractall('ds')
rows = [l.split('|', 1) for l in open('ds/metadata.csv', encoding='utf-8').read().splitlines() if '|' in l]
random.Random(7).shuffle(rows); rows = rows[:N]
refx = load('tts-gen/voices/voice1.mp3'); ref = emb(refx)
print('কণ্ঠ ১ রেফারেন্স নিজের কাঁপা/ওঠানামা:', f0stats(refx), flush=True)
T = {}
for i, t in rows:
    x = load(f'ds/wavs/{i}.wav'); T[i] = dict(x=x, e=emb(x), dur=len(x) / SR, f=f0stats(x))
tf = [v['f'] for v in T.values() if v['f']]
teacher = dict(rough=float(np.mean([a for a, b in tf])), f0std=float(np.mean([b for a, b in tf])), ref_sim=float(np.mean([torch.dot(v['e'], ref) for v in T.values()])))
print('শিক্ষক', teacher, flush=True)
SET = {'a_এখনকার': (0.667, 0.8), 'b_মাঝামাঝি': (0.4, 0.6), 'c_পরিষ্কার': (0.2, 0.4)}
res = {}
for mname, mdir in [('v1', 'm1'), ('v3', 'm3')]:
    for sname, (ns, nw) in SET.items():
        R = dict(ref_sim=[], teach_sim=[], mcd=[], rough=[], f0std=[], dur_err=[])
        for i, t in rows:
            subprocess.run(['python3', '-m', 'piper', '-m', f'{mdir}/model.onnx', '-c', f'{mdir}/model.onnx.json', '--noise-scale', str(ns), '--noise-w-scale', str(nw), '-f', 'o.wav'], input=t, text=True, capture_output=True)
            if not os.path.exists('o.wav'): continue
            y = load('o.wav'); os.remove('o.wav'); e = emb(y); s = f0stats(y)
            R['ref_sim'].append(float(torch.dot(e, ref))); R['teach_sim'].append(float(torch.dot(e, T[i]['e'])))
            R['mcd'].append(mcd(y, T[i]['x'])); R['dur_err'].append(abs(len(y) / SR / T[i]['dur'] - 1))
            if s: R['rough'].append(s[0]); R['f0std'].append(s[1])
        res[f'{mname} {sname}'] = {k: round(float(np.mean(v)), 4) for k, v in R.items()}
        print(mname, sname, res[f'{mname} {sname}'], flush=True)
os.makedirs('tts-train/eval', exist_ok=True)
json.dump(dict(teacher=teacher, models=res, sentences=len(rows)), open('tts-train/eval/scoreboard.json', 'w'), ensure_ascii=False, indent=1)
