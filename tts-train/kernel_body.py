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
os.makedirs(W + '/data/wavs', exist_ok=True)
rows = []; fails = 0
for i, s in enumerate(SENTENCES, 1):
    if time.time() - T0 > 2.5 * 3600: print('সময়সীমা, থামছি', flush=True); break
    try:
        a = model.generate(text=s, ref_audio=W + '/ref.mp3', ref_text=REF_TEXT, language="bn")[0]
        a = a.detach().cpu().numpy() if hasattr(a, 'detach') else np.asarray(a)
        sf.write(f'{W}/data/wavs/{i:04d}.wav', a.astype(np.float32).reshape(-1), 24000, subtype='PCM_16')
        rows.append(f'{i:04d}|{s}'); fails = 0
    except Exception as e:
        fails += 1; print(i, 'ব্যর্থ', repr(e)[:150], flush=True)
        if fails >= 5: break
    if i % 10 == 0:
        print(f'অগ্রগতি {len(rows)}/{len(SENTENCES)} {time.time()-T0:.0f}s', flush=True)
    open(W + '/data/metadata.csv', 'w', encoding='utf-8').write('\n'.join(rows) + '\n')
shutil.make_archive(W + '/dataset', 'zip', W + '/data')
shutil.rmtree(W + '/data'); shutil.rmtree(W + '/hf', ignore_errors=True); os.remove(W + '/ref.mp3')
print('DONE', len(rows), flush=True)
