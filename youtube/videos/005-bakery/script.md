# ভিডিও ৫: রুটিওয়ালাকে নিয়ে গুজব (লং, 4:27, কণ্ঠ নেই)
অবস্থা: মালিককে দেখানো হচ্ছে। **মালিক "হ্যাঁ" না বলা পর্যন্ত আপলোড নয়।**

## কেন এই টপিক
শিক্ষা: কথার দায়। গঠন: ছোট ভুল বড় হয়, আবিষ্কার, অনুশোচনা। টুইস্ট: যাকে চোর বলা হলো সে-ই ছেলের বেতন দিচ্ছিল।

## আগের ভিডিও থেকে শেখা
"দুজন দুই পথে" ছক বাদ; শুরুতেই ফল ও দ্বন্দ্ব; শেষে প্রশ্ন।

## স্কিল যাচাই
হুক (yt-script/hookscore.py):
```

  One sentence from me closed this shop.
  --------------------------------------
    SPECIFICITY   34  ######
    ADDRESS       26  #####
    STAKES        22  ####
    CURIOSITY     24  ####
    BREVITY       78  ###############
    VERDICT       31  WEAK
    formula      Unclassified  (no formula matched - that is usually a summary, not a hook)
    weakest      STAKES - name what it costs them to keep doing it the current way
```
শিরোনাম (yt-package/title.py):
```

  "I Called Him a Thief. Then I Saw the Receipt."
  45 chars   score 80/100
    x  mobile       a mobile feed shows about "I Called Him a Thief. Then I Saw the..." - check the subject survives
    x  no-number    no number, date or name - the most reliable single fix
    ok              45 characters, inside the 60-character desktop cut
    ok              thumbnail and title carry different words
```

## দৃশ্য
হুক (বন্ধ দোকান) → রুটি ও বেতনের চিঠি → রাতের খাম → গুজব (সোম-বুধ) → দোকান বন্ধ → স্কুলের রসিদ → জার ও সাইকেল → ভুল স্বীকার → দোকান খোলা → প্রশ্ন। বিস্তারিত: youtube/story5.py।

## শব্দ
nature.py-র রেকর্ড: পা ফেলা, কাগজ, কয়েন, শ্বাস, বিস্ময়, বাতাস, বৃষ্টি। বাদ্যযন্ত্র ও কণ্ঠ নেই।
