# দৃশ্যের আবেগ অনুযায়ী কণ্ঠের মতো গুনগুন (কম্পিউটারে বানানো; বাদ্যযন্ত্র নয়)।
# render("out/a.wav", [(সেকেন্ড, "calm"|"sad"|"tense"|"hope"|"joy"|"silent"), ...])
import math, sys, wave
import numpy as np
SR = 44100
# সুর (Hz), প্রতি স্বরের দৈর্ঘ্য, জোর, স্বরধ্বনি (ফরম্যান্ট)
MOODS = {"calm": ([220, 247, 262, 247], 1.6, .6, (500, 900)),
         "sad": ([262, 247, 220, 196, 175], 1.9, .5, (350, 800)),
         "tense": ([147, 156, 147, 156, 165, 175], .45, .8, (400, 750)),
         "hope": ([220, 262, 294, 330, 392], 1.0, .75, (650, 1100)),
         "joy": ([330, 392, 440, 392, 494, 523], .5, .8, (750, 1250))}

def note(f, sec, formants):
    t = np.arange(int(sec * SR)) / SR; y = np.zeros(len(t))
    for v in range(4):
        ph = 2 * np.pi * np.cumsum(f * (1 + (v - 1.5) * .004) * (1 + .009 * np.sin(2 * np.pi * (4.6 + v * .4) * t + v))) / SR
        for h in range(1, 14):
            g = sum(math.exp(-((h * f - c) / 190) ** 2) for c in formants) + .04 / h
            y += g * np.sin(h * ph)
    edge = min(.18, sec / 3)
    return y / np.abs(y).max() * np.clip(np.minimum(t, sec - t) / edge, 0, 1)

def render(path, scenes):
    out = []
    for dur, mood in scenes:
        a = np.zeros(int(dur * SR))
        if mood != "silent":
            tune, step, vol, form = MOODS[mood]
            for k in range(math.ceil(dur / step)):
                i = int(k * step * SR); n = note(tune[k % len(tune)], step * 1.15, form)[:len(a) - i]
                a[i:i + len(n)] += vol * .6 * n
            a *= np.clip(np.minimum(np.arange(len(a)), len(a) - np.arange(len(a))) / (.05 * SR), 0, 1)
        out.append(a)
    a = np.concatenate(out); a *= min(1, .8 / max(np.abs(a).max(), 1e-9))
    with wave.open(path, "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((a * 32767).astype(np.int16).tobytes())

if __name__ == "__main__":
    render(sys.argv[1], [(4, "calm"), (4, "sad"), (4, "tense"), (.7, "silent"), (4, "hope"), (4, "joy")])
