# কণ্ঠ ১: Piper (VITS medium) ফাইনটিউন -> sherpa-onnx মডেল
import os, glob, json, zipfile, subprocess, shutil, urllib.request
os.environ['CUDA_VISIBLE_DEVICES'] = '0'   # দুই GPU-তে DDP ক্র্যাশ করে
def sh(c): print('$', c, flush=True); subprocess.run(c, shell=True, check=True)
W = '/kaggle/working'
z = glob.glob('/kaggle/input/**/dataset.zip', recursive=True)
if z: zipfile.ZipFile(z[0]).extractall('/tmp/ds'); D = '/tmp/ds'
else: D = os.path.dirname(glob.glob('/kaggle/input/**/metadata.csv', recursive=True)[0])
rows = [l.split('|', 1) for l in open(D + '/metadata.csv', encoding='utf-8').read().splitlines() if '|' in l]
open('/tmp/meta.csv', 'w', encoding='utf-8').write('\n'.join(f'{i}.wav|{t}' for i, t in rows))
print('বাক্য', len(rows), flush=True)
sh('apt-get install -y -q cmake ninja-build >/dev/null')
sh('git clone -q --depth 1 https://github.com/OHF-Voice/piper1-gpl /tmp/piper')
sh('cd /tmp/piper && pip install -q -e ".[train]" scikit-build cmake ninja onnx && bash build_monotonic_align.sh && python setup.py build_ext --inplace >/dev/null')
ck = '/tmp/base.ckpt'
urllib.request.urlretrieve('https://huggingface.co/datasets/rhasspy/piper-checkpoints/resolve/main/en/en_US/lessac/medium/epoch%3D2164-step%3D1355540.ckpt', ck)
cfg = W + '/config.json'
sh('cd /tmp/piper && python -m piper.train fit --data.voice_name kontho1 --data.csv_path /tmp/meta.csv '
   f'--data.audio_dir {D}/wavs --model.sample_rate 22050 --data.espeak_voice bn --data.cache_dir /tmp/cache '
   f'--data.config_path {cfg} --data.batch_size 16 --model.warmstart_ckpt {ck} '
   '--trainer.devices 1 --trainer.max_epochs 6000 --trainer.max_time 00:05:00:00 --trainer.default_root_dir /tmp/run')
last = max(glob.glob('/tmp/run/**/*.ckpt', recursive=True), key=os.path.getmtime)
shutil.copy(last, W + '/last.ckpt')   # পরে এখান থেকে চালিয়ে যাওয়ার জন্য
sh(f'cd /tmp/piper && python -m piper.train.export_onnx --checkpoint "{last}" --output-file {W}/model.onnx')
c = json.load(open(cfg))
open(W + '/tokens.txt', 'w', encoding='utf-8').write(''.join(f'{s} {i[0]}\n' for s, i in c['phoneme_id_map'].items()))
import onnx
m = onnx.load(W + '/model.onnx')
for k, v in dict(model_type='vits', comment='piper', language='Bengali', voice='bn', has_espeak=1, n_speakers=1, sample_rate=22050).items():
    p = m.metadata_props.add(); p.key = k; p.value = str(v)
onnx.save(m, W + '/model.onnx')
shutil.copy(cfg, W + '/model.onnx.json')
for n, t in enumerate(['[[ ˈassalˌamu ˈalaˌikum ]], আপনি কেমন আছেন?', 'তুমি কি কখনো ভেবে দেখেছ, এই আকাশ, কে সৃষ্টি করলেন?', 'আজ আকাশ পরিষ্কার, বাতাসও বেশ মনোরম।', 'আহা! কী চমৎকার একটি সকাল!']):
    subprocess.run(['python', '-m', 'piper', '-m', W + '/model.onnx', '-c', W + '/model.onnx.json', '-f', f'{W}/sample{n}.wav'], input=t, text=True, cwd='/tmp/piper')
print('DONE', flush=True)
