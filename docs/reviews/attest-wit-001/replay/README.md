# ATTEST-WIT-001 · From an attestation exchange to a release record

Research review copy 1 · 19 December 2026 UTC. No external author has approved the mapping or the row. The examples do not report a production incident. Read proposal/MAPPING.md and study/DESIGN.md first. The PDF report and the six-figure supplement are separate attachments. Open wn/index.html locally to compare diagrams.

## Offline replay

Use Python 3.11 or later, standard library only. Extract into a new directory and run from its root.

    python3 -B verify.py
    python3 -B study.py
    python3 -B bench.py

The first command verifies SHA-256, checks the frozen proposal, recalculates the 12 application cases for three supplied views, repeats the eight temporary file trials and recalculates the synthetic pilot in Python. It compares both saved Core results to each full expectation as logical values and checks six WN projections. It does not fetch upstream data or run the two Core engines. A checksum detects changes relative to this manifest. It does not authenticate the sender.

The file trials start with a fresh directory per case. A writer uses the gate and a controlled mode. A separate process enumerates files and hashes their contents before and after. B1 and B2 change the approved population. B2 and B3 hold eligibility fixed and change whether the writer acts. B4 and B5 remove current entitlement. B6 and B7 are controls for attempt and recipient binding. B8 is an unchanged-member control. All processes share one host and operator. Only file appearance at the modeled handoff is observed.

## Fresh extraction and engine replay

Use the commits listed in proposal/SOURCE-PINS.json. Make local clones under a separate REPOS/owner/repository directory, retaining all public branch tips and tags. Git must have the specified commits, including the measurements branch. Repository names are case-sensitive. With Git installed, run the following from the extracted package.

    python3 -B prepare_cache.py ../REPOS ../CACHE
    python3 -B study.py --sources ../CACHE/sources
    python3 -B core.py --ref ../CACHE/wexp_ref --check ../CACHE/wexp_check --output ../new-results.json

The cache directory and output file must be new. To prepare only source inputs, place each raw external file at its listed local path below the folder given to --sources. To run only the engines, point --ref and --check directly at checkouts containing the pinned modules. The replay copies only those verified modules into separate empty directories and runs each engine in a fresh isolated Python interpreter per case. No attestation implementation is imported or executed. A changed cache, order marker or source hash requires investigation. Never update the expectations to remove a discrepancy.

Core inputs are explicitly normalized by this project. The engines assess the supplied findings. File pins identify raw Git contents and do not assert equivalence of rendered editions. The fresh comparison uses the same logical set conventions as the proposal tooling. It is a separate harness with module-level pins, not a public proposal workflow or an independent reproduction.

## Reading the evidence

- results/source.json records line numbers and interpreted fields. Extraction relies on the fixed formatting of the two figures and the stated terminology. A clause anchor is a locator. The rules in delivery.csv are an interpretation for review.
- results/delivery.json pairs the same 12 rows with three placements or models. Transport has no input to our eligibility function. The invariance is intentional. D11 records a reported release despite the rule. B trials are separate controlled file outcomes.
- proposal/evidence/comparison.json contains both full outputs for each case. Counter-evidence was not supplied. No actual authority, proof of delivery to an inbox or universal coverage is claimed.
- pilot/inputs.json contains only the original fixtures and six targeted controls. node-output.json is the unchanged stdout. receipt.json identifies the historical Node inputs and program by digest. The historical wrapper metadata and original Node program are not needed by the Python replay. Its 65 primary outcomes concern environment at tick 10, invocation and recorded allow at tick 20, effect record at tick 30, and conditional closure of that exact observation set. The W1 independence assumption is not checked. Six more rows test one specific predicate each.
- wn/ contains source 0.7 JSON and original SVG output of the WN 0.10.1 generator. Generation is separate from result replay. The generator is available on request from the notation project. The public schema checks structure. Regeneration also requires the reference checker. A struck arrow denotes insufficient support under the named premises. The two upper C3/C4 arrows describe record contents. Only the third projects the execution verdict.

## Sources and attribution

See SOURCES.md and proposal/SOURCE-PINS.json. The study and the drawings are original interpretations. Witnessability Notation v0.10, witnessability.io. No upstream code, Internet-Draft text, private correspondence, received material or generator is bundled. No endorsement, comparative security test, operational recommendation, hardware appraisal or native Coverage verdict is implied.
