import os, re, subprocess, sys, time, base64, json
subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'omnivoice', 'soundfile'], check=False)
import torch, numpy as np, soundfile as sf
from omnivoice import OmniVoice
open('/kaggle/working/ref.mp3', 'wb').write(base64.b64decode(REF_B64))
ref = '/kaggle/working/ref.mp3'
parts = [p.strip() for p in re.split(r'(?<=[।?!\n])', TEXT) if p.strip()]
dev = 'cuda' if torch.cuda.is_available() else 'cpu'
print('device:', dev, '| parts:', len(parts), flush=True)
model = OmniVoice.from_pretrained("k2-fsa/OmniVoice", device_map=dev, dtype=torch.float32)
sr = 24000; chunks = []
for i, p in enumerate(parts, 1):
    t = time.time()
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
