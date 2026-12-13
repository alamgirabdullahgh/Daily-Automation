import io, itertools, collections, numpy as np, librosa, soundfile as sf
from datasets import load_dataset, Audio

def feats(b):
    y, sr = sf.read(io.BytesIO(b), dtype='float32')
    if y.ndim > 1: y = y.mean(1)
    if sr != 16000: y = librosa.resample(y, orig_sr=sr, target_sr=16000); sr = 16000
    d = len(y)/sr
    if d < 3 or d > 14: return None
    f0 = librosa.yin(y, fmin=60, fmax=400, sr=sr, frame_length=1024)
    rms = librosa.feature.rms(y=y, frame_length=1024, hop_length=256)[0]
    rms = rms[rms > 0]
    snr = 20*np.log10(np.percentile(rms, 90)/max(np.percentile(rms, 10), 1e-6))
    return d, float(np.median(f0)), float(snr)

def run(name, split, N, keyfn, cfg=None, gender=None):
    ds = load_dataset(name, cfg, split=split, streaming=True) if cfg else load_dataset(name, split=split, streaming=True)
    ds = ds.cast_column("audio", Audio(decode=False))
    st = collections.defaultdict(lambda: [0, 0.0, []])  # n, secs, f0 list
    clean = collections.defaultdict(float)
    tot = 0
    for ex in itertools.islice(ds, N):
        if gender and str(ex.get("gender")) != gender: continue
        try: r = feats(ex["audio"]["bytes"])
        except Exception: continue
        if not r: continue
        d, f0, snr = r; k = keyfn(ex); tot += 1
        s = st[k]; s[0] += 1; s[1] += d; s[2].append(f0)
        if snr >= 25: clean[k] += d
    print(f"--- {name}: analysed {tot} clips")
    rows = sorted(st.items(), key=lambda kv: -kv[1][1])[:8]
    for k, (n, secs, f0s) in rows:
        m = np.median(f0s)
        print(f"{str(k)[:28]:28s} clips={n:4d} min={secs/60:5.1f} cleanmin(SNR>=25dB)={clean[k]/60:5.1f} medF0={m:.0f}Hz {'male-like' if m<150 else 'female/uncertain'}")
    allf0 = [x for s in st.values() for x in s[2]]
    if allf0: print("share of clips with F0<150Hz:", round(float(np.mean(np.array(allf0) < 150)), 2))

run("SUST-CSE-Speech/SUBAK.KO", "train", 500, lambda ex: ex["file_path"].split('/')[-1].split('_page')[0][:28])
run("bengaliAI/CommonVoiceBangla", "train", 1500, lambda ex: ex["client_id"][:10], gender="male")
