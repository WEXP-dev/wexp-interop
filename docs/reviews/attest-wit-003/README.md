# ATTEST-WIT-003 · Signing, conveyance, association and delivery attribution

WEXP Interop Lab · Controlled synthetic evidence appraisal · 20 December 2026

Can an auditor infer when a signed statement was generated from the time it arrived? Can an explicit association with a connection identify the particular application attempt that delivered a document?

In each of two orders of a controlled experiment, 32 TLS 1.3 connections conveyed synthetic software-signed statements. Among the 20 post-handshake arrivals, 18 had identical signed bytes despite three different signing phases. The lab appraiser supported the explicit association claim for 12 of 32 connections in the first review and 22 of 32 in the later review. In all 16 paired comparisons, removing the handoff pairing made the two delivery histories indistinguishable; retaining it distinguished all 16.

These are finite, deliberately selected conditions, not observed failure rates. The test used a software signer, a local test harness and a fictional document. It does not establish hardware remote attestation, authenticated signing time, EXPAT conformance, G3 or delivery to an end user. Both orders and the two offline appraisal implementations were operated by the same researcher; no external reproduction of 003 is claimed.

The audit finding is limited: preserve the signing, conveyance, binding and decision-time availability distinctions when relevant. An established channel association does not by itself settle an application-level attempt attribution question. A later observation can support a new finding without changing the earlier evidential snapshot.

## Materials

- [Working report](ATTEST-WIT-003.md)
- [Recorded aggregate results](results.json)
- [Recorded offline cross-check](crosscheck.json)
- [Original evidence archive](ATTEST-WIT-003.zip) (contains the frozen plan, observations, original report and internal manifests)
- [SHA-256 manifest](SHA256SUMS)

Earlier reviews: [001](https://github.com/WEXP-dev/wexp-interop/tree/9a3e40f48c0185ae5e633d3d018088481437fc76/docs/reviews/attest-wit-001), [002](https://github.com/WEXP-dev/wexp-interop/tree/4934d53fdda75cab7a83918d437b1bc9830ec1eb/docs/reviews/attest-wit-002). The [external reproduction report for 002](https://github.com/muhammad-usama-sardar/intra-handshake-fail/issues/68#issuecomment-7881296098) supports the 002 finite local-file results and clarifies scope of attempt identifiers; it is not a replication of 003.
