package com.rahcare.ttstest

// tts-text/bn_text.py-এর Kotlin রূপ (অভিধান ছাড়া)
object BnText {
    private val n = "শূন্য এক দুই তিন চার পাঁচ ছয় সাত আট নয় দশ এগারো বারো তেরো চৌদ্দ পনেরো ষোলো সতেরো আঠারো উনিশ বিশ একুশ বাইশ তেইশ চব্বিশ পঁচিশ ছাব্বিশ সাতাশ আটাশ উনত্রিশ ত্রিশ একত্রিশ বত্রিশ তেত্রিশ চৌত্রিশ পঁয়ত্রিশ ছত্রিশ সাঁইত্রিশ আটত্রিশ উনচল্লিশ চল্লিশ একচল্লিশ বিয়াল্লিশ তেতাল্লিশ চুয়াল্লিশ পঁয়তাল্লিশ ছেচল্লিশ সাতচল্লিশ আটচল্লিশ উনপঞ্চাশ পঞ্চাশ একান্ন বায়ান্ন তিপ্পান্ন চুয়ান্ন পঞ্চান্ন ছাপ্পান্ন সাতান্ন আটান্ন উনষাট ষাট একষট্টি বাষট্টি তেষট্টি চৌষট্টি পঁয়ষট্টি ছেষট্টি সাতষট্টি আটষট্টি উনসত্তর সত্তর একাত্তর বাহাত্তর তিয়াত্তর চুয়াত্তর পঁচাত্তর ছিয়াত্তর সাতাত্তর আটাত্তর উনআশি আশি একাশি বিরাশি তিরাশি চুরাশি পঁচাশি ছিয়াশি সাতাশি আটাশি উননব্বই নব্বই একানব্বই বিরানব্বই তিরানব্বই চুরানব্বই পঁচানব্বই ছিয়ানব্বই সাতানব্বই আটানব্বই নিরানব্বই".split(" ")
    private val abbr = listOf("(সা.)" to "সাল্লাল্লাহু আলাইহি ওয়াসাল্লাম","(সাঃ)" to "সাল্লাল্লাহু আলাইহি ওয়াসাল্লাম","(আ.)" to "আলাইহিস সালাম","(রা.)" to "রাদিয়াল্লাহু আনহু","(রহ.)" to "রাহিমাহুল্লাহ","ডা." to "ডাক্তার","ড." to "ডক্টর","মো." to "মোহাম্মদ","মোঃ" to "মোহাম্মদ","খ্রি." to "খ্রিস্টাব্দ")
    private fun num(v: Long): String {
        if (v < 100) return n[v.toInt()]
        for ((size, name) in listOf(10000000L to " কোটি", 100000L to " লাখ", 1000L to " হাজার", 100L to "শ"))
            if (v >= size) return num(v / size) + name + (if (v % size > 0) " " + num(v % size) else "")
        return ""
    }
    private fun digits(s: String) = s.map { n[it - '0'] }.joinToString(" ")
    private fun say(s: String) = if (s.length > 12 || (s.length > 1 && s[0] == '0')) digits(s) else num(s.toLong())
    private fun year(v: Int) = if (v in 1100..1999) n[v / 100] + "শ" + (if (v % 100 > 0) " " + n[v % 100] else "") else num(v.toLong())
    fun normalize(input: String): String {
        var t = input
        for ((k, v) in abbr) t = t.replace(Regex("(?<![\\u0980-\\u09FF])" + Regex.escape(k)), v)
        t = t.map { if (it in '০'..'৯') '0' + (it - '০') else it }.joinToString("")
        t = t.replace(Regex("(?<=[0-9]),(?=[0-9])"), "")
        t = Regex("([0-9]+)\\.([0-9]+)").replace(t) { say(it.groupValues[1]) + " দশমিক " + digits(it.groupValues[2]) }
        t = Regex("(?<![0-9])([0-9]{4})(?=\\s*(সাল|খ্রিস্টাব্দ))").replace(t) { year(it.value.toInt()) }
        t = Regex("([0-9]+)\\s*%").replace(t) { say(it.groupValues[1]) + " শতাংশ" }
        t = Regex("৳\\s*([0-9]+)").replace(t) { say(it.groupValues[1]) + " টাকা" }
        t = Regex("[0-9]+").replace(t) { say(it.value) }
        return t.replace(Regex("\\s*[—–]\\s*"), ", ").replace(Regex("[ \t]+"), " ").trim()
    }
    fun sentences(t: String) = normalize(t).split(Regex("(?<=[।?!\n])")).map { it.trim() }.filter { it.isNotEmpty() }
}
