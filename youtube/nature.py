# দৃশ্য অনুযায়ী আসল রেকর্ড করা প্রাকৃতিক শব্দ (CC0, youtube/sounds/SOURCES.md)।
# render("out/a.wav", [(সেকেন্ড, নাম বা None), ...])  নাম: rain water wind drops heartbeat step breath gasp
import os, subprocess, sys, wave
import numpy as np
SR = 44100
DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sounds")
EVERY = {"heartbeat": .8, "step": .5, "breath": 1.1, "gasp": 9}  # ছোট শব্দ: কত সেকেন্ড পরপর

def load(name):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f"{DIR}/{name}.ogg", "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.int16) / 32768
    return a / max(np.abs(a).max(), 1e-9)

def render(path, scenes):
    out = []
    for dur, name in scenes:
        a = np.zeros(int(dur * SR))
        if name:
            s = load(name)
            if name in EVERY:
                for i in range(0, len(a), int(EVERY[name] * SR)): a[i:i + len(s)] += s[:len(a) - i]
            else: a += np.resize(s, len(a))
            a *= np.clip(np.minimum(np.arange(len(a)), len(a) - np.arange(len(a))) / (.15 * SR), 0, 1) * .6
        out.append(a)
    a = np.concatenate(out); a *= min(1, .8 / max(np.abs(a).max(), 1e-9))
    with wave.open(path, "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((a * 32767).astype(np.int16).tobytes())

def mix(path, total, beds, cues):
    # beds: [(শুরু, শেষ, নাম, গড় জোর)]; cues: [(মুহূর্ত, নাম, সর্বোচ্চ জোর)]। সময় সেকেন্ডে।
    a = np.zeros(int(total * SR))
    for start, end, name, level in beds:
        i, j = int(start * SR), min(int(end * SR), len(a))
        s = load(name); s = np.resize(s * level / max(np.sqrt((s * s).mean()), 1e-9), j - i)
        a[i:j] += s * np.clip(np.minimum(np.arange(j - i), j - i - np.arange(j - i)) / (.2 * SR), 0, 1)
    for at, name, peak in cues:
        i = int(at * SR); s = load(name)[:len(a) - i] * peak
        a[i:i + len(s)] += s
    a *= min(1, .9 / max(np.abs(a).max(), 1e-9))
    with wave.open(path, "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((a * 32767).astype(np.int16).tobytes())

if __name__ == "__main__":
    render(sys.argv[1], [(4, "wind"), (4, "heartbeat"), (4, "rain"), (3, "step"), (4, "water")])
