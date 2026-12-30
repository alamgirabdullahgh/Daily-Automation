# বর্ণনার কণ্ঠ (Kokoro-82M, Apache-2.0, CPU): python3 voice.py <script.md> <কয়টি অধ্যায়> <model dir>
# ফল: out/voice.wav, out/lines.json [[শুরু, শেষ, বাক্য], ...]
import json, os, sys
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
md, n, mdir = sys.argv[1], int(sys.argv[2]), sys.argv[3]
k = Kokoro(f"{mdir}/kokoro-v1.0.int8.onnx", f"{mdir}/voices-v1.0.bin")
secs = open(md, encoding="utf-8").read().split("\n## ")[1:n + 1]
parts, lines, t, SR = [np.zeros(12000)], [], .5, 24000
for sec in secs:
    for s in [x.strip() for x in sec.split("\n")[1:] if x.strip()]:
        a, SR = k.create(s, voice="am_michael", speed=.95, lang="en-us")
        lines.append([round(t, 2), round(t + len(a) / SR, 2), s]); gap = .55
        parts += [a, np.zeros(int(gap * SR))]; t += len(a) / SR + gap
    parts.append(np.zeros(SR)); t += 1
os.makedirs("out", exist_ok=True)
sf.write("out/voice.wav", np.concatenate(parts), SR); json.dump(lines, open("out/lines.json", "w"))
print(len(lines), "lines,", round(t, 1), "s")
