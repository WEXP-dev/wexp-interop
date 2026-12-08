# License and source scope

New comparison, replay-recording and diagnostic-building code in `scripts/` is
supplied under the collection's [MIT license](../../../LICENSES/MIT.txt).
New explanatory prose is supplied under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## Diagnostic fixture source and modification notice

The nine JSON files in `evidence/reader/boundary-inputs/` are local diagnostic
derivatives of the SCITT/COSE base fixture `vb597197fe839c601` from
[`probityai/agent-evidence-vectors` at
`f235c9ec06b0fd8f4bff1504e412e787865809ee`](https://github.com/probityai/agent-evidence-vectors/blob/f235c9ec06b0fd8f4bff1504e412e787865809ee/corpora/vectors-scitt-cose/statements/vb597197fe839c601.json).
They retain the upstream [Apache-2.0 terms](../../../LICENSES/Apache-2.0.txt)
and attribution: **Copyright 2026 Sankalp Gilda**. The pinned
[upstream license](https://github.com/probityai/agent-evidence-vectors/blob/f235c9ec06b0fd8f4bff1504e412e787865809ee/LICENSE)
is the source of that notice. The locally added fixture material is also
supplied under Apache-2.0.

**Modified for this record on 2026-12-08:** these are newly constructed boundary
diagnostics, not unchanged upstream corpus members. The builder retains the
base payload, trust configuration and relevant header fields, sets one of
`exp`, `nbf` or receipt `iat` to one second before, equal to, or one second after
the fixed verification instant, and regenerates both signatures and a
single-leaf inclusion proof using the published fixture test keys. The exact
case list, resulting file hashes and construction are recorded in
[`boundary-plan.json`](evidence/reader/boundary-plan.json). No production key or
service receipt is represented by these diagnostic files.

## Preserved observations and referenced implementations

Run reports, hashes and logs preserve the provenance and scope of the observed
executions. Quoted condition descriptions and other third-party material keep
their source terms; the new collection notices do not relicense them or assign
their authorship to this record.

The upstream corpus, its generator and checker, Zhao's reader, the r12/r13
archives and dependency wheels are identified by pinned sources and hashes.
They are not redistributed in this record. The nine modified diagnostic
fixtures described above are the bounded exception for derived input data.

The historical r12 record retains
[its own license scope](../zhao-r12-2026-12-04/LICENSE-SCOPE.md).
The collection's [license scope](../../../LICENSES/README.md) continues to
apply. This record does not grant trademarks or imply endorsement by an
upstream author, project or standards body.
