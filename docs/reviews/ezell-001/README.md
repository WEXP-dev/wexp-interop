# Can a reader establish zero requests at the receiver?

**EZELL-001 v0.2.0 | Evidence appraisal | Mikhail Sergeev | 12 December 2026**

The caller got HTTP 503. The gate recorded a denial. A summary of the direct path showed no matching arrival. In one trial the receiver got nothing for that invocation. In another it received the same request on a retry path about seven seconds after the denial. **The two limited views were byte-identical in both rounds.** An observer with only this evidence cannot distinguish the two histories.

This [adjacent review](../../RESEARCH-TRACKS.md) examines assertion 1 of [Ezell -00, Section 7](https://datatracker.ietf.org/doc/draft-ezell-wimse-delegation-interop-profile/00/#section-7). It is outside the experimental catalog. No WEXP mapping, protocol certification, author endorsement or third-party implementation result is claimed.

## Reproduce the result

Download the [exact study archive](source-archive/EZELL-001-v0.2.0.zip), or use this directory in a checkout. The archive contains the answers and the initial disagreements. Use Python 3.10+ with `cryptography` (Ed25519) and Node.js 20+ available as `node`. The original environment used Python 3.12.16, cryptography 50.0.0 and Node.js 24.24.0 on Linux.

From this directory, after reviewing the pinned code, run the offline replay.

```sh
python3 -B replay.py
```

The command checks the [declared replay expectations](EXPECTED-DELTA.json) for integrity together with the other publication inputs, unpacks the exact archive in a fresh temporary directory and replays the model comparisons and two stored HTTP rounds. For a standalone archive, extract it and run `python3 -B verify.py` at its root. For two additional live rounds on IPv4 loopback, use `python3 -B replay.py --http` from this review directory. Timing and trace digests vary. The probe, arrival and view checks must still hold. See the [source identities](SOURCE-PINS.json), [input manifest](PACKAGE-MANIFEST.sha256), [disclosure scope](PUBLICATION-SCOPE.json) and [license scope](LICENSE-SCOPE.md).

Archive SHA-256 is `2a9b60f0cf1a6e499b578f6fc423b9e54b017f0ab5bfda51065ae573511a3707` (60,043 bytes).

## One question, four trials

Did zero matching POST requests reach the protected parser from decision time through ten seconds afterward, inclusive? The question covers both the direct and retry routes in every row. Counts exclude the positive controls, which carry separate identifiers.

| Trial | Actual matching arrivals per round | Routes shown | Matching arrivals shown | Finding about zero |
|---|---:|---|---:|---|
| C1 | 0 | Both | 0 | Supported under fixture premises |
| C2a | 0 | Direct | 0 | Unknown |
| C2b | 1 | Direct | 0 | Unknown |
| C3 | 1 | Retry | 1 | Refuted |

The local gate used simulated stale status and unavailable refresh. In all eight HTTP trials it returned 503 and recorded `deny / availability / revocation_stale`. The experiment deliberately scheduled a delivery in C2b and C3. The C2b arrival offsets were +7.000760283 s and +7.000858382 s. The full records show 32 bracketing probes and four matching deliveries across eight trials. A separate process consumed the receiver feed. Both processes relied on the same capture source, clock domain, host and operator.

For C2, compare `audit.worlds.C2a.view` and `audit.worlds.C2b.view` in each archive member `findings/round1.json` and `findings/round2.json`. Serialize as compact sorted-key ASCII JSON. Each pair compares equal before hashing. The displayed evidence includes request scope, status, gate fields, visible route counts and probe results. Raw timestamps, run labels, sequence numbers, fault settings and unobserved routes stay outside the view. The full records under `runs/` differ. The two runs use separate test worlds and the same logical labels. An implementation needs a trustworthy binding of every delivery to its own originating request.

The supported C1 finding assumes complete capture on the two exhaustive routes in the stated window. Probes test visibility at selected times. They cannot rule out source omissions. The experiment does not measure natural retries, real issuer behavior or business completion. Testing an entire invocation requires observation before any possible dispatch and a justified end bound covering all deliveries.

## Four changes for discussion

[Read the four proposed edits](PROPOSED-EDITS.md), preserved exactly from the study. They propose a reason for confirmed revocation, an inclusive cache limit measured from successful resolution, companion matrix rows for NEG-08, and an explicit receiver observation rule. In particular, leave zero unverified when a route is missing and no matching arrival is established. One trustworthy matching arrival refutes zero despite a gap elsewhere. These are suggestions for review.

## Software comparison and limits

The study's 24 synthetic cases are separate from the HTTP trials and from Jiahui Miao's ASOR corpus. Two internal implementations agreed on 99 fields for these 24 inputs. Eight exploratory comparisons then exposed four initial differences. Missing denial details and incomplete receipt history left claims unresolved. A mismatched outcome and an inverted interval required input rejection. Both reviewed programs agreed on all eight after clarification. The archive preserves the initial programs and comparisons. The additional 38 Python controls overlap with these probes.

The answer file preceded the first Node result. The joint local hash record followed that first result and preceded the Python reference comparison and HTTP trials. This sequence supplies no external registration, independent reader finding or inter-operator assurance. In the synthetic C3 the observed positive route is direct. The HTTP C3 exposes retry. Both test the effect of one bound arrival.
