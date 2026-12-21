package com.rahcare.ttstest

import android.app.Activity
import android.media.AudioAttributes
import android.media.AudioFormat
import android.media.AudioTrack
import android.os.Bundle
import android.widget.*
import com.k2fsa.sherpa.onnx.*
import java.io.File
import kotlin.concurrent.thread

class MainActivity : Activity() {
    private val buttons = mutableListOf<Button>()
    private var track: AudioTrack? = null
    private var loadedDir = ""
    private var tts: OfflineTts? = null

    override fun onCreate(state: Bundle?) {
        super.onCreate(state)
        val box = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(32, 96, 32, 64) }
        val input = EditText(this).apply {
            setText("আজ আকাশ পরিষ্কার, বাতাসও বেশ মনোরম। আমরা বিকেলে নদীর ধারে হাঁটতে যাব এবং সন্ধ্যার আগেই বাড়ি ফিরে আসব। আপনি চাইলে আমাদের সাথে আসতে পারেন। পথে গরম চা খেতে খেতে অনেক গল্প করা যাবে।")
        }
        val speaker = EditText(this).apply { hint = "কণ্ঠ ২-এর বক্তা নম্বর (০-১৫)"; inputType = 2 }
        val result = TextView(this).apply { textSize = 18f; setPadding(0, 32, 0, 0) }
        box.addView(input)
        fun button(label: String, dir: String, model: String) {
            val b = Button(this).apply { text = label }
            b.setOnClickListener {
                val text = input.text.toString()
                val sid = if (dir.contains("mimic3")) (speaker.text.toString().toIntOrNull() ?: 0).coerceIn(0, 15) else 0
                buttons.forEach { it.isEnabled = false }
                result.text = "অডিও তৈরি হচ্ছে…"
                track?.release(); track = null
                thread {
                    val message = try { speak(text, dir, model, sid) } catch (e: Throwable) { "সমস্যা: ${e.message}" }
                    runOnUiThread { result.text = message; buttons.forEach { it.isEnabled = true } }
                }
            }
            buttons.add(b)
            if (!assets.list(dir).isNullOrEmpty()) box.addView(b)
        }
        button("কণ্ঠ ১ (নারী)", "vits-coqui-bn-custom_female", "model.onnx")
        if (!assets.list("vits-mimic3-bn-multi_low").isNullOrEmpty()) box.addView(speaker)
        button("কণ্ঠ ২ (১৬ জন বক্তা)", "vits-mimic3-bn-multi_low", "bn-multi_low.onnx")
        box.addView(result)
        setContentView(ScrollView(this).apply { addView(box) })
    }

    private fun copy(path: String) {
        val children = assets.list(path) ?: emptyArray()
        val out = File(filesDir, path)
        if (children.isEmpty()) {
            out.parentFile?.mkdirs()
            assets.open(path).use { i -> out.outputStream().use { i.copyTo(it) } }
        } else children.forEach { copy("$path/$it") }
    }

    private fun speak(text: String, dir: String, model: String, sid: Int): String {
        var load = 0.0
        if (loadedDir != dir) {
            val start = System.nanoTime()
            val done = File(filesDir, "$dir.ok")
            if (!done.exists()) { copy(dir); done.createNewFile() }
            val root = File(filesDir, dir).absolutePath
            val data = File(root, "espeak-ng-data")
            tts?.release(); tts = null; loadedDir = ""
            tts = OfflineTts(config = OfflineTtsConfig(model = OfflineTtsModelConfig(
                vits = OfflineTtsVitsModelConfig(model = "$root/$model", tokens = "$root/tokens.txt",
                    dataDir = if (data.isDirectory) data.absolutePath else ""),
                numThreads = 2)))
            loadedDir = dir
            load = (System.nanoTime() - start) / 1e9
        }
        val start = System.nanoTime()
        val audio = tts!!.generate(text = text, sid = sid)
        val took = (System.nanoTime() - start) / 1e9
        if (audio.samples.isEmpty()) return "কোনো অডিও তৈরি হয়নি"
        val seconds = audio.samples.size.toDouble() / audio.sampleRate
        track = AudioTrack.Builder()
            .setAudioAttributes(AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_MEDIA).build())
            .setAudioFormat(AudioFormat.Builder().setEncoding(AudioFormat.ENCODING_PCM_FLOAT)
                .setSampleRate(audio.sampleRate).setChannelMask(AudioFormat.CHANNEL_OUT_MONO).build())
            .setTransferMode(AudioTrack.MODE_STATIC)
            .setBufferSizeInBytes(audio.samples.size * 4)
            .build().apply { write(audio.samples, 0, audio.samples.size, AudioTrack.WRITE_BLOCKING); play() }
        return "অডিও: %.1f সেকেন্ড\nতৈরি হতে লেগেছে: %.1f সেকেন্ড\nপ্রথমবার মডেল চালু: %.1f সেকেন্ড".format(seconds, took, load)
    }
}
