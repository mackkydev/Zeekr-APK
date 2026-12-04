package com.openzeekr.app.net

import org.junit.Assert.*
import org.junit.Test

class EmailOtpTest {
    private fun challenge() = EmailOtpChallenge("owner@example.test", "https://example.test/uc/", "TH", "server-id", 1_000L)
    private fun EmailOtpChallenge.matchesAt(now: Long) = matches("owner@example.test", "https://example.test/uc/", "TH", now)

    @Test fun accountAndRegionAreBoundToChallenge() {
        val c = challenge()
        assertTrue(c.matchesAt(1_001L))
        assertTrue(c.matches(" owner@example.test ", "https://example.test/uc/", "TH", 1_001L))
        assertFalse(c.matches("other@example.test", "https://example.test/uc/", "TH", 1_001L))
        assertFalse(c.matches("owner@example.test", "https://other.test/uc/", "TH", 1_001L))
        assertFalse(c.matches("owner@example.test", "https://example.test/uc/", "SG", 1_001L))
    }

    @Test fun expiredOrRewoundClockFailsClosed() {
        assertTrue(challenge().matchesAt(601_000L))
        assertFalse(challenge().matchesAt(601_001L))
        assertFalse(challenge().matchesAt(999L))
    }

    @Test fun codeKeepsLeadingZerosAndRejectsInvalidInput() {
        assertEquals("001234", challenge().proof("001234").code)
        for (invalid in listOf("", "123", "123456789", "12 3456", "123abc", "๑๒๓๔๕๖")) {
            try { challenge().proof(invalid); fail("Invalid code was accepted") }
            catch (_: IllegalArgumentException) { }
        }
    }

    @Test fun diagnosticTextContainsNoOtpOrChallengeSecrets() {
        val c = challenge()
        val text = c.toString() + c.proof("001234").toString()
        for (secret in listOf("owner@example.test", "server-id", "001234")) assertFalse(text.contains(secret))
    }
}
