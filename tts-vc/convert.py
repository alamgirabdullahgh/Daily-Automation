# বাংলাদেশি বক্তার পড়া -> কণ্ঠ ১ (kNN-VC)
import glob, subprocess, zipfile, torch, torchaudio, soundfile as sf
def wav(i, o): subprocess.run(['ffmpeg','-y','-loglevel','error','-i',i,'-ac','1','-ar','16000',o], check=True)
def mp3(i, o): subprocess.run(['ffmpeg','-y','-loglevel','error','-i',i,'-b:a','96k',o], check=True)
zipfile.ZipFile('dataset.zip').extractall('/tmp/ds')
refs = []
for n, f in enumerate(['tts-gen/voices/voice1.mp3'] + sorted(glob.glob('/tmp/ds/**/*.wav', recursive=True))):
    wav(f, f'/tmp/ref{n}.wav'); refs.append(f'/tmp/ref{n}.wav')
wav('tts-voice-search/samples/bd_sust_0.mp3', '/tmp/src.wav')
vc = torch.hub.load('bshall/knn-vc', 'knn_vc', prematched=True, trust_repo=True, device='cpu')
q = vc.get_features('/tmp/src.wav')
refs = [r for r in refs if sf.info(r).duration > 0.5]
print("ref", len(refs), flush=True)
m = vc.get_matching_set(refs, vad_trigger_level=0)
out = vc.match(q, m, topk=4)
sf.write('/tmp/out.wav', out.numpy(), 16000)
import os; os.makedirs('tts-vc/out', exist_ok=True)
mp3('/tmp/src.wav', 'tts-vc/out/1_asol_bokta.mp3')
mp3('/tmp/out.wav', 'tts-vc/out/2_rupantorito.mp3')
mp3('tts-gen/voices/voice1.mp3', 'tts-vc/out/3_kontho1.mp3')
