# তৈরি ছোট বাংলা TTS মডেলগুলোর তুলনা: একই বাক্য, আকার ও গতি
import glob, os, subprocess, tarfile, time, urllib.request
import numpy as np, soundfile as sf
S = {'swabhabik':'আজ আমরা একটি সুন্দর গল্প শুনব, মন দিয়ে শোনো।',
     'anondo':'আহা! কী চমৎকার একটি সকাল!',
     'dukkho':'হায়! সেই দিনগুলো আর কখনো ফিরে আসবে না।',
     'rag':'না, আমি কিছুতেই এটা মেনে নিতে পারি না!'}
os.makedirs('tts-compare/out', exist_ok=True)
rep = []
def save(name, make, size):
    for k, t in S.items():
        s = time.time(); a, sr = make(t); took = time.time() - s
        sf.write('/tmp/a.wav', a, sr)
        subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/a.wav','-b:a','64k',f'tts-compare/out/{name}_{k}.mp3'], check=True)
        rep.append(f'{name} {k}: {size/1e6:.0f} MB, গতি-অনুপাত {took/(len(a)/sr):.2f}')
def sherpa(tag, sids):
    import sherpa_onnx
    u = f'https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/{tag}.tar.bz2'
    urllib.request.urlretrieve(u, '/tmp/m.tar.bz2'); tarfile.open('/tmp/m.tar.bz2').extractall('/tmp')
    d = '/tmp/' + tag; m = glob.glob(d + '/*.onnx')[0]
    v = sherpa_onnx.OfflineTtsVitsModelConfig(model=m, tokens=d + '/tokens.txt',
        data_dir=d + '/espeak-ng-data' if os.path.isdir(d + '/espeak-ng-data') else '')
    tts = sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(vits=v, num_threads=2)))
    for i in sids:
        if i < max(tts.num_speakers, 1):
            def make(t, i=i):
                r = tts.generate(t, sid=i); return np.array(r.samples), r.sample_rate
            save(f'{tag}_s{i}', make, os.path.getsize(m))
def mms():
    import torch
    from transformers import VitsModel, AutoTokenizer
    n = 'facebook/mms-tts-ben'
    model = VitsModel.from_pretrained(n); tok = AutoTokenizer.from_pretrained(n)
    def make(t):
        if tok.is_uroman:
            import uroman; t = uroman.Uroman().romanize_string(t)
        with torch.no_grad(): w = model(**tok(t, return_tensors='pt')).waveform[0]
        return w.numpy(), model.config.sampling_rate
    save('mms', make, sum(p.numel()*p.element_size() for p in model.parameters()))
for f in (lambda: sherpa('vits-coqui-bn-custom_female', [0]), lambda: sherpa('vits-mimic3-bn-multi_low', [0,1,2,3,4]), mms):
    try: f()
    except Exception as e:
        import traceback; traceback.print_exc(); rep.append(f'ব্যর্থ: {e!r}')
open('tts-compare/out/report.txt','w').write('\n'.join(rep)+'\n'); print('\n'.join(rep))
