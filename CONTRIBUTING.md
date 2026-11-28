# Contributing

## Setup and checks

Clone this repository. Python 3.9+ is sufficient; no pip/npm dependencies
are needed for the scripts or tests.

```sh
python3 -m unittest discover -s tests -v
python3 -m compileall -q skills tests benchmark
python3 benchmark/run_benchmark.py
```

CI targets Python 3.9, 3.11 and 3.12 on Linux. A configured matrix is not
evidence that those remote jobs passed. Windows PowerShell installation
needs Windows testing before release.

## Changes

- Keep the main skill concise; put technical detail in linked references.
- Use Python stdlib, type hints, small functions, explicit failures and UTF-8.
- Add regression tests for bugs, including negative and security cases.
- Do not run arbitrary repository build/test commands without inspection.
- Preserve existing changes. Do not add credentials or real customer data.
- Add framework detection using manifest/file evidence and source indicators;
  distinguish declared dependencies from proven runtime use. Include an
  isolated fixture and document any untested framework behaviour.
- Add scenarios as small, synthetic broken projects under `tests/fixtures`.
  Record expected cause and safe verification. Never contact live providers.
- Benchmark evaluator assertions are not agent diagnoses. Do not count
  prewritten mappings or substring checks as autonomous repairs or generated
  regression tests. Report missed targets honestly.

## Pull requests

Explain the symptom, evidence, minimal change, executed tests and limitations.
Avoid unrelated refactoring. Update documentation and changelog as appropriate.
No automatic commit, push or deployment is part of the skill.

## Security reporting

Never put secrets or exploit payloads containing real data in public issues.
Use the repository's private GitHub vulnerability reporting if enabled;
otherwise contact the maintainer through an available private channel before
disclosing details. This project does not promise a response SLA. Redaction
is defense in depth, not a guarantee that arbitrary prose is safe to share.
