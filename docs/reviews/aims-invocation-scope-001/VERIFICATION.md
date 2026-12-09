# Artifact verification

Run from this directory with Python 3 and its standard library:

```sh
python3 verify_artifacts.py
```

The utility checks the raw challenge and reveal hashes, the salted commitment, original ZIP membership and extracted bytes, unique case identifiers, result types, and all five committed answer fields for each of seven pairs. It reads local files and prints JSON; it has no network access or publication operation. It does not derive semantic answers from the challenge.

Expected outcome: exit code 0; seven matching cases, 35 matching result fields; five consistent, one conflict and one unresolved case. The expected delta was recorded in [EXPECTED-DELTA.json](EXPECTED-DELTA.json) before this packaged check. Actual output is preserved in [artifact-check-output.json](artifact-check-output.json); command, environment, exit status and implementation identity are in [VERIFICATION.json](VERIFICATION.json).

This is the coordinator's packaging check. It is separate from Songbo Bu's first semantic reading and his later reported confirmation against the original pack. It does not establish an independently authored reader implementation, cryptographic signature validity, actual execution, source independence, or completeness. The seven reason strings are not part of the 35 exact answer comparisons.

The repository's general collection CI is not asserted to run this utility automatically. Its success must be recorded from this command, rather than inferred from an unrelated CI result.
