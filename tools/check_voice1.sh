#!/bin/sh
# কণ্ঠ ১ তালা: রেফারেন্স অডিও বা তার লেখা বদলালে ব্যর্থ হয়। ইচ্ছাকৃতভাবে বদলাতে হলে VOICE1.lock নিজে হালনাগাদ করতে হবে।
cd "$(dirname "$0")/.." || exit 1
want=$(cat tts-gen/voices/VOICE1.lock)
got="$(sha256sum tts-gen/voices/voice1.mp3 | cut -d' ' -f1) $(python3 -I -c "import json,hashlib;print(hashlib.sha256(json.load(open('tts-gen/voices/voices.json',encoding='utf-8'))['voice1']['text'].encode()).hexdigest())")"
[ "$want" = "$got" ] || { echo "কণ্ঠ ১ বদলে গেছে! কাজ বন্ধ।"; exit 1; }
echo "কণ্ঠ ১ অপরিবর্তিত"
