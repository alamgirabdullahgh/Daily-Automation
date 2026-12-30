# কণ্ঠ + আসল রেকর্ড করা শব্দ (বাদ্যযন্ত্র নেই) -> out/mix.wav
import json, subprocess, sys, wave, os
import numpy as np
sys.path.insert(0, sys.argv[1]); import nature
d = json.load(open("out/cues.json"))
nature.mix("out/sfx.wav", d["dur"], [(0, d["dur"], "room", .006)], [tuple(x) for x in d["cues"]])
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "out/voice.wav", "-i", "out/sfx.wav", "-filter_complex",
    "[0]aresample=44100,volume=1.6[v];[1]volume=0.5[s];[v][s]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-15:TP=-1.5", "-ar", "44100", "out/mix.wav"], check=True)
