package com.openzeekr.app.update

import android.app.Application
import android.content.Context
import android.content.Intent
import android.content.pm.PackageInfo
import android.content.pm.PackageManager
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.provider.Settings
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.unit.dp
import androidx.core.content.FileProvider
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.ViewModelProvider
import androidx.lifecycle.viewModelScope
import com.openzeekr.app.R
import com.openzeekr.app.net.ReleaseInfo
import com.openzeekr.app.net.UpdateChecker
import kotlinx.coroutines.*
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.asStateFlow
import okhttp3.OkHttpClient
import okhttp3.Request
import java.io.File
import java.security.MessageDigest
import java.util.concurrent.TimeUnit

/** Only our app can open this activity. Android always owns the final install confirmation. */
class AppUpdateActivity : ComponentActivity() {
    override fun attachBaseContext(base: Context) {
        super.attachBaseContext(com.openzeekr.app.config.AppLanguage.wrap(base))
    }
    private lateinit var model: AppUpdateViewModel
    private var permissionRequested = false

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        permissionRequested = savedInstanceState?.getBoolean("install_permission_requested") ?: false
        model = ViewModelProvider(this)[AppUpdateViewModel::class.java]
        setContent {
            val s by model.state.collectAsState()
            MaterialTheme {
                Surface(Modifier.fillMaxSize()) {
                    Column(Modifier.fillMaxSize().systemBarsPadding().imePadding().verticalScroll(rememberScrollState())
                        .padding(24.dp), verticalArrangement = Arrangement.spacedBy(16.dp)) {
                        Text(stringResource(R.string.app_update_title), style = MaterialTheme.typography.headlineSmall)
                        Text(s.release?.let { stringResource(R.string.app_update_version, it.version) }
                            ?: stringResource(R.string.app_update_source))
                        if (s.checking) { CircularProgressIndicator(); Text(stringResource(R.string.settings_checking_updates)) }
                        if (s.downloading) {
                            LinearProgressIndicator(progress = { s.progress }, modifier = Modifier.fillMaxWidth())
                            Text(stringResource(R.string.app_update_downloading, (s.progress * 100).toInt()))
                        }
                        s.message?.let { Text(it) }
                        if (s.file != null) {
                            Text(stringResource(R.string.app_update_ready))
                            Button(onClick = ::install, modifier = Modifier.fillMaxWidth()) {
                                Text(stringResource(R.string.app_update_install))
                            }
                        } else if (s.release != null && !s.downloading && !s.checking) {
                            Button(onClick = model::download, enabled = s.release?.apk != null, modifier = Modifier.fillMaxWidth()) {
                                Text(stringResource(R.string.app_update_download))
                            }
                        }
                        if (!s.checking && !s.downloading) {
                            OutlinedButton(onClick = model::check, modifier = Modifier.fillMaxWidth()) {
                                Text(stringResource(R.string.settings_check_updates_btn))
                            }
                        }
                        if (!s.release?.notes.isNullOrBlank()) Text(s.release?.notes.orEmpty(), style = MaterialTheme.typography.bodySmall)
                        TextButton(onClick = { finish() }) { Text(stringResource(R.string.onb_back)) }
                    }
                }
            }
        }
    }

    override fun onSaveInstanceState(outState: Bundle) {
        outState.putBoolean("install_permission_requested", permissionRequested)
        super.onSaveInstanceState(outState)
    }

    override fun onResume() {
        super.onResume()
        if (::model.isInitialized && permissionRequested) {
            permissionRequested = false
            if (packageManager.canRequestPackageInstalls()) install()
            else model.message(getString(R.string.app_update_permission_needed))
        }
    }

    private fun install() {
        val file = model.state.value.file ?: return
        try {
            if (!packageManager.canRequestPackageInstalls()) {
                model.message(getString(R.string.app_update_permission_needed))
                permissionRequested = true
                startActivity(Intent(Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES, Uri.parse("package:$packageName")))
                return
            }
            // Re-check the file at the install boundary, including after visiting Android Settings.
            model.validate(file)
            val uri = FileProvider.getUriForFile(this, "$packageName.fileprovider", file)
            startActivity(Intent(Intent.ACTION_VIEW).setDataAndType(uri, "application/vnd.android.package-archive")
                .addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION))
        } catch (e: Exception) {
            permissionRequested = false
            model.message(getString(R.string.app_update_failed, e.message.orEmpty()))
        }
    }

    companion object {
        fun open(context: Context) {
            context.startActivity(Intent(context, AppUpdateActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
        }
    }
}

data class AppUpdateState(
    val checking: Boolean = true, val release: ReleaseInfo? = null, val downloading: Boolean = false,
    val progress: Float = 0f, val file: File? = null, val message: String? = null,
)

class AppUpdateViewModel(app: Application) : AndroidViewModel(app) {
    private val ctx = app
    private val mutable = MutableStateFlow(AppUpdateState())
    val state = mutable.asStateFlow()
    private var job: Job? = null
    private val client = OkHttpClient.Builder().followSslRedirects(false)
        .connectTimeout(20, TimeUnit.SECONDS).readTimeout(30, TimeUnit.SECONDS).build()

    init { check() }

    fun message(text: String) { mutable.value = mutable.value.copy(message = text) }

    fun check() {
        if (job?.isActive == true) return
        mutable.value = AppUpdateState()
        job = viewModelScope.launch {
            try {
                val latest = withContext(Dispatchers.IO) { UpdateChecker.fetchLatestOrThrow() }
                val installed = ctx.packageManager.getPackageInfo(ctx.packageName, 0).versionName.orEmpty()
                val newer = latest?.takeIf { UpdateChecker.isNewer(installed, it.version) }
                mutable.value = AppUpdateState(checking = false, release = newer, message = when {
                    latest == null -> ctx.getString(R.string.app_update_no_release)
                    newer == null -> ctx.getString(R.string.settings_update_latest)
                    newer.apk == null -> ctx.getString(R.string.app_update_asset_missing)
                    else -> null
                })
            } catch (e: CancellationException) { throw e }
            catch (e: Exception) {
                mutable.value = AppUpdateState(checking = false, message = ctx.getString(R.string.app_update_failed, e.message.orEmpty()))
            }
        }
    }

    fun download() {
        if (job?.isActive == true) return
        val apk = mutable.value.release?.apk ?: return
        mutable.value = mutable.value.copy(downloading = true, progress = 0f, file = null, message = null)
        job = viewModelScope.launch {
            val dir = File(ctx.cacheDir, "app-updates").apply { mkdirs() }
            val partial = File(dir, "update.part")
            val complete = File(dir, "update.apk")
            try {
                withContext(Dispatchers.IO) {
                    complete.delete()
                    client.newCall(Request.Builder().url(apk.url).build()).execute().use { response ->
                        check(response.isSuccessful && response.request.url.isHttps) { "HTTP ${response.code}" }
                        val body = requireNotNull(response.body)
                        val hash = MessageDigest.getInstance("SHA-256")
                        var total = 0L
                        body.byteStream().use { input -> partial.outputStream().use { output ->
                            val buffer = ByteArray(64 * 1024)
                            while (true) {
                                ensureActive()
                                val count = input.read(buffer)
                                if (count < 0) break
                                total += count
                                check(total <= apk.size) { ctx.getString(R.string.app_update_invalid_file) }
                                output.write(buffer, 0, count); hash.update(buffer, 0, count)
                                mutable.value = mutable.value.copy(progress = total.toFloat() / apk.size.toFloat())
                            }
                        } }
                        check(total == apk.size && hash.digest().hex().equals(apk.sha256, true)) {
                            ctx.getString(R.string.app_update_invalid_file)
                        }
                    }
                    validate(partial)
                    check(partial.renameTo(complete)) { ctx.getString(R.string.app_update_invalid_file) }
                }
                mutable.value = mutable.value.copy(downloading = false, file = complete, progress = 1f)
            } catch (e: CancellationException) { partial.delete(); throw e }
            catch (e: Exception) {
                partial.delete(); complete.delete()
                mutable.value = mutable.value.copy(downloading = false, message = ctx.getString(R.string.app_update_failed, e.message.orEmpty()))
            }
        }
    }

    @Suppress("DEPRECATION")
    fun validate(file: File) {
        val flags = if (Build.VERSION.SDK_INT >= 28) PackageManager.GET_SIGNING_CERTIFICATES else PackageManager.GET_SIGNATURES
        val candidate = ctx.packageManager.getPackageArchiveInfo(file.absolutePath, flags)
        val installed = ctx.packageManager.getPackageInfo(ctx.packageName, flags)
        check(candidate != null && candidate.packageName == ctx.packageName && version(candidate) > version(installed)) {
            ctx.getString(R.string.app_update_wrong_package)
        }
        val currentSigners = signers(installed)
        check(currentSigners.isNotEmpty() && currentSigners == signers(candidate)) {
            ctx.getString(R.string.app_update_wrong_signature)
        }
    }

    @Suppress("DEPRECATION")
    private fun version(info: PackageInfo): Long = if (Build.VERSION.SDK_INT >= 28) info.longVersionCode else info.versionCode.toLong()

    @Suppress("DEPRECATION")
    private fun signers(info: PackageInfo): Set<String> {
        val signatures = if (Build.VERSION.SDK_INT >= 28) info.signingInfo?.apkContentsSigners else info.signatures
        return signatures.orEmpty().map { MessageDigest.getInstance("SHA-256").digest(it.toByteArray()).hex() }.toSet()
    }

    private fun ByteArray.hex(): String = joinToString("") { "%02x".format(it) }
}
