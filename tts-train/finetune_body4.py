# কণ্ঠ ১: Piper (VITS medium) ফাইনটিউন -> sherpa-onnx মডেল
import os, glob, json, zipfile, subprocess, shutil, urllib.request
os.environ['CUDA_VISIBLE_DEVICES'] = '0'   # দুই GPU-তে DDP ক্র্যাশ করে
def sh(c): print('$', c, flush=True); subprocess.run(c, shell=True, check=True)
W = '/kaggle/working'
# v4: কণ্ঠ ১-এ রূপান্তরিত বাংলাদেশি ডেটা; v3-এর last.ckpt থেকে
d = '/tmp/ds'; zipfile.ZipFile(glob.glob('/kaggle/input/**/dataset.zip', recursive=True)[0]).extractall(d)
rows = []
for l in open(d + '/metadata.csv', encoding='utf-8').read().splitlines():
    if '|' in l: i, t = l.split('|', 1); rows.append(f'{i}.wav|{t}')
assert len(rows) > 1500
open('/tmp/meta.csv', 'w', encoding='utf-8').write('\n'.join(rows)); D = d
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
   '--trainer.devices 1 --trainer.max_epochs 6000 --trainer.max_time 00:04:30:00 --trainer.default_root_dir /tmp/run')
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
for n, t in enumerate(['[[ ˈassalˌamu ˈalaˌikum ]], আপনি কেমন আছেন?', 'তুমি কি কখনো ভেবে দেখেছ, এই আকাশ, কে সৃষ্টি করলেন?', 'আজ আকাশ পরিষ্কার, বাতাসও বেশ মনোরম।', 'আহা! কী চমৎকার একটি সকাল!', 'বিশ্ববিদ্যালয়ের শিক্ষার্থীরা স্বাস্থ্যকর খাদ্যাভ্যাস সম্পর্কে প্রশ্ন করল।', 'আল্লাহ ক্ষমাশীল ও পরম দয়ালু; তিনি জ্ঞানীদের পছন্দ করেন।', 'শ্রদ্ধেয় শিক্ষক দৃষ্টিভঙ্গি পরিবর্তনের গুরুত্ব বুঝিয়ে বললেন।']):
    subprocess.run(['python', '-m', 'piper', '-m', W + '/model.onnx', '-c', W + '/model.onnx.json', '-f', f'{W}/sample{n}.wav'], input=t, text=True, cwd='/tmp/piper')
print('DONE', flush=True)
