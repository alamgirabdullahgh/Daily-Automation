import os, json, base64, subprocess
V = json.load(open('tts-gen/voices/voices.json', encoding='utf-8'))['voice1']
S = open('tts-train/sentences_v2_core.txt', encoding='utf-8').read().split('\n')
S = [x.split('|', 1)[1] for x in S if '|' in x]
b64 = base64.b64encode(open('tts-gen/voices/' + V['file'], 'rb').read()).decode()
os.makedirs('/tmp/k', exist_ok=True)
open('/tmp/k/run.py', 'w', encoding='utf-8').write(f"SENTENCES = {S!r}\nREF_TEXT = {V['text']!r}\nREF_B64 = {b64!r}\n" + open('tts-train/kernel_body2.py', encoding='utf-8').read())
u = os.environ['KAGGLE_USERNAME']
st = subprocess.run(['kaggle', 'kernels', 'status', f'{u}/tts-prep'], capture_output=True, text=True).stdout
json.dump({"id": f"{u}/tts-bn-data2", "title": "tts-bn-data2", "code_file": "run.py", "language": "python", "kernel_type": "script",
    "is_private": True, "enable_gpu": True, "enable_internet": True, "dataset_sources": [], "competition_sources": [],
    "kernel_sources": [f'{u}/tts-prep'] if 'COMPLETE' in st else []}, open('/tmp/k/kernel-metadata.json', 'w'))
r = subprocess.run(['kaggle', 'kernels', 'push', '-p', '/tmp/k'], capture_output=True, text=True)
out = r.stdout + r.stderr; print(out)
if r.returncode or any(w in out.lower() for w in ('error', 'denied', 'invalid', 'maximum')): raise SystemExit('Kaggle-এ পাঠানো ব্যর্থ')
