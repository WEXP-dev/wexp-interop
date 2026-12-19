# ATTEST-WIT-001 · Attestation and the evidence of a document release

**WEXP Interop Lab · Public research review · 19 December 2026 UTC**

What lets an auditor tell a permission check from a handoff to one recipient on one attempt? This study uses the document example in [§14.4 of draft-intra-handshake-fail-71](https://datatracker.ietf.org/doc/html/draft-intra-handshake-fail-71#section-14.4), the [timing taxonomy](https://datatracker.ietf.org/doc/html/draft-usama-seat-intra-vs-post-05#section-4.1.1) and [EXPAT's two client examples](https://datatracker.ietf.org/doc/html/draft-fossati-seat-expat-05#section-4.1).

## Review materials

The preparation commit fixes the inputs and comparison rules. The completed review has a report, six diagrams, replay archive and run record alongside this page. The links to results are added with the observed outputs.

## What was tested

- **Exchange descriptions.** In EXPAT Background Check the relying party receives Evidence. In Passport it receives an Attestation Result. Both examples place the exchange after the initial handshake. The scripts read the pinned text and two QUIC code snapshots as data. No TLS connection or hardware attestation was performed.
- **Application policy.** Twelve [document scenarios](replay/study/delivery.csv) distinguish approval scope, entitlement at release and a matching report. Each is paired with three transport descriptions. The [rule](replay/study/DESIGN.md) deliberately leaves transport out of the eligibility decision. These are twelve cases viewed three ways.
- **Observed file handoff.** A writer and a separate reader use temporary directories on one host. An observed path and its bytes can identify one modeled handoff. The observations cannot establish end-user receipt or the absence of a transient write.
- **Appraisal.** Two pinned Core-02 implementations evaluate seven [normalized inputs](replay/proposal/inputs). The [mapping](replay/proposal/MAPPING.md) supplies the findings and the chosen trust requirements. The engines do not infer whether a deployment meets those requirements.

## Status and scope

This is a WEXP-initiated evidence appraisal with a Core-02 comparison. External author review and independent reproduction remain open. No jointly agreed result, protocol comparison, formal interoperability finding or catalog release is claimed. The terms “private” and “candidate” in the preserved proposal files describe their preparation stage. They do not restrict access to this public copy.

See the [source list](replay/SOURCES.md), [file and engine pins](replay/proposal/SOURCE-PINS.json), [comparison plan](EXPECTED-DELTA.json) and [license scope](LICENSE-SCOPE.md). The three download files retain the original research-copy bytes.
