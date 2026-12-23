import os, sys, json, base64, subprocess
u = os.environ['KAGGLE_USERNAME']; what = sys.argv[1]; os.makedirs('/tmp/k', exist_ok=True)
if what == 'vc':
    name = 'kontho1-vc'
    ref = base64.b64encode(open('tts-gen/voices/voice1.mp3', 'rb').read()).decode()
    code = f'REF_B64 = {ref!r}\n' + open('tts-vc/kernel_vc.py', encoding='utf-8').read()
    ds, ks = ['tonmoydaa/sust-tts'], [f'{u}/tts-bn-data2']
else:
    name = 'kontho1-finetune4'
    code = open('tts-train/finetune_body4.py', encoding='utf-8').read()
    ds, ks = [], [f'{u}/kontho1-vc', f'{u}/kontho1-finetune2']
open('/tmp/k/run.py', 'w', encoding='utf-8').write(code)
json.dump({"id": f"{u}/{name}", "title": name, "code_file": "run.py", "language": "python", "kernel_type": "script",
    "is_private": True, "enable_gpu": True, "enable_internet": True, "dataset_sources": ds, "competition_sources": [],
    "kernel_sources": ks}, open('/tmp/k/kernel-metadata.json', 'w'))
r = subprocess.run(['kaggle', 'kernels', 'push', '-p', '/tmp/k'], capture_output=True, text=True)
out = r.stdout + r.stderr; print(out)
if r.returncode or any(w in out.lower() for w in ('error', 'denied', 'invalid', 'maximum')): raise SystemExit('Kaggle-এ পাঠানো ব্যর্থ')
