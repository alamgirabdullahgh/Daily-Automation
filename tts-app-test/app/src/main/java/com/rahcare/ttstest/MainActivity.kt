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
    @Volatile private var run = 0
    private var tts: OfflineTts? = null

    override fun onCreate(state: Bundle?) {
        super.onCreate(state)
        val box = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(32, 96, 32, 64) }
        val input = EditText(this).apply {
            setText("আজ আকাশ পরিষ্কার, বাতাসও বেশ মনোরম। আমরা বিকেলে নদীর ধারে হাঁটতে যাব এবং সন্ধ্যার আগেই বাড়ি ফিরে আসব। আপনি চাইলে আমাদের সাথে আসতে পারেন। পথে গরম চা খেতে খেতে অনেক গল্প করা যাবে।")
        }
        val shared = intent.getCharSequenceExtra("android.intent.extra.PROCESS_TEXT") ?: intent.getCharSequenceExtra("android.intent.extra.TEXT")
        if (shared != null) input.setText(shared)
        val status = TextView(this).apply { textSize = 18f; setPadding(0, 32, 0, 0) }
        val dir = "kontho1-v3"
        val play = Button(this).apply { text = "পড়ে শোনাও" }
        val stop = Button(this).apply { text = "থামাও" }
        play.setOnClickListener {
            val parts = BnText.sentences(input.text.toString())
            val mine = ++run
            play.isEnabled = false
            status.text = "অডিও তৈরি হচ্ছে…"
            thread {
                val end = try {
                    synchronized(this) {
                        for ((i, s) in parts.withIndex()) {
                            if (mine != run) break
                            runOnUiThread { if (mine == run) status.text = "পড়ছি ${i + 1}/${parts.size}" }
                            speak(s, dir, mine)
                        }
                    }
                    "শেষ"
                } catch (e: Throwable) { "সমস্যা: ${e.message}" }
                runOnUiThread { if (mine == run) { status.text = end; play.isEnabled = true } }
            }
        }
        stop.setOnClickListener { run++; play.isEnabled = true; status.text = "থামানো হয়েছে" }
        val about = TextView(this).apply { text = "কণ্ঠ ১, পরীক্ষামূলক মডেল v3" }
        val update = Button(this).apply { text = "আপডেট দেখুন (সংস্করণ ${Updater.current(this@MainActivity)})" }
        update.setOnClickListener { Updater.check(this, true) }
        if (state == null) Updater.check(this, false)
        listOf(about, play, stop, status, input, update).forEach { box.addView(it) }
        setContentView(ScrollView(this).apply { addView(box) })
    }

    override fun onNewIntent(intent: android.content.Intent) { super.onNewIntent(intent); Updater.onResult(this, intent) }

    override fun onDestroy() { run++; super.onDestroy() }

    private fun copy(path: String) {
        val children = assets.list(path) ?: emptyArray()
        val out = File(filesDir, path)
        if (children.isEmpty()) {
            out.parentFile?.mkdirs()
            assets.open(path).use { i -> out.outputStream().use { i.copyTo(it) } }
        } else children.forEach { copy("$path/$it") }
    }

    private fun speak(text: String, dir: String, mine: Int) {
        if (tts == null) {
            val done = File(filesDir, "$dir.ok")
            if (!done.exists()) { copy(dir); done.createNewFile() }
            val root = File(filesDir, dir).absolutePath
            val data = File(root, "espeak-ng-data")
            tts = OfflineTts(config = OfflineTtsConfig(model = OfflineTtsModelConfig(
                vits = OfflineTtsVitsModelConfig(model = "$root/model.onnx", tokens = "$root/tokens.txt",
                    dataDir = data.absolutePath, noiseScale = 0.2f, noiseScaleW = 0.4f),
                numThreads = 2), silenceScale = 1.0f))
        }
        val audio = tts!!.generateWithConfig(text, GenerationConfig().apply { silenceScale = 1.0f })
        if (audio.samples.isEmpty() || mine != run) return
        val track = AudioTrack.Builder()
            .setAudioAttributes(AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_MEDIA).build())
            .setAudioFormat(AudioFormat.Builder().setEncoding(AudioFormat.ENCODING_PCM_FLOAT)
                .setSampleRate(audio.sampleRate).setChannelMask(AudioFormat.CHANNEL_OUT_MONO).build())
            .setTransferMode(AudioTrack.MODE_STATIC)
            .setBufferSizeInBytes(audio.samples.size * 4)
            .build()
        track.write(audio.samples, 0, audio.samples.size, AudioTrack.WRITE_BLOCKING)
        track.play()
        while (mine == run && track.playbackHeadPosition < audio.samples.size) Thread.sleep(50)
        track.release()
    }
}
