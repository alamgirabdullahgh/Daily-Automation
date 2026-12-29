# খাতা
- ২০২৬-১২-২৯: ধাপগুলো লেখা হলো (PIPELINE.md)। চাবি পরীক্ষার ওয়ার্কফ্লো `youtube-check` যোগ।
- ২০২৬-১২-২৯: চাবি পরীক্ষা: invalid_grant (YOUTUBE_REFRESH_TOKEN অচল)। বাকি: মালিক নতুন refresh token বসাবেন (scope: youtube.upload, youtube.force-ssl, yt-analytics.readonly), তারপর youtube-check, তারপর ধাপ ১।
- ২০২৬-১২-২৯: YouTube ও Blogger-এর OAuth client প্রজেক্ট my-agent-514201-এ (দেখানো নাম "YouTube and Blogger" করার কাজ: gcp-rename)। My First Project-এ নয়; In production করতে হবে my-agent-514201-এ।
- ২০২৬-১২-২৯ ১৪:২৭ UTC: আবার youtube-check: invalid_grant। YOUTUBE_* সিক্রেট ১৬ ডিসেম্বরের পর বদলায়নি। client-এ redirect URI (OAuth Playground) যোগ ও Save হয়েছে। বাকি: মালিক Playground থেকে নতুন refresh token নিয়ে YOUTUBE_REFRESH_TOKEN-এ বসাবেন (নতুন client secret বানালে YOUTUBE_CLIENT_SECRET-ও), তারপর youtube-check, তারপর ধাপ ১।
- ২০২৬-১২-২৯: youtube-link (লিংক: youtube-link ব্রাঞ্চের link.txt) ও youtube-exchange বানানো হলো। বাকি: মালিক লিংকে Allow করে কোড দেবেন; ওয়ার্কস্পেস নিজের অস্থায়ী কী-জোড়া বানিয়ে youtube-exchange চালাবে (inputs: code, pubkey), SEALED ফল খুলে YOUTUBE_REFRESH_TOKEN সিক্রেটে বসাবে, তারপর youtube-check।
- ২০২৬-১২-২৯: নতুন refresh token বসানো হলো, youtube-check সফল (চ্যানেল Alamgir Abdullah, ০ ভিডিও)। ধাপ ১: BD ট্রেন্ডিং বেশিরভাগ গান/গেম/ট্রেলার (কপি-ঝুঁকি); মালিককে ৫টি নিজস্ব টপিক প্রস্তাব। বাকি: মালিক টপিক বাছবেন, তারপর ধাপ ২।
- ২০২৬-১২-২৯: মালিকের নির্দেশ: টপিক ইসলামিক হওয়া শর্ত নয়, ট্রেন্ডিং হবে, হারাম নয়। নতুন প্রস্তাব: ২০২৭-এর নতুন পাঠ্য বিষয়, হজ ২০২৭-এর নিয়ম, আয়কর রিটার্ন, AI দিয়ে ফোনে কাজ। বাছাই বাকি।
- ২০২৬-১২-২৯: ১১টি yt-* স্কিল যোগ। মালিক চান বিস্তৃত ট্রেন্ডিং টপিক (মোটিভেশন, স্কিল ইত্যাদি), হারাম নয়। বাকি: টপিক বাছাই, তারপর ধাপ ২ (yt-script)।
- 2026-12-29: টপিক ১ (৫টি স্কিল) ধরে স্ক্রিপ্টের খসড়া: youtube/videos/001-skills/script.md। বাকি: মালিকের অনুমোদন, তারপর ধাপ ৩ (ভয়েস)।
