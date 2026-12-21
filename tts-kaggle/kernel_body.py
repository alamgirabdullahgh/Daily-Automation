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
open('/kaggle/working/ref.mp3', 'wb').write(base64.b64decode(REF_B64))
ref = '/kaggle/working/ref.mp3'
parts = [p.strip() for p in re.split(r'(?<=[।?!\n])', TEXT) if p.strip()]
dev = 'cuda' if torch.cuda.is_available() else 'cpu'
print('device:', dev, '| parts:', len(parts), f'{time.time()-T0:.0f}s', flush=True)
try:
    model = OmniVoice.from_pretrained("k2-fsa/OmniVoice", device_map=dev, dtype=torch.float32)
except Exception as e:
    print('জমা-রাখা মডেল পাওয়া যায়নি, অনলাইনে নামাচ্ছি:', repr(e)[:150], flush=True)
    for r_, ds_, fs_ in os.walk('/kaggle/working/hf'):
        if r_.count(os.sep) <= 6: print('hf:', r_, ds_[:5], fs_[:5], flush=True)
    import huggingface_hub.constants as hc
    os.environ.pop('HF_HUB_OFFLINE', None); hc.HF_HUB_OFFLINE = False
    model = OmniVoice.from_pretrained("k2-fsa/OmniVoice", device_map=dev, dtype=torch.float32)
sr = 24000; chunks = []
for i, p in enumerate(parts, 1):
    t = time.time()
    torch.manual_seed(1234); np.random.seed(1234)   # একই seed: কণ্ঠের তফাত কমায়
    try:
        a = model.generate(text=p, ref_audio=ref, ref_text=REF_TEXT, language="bn")
    except TypeError:
        a = model.generate(text=p, ref_audio=ref, ref_text=REF_TEXT)
    a = a[0]
    a = a.detach().cpu().numpy() if hasattr(a, 'detach') else np.asarray(a)
    a = a.astype(np.float32).reshape(-1); chunks += [a, np.zeros(int(sr * (PAUSE_Q if p[-1:] in '?!' else PAUSE_END)), dtype=np.float32)]
    print(f'{i}/{len(parts)} {len(a)/sr:.1f}s audio in {time.time()-t:.1f}s', flush=True)
sf.write('/kaggle/working/out.wav', np.concatenate(chunks), sr)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', '/kaggle/working/out.wav', '-b:a', '128k', '/kaggle/working/out.mp3'])
os.remove('/kaggle/working/out.wav'); os.remove(ref)
print('DONE', flush=True)
