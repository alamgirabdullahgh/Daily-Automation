import os, glob, wave, time, csv, torch, soundfile as sf, subprocess
from omnivoice import OmniVoice
IDX = {}
for row in csv.reader(open('/tmp/d/line_index.tsv', encoding='utf-8'), delimiter='\t'):
    IDX[row[0]] = row[1]
TEXT = ('রাকি ও মুদাব্বির ভাইয়েরা, রোগীর শরীরে জ্বিন হাজির হচ্ছে না? "জ্বিনের মোকাবেলা" বইয়ে আছে '
        'জ্বিন হাজির করার পদ্ধতি, হাজির হলে বুঝার উপায়, আয়না টেকনিকসহ ত্রিশটি বিষয়। '
        'দাম মাত্র পাঁচশো টাকা। আজই হোয়াটসঅ্যাপে অর্ডার করুন।')
def pick(spk):
    best = None
    for f in sorted(glob.glob(f'/tmp/d/wavs/{spk}_*.wav')):
        w = wave.open(f); d = w.getnframes()/w.getframerate()
        if 6 <= d <= 8.5: best = f; break
    return best
t0 = time.time()
model = OmniVoice.from_pretrained("k2-fsa/OmniVoice", device_map="cpu", dtype=torch.float32)
print("model loaded in %.0fs" % (time.time()-t0), flush=True)
os.makedirs('tts-exp/exp1', exist_ok=True)
for spk in ['ban_00737', 'ban_02194']:
    ref = pick(spk); key = os.path.basename(ref)[:-4]
    ref_text = IDX[key]
    print(spk, 'ref:', os.path.basename(ref), '|', ref_text, flush=True)
    t = time.time()
    try:
        audio = model.generate(text=TEXT, ref_audio=ref, ref_text=ref_text, language="bn")
    except TypeError:
        audio = model.generate(text=TEXT, ref_audio=ref, ref_text=ref_text)
    a = audio[0]; dur = len(a)/24000
    print(f"{spk}: generated {dur:.1f}s audio in {time.time()-t:.0f}s (RTF {(time.time()-t)/dur:.2f})", flush=True)
    sf.write(f'tts-exp/exp1/{spk}_clone.wav', a, 24000)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'tts-exp/exp1/{spk}_clone.wav','-b:a','96k',f'tts-exp/exp1/{spk}_clone.mp3'])
    os.remove(f'tts-exp/exp1/{spk}_clone.wav')
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',ref,'-ar','24000','-b:a','96k',f'tts-exp/exp1/{spk}_reference.mp3'])
