# ATTEST-WIT-003 · When was it signed, and what can an auditor tell?

WEXP · 20 December 2026 · Working report for review

**A signed object arrived after the handshake. When was it signed?** In this
experiment the same bytes arrived after TLS setup in three cases. A software
signer had signed them before, during or after setup. An observer who knew the
carrier and could validate the signature still needed another source to date
the signing event.

A second question concerns the document example in §14.4. Even a signed association
with the right connection left two different delivery histories consistent with
the same summary. The receiving application could distinguish them while it still
had the attempt label for each arrival.

## Results

Each run used 32 fresh, server-authenticated TLS 1.3 connections, two for each
of 16 conditions. We changed the order and regenerated the keys and certificates
for the second run. Both produced the following counts. They describe deliberately
selected cases, so no failure rate or security ranking follows.

| Time the software signed the test statement | Received during handshake | Received after handshake |
| --- | ---: | ---: |
| Before | 6 | 6 |
| During | 6 | 6 |
| After | 0 | 8 |
| Total per run | 12 | 20 |

**1. Signing and conveyance.** Of the 20 objects received after setup, 18 had
identical signed bytes within each run, six from each signing phase. Another
two included a connection identifier in the original signed content. Across
both carriers, 30 copies of the same signed object spanned all five possible combinations
of signing and conveyance. Counting actual signing calls in the trusted harness
resolved all five. The signature alone contains no event time. A later observer
also cannot tell which invocation produced a particular copy of identical bytes.

**2. What the reviewer could verify at the time.** We asked a deliberately narrow
question. Does the lab signer explicitly associate this exact signed object with
the channel identifier checked by the client? The transport authenticates the
received bytes in every case. Only the selected records support the additional
statement by the lab signer.

| Evidence for the explicit association | Connections | First review | Second review |
| --- | ---: | --- | --- |
| No channel reference by the lab signer | 10 | Unresolved | Unresolved |
| Separate signed reference already present | 10 | Supported | Supported |
| Separate signed reference arrived later | 10 | Unresolved | Supported |
| Original signed statement includes channel tag | 2 | Supported | Supported |

The result changed from **12/32 to 22/32** by design. The second review had more
information. The earlier snapshot was unchanged. The additional signature covers
a digest of an object and a channel tag. It can identify the object the signer
later associated with the channel. It cannot make the original signing event
more recent, establish that the original signer observed a platform on that
channel, or show that the information was available when the first review ran.

**3. Which attempt delivered the file?** Two application messages traversed each
connection, one per batch. Each batch had one arrival on A and one on B for the
same synthetic recipient and document. Both batches had one attempt numbered 1
and one numbered 2. They differed in the pairing.

| Batch | Connection A | Connection B | Did A1 deliver? |
| --- | --- | --- | --- |
| X | 1 | 2 | Yes |
| Y | 2 | 1 | No |

In **16 of 16** comparisons, the summaries were identical when only the pairing
was removed and arrival order was unavailable. All 16 differed when the pairing
was retained. This held in all 11 conditions with an explicit association on both
connections by the second review, including the condition where each original
statement carried its own channel tag. Both batches used the same TLS
connections. The receipt of the test payload was observed at the client.
End-user delivery and the truth of an external sender's attempt label were
outside the experiment.

## Implication for the two drafts

[Task-Relative Evidence Requirements §1.3](https://datatracker.ietf.org/doc/html/draft-sergeev-audit-task-requirements-00#section-1.3)
leaves protocol choice to the applicable specification. [§6.2](https://datatracker.ietf.org/doc/html/draft-sergeev-audit-task-requirements-00#section-6.2)
can make the following distinction explicit when a task depends on attested TLS.

> Where an Audit Task depends on attestation timing or channel binding, distinguish
> when the Claims were signed, when the Evidence was conveyed, and what binding the
> available evidence establishes. For a decision under review, identify which of
> those facts the decision maker could establish at the time. If a required relation
> remains unestablished, leave the dependent question unresolved.

This is proposed wording for discussion only. A task need not know every time
or every relation. A supported finding on one question can stand on its own.

[§4.2](https://datatracker.ietf.org/doc/html/draft-sergeev-audit-task-requirements-00#section-4.2)
and [Issue 68](https://github.com/muhammad-usama-sardar/intra-handshake-fail/issues/68)
ask about a further link at the application boundary.
[PR 64](https://github.com/zhaoxinghua09-cell/intra-handshake-fail/blob/0e82d7c79381dad40fe94e9270f393707507a02a/draft-intra-handshake-fail.md#L1420-L1436)
separates receipt of a withdrawal, enforcement across paths and each recipient's outcome.
[PR 66](https://github.com/chrisjleal/intra-handshake-fail/blob/41775e184abba8bc7251a8676d0824b3e27355e4/draft-intra-handshake-fail.md#L1337-L1341)
covers checks at dispatch, retries, alternate routes and the limits of a decision
record. Neither passage explicitly calls for recording that the delivery is known
while attribution to a particular attempt is unresolved. A short addition to
the [existing example](https://github.com/muhammad-usama-sardar/intra-handshake-fail/blob/e49b77fdb4fbcea71e79dd874e60f1458ef6c9ee/draft-intra-handshake-fail.md#L1358-L1369)
could cover that point without adding a new verdict or changing the retry rule.

## What was tested

- Real TLS 1.3 between OpenSSL endpoints on an in-memory BIO pair, with a local
  CA, an authenticated server certificate, a hostname check and full handshakes.
  The server sent the signed test value in an experimental private-use leaf
  CertificateEntry extension or as ordinary TLS application data after both
  endpoints finished. The harness checked the client callback ran inside the
  handshake before recording that event in the trace.
- One software Ed25519 key per run signed all lab objects. It was distinct from
  the TLS and CA keys. The statement carried a constant fictional sample. The lab
  captured the signing invocation using local event order. It asserts neither
  an authenticated clock nor an independent witness.
- Both endpoints independently obtained their corresponding RFC 9266 channel
  binding. Only its SHA-256 digest was used as a channel tag. The offline checker
  trusts the captured client observation and the bundled test public key. A
  signature over a tag here is an explicit lab assertion. The check does not
  establish access to any traffic key, the presence of a TEE or co-location.
- Both reviews preceded the document messages. These were evidence snapshots,
  with no authorization or release policy. At intake the client read the same
  document and a controlled attempt label from the TLS stream. Batch pairing is
  by each stream's local position. There is no cross-connection clock assumption.
- Two Python versions agreed. Each run met ten appraisal controls. A second
  offline checker in Node.js verified 52 signed envelopes per run, including
  repeated identical statements, and compared the two projections even with all
  pre-intake history retained. Same operator and same host throughout. No external
  replication has been claimed.

## Scope and sources

The [timing taxonomy, §§1–2](https://datatracker.ietf.org/doc/html/draft-usama-seat-intra-vs-post-05#section-1)
motivated the distinction between signing and conveyance. The protocol experiment
uses [TLS 1.3](https://www.rfc-editor.org/rfc/rfc8446.html) and the
[tls-exporter channel identifier](https://www.rfc-editor.org/rfc/rfc9266.html#section-2).
It implements neither hardware remote attestation nor the
[EXPAT draft](https://datatracker.ietf.org/doc/html/draft-fossati-seat-expat-05).
It does not test the [G3 property](https://datatracker.ietf.org/doc/html/draft-intra-handshake-fail-71)
or compare the security of attestation protocols. In particular a post-handshake
application message is not an Exported Authenticator. This is an audit experiment
with synthetic claims. The paired delivery example extends
[ATTEST-WIT-002](https://github.com/WEXP-dev/wexp-interop/tree/4934d53fdda75cab7a83918d437b1bc9830ec1eb/docs/reviews/attest-wit-002).
