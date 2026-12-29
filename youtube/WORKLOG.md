# খাতা
- ২০২৬-১২-২৯: ধাপগুলো লেখা হলো (PIPELINE.md)। চাবি পরীক্ষার ওয়ার্কফ্লো `youtube-check` যোগ।
- ২০২৬-১২-২৯: চাবি পরীক্ষা: invalid_grant (YOUTUBE_REFRESH_TOKEN অচল)। বাকি: মালিক নতুন refresh token বসাবেন (scope: youtube.upload, youtube.force-ssl, yt-analytics.readonly), তারপর youtube-check, তারপর ধাপ ১।
- ২০২৬-১২-২৯: YouTube ও Blogger-এর OAuth client প্রজেক্ট my-agent-514201-এ (দেখানো নাম "YouTube and Blogger" করার কাজ: gcp-rename)। My First Project-এ নয়; In production করতে হবে my-agent-514201-এ।
- ২০২৬-১২-২৯ ১৪:২৭ UTC: আবার youtube-check: invalid_grant। YOUTUBE_* সিক্রেট ১৬ ডিসেম্বরের পর বদলায়নি। client-এ redirect URI (OAuth Playground) যোগ ও Save হয়েছে। বাকি: মালিক Playground থেকে নতুন refresh token নিয়ে YOUTUBE_REFRESH_TOKEN-এ বসাবেন (নতুন client secret বানালে YOUTUBE_CLIENT_SECRET-ও), তারপর youtube-check, তারপর ধাপ ১।
