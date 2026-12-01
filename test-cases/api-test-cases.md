# API Test Cases & Results

Executed automatically with pytest against `mobile-app-GoWaste@c26f740` on 2026-12-01.
Full HTML report: [`reports/api-test-report.html`](../reports/api-test-report.html).

**32 passed, 7 failed** out of 39 cases. Every failure is logged in [`bug-reports/`](../bug-reports/).

| ID | Test case (expected behaviour) | File | Result |
|---|---|---|---|
| TC-AUTH-01 | register with valid data returns user + token. | `test_auth.py` | Pass |
| TC-AUTH-02 | second registration with the same email is rejected. | `test_auth.py` | Pass |
| TC-AUTH-03 | e-mail uniqueness ignores letter case. | `test_auth.py` | Pass |
| TC-AUTH-04 | only 'masyarakat' and 'pembudidaya' are valid roles. | `test_auth.py` | Pass |
| TC-AUTH-05 | request without a required field fails validation. | `test_auth.py` | Pass |
| TC-AUTH-06 | e-mail must have a valid format. | `test_auth.py` | Fail (known bug BUG-005) |
| TC-AUTH-07 | password shorter than 6 characters is rejected (app UI enforces min 6). | `test_auth.py` | Fail (known bug BUG-006) |
| TC-AUTH-08 | login with correct credentials returns a new token. | `test_auth.py` | Pass |
| TC-AUTH-09 | wrong password returns 401. | `test_auth.py` | Pass |
| TC-AUTH-10 | unknown e-mail returns 401. | `test_auth.py` | Pass |
| TC-AUTH-11 | logging in again invalidates the previous token. | `test_auth.py` | Pass |
| TC-AUTH-12 | after logout the token can no longer be used. | `test_auth.py` | Pass |
| TC-AUTH-13 | protected endpoint without token returns 401. | `test_auth.py` | Pass |
| TC-AUTH-14 | protected endpoint with a made-up token returns 401. | `test_auth.py` | Pass |
| TC-CON-01 | 5 breeders accept the same deposit simultaneously -> exactly one 200. | `test_concurrency.py` | Pass |
| TC-CON-02 | one breeder accepts while another rejects -> exactly one wins. | `test_concurrency.py` | Pass |
| TC-SEC-01 | the data-seeding endpoint must not be callable anonymously. | `test_security.py` | Fail (known bug BUG-004) |
| TC-SEC-02 | password (or its hash) is never returned in a response. | `test_security.py` | Pass |
| TC-SEC-03 | login rejects a NoSQL-injection style payload. | `test_security.py` | Pass |
| TC-SEC-04 | a user cannot promote themselves by sending 'role' in a profile update. | `test_security.py` | Pass |
| TC-TRX-01 | citizen creates a deposit; status starts as 'menunggu'. | `test_transactions.py` | Pass |
| TC-TRX-02 | breeders are not allowed to create deposits. | `test_transactions.py` | Pass |
| TC-TRX-03 | waste_type outside the 3 categories is rejected. | `test_transactions.py` | Pass |
| TC-TRX-04 | negative weight must be rejected. | `test_transactions.py` | Fail (known bug BUG-001) |
| TC-TRX-05 | zero weight must be rejected. | `test_transactions.py` | Fail (known bug BUG-001) |
| TC-TRX-06 | latitude must be within -90..90. | `test_transactions.py` | Fail (known bug BUG-002) |
| TC-TRX-07 | a valid base64 JPEG is saved and a photo_url is returned. | `test_transactions.py` | Pass |
| TC-TRX-08 | data that is not an image must not be stored as a photo. | `test_transactions.py` | Fail (known bug BUG-003) |
| TC-TRX-09 | history endpoint returns the citizen's own transactions. | `test_transactions.py` | Pass |
| TC-TRX-10 | another citizen gets 403 on someone else's transaction. | `test_transactions.py` | Pass |
| TC-TRX-11 | unknown transaction id returns 404. | `test_transactions.py` | Pass |
| TC-TRX-12 | new deposits appear in the breeder's pending list. | `test_transactions.py` | Pass |
| TC-TRX-13 | pending list is breeder-only. | `test_transactions.py` | Pass |
| TC-TRX-14 | menunggu -> diterima -> selesai by the same breeder. | `test_transactions.py` | Pass |
| TC-TRX-15 | 'selesai' is only allowed after 'diterima'. | `test_transactions.py` | Pass |
| TC-TRX-16 | once breeder A accepts, breeder B gets 409. | `test_transactions.py` | Pass |
| TC-TRX-17 | citizens cannot change transaction status. | `test_transactions.py` | Pass |
| TC-TRX-18 | unknown status value is rejected. | `test_transactions.py` | Pass |
| TC-TRX-19 | completed weight is reflected in the citizen's stats. | `test_transactions.py` | Pass |
