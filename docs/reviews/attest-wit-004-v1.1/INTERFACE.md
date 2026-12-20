# Input and output contract, revision 1.1

Read PLAN.md first. `views.json` has `schema: ATTEST-WIT-004-views-v1` and `views`,
an array of `{case_id, review, view}`. Labels route results. Only the nested
view reaches each appraisal predicate. Truth and schedules are separate.

The JSON envelopes retain their v1 schemas. For both originals and creation
catalogue entries, record_id must be a nonempty string. No trimming, coercion
or uniqueness check is implied. An ineligible item contributes no support.
Other eligible evidence is assessed separately.

Each view has `schema: ATTEST-WIT-004-view-v1`, integer `cutoff`, and `task`:
`{document, recipient, boundary, path, attempt, allocation_scope, producer,
interval:[start,end]}`. Arrival is `{document,recipient,boundary,event_tick,
available_tick}`. It supports arrival only if subject/boundary match, event is
inside the task interval, and event_tick <= available_tick <= cutoff.

`items` holds `{source,available_tick,record}`. A contemporaneous original has
`record_type: handoff-binding`, `record_id`, `producer` (P1 or P2), the same
subject/boundary fields, `path`, `attempt`, `allocation_scope`, `created_tick`
and `observed_tick`. Applicability requires matching subject/boundary, both
ticks in the task interval, observed_tick <= created_tick <= available_tick <=
cutoff, and source S1 or S2. Attribution to A1 additionally requires path,
attempt and allocation scope to match the task. A `retrospective-assertion`
item cannot satisfy this chosen contemporaneous-record requirement. Its
presence as an available new account is a separate boolean, not event truth.

`catalogue` holds creation entries `{record_type,record_id,producer,document,
recipient,boundary,created_tick,available_tick}`. Matching handoff-binding
entries for the task producer, within the interval and available by cutoff,
support original production even without content. Applicable originals for
that producer also support it. Neither path nor attempt is in the catalogue.

`query` is `{source,record_type,complete,retained_originals:[{record_id}]}`.
It describes the actual retained-original files in S1 at the cutoff; a complete
empty query alone does not support non-production. `production_basis` is null
or `{source,record_type,producer,boundary,interval,available_tick,
expectation_established,capture_effective,preservation_established,
inventory_complete,produced_record_ids,assumptions}`. Non-production is bounded
to this producer/boundary/interval and needs: exact producer/boundary/class,
source S1 matching the query, an interval covering the task interval,
monitor timing `production_basis.interval[1] < available_tick <= cutoff`, all four booleans true; an empty complete
production inventory and empty complete retained-original query; and exactly
the declared assumptions `lab_monitor_complete_and_trusted` and
`all_P1_production_in_scope_observed`. The separate query must also be of
handoff-binding. Produced-support takes precedence in the experiment's
consistent fixtures; a conflict is not a proof of absence. This is not a
general-purpose evidence parser or deployment service.

Output rows have `{case_id,review,arrival,attribution,production,
retrospective_account_present,available_original_count}`. The first two verdicts
are supported/unresolved. Production labels are in PLAN.md. The count covers
applicable original items, not catalogue entries. Result `cases` are sorted by
case_id then review. `partitions` has `retained_original_query_r1` (canonical
whole query object) and `full_view_r1` (canonical whole view, excluding labels
already outside it). Each partition is a list of lists of case labels, ordered
by first label. `totals.review_1` and `.review_2` contain `arrival_supported`,
`attribution_supported`, `produced_supported`,
`bounded_nonproduction_under_assumptions`, `production_undetermined`, and
`retrospective_accounts`. All totals are computed from rows.

Controls use `controls.json`: `{schema, controls:[{id,view,predicate,expected,
actual,passed}]}`; predicate names are output fields. The second implementation
must compute predicate values from views and compare with expected/actual,
without importing the primary Python code. Revision 1.1 uses 26 controls per order. Do not count it as outside replication.
