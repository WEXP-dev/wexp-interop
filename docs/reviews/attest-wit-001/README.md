# ATTEST-WIT-001 · Attestation and the evidence of a document release

**WEXP Interop Lab · Public research review · 19 December 2026 UTC**

What lets an auditor tell a permission check from a handoff to one recipient on one attempt? This study uses the document example in [§14.4 of draft-intra-handshake-fail-71](https://datatracker.ietf.org/doc/html/draft-intra-handshake-fail-71#section-14.4), the [timing taxonomy](https://datatracker.ietf.org/doc/html/draft-usama-seat-intra-vs-post-05#section-4.1.1) and [EXPAT's two client examples](https://datatracker.ietf.org/doc/html/draft-fossati-seat-expat-05#section-4.1).

## Review materials

[Report (PDF)](ATTEST-WIT-001-report.pdf) · [Six WN diagrams (PDF)](ATTEST-WIT-001-WN.pdf) · [Replay archive (ZIP)](ATTEST-WIT-001-replay.zip) · [Browse the files](replay) · [SHA-256](SHA256SUMS)

The service can decide that a handoff is allowed and still stop before writing a file. In the controlled file test, B2 and B3 share that decision. Only B2 produced the target file. In C3 and C4 the report stays the same. Changing the required evidence about the recorder changes which conclusion the report supports.

| Comparison | Observed result | Evidence |
| --- | --- | --- |
| Twelve document cases | Five eligible, seven withhold. Two cases include matching release reports, including one that conflicts with the rule. | [Paired observations](replay/results/delivery.json) |
| Eight file trials | B2 and B8 matched the path and bytes. B6 and B7 produced the right bytes for a different attempt or recipient. | [Before and after inventories](replay/results/bench.json) |
| Seven Core-02 inputs | Both appraisers matched all seven expected logical results. C3 and C6 received accept. The other five received downgrade. | [Full outputs](replay/proposal/evidence/comparison.json) |
| Earlier synthetic pilot | 65 task results and six targeted controls matched. Closed-set completeness is conditional on a supplied universe. | [Pilot results](replay/pilot/node-output.json) |

### Read C3 and C4 together

The first two arrows describe record contents. In [C3](replay/wn/C3.svg) the evaluation context accepts attribution to service S. In [C4](replay/wn/C4.svg) it requires attested placement and control. The first two findings survive. Only the third arrow loses support, with `E_BOUNDARY_NOT_SUPPORTED`. The slash does not refute the release claim. See [the six sources and diagrams](replay/wn) or open `wn/index.html` after extracting the ZIP.

### Reproduce the review

With Python 3.11 or later, run `python3 -B verify.py` inside the extracted ZIP directory. In a checkout, run `python3 -B verify_distribution.py` from this review directory to include archive and document checks. Add `--node` for the original Node evaluator on the public pilot fixtures. These offline commands compare the **saved** Core results. For a fresh run of both engines and a fresh extraction of the seven sources, follow the [full instructions](replay/README.md).

The [preparation commit](https://github.com/WEXP-dev/wexp-interop/commit/c66d764741bc20128315f57fb3158bd8d865387b) precedes this public replay. The [run record](RUN.json) lists the environment, commands, logs and comparison with the earlier research copy. The complete Core comparison reproduced byte for byte. The pilot fixture outside the archive omits internal wrapper metadata. The test data and expectations are unchanged.

## What was tested

- **Exchange descriptions.** In EXPAT Background Check the relying party receives Evidence. In Passport it receives an Attestation Result. Both examples place the exchange after the initial handshake. The scripts read the pinned text and two QUIC code snapshots as data. No TLS connection or hardware attestation was performed.
- **Application policy.** Twelve [document scenarios](replay/study/delivery.csv) distinguish approval scope, entitlement at release and a matching report. Each is paired with three transport descriptions. The [rule](replay/study/DESIGN.md) deliberately leaves transport out of the eligibility decision. These are twelve cases viewed three ways.
- **Observed file handoff.** A writer and a separate reader use temporary directories on one host. An observed path and its bytes can identify one modeled handoff. The observations cannot establish end-user receipt or the absence of a transient write.
- **Appraisal.** Two pinned Core-02 implementations evaluate seven [normalized inputs](replay/proposal/inputs). The [mapping](replay/proposal/MAPPING.md) supplies the findings and the chosen trust requirements. The engines do not infer whether a deployment meets those requirements.

## Status and scope

This is a WEXP-initiated evidence appraisal with a Core-02 comparison. External author review and independent reproduction remain open. No jointly agreed result, protocol comparison, formal interoperability finding or catalog release is claimed. The terms “private” and “candidate” in the preserved proposal files describe their preparation stage. They do not restrict access to this public copy.

See the [source list](replay/SOURCES.md), [file and engine pins](replay/proposal/SOURCE-PINS.json), [comparison plan](EXPECTED-DELTA.json) and [license scope](LICENSE-SCOPE.md). The three download files retain the original research-copy bytes.
