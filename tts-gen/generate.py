import os, re, json, time, subprocess, torch, numpy as np, soundfile as sf
from omnivoice import OmniVoice
TEXT = os.environ['TEXT'].strip(); VOICE = os.environ.get('VOICE', 'voice1'); NAME = os.environ.get('NAME') or 'out'
V = json.load(open('tts-gen/voices/voices.json', encoding='utf-8'))[VOICE]
ref = 'tts-gen/voices/' + V['file']
parts = [p.strip() for p in re.split(r'(?<=[।?!\n])', TEXT) if p.strip()]
print(len(parts), 'অংশ', flush=True)
model = OmniVoice.from_pretrained("k2-fsa/OmniVoice", device_map="cpu", dtype=torch.float32)
sr = 24000; gap = np.zeros(int(sr * 0.25), dtype=np.float32); chunks = []
for i, p in enumerate(parts, 1):
    t = time.time()
    try:
        a = model.generate(text=p, ref_audio=ref, ref_text=V['text'], language="bn")
    except TypeError:
        a = model.generate(text=p, ref_audio=ref, ref_text=V['text'])
    a = np.asarray(a[0], dtype=np.float32); chunks += [a, gap]
    print(f'{i}/{len(parts)} {len(a)/sr:.1f}s অডিও, {time.time()-t:.0f}s লেগেছে', flush=True)
os.makedirs('tts-gen/out', exist_ok=True)
wav = f'tts-gen/out/{NAME}.wav'; sf.write(wav, np.concatenate(chunks), sr)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', wav, '-b:a', '128k', f'tts-gen/out/{NAME}.mp3']); os.remove(wav)
open(f'tts-gen/out/{NAME}.txt', 'w', encoding='utf-8').write(TEXT)
print('শেষ:', f'tts-gen/out/{NAME}.mp3')
