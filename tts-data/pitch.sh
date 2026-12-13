set -e
mkdir -p /tmp/d && cd /tmp/d
wget -q https://openslr.org/resources/37/bn_bd.zip -O bn_bd.zip && unzip -q bn_bd.zip
pip install -q librosa soundfile >/dev/null 2>&1
python3 - <<'PY'
import glob,os,collections,numpy as np,librosa
by=collections.defaultdict(list)
for f in sorted(glob.glob('/tmp/d/wavs/*.wav')):
    b=os.path.basename(f); k='_'.join(b.split('_')[:2])
    if len(by[k])<12: by[k].append(f)
for k,fs in by.items():
    med=[]
    for f in fs:
        y,sr=librosa.load(f,sr=16000)
        f0,v,_=librosa.pyin(y,fmin=60,fmax=400,sr=sr)
        f0=f0[~np.isnan(f0)]
        if len(f0)>20: med.append(np.median(f0))
    m=float(np.median(med))
    print(k,'median_F0_Hz=%.0f'%m,'->', 'পুরুষ-সদৃশ' if m<150 else ('নারী-সদৃশ' if m>180 else 'অনিশ্চিত'))
PY
