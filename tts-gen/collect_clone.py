import os, csv, json, subprocess, time, collections, torch, numpy as np, soundfile as sf
from huggingface_hub import hf_hub_download, list_repo_files
from omnivoice import OmniVoice
REPO = "SUST-CSE-Speech/SUBAK.KO"
SPK = ['TNM22_MESBA', 'TNM15_SAAD', 'TNM06_RASHED', 'TNM12_RAFID', 'TNM33_POLLOB', 'TNM16_SIDDIK', 'TNM18_RASEL', 'TNM32_TUHIN']
TEST = 'রোগীর শরীরে জ্বিন হাজির হচ্ছে না? বইটির দাম মাত্র পাঁচশো টাকা।'
from datasets import load_dataset, Audio
def dur(path):
    o = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path], capture_output=True, text=True).stdout.strip()
    return float(o) if o else 0
os.makedirs('tts-gen/voices', exist_ok=True); os.makedirs('tts-gen/out', exist_ok=True); os.makedirs('tts-gen/cand', exist_ok=True); os.makedirs('/tmp/raw', exist_ok=True)
vj = json.load(open('tts-gen/voices/voices.json', encoding='utf-8'))
found = {}; seen = collections.Counter(); n = 0
for split in ['train', 'validation', 'test']:
    try: ds = load_dataset(REPO, split=split, streaming=True).cast_column('audio', Audio(decode=False))
    except Exception as e: print('split ব্যর্থ', split, repr(e)[:150], flush=True); continue
    for ex in ds:
        n += 1
        if n == 1: print('কলাম:', list(ex.keys()), flush=True)
        if n > 60000 or len(found) == len(SPK): break
        fp = ex.get('file_path') or ex.get('file_name') or ''
        spk = '_'.join(os.path.basename(fp).split('_page')[0].split('_')[:2])
        if spk not in SPK or spk in found: continue
        tx = (ex.get('transcription') or ex.get('sentence') or '').strip()
        if not (45 <= len(tx) <= 110): continue
        seen[spk] += 1
        if seen[spk] > 400: continue
        b = ex['audio'].get('bytes')
        if not b: continue
        loc = f'/tmp/raw/{spk}.wav'; open(loc, 'wb').write(b)
        d = dur(loc)
        if 5.0 <= d <= 9.0: found[spk] = (loc, tx, d); print('পাওয়া:', spk, f'{d:.1f}s', flush=True)
    if len(found) == len(SPK): break
print('মোট দেখা:', n, 'পাওয়া:', list(found), flush=True)
model = OmniVoice.from_pretrained("k2-fsa/OmniVoice", device_map="cpu", dtype=torch.float32)
for spk in SPK:
    if spk not in found: print(spk, 'কোনো ক্লিপ মেলেনি', flush=True); continue
    loc, tx, d = found[spk]; out = f'tts-gen/voices/{spk}.mp3'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', loc, '-ac', '1', '-ar', '24000', '-b:a', '96k', out])
    vj[spk] = {"file": os.path.basename(out), "text": tx, "source": "SUBAK.KO CC BY 4.0"}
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
