package com.rahcare.ttstest

import android.app.Activity
import android.app.AlertDialog
import android.app.PendingIntent
import android.content.Intent
import android.content.pm.PackageInstaller
import android.net.Uri
import android.os.Build
import android.provider.Settings
import android.widget.Toast
import org.json.JSONObject
import java.net.URL
import kotlin.concurrent.thread

/** GitHub Release থেকে নতুন সংস্করণ দেখে, নামায় ও ইনস্টল করে। */
object Updater {
    private const val BASE = "https://github.com/alamgirabdullahgh/Daily-Automation/releases/download/bangla-poruya/"
    const val ACTION = "com.rahcare.banglaporuya.INSTALL"
    @Volatile private var busy = false

    private fun say(a: Activity, s: String) = a.runOnUiThread { Toast.makeText(a, s, Toast.LENGTH_LONG).show() }

    @Suppress("DEPRECATION")
    fun current(a: Activity) = a.packageManager.getPackageInfo(a.packageName, 0).versionCode

    fun check(a: Activity, manual: Boolean) {
        thread {
            try {
                val latest = JSONObject(URL(BASE + "version.json").readText()).getInt("versionCode")
                if (latest <= current(a)) { if (manual) say(a, "সর্বশেষ সংস্করণই আছে"); return@thread }
                a.runOnUiThread {
                    if (!a.isFinishing) AlertDialog.Builder(a).setTitle("নতুন আপডেট $latest")
                        .setMessage("এখনই নামিয়ে ইনস্টল করবেন?")
                        .setPositiveButton("আপডেট") { _, _ -> install(a) }
                        .setNegativeButton("পরে", null).show()
                }
            } catch (e: Exception) { if (manual) say(a, "আপডেট দেখা গেল না, ইন্টারনেট দেখুন") }
        }
    }

    private fun install(a: Activity) {
        if (Build.VERSION.SDK_INT >= 26 && !a.packageManager.canRequestPackageInstalls()) {
            say(a, "অনুমতি চালু করে ফিরে এসে আবার আপডেট চাপুন")
            a.startActivity(Intent(Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES, Uri.parse("package:" + a.packageName)))
            return
        }
        if (busy) return
        busy = true
        say(a, "আপডেট নামছে…")
        thread {
            try {
                val pi = a.packageManager.packageInstaller
                val id = pi.createSession(PackageInstaller.SessionParams(PackageInstaller.SessionParams.MODE_FULL_INSTALL))
                pi.openSession(id).use { s ->
                    URL(BASE + "bangla-poruya.apk").openStream().use { input ->
                        s.openWrite("apk", 0, -1).use { out -> input.copyTo(out); s.fsync(out) }
                    }
                    val flags = PendingIntent.FLAG_UPDATE_CURRENT or (if (Build.VERSION.SDK_INT >= 31) PendingIntent.FLAG_MUTABLE else 0)
                    val done = Intent(a, MainActivity::class.java).setAction(ACTION)
                    s.commit(PendingIntent.getActivity(a, id, done, flags).intentSender)
                }
            } catch (e: Exception) { say(a, "আপডেট হলো না: ${e.message}") }
            busy = false
        }
    }

    @Suppress("DEPRECATION")
    fun onResult(a: Activity, i: Intent) {
        if (i.action != ACTION) return
        val status = i.getIntExtra(PackageInstaller.EXTRA_STATUS, -999)
        if (status == PackageInstaller.STATUS_PENDING_USER_ACTION)
            i.getParcelableExtra<Intent>(Intent.EXTRA_INTENT)?.let { a.startActivity(it) }
        else if (status != PackageInstaller.STATUS_SUCCESS)
            say(a, "ইনস্টল হলো না: " + i.getStringExtra(PackageInstaller.EXTRA_STATUS_MESSAGE))
    }
}
