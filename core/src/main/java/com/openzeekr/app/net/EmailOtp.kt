package com.openzeekr.app.net

import android.os.SystemClock

/** Ephemeral server challenge. Never persist it or include it in logs. */
class EmailOtpChallenge internal constructor(
    internal val email: String,
    internal val usercenterUrl: String,
    internal val countryCode: String,
    internal val codeId: String,
    private val issuedAt: Long = SystemClock.elapsedRealtime(),
) {
    internal fun matches(email: String, usercenterUrl: String, countryCode: String,
                         now: Long = SystemClock.elapsedRealtime()): Boolean =
        this.email == email.trim() && this.usercenterUrl == usercenterUrl && this.countryCode == countryCode &&
            now - issuedAt in 0..600_000L

    fun proof(code: String): EmailOtpProof {
        require(code.matches(Regex("[0-9]{4,8}"))) { "Enter the email verification code" }
        return EmailOtpProof(this, code)
    }

    override fun toString(): String = "EmailOtpChallenge([redacted])"
}

class EmailOtpProof internal constructor(internal val challenge: EmailOtpChallenge, internal val code: String) {
    override fun toString(): String = "EmailOtpProof([redacted])"
}

