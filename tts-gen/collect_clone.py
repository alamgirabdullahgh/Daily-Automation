import os, csv, json, subprocess, time, collections, torch, numpy as np, soundfile as sf
from huggingface_hub import hf_hub_download, list_repo_files
from omnivoice import OmniVoice
REPO = "SUST-CSE-Speech/SUBAK.KO"
SPK = ['TNM22_MESBA', 'TNM15_SAAD', 'TNM06_RASHED', 'TNM12_RAFID', 'TNM33_POLLOB', 'TNM16_SIDDIK', 'TNM18_RASEL', 'TNM32_TUHIN']
TEST = 'রোগীর শরীরে জ্বিন হাজির হচ্ছে না? বইটির দাম মাত্র পাঁচশো টাকা।'
files = list_repo_files(REPO, repo_type="dataset")
base = {os.path.basename(f): f for f in files if not f.lower().endswith(('.tsv', '.md', '.json', '.gitattributes'))}
stem = {os.path.splitext(k)[0]: v for k, v in base.items()}
print('audio files in repo:', len(base), 'নমুনা:', list(base.items())[:2], flush=True)
rows = collections.defaultdict(list)
for f in [f for f in files if f.lower().endswith('.tsv')]:
    p = hf_hub_download(REPO, f, repo_type="dataset")
    with open(p, encoding='utf-8') as fh:
        rd = csv.reader(fh, delimiter='\t'); head = next(rd)
        for r in rd:
            d = dict(zip(head, r)); fp = d.get('file_name') or r[0]
            spk = '_'.join(os.path.basename(fp).split('_page')[0].split('_')[:2])
            if spk in SPK and 45 <= len(d.get('transcription', '')) <= 110: rows[spk].append((fp, d['transcription']))
def dur(path):
    o = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path], capture_output=True, text=True).stdout.strip()
    return float(o) if o else 0
os.makedirs('tts-gen/voices', exist_ok=True); os.makedirs('tts-gen/out', exist_ok=True)
vj = json.load(open('tts-gen/voices/voices.json', encoding='utf-8'))
print('সারি:', {k: len(v) for k, v in rows.items()}, 'নমুনা:', [r for v in rows.values() for r in v[:1]][:2], flush=True)
model = OmniVoice.from_pretrained("k2-fsa/OmniVoice", device_map="cpu", dtype=torch.float32)
for spk in SPK:
    got = None; ds_ = []
    for fp, tx in rows[spk][:60]:
        key = os.path.basename(fp); path = base.get(key) or stem.get(os.path.splitext(key)[0]) or fp
        try: loc = hf_hub_download(REPO, path, repo_type="dataset")
        except Exception as e:
            if not globals().get('_shown'): globals()['_shown'] = 1; print('নামানো ব্যর্থ:', path, repr(e)[:200], flush=True)
            continue
        d = dur(loc); ds_.append(round(d, 1))
        if 5.0 <= d <= 9.0:
            out = f'tts-gen/voices/{spk}.mp3'
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', loc, '-ac', '1', '-ar', '24000', '-b:a', '96k', out]); got = (out, tx, d); break
    if not got: print(spk, 'কোনো ক্লিপ মেলেনি; দৈর্ঘ্য:', ds_[:15], flush=True); continue
    out, tx, d = got; vj[spk] = {"file": os.path.basename(out), "text": tx, "source": "SUBAK.KO CC BY 4.0"}
    json.dump(vj, open('tts-gen/voices/voices.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(spk, f'রেফারেন্স {d:.1f}s |', tx, flush=True)
    t = time.time()
    try: a = model.generate(text=TEST, ref_audio=out, ref_text=tx, language="bn")
    except TypeError: a = model.generate(text=TEST, ref_audio=out, ref_text=tx)
    a = np.asarray(a[0], dtype=np.float32).reshape(-1)
    sf.write('/tmp/c.wav', a, 24000)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', '/tmp/c.wav', '-b:a', '96k', f'tts-gen/cand/{spk}_clone.mp3'])
    subprocess.run(['cp', out, f'tts-gen/cand/{spk}_reference.mp3'])
    print(spk, f'ক্লোন {len(a)/24000:.1f}s অডিও, {time.time()-t:.0f}s লেগেছে', flush=True)
