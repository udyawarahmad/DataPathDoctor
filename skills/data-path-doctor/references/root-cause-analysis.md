# Root Cause Analysis

Do not list every possible cause. Prove one.

## Workflow

1. **Symptom.** What exactly is observed? Expected vs actual.
2. **Affected feature + data path.** Which flow carries the value?
3. **Evidence.** What do files, logs, responses, and tests actually show?
4. **Competing hypotheses.** Write 2–5 concrete, falsifiable hypotheses.
   Each must name a file/function and predict an observable outcome.
5. **Smallest safe test per hypothesis.** A read, a grep, a localhost
   request, a unit test, a log line. Prefer tests that can eliminate a
   hypothesis, not just confirm a favourite.
6. **Eliminate.** Discard hypotheses contradicted by evidence.
7. **Rank.** Report the best-supported cause with confidence:
   - **HIGH** — direct evidence establishes the cause.
   - **MEDIUM** — multiple observations support it; confirmation missing.
   - **LOW** — plausible but inadequately tested.
8. **Multiple causes.** If evidence supports more than one, say so and
   explain how they interact. Never force a single answer.

## Finding format

For every finding include: problem, root cause, affected file, function/
component, line number (when known), expected behaviour, actual behaviour,
evidence, confidence, recommended repair, verification strategy.

## Anti-patterns

- Presenting a LOW-confidence guess as a confirmed diagnosis.
- Fixing the first plausible cause without testing alternatives.
- Treating correlation (file changed recently) as causation.
- Hiding uncertainty to make the report look complete.

## Grouping symptoms

One upstream failure often causes several downstream symptoms (failed API
→ empty table + missing chart + wrong totals). Diagnose the shared cause
once; list downstream effects as symptoms, not separate bugs.
