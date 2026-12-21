import os, io, collections, subprocess, numpy as np, soundfile as sf, librosa
from datasets import load_dataset, Audio
got = collections.defaultdict(list); count = collections.Counter(); chars = collections.Counter()
for split in ['train', 'validation', 'test']:
    ds = load_dataset('SUST-CSE-Speech/SUBAK.KO', split=split, streaming=True).cast_column('audio', Audio(decode=False))
    for ex in ds:
        fp = ex.get('file_path') or ex.get('file_name') or ''
        spk = '_'.join(os.path.basename(fp).split('_page')[0].split('_')[:2])
        if not spk.startswith('TNM'): continue
        tx = (ex.get('transcription') or '').strip(); count[spk] += 1; chars[spk] += len(tx)
        if len(got[spk]) >= 10 or len(tx) < 45 or not ex['audio'].get('bytes'): continue
        y, sr = sf.read(io.BytesIO(ex['audio']['bytes']), dtype='float32')
        if y.ndim > 1: y = y.mean(1)
        if 4 <= len(y) / sr <= 12: got[spk].append((librosa.resample(y, orig_sr=sr, target_sr=16000), tx))
rows = []
for spk, cl in got.items():
    f0 = np.concatenate([librosa.pyin(y, fmin=60, fmax=350, sr=16000)[0] for y, _ in cl[:6]]); f0 = f0[~np.isnan(f0)]
    if len(f0): rows.append((float(np.median(f0)), spk, count[spk]))
rows.sort()
os.makedirs('tts-data/deep', exist_ok=True)
with open('tts-data/deep/report.txt', 'w') as r:
    for f, s, n in rows: r.write(f'{s} F0={f:.0f}Hz clips={n} chars={chars[s]}\n')
# প্রশিক্ষণের জন্য অন্তত ৫০০ ক্লিপ আছে, এমন সবচেয়ে ভরাট ৫ জন
for i, (f, s, n) in enumerate([x for x in rows if x[2] >= 500][:5], 1):
    sil = np.zeros(8000, dtype='float32')
    y = np.concatenate([np.concatenate([c, sil]) for c, _ in got[s][:3]])
    sf.write('/tmp/s.wav', y, 16000)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', '/tmp/s.wav', '-b:a', '96k', f'tts-data/deep/{i}_{s}.mp3'], check=True)
print(open('tts-data/deep/report.txt').read())
