# Revocation and downstream receipt in the WIMSE delegation profile

Four proposed edits for review against [draft-ezell-wimse-delegation-interop-profile-00](https://datatracker.ietf.org/doc/draft-ezell-wimse-delegation-interop-profile/00/), 12 December 2026. The proposed requirements below are candidates for -01. They leave the provisional record format in Section 6 open.

## 1. Section 4.1, after the policy failure paragraph

Section 4.2 covers a revoked ancestor. The closed set in Table 1 lacks a dedicated reason for that denial. NEG-08 tests loss of usable status information.

**Proposed insertion**

> When a current status assertion from an authorized source establishes revocation of a token in the presented chain, the gate MUST deny the request. For this failure the gate MUST record `outcome_class` = `policy` and `reason_code` = `revoked`, and return HTTP 401 with a DPoP challenge using `invalid_token`. The response MUST NOT identify the affected hop. The Problem Details requirements of this section apply.

This choice treats the presented credential as unusable even when its own leaf entry remains valid. See [RFC 6750, Section 3.1](https://www.rfc-editor.org/rfc/rfc6750.html#section-3.1), [RFC 9449, Section 7](https://www.rfc-editor.org/rfc/rfc9449.html#section-7) and [ASOR -04, Section 6 and Table 2](https://datatracker.ietf.org/doc/html/draft-asor-wimse-agent-delegation-chain-04). The tests isolate one failure at a time.

## 2. Section 4.2, item 1, after the first sentence

**Proposed insertion**

> Measure cache age in seconds at the revocation check from completion of the last successful resolution of the applicable status artifact. A cache read or failed refresh MUST NOT reset that origin. A cached answer meets this age limit only when the verifier can establish that its age is in the inclusive interval from zero through `max_status_age`. If the verifier cannot establish a usable age and cannot refresh the status, it MUST treat the status as indeterminate and return HTTP 503. Expiration, applicable issuer limits and any stricter local freshness checks still apply.

This keeps the comparison implied by the wording of NEG-08. An exclusive deadline would require changing both item 1 and NEG-08 to trigger at or above the limit. The primary EZELL-001 v0.1.0 model exercises that stricter alternative. Its inclusive comparison exercises the proposed text. Item 3's rules for high-impact operations remain unchanged.

**Read operation control.** Permit cache reuse, make refresh unavailable, set the limit to 300 seconds and keep all other limits nonbinding. With issuance at 0 and resolution at 60, a check at 320 gives 260 seconds of cache age and 320 seconds of signed age. A separate 300-second cap on signed age would change the result. See [Token Status List -21, Sections 8.3 and 13.7](https://datatracker.ietf.org/doc/html/draft-ietf-oauth-status-list-21#section-8.3).

| Check time | Cache age | Inclusive proposal | Exclusive alternative |
|---|---|---|---|
| 359 | 299 | Eligible | Eligible |
| 360 | 300 | Eligible | 503 |
| 361 | 301 | 503 | 503 |

Eligibility concerns this check alone.

## 3. Section 7, Table 1, companion rows to NEG-08

Assign identifiers during editing. Use an otherwise valid chain and check all three assertions for each denial.

| Condition | Class and HTTP | Audit reason |
|---|---|---|
| A fresh, authoritative list marks the root revoked while descendant entries are valid. Repeat with only an intermediate revoked. | policy (401) | `revoked` |
| An unusably old cached answer says valid. A successful refresh supplies an applicable, verified list showing the leaf revoked. | policy (401) | `revoked` |

As the paired control, make the refresh fail with no usable alternative. Expect the existing NEG-08 result of availability (503) and `revocation_stale`. These contrasts adapt Jiahui Miao's WIMSE step 7 cases REV-008, REV-009, REV-012 and REV-011 of 11 December 2026.

## 4. Section 7, after assertion 3 and before Table 1

**Proposed insertion**

> For assertion 1, the test harness MUST identify the protected ingress and distinguish each test request, including all of its delivery attempts, from unrelated traffic. Observation MUST begin before submission and cover every applicable ingress path through a justified bound on delivery and retries. The harness MUST establish that capture covered that scope and SHOULD verify visibility by delivering a separate positive control. A matching arrival refutes assertion 1, even if a different path has a gap. If no such arrival is observed and coverage cannot be established, the harness MUST report the assertion as unverified and MUST NOT award a pass. The response and denial record MUST be assessed separately.

Apply this test per denied request in NEG-11. A concurrent winner may legitimately arrive. A positive control tests visibility at the instant of delivery. It cannot rule out a later gap. An unverified observation describes test evidence and adds no gate reason code.
