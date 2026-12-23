# কণ্ঠ ১: Piper (VITS medium) ফাইনটিউন -> sherpa-onnx মডেল
import os, glob, json, zipfile, subprocess, shutil, urllib.request
os.environ['CUDA_VISIBLE_DEVICES'] = '0'   # দুই GPU-তে DDP ক্র্যাশ করে
def sh(c): print('$', c, flush=True); subprocess.run(c, shell=True, check=True)
W = '/kaggle/working'
# v3: নতুন বাছাই-করা ডেটা (v2) ৩ গুণ ওজনে + আগের ডেটা ১ গুণ; আগের last.ckpt থেকে চালিয়ে যাওয়া
os.makedirs('/tmp/all/wavs', exist_ok=True); meta = []
for zp in glob.glob('/kaggle/input/**/dataset.zip', recursive=True):
    new = 'tts-bn-data2' in zp; tag = 'n' if new else 'o'
    d = '/tmp/ds_' + tag; zipfile.ZipFile(zp).extractall(d)
    for l in open(d + '/metadata.csv', encoding='utf-8').read().splitlines():
        if '|' not in l: continue
        i, t = l.split('|', 1); shutil.copy(f'{d}/wavs/{i}.wav', f'/tmp/all/wavs/{tag}_{i}.wav')
        meta += [f'{tag}_{i}.wav|{t}'] * (3 if new else 1)
open('/tmp/meta.csv', 'w', encoding='utf-8').write('\n'.join(meta)); D = '/tmp/all'
rows = meta
print('বাক্য', len(rows), flush=True)
sh('apt-get install -y -q cmake ninja-build >/dev/null')
sh('git clone -q --depth 1 https://github.com/OHF-Voice/piper1-gpl /tmp/piper')
sh('cd /tmp/piper && pip install -q -e ".[train]" scikit-build cmake ninja onnx && bash build_monotonic_align.sh && python setup.py build_ext --inplace >/dev/null')
prev = glob.glob('/kaggle/input/**/last.ckpt', recursive=True)
assert prev, 'আগের last.ckpt পাওয়া যায়নি'
ck = prev[0]; print('শুরু হচ্ছে', ck, flush=True)
cfg = W + '/config.json'
sh('cd /tmp/piper && python -m piper.train fit --data.voice_name kontho1 --data.csv_path /tmp/meta.csv '
   f'--data.audio_dir {D}/wavs --model.sample_rate 22050 --data.espeak_voice bn --data.cache_dir /tmp/cache '
   f'--data.config_path {cfg} --data.batch_size 16 --model.warmstart_ckpt {ck} '
   '--trainer.devices 1 --trainer.max_epochs 6000 --trainer.max_time 00:02:30:00 --trainer.default_root_dir /tmp/run')
last = max(glob.glob('/tmp/run/**/*.ckpt', recursive=True), key=os.path.getmtime)
shutil.copy(last, W + '/last.ckpt')   # পরে এখান থেকে চালিয়ে যাওয়ার জন্য
sh(f'cd /tmp/piper && python -m piper.train.export_onnx --checkpoint "{last}" --output-file {W}/model.onnx')
c = json.load(open(cfg))
open(W + '/tokens.txt', 'w', encoding='utf-8').write(''.join(f'{s} {i[0]}\n' for s, i in c['phoneme_id_map'].items() if len(s) == 1))  # sherpa-onnx: এক অক্ষরের টোকেন
import onnx
m = onnx.load(W + '/model.onnx')
for k, v in dict(model_type='vits', comment='piper', language='Bengali', voice='bn', has_espeak=1, n_speakers=1, sample_rate=22050).items():
    p = m.metadata_props.add(); p.key = k; p.value = str(v)
onnx.save(m, W + '/model.onnx')
shutil.copy(cfg, W + '/model.onnx.json')
for n, t in enumerate(['[[ ˈassalˌamu ˈalaˌikum ]], আপনি কেমন আছেন?', 'তুমি কি কখনো ভেবে দেখেছ, এই আকাশ, কে সৃষ্টি করলেন?', 'আজ আকাশ পরিষ্কার, বাতাসও বেশ মনোরম।', 'আহা! কী চমৎকার একটি সকাল!']):
    subprocess.run(['python', '-m', 'piper', '-m', W + '/model.onnx', '-c', W + '/model.onnx.json', '-f', f'{W}/sample{n}.wav'], input=t, text=True, cwd='/tmp/piper')
print('DONE', flush=True)
