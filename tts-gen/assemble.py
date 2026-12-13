import os, json, subprocess, numpy as np, soundfile as sf
NAME = os.environ['NAME']
END = float(os.environ.get('PAUSE_END') or 0.5)      # ।
Q = float(os.environ.get('PAUSE_Q') or 0.6)          # ? !
d = f'tts-gen/out/parts_{NAME}'; meta = json.load(open(f'{d}/meta.json', encoding='utf-8')); sr = 24000
out = []
for m in meta:
    a, _ = sf.read(f"{d}/{m['i']:03d}.flac", dtype='float32'); out.append(a)
    t = m['text'].rstrip(); sec = Q if t[-1:] in '?!' else END
    out.append(np.zeros(int(sr * sec), dtype=np.float32))
sf.write('/tmp/a.wav', np.concatenate(out[:-1] if len(out) > 1 else out), sr)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', '/tmp/a.wav', '-b:a', '128k', f'tts-gen/out/{NAME}.mp3'])
print('assembled', NAME, 'pause', END, Q)
