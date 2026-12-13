import os, re, json, time, subprocess, torch, numpy as np, soundfile as sf
from omnivoice import OmniVoice
TEXT = os.environ['TEXT'].strip(); VOICE = os.environ.get('VOICE', 'voice1'); NAME = os.environ.get('NAME') or 'out'
V = json.load(open('tts-gen/voices/voices.json', encoding='utf-8'))[VOICE]
ref = 'tts-gen/voices/' + V['file']
parts = [p.strip() for p in re.split(r'(?<=[।?!\n])', TEXT) if p.strip()]
print(len(parts), 'অংশ', flush=True)
model = OmniVoice.from_pretrained("k2-fsa/OmniVoice", device_map="cpu", dtype=torch.float32)
sr = 24000; chunks = []; meta = []; os.makedirs(f'tts-gen/out/parts_{NAME}', exist_ok=True)
for i, p in enumerate(parts, 1):
    t = time.time()
    try:
        a = model.generate(text=p, ref_audio=ref, ref_text=V['text'], language="bn")
    except TypeError:
        a = model.generate(text=p, ref_audio=ref, ref_text=V['text'])
    a = np.asarray(a[0], dtype=np.float32).reshape(-1); chunks.append(a)
    sf.write(f'tts-gen/out/parts_{NAME}/{i:03d}.flac', a, sr); meta.append({'i': i, 'text': p})
    print(f'{i}/{len(parts)} {len(a)/sr:.1f}s অডিও, {time.time()-t:.0f}s লেগেছে', flush=True)
json.dump(meta, open(f'tts-gen/out/parts_{NAME}/meta.json', 'w', encoding='utf-8'), ensure_ascii=False)
subprocess.run(['python3', 'tts-gen/assemble.py'], env={**os.environ, 'NAME': NAME})
open(f'tts-gen/out/{NAME}.txt', 'w', encoding='utf-8').write(TEXT)
print('শেষ:', f'tts-gen/out/{NAME}.mp3')
