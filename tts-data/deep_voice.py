import os, io, collections, subprocess, numpy as np, soundfile as sf, librosa
from datasets import load_dataset, Audio
got = collections.defaultdict(list); count = collections.Counter(); chars = collections.Counter()
for split in ['train', 'validation', 'test']:
    ds = load_dataset('SUST-CSE-Speech/SUBAK.KO', split=split, streaming=True).cast_column('audio', Audio(decode=False))
    for ex in ds:
        fp = ex.get('file_path') or ex.get('file_name') or ''
        spk = '_'.join(os.path.basename(fp).split('_page')[0].split('_')[:2])
        if spk != 'TNM19_ASIM': continue
        tx = (ex.get('transcription') or '').strip(); count[spk] += 1; chars[spk] += len(tx)
        if len(got[spk]) >= 3 or len(tx) < 45 or not ex['audio'].get('bytes'): continue
        y, sr = sf.read(io.BytesIO(ex['audio']['bytes']), dtype='float32')
        if y.ndim > 1: y = y.mean(1)
        if 4 <= len(y) / sr <= 12: got[spk].append((librosa.resample(y, orig_sr=sr, target_sr=16000), tx))
sil = np.zeros(8000, dtype='float32')
os.makedirs('tts-data/deep', exist_ok=True)
sf.write('/tmp/s.wav', np.concatenate([np.concatenate([c, sil]) for c, _ in got['TNM19_ASIM'][:3]]), 16000)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', '/tmp/s.wav', '-b:a', '96k', 'tts-data/deep/0_TNM19_ASIM.mp3'], check=True)
