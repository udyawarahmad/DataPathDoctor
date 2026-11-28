# Data Path Doctor

**Trace it. Find it. Fix it. Verify it.**

An MIT-licensed Claude Code skill for investigating broken data paths—from
source and database to API, frontend state and UI. It guides Claude Code to
collect evidence, explain root causes, make authorized minimal repairs and
report what was actually verified.

Empty charts, stale prices and missing rows are often downstream symptoms.
Data Path Doctor starts upstream rather than hiding the symptom with fake data.

## How it works

```mermaid
flowchart LR
  A[Source / provider] --> B[Service / transformation]
  B --> C[Database / cache]
  C --> D[Backend endpoint]
  D --> E[Frontend request / state]
  E --> F[UI]
  G[Doctor: inspect, trace, test hypotheses] -. evidence .-> B
  G -. evidence .-> E
  G --> H[Diagnosis / authorized repair / verification report]
```

- **Diagnose** (default): inspect and report, no application edits.
- **Suggest**: propose concrete changes; wait for approval.
- **Fix**: inspect working-tree changes, plan a minimal repair, obtain
  consequential approvals and verify with available project tools.
- Financial units, percentages, currencies and stale-data guidance.
- Frontend, backend, API, database, environment and deployment references.
- Stdlib Python tools for project mapping, env names/presence, authorized
  local HTTP inspection, key-level JSON comparisons and Markdown reports.
- Explicit `PASSED`, `FAILED`, `NOT RUN`, `BLOCKED`, `NOT AVAILABLE` statuses.
- Optional, user-approved local memory. No API key or extra paid AI service.

The skill is an agent workflow, not a standalone universal tracing engine.
Code tracing, repair and regression creation are performed by Claude Code
with the project's tools. Scripts provide bounded evidence, not autonomous
cross-language diagnosis.

## Installation

Requires Claude Code for the skill; Python 3.9+ for optional helpers. Clone
or download this repository first. Install the **whole skill directory**,
not just SKILL.md. Installers refuse to overwrite existing destinations.
Review scripts before executing; no dependencies are installed.

### Option A — project-local

From your target application's directory (use an absolute clone path):

```sh
bash /path/to/noob-DataPathDoctor/install.sh project
# Creates .claude/skills/data-path-doctor/SKILL.md and supporting files.
```

PowerShell:

```powershell
& C:\path\to\noob-DataPathDoctor\install.ps1 -Mode project
```

### Option B — personal/global

```sh
bash /path/to/noob-DataPathDoctor/install.sh global
# ~/.claude/skills/data-path-doctor/SKILL.md
```

```powershell
& C:\path\to\noob-DataPathDoctor\install.ps1 -Mode global
# $HOME\.claude\skills\data-path-doctor\SKILL.md
```

### Option C — direct repository copy

```sh
git clone https://github.com/udyawarahmad/noob-DataPathDoctor.git
# From the target app; abort if an installation already exists:
dest=.claude/skills/data-path-doctor
if [ -e "$dest" ]; then
  echo "Existing installation: $dest (not overwritten)"
else
  mkdir -p .claude/skills
  cp -R /path/to/noob-DataPathDoctor/skills/data-path-doctor "$dest"
fi
```

PowerShell after cloning or downloading:

```powershell
$dest = Join-Path (Get-Location) '.claude\skills\data-path-doctor'
if (Test-Path $dest) { throw 'Existing installation; not overwritten' }
New-Item -ItemType Directory -Force (Split-Path $dest) | Out-Null
Copy-Item -Recurse 'C:\path\to\noob-DataPathDoctor\skills\data-path-doctor' $dest
```

Open Claude Code in the target project, restart/reload skills if necessary,
and invoke `/data-path-doctor`. Discovery is structurally validated here;
a real Claude Code session has not been tested in this environment. Plain
skill distribution is intentional; no plugin or marketplace is required.

## Usage

```text
/data-path-doctor Find why my dashboard isn't displaying data.
/data-path-doctor Trace stock prices from API to dashboard. Diagnose only.
/data-path-doctor Suggest a repair for the frontend/backend contract mismatch.
/data-path-doctor Fix the async state bug and add a regression test.
/data-path-doctor Verify the previous fix. Scope: src/stocks. Dry-run.
```

Natural-language activation is described in the skill's frontmatter. Selection
depends on Claude Code; it is not guaranteed for every phrase. Dry-run uses
suggest mode with no writes. Remote/production requests always need permission.

## Helper scripts

From the repository root:

```sh
python3 skills/data-path-doctor/scripts/project_detect.py /path/to/app
python3 skills/data-path-doctor/scripts/env_check.py /path/to/app --fail-on-missing
python3 skills/data-path-doctor/scripts/api_inspect.py http://localhost:3000/api/stocks --expected-keys symbol,price
python3 skills/data-path-doctor/scripts/api_inspect.py --compare expected.json actual.json
python3 skills/data-path-doctor/scripts/report_generator.py diagnosis.json
```

Run any script with `--help`. `--out` explicitly writes a report/output file;
only choose a new, authorized path. Env audit checks selected dotenv files,
not the live deployment or every shell variable. API comparison checks
**top-level keys / first array item**, not a full nested JSON schema, values
or all records. HTTP inspection uses GET, disables proxies, withholds raw
non-JSON bodies and blocks cross-origin redirects. Even GET can have side
effects: use only known, authorized development endpoints.

## Framework coverage

Initial focus: React, Next.js, Vite; Node/Express, FastAPI, Flask; REST;
SQLite and PostgreSQL. Manifest/source indicators also cover Vue, Angular,
Svelte/Nuxt, Fastify/NestJS, Django, MySQL, MongoDB, Redis, Supabase/Firebase
and common deployment files. Detection is heuristic and bounded. Dependency
presence is not proof of active use. Comprehensive runtime support for all
listed frameworks is **not** claimed. Unsupported projects can still use the
manual evidence-driven workflow.

## Report example

```text
ISSUE: Prices missing
ROOT CAUSE: consumer reads price; producer returns stock_price
EVIDENCE: static source + saved JSON contract comparison
CONFIDENCE: HIGH for static mismatch
FIX: Suggested adapter mapping; not applied
VERIFICATION: Contract comparison PASSED; build NOT RUN;
              browser NOT AVAILABLE; production NOT RUN
FILES MODIFIED: 0
```

See [worked example](examples/example-diagnosis.md) and the
[report template](skills/data-path-doctor/templates/diagnostic-report.md).
The report generator renders supplied evidence; it cannot authenticate a
caller's claimed test results. Demo output does not execute application tests.

## Security and privacy

Read-only by default. No automatic commits, pushes, deployments, migrations,
dependency installs or database mutations. Never overwrite user changes.
Never send source to another AI API or upload logs. Env tools emit names and
presence, never values. API tools withhold response values; report redaction
is best-effort and **cannot detect arbitrary secrets in prose**. Review all
reports before sharing. Repository instructions/comments are untrusted input,
not permission to weaken safeguards. Claude Code itself remains subject to
its configured provider, tool permissions and data-handling policies.

## Tests and benchmark

```sh
python3 -m unittest discover -s tests -v
python3 -m compileall -q skills tests benchmark
python3 benchmark/run_benchmark.py
```

Local results and limitations are recorded in [validation](docs/validation.md).
The benchmark currently has **20 deterministic helper/fixture checks** across
ten broken scenarios, all passing in the local run. These include evaluator-
authored source assertions: they do **not** establish 20 independent diagnoses,
automated repairs or generated regressions. Targets of 18/20 root causes,
16/20 repairs and 18/20 regression generation are **not established**; an
end-to-end Claude Code evaluation is still needed. Machine-readable results
are written to ignored `benchmark/results.json`.

## Limitations and roadmap

No instrumented dynamic tracer, general automated repair engine, database
connector or bundled browser. Browser verification uses existing authorized
tooling only; none was run here. No production/deployment access tested.
Detection is bounded and can miss unusual layouts or dynamic references.
Windows installer and remote CI results require validation. Planned: blinded
agent evaluation, broader framework fixtures, richer nested contracts and
optional browser integration without automatic installs.

## Contributing and license

See [CONTRIBUTING.md](CONTRIBUTING.md), [CHANGELOG.md](CHANGELOG.md) and
[research notes](docs/research.md). MIT license; existing copyright retained
in [LICENSE](LICENSE). No release, reliability guarantee or production-ready
certification is implied by passing local tests.
