package com.openzeekr.app.ui

import android.os.SystemClock
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.unit.dp
import com.openzeekr.app.Deps
import com.openzeekr.app.R
import com.openzeekr.app.net.EmailOtpChallenge
import com.openzeekr.app.net.EmailOtpProof
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch

/** Memory only: changing account, gateway or country discards the challenge and typed code. */
@Stable
internal class EmailOtpState(
    val email: String,
    private val emailMode: MutableState<Boolean>,
    val request: suspend (String) -> Result<EmailOtpChallenge>,
) {
    var enabled by emailMode
    var code by mutableStateOf("")
    var challenge by mutableStateOf<EmailOtpChallenge?>(null)
    var sending by mutableStateOf(false)
    var status by mutableStateOf("")
    var nextSendAt by mutableLongStateOf(0L)
    var now by mutableLongStateOf(SystemClock.elapsedRealtime())
    val resendSeconds: Int get() = ((nextSendAt - now + 999L) / 1000L).coerceAtLeast(0).toInt()
    fun ready(password: String): Boolean = !sending && if (enabled)
        challenge != null && code.matches(Regex("[0-9]{4,8}")) else password.isNotBlank()
    fun proof(): EmailOtpProof? = if (enabled) requireNotNull(challenge).proof(code) else null
    fun clear() { code = ""; challenge = null; status = "" }
}

@Composable
internal fun rememberEmailOtpState(deps: Deps, email: String): EmailOtpState {
    val cfg by deps.config.config.collectAsState()
    val emailMode = remember { mutableStateOf(false) }
    val state = remember(deps, email.trim(), cfg.usercenterUrl, cfg.countryCode) {
        EmailOtpState(email.trim(), emailMode) { deps.auth.requestEmailOtp(it) }
    }
    LaunchedEffect(state) {
        while (true) { state.now = SystemClock.elapsedRealtime(); delay(1000) }
    }
    return state
}

@Composable
internal fun EmailOtpFields(
    s: EmailOtpState, password: String, onPassword: (String) -> Unit,
    busy: Boolean, onDone: () -> Unit,
) {
    val scope = rememberCoroutineScope()
    val ctx = LocalContext.current
    Row(verticalAlignment = Alignment.CenterVertically) {
        Checkbox(checked = s.enabled, enabled = !busy && !s.sending, onCheckedChange = {
            s.enabled = it; s.clear()
        })
        Text(stringResource(R.string.login_use_email_otp))
    }
    if (!s.enabled) {
        LoginField(password, onPassword, LoginFieldKind.Password, Modifier.fillMaxWidth(), onDone = onDone)
    } else {
        Text(stringResource(R.string.login_otp_region_note), style = MaterialTheme.typography.bodySmall)
        OutlinedButton(
            enabled = !busy && !s.sending && s.resendSeconds == 0 &&
                android.util.Patterns.EMAIL_ADDRESS.matcher(s.email).matches(),
            onClick = {
                s.sending = true; s.clear()
                // A failed request may still have delivered mail. Also throttle failures locally.
                s.nextSendAt = SystemClock.elapsedRealtime() + 60_000L
                s.now = SystemClock.elapsedRealtime()
                scope.launch {
                    try {
                        s.request(s.email).fold(
                            onSuccess = { s.challenge = it; s.status = ctx.getString(R.string.login_otp_sent, s.email) },
                            onFailure = {
                                if (it is CancellationException) throw it
                                s.status = ctx.getString(R.string.login_otp_send_failed, it.message ?: "")
                            },
                        )
                    } finally { s.sending = false }
                }
            },
            modifier = Modifier.fillMaxWidth(),
        ) {
            Text(when {
                s.sending -> stringResource(R.string.login_otp_sending)
                s.resendSeconds > 0 -> stringResource(R.string.login_otp_resend_in, s.resendSeconds)
                else -> stringResource(R.string.login_otp_send)
            })
        }
        OutlinedTextField(
            value = s.code,
            onValueChange = { s.code = it.filter { ch -> ch in '0'..'9' }.take(8) },
            enabled = !busy && !s.sending && s.challenge != null,
            label = { Text(stringResource(R.string.login_otp_code)) },
            singleLine = true,
            keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.NumberPassword),
            modifier = Modifier.fillMaxWidth(),
        )
        if (s.status.isNotBlank()) Text(s.status, style = MaterialTheme.typography.bodySmall)
    }
}
