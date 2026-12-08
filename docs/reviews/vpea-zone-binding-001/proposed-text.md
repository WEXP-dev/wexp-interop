# Proposed edits
6.3.1: When geometry is the public input, the Verifier MUST derive the expected geometry and compute or verify the boundary digest from the same exact zone-definition octets in its appraisal policy. It MUST verify the proof against that geometry. The derivation MUST preserve the zone semantics under the approved circuit specification. A geometry-bound proof does not establish which encoding the prover used.

5.6: A Verifier MUST NOT credit an observation under an unsupported statement profile or where the subject reference and trusted association evidence are insufficient to establish the device-to-platform association at observation time.

F.2: If the required authenticated observation time is missing, the MNO observation cannot support the MNO-backed residency conclusion. Other sufficient evidence may support a result with omitted observation bounds.

Negative case 4: Different geometry fails the expected input check. Identical geometry from different octets may verify in geometry mode, but the result digest MUST identify the policy file. In digest mode a different bound digest fails.
