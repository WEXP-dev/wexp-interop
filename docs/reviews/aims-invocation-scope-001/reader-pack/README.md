# AIMS §11 · Two-report reading exercise

This is a semantic comparison of seven independent, synthetic cases. Review the two reports in each case. Determine which invocation and final-event references they support and what they say about the final result. Complete a copy of response-template.json before looking at another reader’s output.

## Facts supplied to the reader

An application assigns a stable call ID to an invocation. Within one application and allocation period it never assigns that ID to another invocation. IDs may recur in a different application or allocation period. Each invocation in this exercise has one immutable final event. Event labels are local to the invocation. The only variable protected outcome field in this exercise is result.

Each report names its reporter and delivery envelope. Its origin_basis points to independent, accepted evidence binding the protected call, final_event and result to the application that originally allocated the call ID. A reporter may forward an original claim. The origin context gives the original signing key, its authenticated application when used, and the allocation period of the call if known. A null period means that the period is undetermined. Labels have meaning only within their case. Keys, periods and origins are supplied facts. The task asks what follows from them. Signature verification, transport behavior, population completeness and actual execution are outside this exercise.

## Returning a reading

Fill in reader (a name or alias), method (briefly describe manual or software-assisted reading, including software version if relevant) and all six result fields per case. For each case give:

- raw_reports — number of supplied report entries.
- resolved_invocation_refs — number of distinct invocation references whose allocating application, allocation period and local ID can be identified.
- invocation_refs_in_pair — exact number of distinct invocation references represented by the pair, or JSON null if this cannot be determined.
- final_event_refs_in_pair — exact number of distinct final event references represented by the pair, or JSON null if this cannot be determined.
- final_claims — consistent, conflict or unresolved, assessing the final claims under the stated assumptions. Use consistent for established compatible claims, conflict for an established incompatibility, and unresolved where comparison cannot be completed.
- reason — a short sentence identifying the evidence that determined your answer.

Keep the case IDs and challenge_sha256 in the template. The commitment identifies the exact challenge and the coordinator’s preregistered answer file. It can be verified after the coordinator releases that file. Return only your completed response to the organizer.
