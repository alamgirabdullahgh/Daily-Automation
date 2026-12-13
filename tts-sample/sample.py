import asyncio, edge_tts, pathlib
TEXT = ('রাকি ও মুদাব্বির ভাইয়েরা, রোগীর শরীরে জ্বিন হাজির হচ্ছে না? "জ্বিনের মোকাবেলা" বইয়ে আছে '
        'জ্বিন হাজির করার পদ্ধতি, হাজির হলে বুঝার উপায়, আয়না টেকনিকসহ ত্রিশটি বিষয়। '
        'দাম মাত্র পাঁচশো টাকা। আজই হোয়াটসঅ্যাপে অর্ডার করুন।')
VOICES = {'pradeep-bd': 'bn-BD-PradeepNeural', 'bashkar-in': 'bn-IN-BashkarNeural'}
async def main():
    out = pathlib.Path('tts-sample/out'); out.mkdir(exist_ok=True)
    for name, v in VOICES.items():
        for attempt in range(3):
            try:
                await edge_tts.Communicate(TEXT, v).save(str(out / f'{name}.mp3')); break
            except Exception as e:
                print('retry', name, attempt, type(e).__name__)
                await asyncio.sleep(3)
        print(name, (out / f'{name}.mp3').stat().st_size)
asyncio.run(main())
