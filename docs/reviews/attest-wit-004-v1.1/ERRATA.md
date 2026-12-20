# What changed from ATTEST-WIT-004 v1

[Version 1](https://github.com/WEXP-dev/wexp-interop/tree/621f0556068b2a085b6fefcc2e445eceb1a9d227/docs/reviews/attest-wit-004) remains available with its original files and checksums.
Two edge cases affected the supplied evaluators. Neither occurs in the eight
recorded histories or their first fourteen controls.

## When can the monitor support a finding of non-production?

The v1 contract required availability after the end of the covered interval.
Both implementations accepted equality. A monitor closing at tick 30 cannot
establish that it saw the whole of tick 30 under this ordering model. Both
evaluators now require the inventory to become available **strictly after**
the end of its own interval and **by** the review cutoff. In C6 the recorded
ticks are 30, 40 and 50 at the first review. The monitor assumptions still apply.
The ordering rules for arrival and creation remain inclusive.

## What counts as an identified original or catalogue entry?

The v1 Node checker required a nonempty string for `record_id`. Python could
count an item with a missing, empty or numeric identifier. The v1.1 contract
and both evaluators require a nonempty string in these two places. A valid
catalogue entry can still support creation if a separate original lacks an ID.
This check alone says nothing about the uniqueness or authenticity of an ID.

## Scope retained from v1

Case labels route outputs. Only the nested view reaches the appraisal
predicates. The two stores in C7 share one operator. The late account in C8
is a new assertion. Neither the internal comparisons nor the separate storage
locations establish an independent witness.
