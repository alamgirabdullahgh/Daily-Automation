import os, re, subprocess, sys, time, base64, json, shutil
T0 = time.time()
def _prep():
    """জমা-রাখা প্যাকেজ ও মডেল থাকলে সেখান থেকে নেয়; না থাকলে আগের মতো নামায়"""
    root = None
    for d, ds, fs in os.walk('/kaggle/input'):
        if os.path.basename(d) == 'wheels' and os.path.exists(os.path.join(os.path.dirname(d), 'changed.json')): root = os.path.dirname(d); break
    if root:
        try:
            pk = json.load(open(root + '/changed.json'))
            r = subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', '--no-index', '--find-links', root + '/wheels'] + pk + ['soundfile'], capture_output=True, text=True)
            if r.returncode == 0 and os.path.isdir(root + '/hf'):
                shutil.copytree(root + '/hf', '/kaggle/working/hf', dirs_exist_ok=True)
                os.environ['HF_HOME'] = '/kaggle/working/hf'; os.environ['HF_HUB_OFFLINE'] = '1'
                print('জমা-রাখা প্যাকেজ ও মডেল থেকে', f'{time.time()-T0:.0f}s', flush=True); return
            print('জমা-রাখা পথ ব্যর্থ, অনলাইনে নামাচ্ছি:', r.stderr[-200:], flush=True)
        except Exception as e: print('জমা-রাখা পথ ব্যর্থ:', repr(e)[:200], flush=True)
    subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'omnivoice', 'soundfile'], check=False)
    print('অনলাইনে নামানো', f'{time.time()-T0:.0f}s', flush=True)
_prep()
import torch, numpy as np, soundfile as sf
from omnivoice import OmniVoice
W = '/kaggle/working'
open(W + '/ref.mp3', 'wb').write(base64.b64decode(REF_B64))
dev = 'cuda' if torch.cuda.is_available() else 'cpu'
print('device:', dev, flush=True)
assert dev == 'cuda', 'GPU পাওয়া যায়নি'
try:
    model = OmniVoice.from_pretrained("k2-fsa/OmniVoice", device_map=dev, dtype=torch.float32)
except Exception as e:
    print('অনলাইনে নামাচ্ছি:', repr(e)[:150], flush=True)
    import huggingface_hub.constants as hc
    os.environ.pop('HF_HUB_OFFLINE', None); hc.HF_HUB_OFFLINE = False
    model = OmniVoice.from_pretrained("k2-fsa/OmniVoice", device_map=dev, dtype=torch.float32)

# ---- v2: প্রতি বাক্য N বার বানিয়ে সেরাটা রাখা (কণ্ঠ ১-এর কাছাকাছি + লেখার সাথে মেলা) ----
import csv, librosa
import huggingface_hub.constants as hc
os.environ.pop('HF_HUB_OFFLINE', None); hc.HF_HUB_OFFLINE = False
subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'transformers', 'accelerate', 'librosa'], check=False)
from transformers import pipeline, WavLMForXVector, AutoFeatureExtractor
fe = AutoFeatureExtractor.from_pretrained('microsoft/wavlm-base-plus-sv')
sv = WavLMForXVector.from_pretrained('microsoft/wavlm-base-plus-sv').to(dev).eval()
asr = pipeline('automatic-speech-recognition', model='openai/whisper-large-v3', device=0, torch_dtype=torch.float16)
N_CAND, SEED = 3, 20261223
def emb(x16):
    inp = fe(x16, sampling_rate=16000, return_tensors='pt', padding=True).to(dev)
    with torch.no_grad(): e = sv(**inp).embeddings
    return torch.nn.functional.normalize(e, dim=-1)[0].float().cpu()
ref16, _ = librosa.load(W + '/ref.mp3', sr=16000)
REF_E = emb(ref16)
def norm(s): return re.sub(r'[^\u0980-\u09FF]', '', s).replace('\u200c', '').replace('\u200d', '')
def ed(a, b):
    p = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        c = [i]
        for j, cb in enumerate(b, 1): c.append(min(p[j] + 1, c[j-1] + 1, p[j-1] + (ca != cb)))
        p = c
    return p[-1]
def cer(a, b): a, b = norm(a), norm(b); return ed(a, b) / max(1, len(a))
os.makedirs(W + '/data/wavs', exist_ok=True)
rows, scores, dropped = [], [], 0
for i, s in enumerate(SENTENCES, 1):
    if time.time() - T0 > 2.7 * 3600: print('সময়সীমা, থামছি', flush=True); break
    best = None
    for k in range(N_CAND):
        try:
            torch.manual_seed(SEED + i * 10 + k); np.random.seed(SEED + i * 10 + k)
            a = model.generate(text=s, ref_audio=W + '/ref.mp3', ref_text=REF_TEXT, language="bn")[0]
            a = a.detach().cpu().numpy() if hasattr(a, 'detach') else np.asarray(a)
            a = a.astype(np.float32).reshape(-1)
            x16 = librosa.resample(a, orig_sr=24000, target_sr=16000)
            sim = float(torch.dot(emb(x16), REF_E))
            heard = asr({'raw': x16, 'sampling_rate': 16000}, generate_kwargs={'language': 'bengali', 'task': 'transcribe'})['text']
            c = cer(s, heard); dur = len(a) / 24000; cps = len(norm(s)) / max(dur, 0.1)
            ok = c <= 0.35 and 5 <= cps <= 25
            scores.append([i, k, round(sim, 4), round(c, 3), round(dur, 2), round(cps, 1), int(ok)])
            if ok and (best is None or sim - 0.8 * c > best[0]): best = (sim - 0.8 * c, a)
        except Exception as e:
            print(i, k, 'ব্যর্থ', repr(e)[:120], flush=True)
    if best is None: dropped += 1
    else:
        sf.write(f'{W}/data/wavs/{i:04d}.wav', best[1], 24000, subtype='PCM_16'); rows.append(f'{i:04d}|{s}')
    if i % 5 == 0: print(f'অগ্রগতি {len(rows)} রাখা, {dropped} বাদ, মোট {i}/{len(SENTENCES)} {time.time()-T0:.0f}s', flush=True)
    open(W + '/data/metadata.csv', 'w', encoding='utf-8').write('\n'.join(rows) + '\n')
    csv.writer(open(W + '/scores.csv', 'w', encoding='utf-8')).writerows([['বাক্য', 'প্রার্থী', 'কণ্ঠ-মিল', 'CER', 'সময়', 'অক্ষর/সেকেন্ড', 'গ্রহণযোগ্য']] + scores)
shutil.make_archive(W + '/dataset', 'zip', W + '/data')
shutil.rmtree(W + '/data'); shutil.rmtree(W + '/hf', ignore_errors=True); os.remove(W + '/ref.mp3')
print('DONE', len(rows), 'বাদ', dropped, flush=True)
