# Engineering validation — 2026-11-28

Location: `/home/user/noob-DataPathDoctor`.
Environment: Linux, Python 3.11.2. No packages installed, no paid API used.
Existing MIT LICENSE preserved. No dependencies installed or production access used during validation.
Publication is performed separately with explicit user authorization.

## Executed results

| Check | Result |
|---|---|
| `python3 -m unittest discover -s tests -v` | PASSED: 43 tests |
| `python3 -m compileall -q skills tests benchmark` | PASSED |
| `python3 benchmark/run_benchmark.py` | PASSED: 20/20 deterministic checks |
| Parse repository JSON files with `json.loads` | PASSED |
| `bash -n install.sh` | PASSED |
| Project-local Bash installation in temporary directory | PASSED; copied files compared byte-for-byte |
| Existing installation protection | PASSED; second install refused, user sentinel preserved |
| Skill structure, names, required references and links | PASSED (unit tests) |
| YAML | Frontmatter subset validated; full YAML parser NOT AVAILABLE |
| Claude Code live discovery and invocation | NOT RUN |
| Windows / PowerShell execution | NOT AVAILABLE in this Linux validation |
| Browser, framework builds, production verification | NOT RUN |
| Remote GitHub Actions | NOT RUN |

## Security-oriented checks

Synthetic secret values withheld from env output and redacted from tested
report patterns. HTTP response values and non-JSON bodies withheld. External
URL rejected before network; URLs with credentials/query not echoed.
Project traversal rejects external file symlinks. Fixtures scanned for common
credential prefixes. Standard-library imports checked. Read-only SQLite
queries reproduce the uppercase/lowercase filter bug in an isolated memory
DB. Local HTTP test server is shut down in teardown. Installer preserves an
existing destination. These checks are scoped evidence, not a security audit
or proof that arbitrary unknown secrets cannot leak in arbitrary input prose.

## Benchmark interpretation

20 checks cover 10 fixture scenarios. Actual output is generated at
`benchmark/results.json` (ignored local artifact; rerun to reproduce).

- Static detection: 5/5.
- Root-cause-labelled fixture assertions/contract comparisons: 6/6.
- Repair-labelled checks: 2/2; one compares prewritten matching contracts,
  the other checks an already-written mapping. **No agent repair executed.**
- Financial arithmetic/fixture checks: 3/3.
- Regression fixture assertion: 1/1; **no test generation evaluated**.
- Verification rendering: 1/1.
- Security: 2/2.

These are not 20 independently broken applications diagnosed by Claude Code.
The benchmark contains evaluator-authored source assertions and arithmetic.
Runtime agent diagnosis, autonomous repair and regression generation: **NOT
RUN**. Requested targets (18/20 causes, 16/20 repairs, 18/20 regression
creation) are **not established**, rather than silently counted as achieved.
A blinded, authorized agent evaluation is required before making those claims.

## Repository structure

```text
.
├── README.md
├── LICENSE
├── CONTRIBUTING.md
├── CHANGELOG.md
├── .gitignore
├── install.sh
├── install.ps1
├── .github/workflows/tests.yml
├── benchmark/
│   ├── run_benchmark.py
│   └── results.json (generated, ignored)
├── docs/
│   ├── research.md
│   └── validation.md
├── examples/example-diagnosis.md
├── skills/data-path-doctor/
│   ├── SKILL.md
│   ├── scripts/
│   │   ├── project_detect.py
│   │   ├── env_check.py
│   │   ├── api_inspect.py
│   │   ├── report_generator.py
│   │   └── utilities.py
│   ├── templates/diagnostic-report.md
│   └── references/
│       ├── project-detection.md
│       ├── data-flow-tracing.md
│       ├── frontend-debugging.md
│       ├── backend-debugging.md
│       ├── api-debugging.md
│       ├── database-debugging.md
│       ├── environment-debugging.md
│       ├── deployment-debugging.md
│       ├── root-cause-analysis.md
│       ├── verification.md
│       ├── browser-testing.md
│       ├── financial-data.md
│       ├── performance.md
│       └── security.md
└── tests/
    ├── test_project_detect.py
    ├── test_env_check.py
    ├── test_api_inspect.py
    ├── test_report_generator.py
    ├── test_security.py
    ├── test_skill_structure.py
    ├── test_runtime.py
    └── fixtures/
        ├── missing-env/
        ├── schema-mismatch/
        ├── empty-database/
        ├── stale-data/
        ├── incorrect-units/
        ├── deployment-config/
        ├── incorrect-api-url/
        ├── incorrect-async-state/
        ├── currency-percentage-mismatch/
        └── regression-scenario/
```

Five bundled Python modules (four CLI tools and one utility module), one
benchmark runner, seven test modules, fourteen guides, ten synthetic scenarios.
Fixtures are intentionally broken and are not deployable applications.

## Before public release

1. Run a real Claude Code install/discovery and three-mode smoke test.
2. Run Windows/PowerShell and the configured Python CI matrix.
3. Perform an independent security review and full YAML validation.
4. Evaluate at least 20 independent agent-level cases, capturing before/after
   tests, actual patches, regression creation, baseline preservation and
   authorization/secret-leak checks. Do not substitute this helper benchmark.
5. Exercise existing Playwright tooling in an authorized non-sensitive app.
6. Review official plugin/framework docs before expanding compatibility claims.

This is a working, tested initial skill implementation, not a production-ready
certification or completion of the agent-level performance targets.
