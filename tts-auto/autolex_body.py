# স্বয়ংক্রিয় উচ্চারণ-আবিষ্কার: কণ্ঠ ১ বলে -> Whisper ফেরত শোনে -> ভুল হলে বানানের বিকল্প নিজে পরীক্ষা -> সেরাটা অভিধানে
# হেডার থেকে আসে: WORDS, PAUSE_TESTS, REF_B64, REF_TEXT
import os, re, subprocess, sys, time, base64, json, itertools
T0 = time.time()
VOICE_SEED = 1234
subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'omnivoice', 'soundfile', 'transformers', 'accelerate'], check=False)
import torch, numpy as np, soundfile as sf
from omnivoice import OmniVoice
from transformers import pipeline
open('/kaggle/working/ref.mp3', 'wb').write(base64.b64decode(REF_B64)); ref = '/kaggle/working/ref.mp3'
dev = 'cuda' if torch.cuda.is_available() else 'cpu'
tts = OmniVoice.from_pretrained("k2-fsa/OmniVoice", device_map=dev, dtype=torch.float32)
asr = pipeline('automatic-speech-recognition', model='openai/whisper-large-v3', device=0 if dev == 'cuda' else -1,
               torch_dtype=torch.float16 if dev == 'cuda' else torch.float32)
print('মডেল তৈরি', f'{time.time()-T0:.0f}s', flush=True)
SR = 24000
def say(t):
    torch.manual_seed(VOICE_SEED); np.random.seed(VOICE_SEED)   # প্রতিবার একই seed: কণ্ঠের তফাত কমায়
    try: a = tts.generate(text=t, ref_audio=ref, ref_text=REF_TEXT, language="bn")[0]
    except TypeError: a = tts.generate(text=t, ref_audio=ref, ref_text=REF_TEXT)[0]
    a = a.detach().cpu().numpy() if hasattr(a, 'detach') else np.asarray(a)
    return a.astype(np.float32).reshape(-1)
def hear(a):
    import librosa
    x = librosa.resample(a, orig_sr=SR, target_sr=16000) if True else a
    r = asr({'raw': x, 'sampling_rate': 16000}, generate_kwargs={'language': 'bengali', 'task': 'transcribe'})
    return r['text'].strip()
def norm(s): return re.sub(r'[^\u0980-\u09FF ]', '', s).replace('\u200c', '').replace('\u200d', '')
def ed(a, b):
    p = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        c = [i]
        for j, cb in enumerate(b, 1): c.append(min(p[j] + 1, c[j-1] + 1, p[j-1] + (ca != cb)))
        p = c
    return p[-1]
def cer(a, b):
    a, b = norm(a).replace(' ', ''), norm(b).replace(' ', '')
    return ed(a, b) / max(1, len(a))
# বিকল্প বানান: ঘন ঘন গুলিয়ে যাওয়া বর্ণ-জোড়া
SUBS = [('স', 'ছ'), ('স', 'শ'), ('শ', 'স'), ('ষ', 'শ'), ('জ', 'য'), ('য', 'জ'), ('ণ', 'ন'), ('ড়', 'র'), ('ো', 'ও'), ('ও', 'ো'),
        ('অ', 'ও'), ('আ', 'া'), ('ি', 'ী'), ('ী', 'ি'), ('ু', 'ূ'), ('ূ', 'ু'), ('য়', 'ইয়'), ('ক্ষ', 'খ'), ('জ্ঞ', 'গ্য'), ('ু', '্উ'), ('ি', '্ই'), ('া', '্আ')]
def variants(w, limit=14):
    out = []
    for a, b in SUBS:
        for m in re.finditer(re.escape(a), w):
            v = w[:m.start()] + b + w[m.end():]
            if v != w and v not in out: out.append(v)
    for i in range(1, len(w)):       # হসন্ত (্) বসিয়ে ব্যঞ্জন+স্বরবর্ণ আলাদা করা (যেমন মাস্উদ)
        if re.match(r'[\u0995-\u09B9]', w[i-1]) and re.match(r'[\u0985-\u0994\u0995-\u09B9]', w[i]):
            v = w[:i] + '্' + w[i:]
            if v not in out: out.append(v)
    for i in range(1, len(w)):       # ZWNJ দিয়ে (্) ও ZWNJ দিয়ে বর্ণ আলাদা করার চেষ্টা
        if w[i] not in 'ািীুূৃেৈোৌ্ংঃঁ' and w[i-1] not in '্':
            v = w[:i] + '\u200c' + w[i:]
            if v not in out: out.append(v)
        if len(out) > 120: break
    out.sort(key=lambda v: ed(v, w)); return out[:limit]
os.makedirs('/kaggle/working/clips', exist_ok=True)
report, lex = [], {}
for k, w in enumerate(WORDS, 1):
    t = time.time()
    try:
        a0 = say(w + '।'); h0 = hear(a0); c0 = cer(w, h0)
    except Exception as e:
        print('ব্যর্থ', w, repr(e)[:100], flush=True); continue
    row = {'word': w, 'heard': h0, 'cer': round(c0, 3), 'tries': []}
    if c0 > 0.15:
        best = (c0, None, h0, None)
        for v in variants(w):
            try: a = say(v + '।'); h = hear(a)
            except Exception: continue
            c = cer(w, h); row['tries'].append([v, h, round(c, 3)])
            if c < best[0]: best = (c, v, h, a)
            if c == 0: break
        if best[1] and best[0] <= max(0.1, c0 - 0.15):
            lex[w] = best[1]; row['chosen'] = best[1]; row['cer_after'] = round(best[0], 3)
            sf.write(f'/kaggle/working/clips/{k:03d}_before.wav', a0, SR); sf.write(f'/kaggle/working/clips/{k:03d}_after.wav', best[3], SR)
    report.append(row)
    print(f'{k}/{len(WORDS)} {w} শুনল="{h0}" cer={c0:.2f} -> {row.get("chosen","-")} ({time.time()-t:.0f}s)', flush=True)
    json.dump({'lexicon': lex, 'report': report}, open('/kaggle/working/autolex.json', 'w'), ensure_ascii=False, indent=1)
# বিরতি: Whisper-এর শোনা শব্দ-সংখ্যা কম হলে (শব্দ জোড়া লেগে গেছে) কমা বসিয়ে পরীক্ষা
prep = []
for s in PAUSE_TESTS:
    toks = s.rstrip('।').split(); row = {'text': s, 'tries': []}
    try:
        h = hear(say(s)); row['heard'] = h; base = abs(len(norm(h).split()) - len(toks)) + cer(s, h)
    except Exception as e: print('বিরতি-পরীক্ষা ব্যর্থ', repr(e)[:100]); continue
    best = (base, s)
    if base > 0.12:
        for i in range(1, len(toks)):
            v = ' '.join(toks[:i]) + ', ' + ' '.join(toks[i:]) + '।'
            try: hv = hear(say(v))
            except Exception: continue
            sc = abs(len(norm(hv).split()) - len(toks)) + cer(s, hv); row['tries'].append([v, hv, round(sc, 3)])
            if sc < best[0]: best = (sc, v)
    row['best'] = best[1]; prep.append(row); print('বিরতি:', row['text'], '->', best[1], flush=True)
json.dump({'lexicon': lex, 'report': report, 'pause': prep}, open('/kaggle/working/autolex.json', 'w'), ensure_ascii=False, indent=1)
os.remove(ref); print('DONE', f'{time.time()-T0:.0f}s', flush=True)
