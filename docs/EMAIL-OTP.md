# Email OTP sign-in

Z-MORE offers password sign-in or an email OTP in onboarding and Settings, in both Classic and Studio layouts. The email field determines the recipient. Selecting OTP reveals the send button, a numeric code field and a 60-second resend timer. Password sign-in remains available.

Implementation uses the selected region's existing user-center gateway and HMAC signer:

1. `POST auth/checkUserV2` with `email` and `checkType: "1"`.
2. `POST captcha/email` with `email` and `operationType: "login"`.
3. Require a successful response and a non-empty server-issued `data.codeId` or string `data` identifier.
4. `POST auth/loginByEmailEncrypt` with `email`, `codeId`, and `code`. Password is omitted in OTP mode.
5. Run the existing user-info, TSP and vehicle-list flow only after the server returns a login token.

The OTP route is an **experimental regional integration**. Its contract is inferred from the related IDaaS client's reverse-engineering notes, not from an official public Zeekr API specification or a capture from this user's account:

- [Primary reverse-engineering notes, zeekr_client.py](https://github.com/YossiKon/geely-connect/blob/56d519ea7e7cd3c51f9d42778d49459935a12c82/custom_components/geely_connect/zeekr_client.py#L1)
- [Existing password flow, OpenZeekr](https://github.com/borconi/openzeekr/blob/v0.3.1/core/src/main/java/com/openzeekr/app/net/AccountLogin.kt)

No live Zeekr login or email request has been performed during development. In particular, availability for Zeekr TH/SEA/EU accounts, additional captcha requirements and the actual code-send response shape remain to be confirmed. A rejection or unrecognized response is shown as failure; the app does not fabricate a successful send or fall back to another mail provider. No Geely app keys, identities or gateway hosts were copied into this project.

Challenge and code are kept in memory. Account, gateway or country changes invalidate the challenge. A ten-minute local maximum also limits challenge use; the server may expire a code earlier. Codes accept 4–8 ASCII digits and retain leading zeros. This is input validation only; Zeekr verifies the code. Authentication and captcha response bodies are omitted from diagnostic logs, and verification failures do not include potentially echoed code/identifier values.

`EmailOtpTest.kt` covers account/region binding, expiry, clock rollback, code format and redacted diagnostic text. Local execution uses the real challenge policy with an Android clock stub that throws if called; all test times are explicit. These tests do not establish that Zeekr accepts the inferred email API contract.

Before calling this production-ready, build the APK and test send, resend, correct/wrong/expired OTP, account change, region change and the resulting vehicle session on a real account. Unsupported regions must continue to use password sign-in.
