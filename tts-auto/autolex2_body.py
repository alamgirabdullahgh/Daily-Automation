# স্বয়ংক্রিয় উচ্চারণ-আবিষ্কার v2 (নিজের ভুল ধরার ব্যবস্থাসহ)
# হেডার থেকে আসে: WORDS, PAUSE_TESTS, GOLD, REF_B64, REF_TEXT
# নিয়ম: (১) দুই আলাদা বিচারক (Whisper + MMS-CTC), দুজনই উন্নতি না দেখালে বানান গৃহীত নয়
#       (২) Whisper-এর পুনরাবৃত্তি/হ্যালুসিনেশন ধরা পড়লে সেই শোনা বাতিল
#       (৩) ব্যবহারকারীর যাচাই-করা উত্তর (GOLD) দিয়ে মেশিনকে আগে পরীক্ষা; ফেল করলে ফল 'অবিশ্বস্ত'
#       (৪) ফল শুধু candidates; কখনো নিজে অভিধানে মেশে না
import os, re, subprocess, sys, time, base64, json
T0 = time.time(); BUDGET = 85 * 60
VOICE_SEED = 1234
SR = 24000
CTX = ['{}।', 'আমি {} বলছি।']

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
def bad_hear(h, w):
    """পুনরাবৃত্তি বা অতিরিক্ত লম্বা শোনা = ভরসাযোগ্য নয়"""
    t = norm(h).split()
    if not t or len(t) > 9: return True
    if any(t.count(x) > 3 for x in set(t)): return True
    return len(norm(h)) > 4 * len(w) + 25
def word_score(w, h):
    """শোনা বাক্যের যেকোনো শব্দ/পাশাপাশি দুই শব্দ থেকে লক্ষ্য-শব্দের সবচেয়ে কাছের দূরত্ব"""
    if bad_hear(h, w): return None
    t = norm(h).split()
    cands = t + [t[i] + t[i+1] for i in range(len(t) - 1)]
    return min(cer(w, x) for x in cands)
# বিকল্প বানান (ZWNJ/ZWJ নেই, স→ছ নেই)
SUBS = [('স', 'শ'), ('শ', 'স'), ('ষ', 'শ'), ('জ', 'য'), ('য', 'জ'), ('ণ', 'ন'), ('ো', 'ও'), ('ও', 'ো'),
        ('অ', 'ও'), ('ি', 'ী'), ('ী', 'ি'), ('ু', 'ূ'), ('ূ', 'ু'), ('য়', 'ইয়'), ('ক্ষ', 'খ'), ('জ্ঞ', 'গ্য'), ('ু', '্উ'), ('ি', '্ই'), ('া', '্আ')]
def variants(w, limit=8):
    out = []
    for a, b in SUBS:
        for m in re.finditer(re.escape(a), w):
            v = w[:m.start()] + b + w[m.end():]
            if v != w and v not in out: out.append(v)
    for i in range(1, len(w)):
        if re.match(r'[\u0995-\u09B9]', w[i-1]) and re.match(r'[\u0985-\u0994\u0995-\u09B9]', w[i]):
            v = w[:i] + '্' + w[i:]
            if v not in out: out.append(v)
    out.sort(key=lambda v: ed(v, w)); return out[:limit]
def gaps(a, sr=SR, thr=0.12):
    """শব্দ-সীমার ভেতরের নীরবতা: [(মাঝবিন্দুর ভগ্নাংশ, দৈর্ঘ্য)]"""
    import librosa
    iv = librosa.effects.split(a, top_db=35, frame_length=1024, hop_length=256)
    if len(iv) < 2: return []
    s, e = iv[0][0], iv[-1][1]; out = []
    for (a0, a1), (b0, b1) in zip(iv[:-1], iv[1:]):
        d = (b0 - a1) / sr
        if d >= thr: out.append((((a1 + b0) / 2 - s) / max(1, e - s), round(d, 2)))
    return out
def has_pause_at(a, frac, tol=0.12):
    return any(abs(f - frac) <= tol for f, d in gaps(a))
# ==MODELS==
subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'omnivoice', 'soundfile', 'transformers', 'accelerate', 'librosa'], check=False)
import torch, numpy as np, soundfile as sf, librosa
from omnivoice import OmniVoice
from transformers import pipeline, Wav2Vec2ForCTC, AutoProcessor
open('/kaggle/working/ref.mp3', 'wb').write(base64.b64decode(REF_B64)); ref = '/kaggle/working/ref.mp3'
dev = 'cuda' if torch.cuda.is_available() else 'cpu'
tts = OmniVoice.from_pretrained("k2-fsa/OmniVoice", device_map=dev, dtype=torch.float32)
asr = pipeline('automatic-speech-recognition', model='openai/whisper-large-v3', device=0 if dev == 'cuda' else -1,
               torch_dtype=torch.float16 if dev == 'cuda' else torch.float32)
mproc = AutoProcessor.from_pretrained('facebook/mms-1b-all', target_lang='ben')
mms = Wav2Vec2ForCTC.from_pretrained('facebook/mms-1b-all', target_lang='ben', ignore_mismatched_sizes=True).to(dev).eval()
print('মডেল তৈরি', f'{time.time()-T0:.0f}s', flush=True)
def say(t):
    torch.manual_seed(VOICE_SEED); np.random.seed(VOICE_SEED)
    try: a = tts.generate(text=t, ref_audio=ref, ref_text=REF_TEXT, language="bn")[0]
    except TypeError: a = tts.generate(text=t, ref_audio=ref, ref_text=REF_TEXT)[0]
    a = a.detach().cpu().numpy() if hasattr(a, 'detach') else np.asarray(a)
    return a.astype(np.float32).reshape(-1)
def to16(a):
    a, _ = librosa.effects.trim(a, top_db=35)
    return librosa.resample(a, orig_sr=SR, target_sr=16000)
def hear_w(x, w):
    gk = {'language': 'bengali', 'task': 'transcribe', 'max_new_tokens': min(60, 6 * len(w) + 12)}
    try: return asr({'raw': x, 'sampling_rate': 16000}, generate_kwargs=dict(gk, no_repeat_ngram_size=4))['text'].strip()
    except Exception: return asr({'raw': x, 'sampling_rate': 16000}, generate_kwargs=gk)['text'].strip()
def hear_m(x):
    inp = mproc(x, sampling_rate=16000, return_tensors='pt')
    with torch.no_grad(): lg = mms(inp['input_values'].to(dev)).logits
    return mproc.decode(torch.argmax(lg, dim=-1)[0])
def judge(w, spelled):
    """spelled বানানে বলিয়ে দুই বিচারকের গড় স্কোর (কম = ভালো); None = ভরসাযোগ্য শোনা নেই"""
    sw, sm, n = [], [], 0
    for c in CTX:
        x = to16(say(c.format(spelled)))
        a = word_score(w, hear_w(x, w)); b = word_score(w, hear_m(x))
        if a is not None: sw.append(a)
        if b is not None: sm.append(b)
    f = lambda L: round(sum(L) / len(L), 3) if L else None
    return {'w': f(sw), 'm': f(sm), 'n': len(sw) + len(sm)}
def comb(j):
    v = [x for x in (j['w'], j['m']) if x is not None]
    return sum(v) / len(v) if v else None
os.makedirs('/kaggle/working/clips', exist_ok=True)
out = {'gold': [], 'candidates': {}, 'report': [], 'pause': [], 'trusted': None}
def save(): json.dump(out, open('/kaggle/working/autolex.json', 'w'), ensure_ascii=False, indent=1)
# ধাপ ১: মেশিনের নিজের পরীক্ষা (ব্যবহারকারীর যাচাই-করা উত্তর)
ok = []
for w, g in GOLD.items():
    jg = {s: judge(w, s) for s in dict.fromkeys([w] + g + variants(w, 4))}
    cs = {s: comb(j) for s, j in jg.items()}
    valid = {s: c for s, c in cs.items() if c is not None}
    best = min(valid, key=valid.get) if valid else None
    p = best in g
    out['gold'].append({'word': w, 'expected': g, 'machine_best': best, 'scores': jg, 'pass': p}); ok.append(p)
    print('GOLD', w, 'প্রত্যাশিত', g, 'মেশিনের বাছাই', best, 'পাস' if p else 'ফেল', flush=True)
out['trusted'] = bool(ok) and all(ok); save()
# ধাপ ২: শব্দ
for k, w in enumerate(WORDS, 1):
    if time.time() - T0 > BUDGET: print('সময়সীমা: থামছি', flush=True); break
    try: base = judge(w, w)
    except Exception as e: print('ব্যর্থ', w, repr(e)[:80], flush=True); continue
    row = {'word': w, 'base': base}; cb = comb(base)
    if cb is None: row['note'] = 'ভরসাযোগ্য শোনা পাওয়া যায়নি; বানান বদলানো হয়নি'
    elif cb > 0.2:
        best = None
        for v in variants(w):
            if time.time() - T0 > BUDGET: break
            try: jv = judge(w, v)
            except Exception: continue
            row.setdefault('tries', []).append([v, jv])
            if jv['n'] < 3: continue
            # দুই বিচারকই (যেগুলো ভরসাযোগ্য) অন্তত ০.২ উন্নতি দেখাতে হবে
            imp = [(base[k] - jv[k]) for k in ('w', 'm') if base[k] is not None and jv[k] is not None]
            if imp and min(imp) >= 0.2 and comb(jv) <= 0.25 and (best is None or comb(jv) < best[0]): best = (comb(jv), v)
        if best: out['candidates'][w] = best[1]; row['candidate'] = best[1]
    out['report'].append(row)
    print(f'{k}/{len(WORDS)} {w} base={base} -> {row.get("candidate", "-")}', flush=True); save()
# ধাপ ৩: বিরতি (নীরবতা মেপে; লেখা-ঠিক শোনার ওপর নির্ভর করে না)
def chunked(l, r):
    A = [librosa.effects.trim(say(p), top_db=35)[0] for p in (l + ',', r + '।')]
    return np.concatenate([A[0], np.zeros(int(0.25 * SR), np.float32), A[1]])
for i, line in enumerate(PAUSE_TESTS):
    if '|' not in line: continue
    if time.time() - T0 > BUDGET + 600: break
    l, r = [x.strip() for x in line.split('|', 1)]; frac = len(l.replace(' ', '')) / max(1, len((l + r).replace(' ', '')))
    row = {'text': l + ' ' + r, 'expected_frac': round(frac, 2), 'variants': {}}
    for name, fn in (('A_plain', lambda: say(l + ' ' + r + '।')), ('B_comma', lambda: say(l + ', ' + r + '।')), ('C_chunked', lambda: chunked(l, r))):
        try: a = fn()
        except Exception as e: row['variants'][name] = {'error': repr(e)[:60]}; continue
        row['variants'][name] = {'pause_at_boundary': bool(has_pause_at(a, frac)), 'gaps': gaps(a)}
        sf.write(f'/kaggle/working/clips/pause{i+1}_{name}.wav', a, SR)
    out['pause'].append(row); print('বিরতি', row['text'], {k: v.get('pause_at_boundary') for k, v in row['variants'].items()}, flush=True); save()
os.remove(ref); print('DONE', f'{time.time()-T0:.0f}s', flush=True)
