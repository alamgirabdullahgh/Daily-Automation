# এককালীন: প্যাকেজের whl আর মডেল Kaggle-এ জমা রাখে (আউটপুট হিসেবে), যাতে মূল কাজ আর নামাতে না হয়
import os, subprocess, sys, json, time
t0 = time.time()
os.environ['HF_HOME'] = '/kaggle/working/hf'
def frz():
    o = subprocess.run([sys.executable, '-m', 'pip', 'freeze'], capture_output=True, text=True).stdout
    return {l.split('==')[0].lower(): l.strip() for l in o.splitlines() if '==' in l}
a = frz()
subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'omnivoice', 'soundfile'])
b = frz()
chg = [v for k, v in b.items() if a.get(k) != v]
print('বদলানো প্যাকেজ:', chg, flush=True)
os.makedirs('/kaggle/working/wheels', exist_ok=True)
for c in chg:
    subprocess.run([sys.executable, '-m', 'pip', 'download', '-q', '--no-deps', '-d', '/kaggle/working/wheels', c])
json.dump(chg, open('/kaggle/working/changed.json', 'w'))
print('whl জমা:', os.listdir('/kaggle/working/wheels'), f'{time.time()-t0:.0f}s', flush=True)
import torch
from omnivoice import OmniVoice
m = OmniVoice.from_pretrained("k2-fsa/OmniVoice", device_map='cpu', dtype=torch.float32)
try: m.generate(text="আসসালামু আলাইকুম।", language="bn")
except Exception as e: print('ছোট পরীক্ষা বাদ:', repr(e)[:150], flush=True)
print('মডেল ক্যাশ হয়েছে', f'{time.time()-t0:.0f}s', flush=True)
print('PREP_DONE', flush=True)
