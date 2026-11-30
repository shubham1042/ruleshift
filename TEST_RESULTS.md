# RULESHIFT — validation report

## Automated checks

- `node test.cjs`: passed the original mathematical and state tests (30 Shortage, 20 Power, 21 Matching participants).
- `node extended_test.cjs`: passed concurrent requests to the actual local Node HTTP API with 100 simulated Shortage participants across 12 rounds, 30 Power participants across 3 rounds, and 21 Matching participants across 3 rounds. Verified authorization, roster, duplicate roll and submission rejection, incorrect game, stale round, invalid choice, missing responses, role assignment, payoff totals, round limits and result visibility.
- Mathematical benchmarks: both power indices normalize to 100% within rounding; dummy players D/E at 60%; Gale–Shapley example A→X, C→Y, B unmatched; no stable allocation in complementary-team case; one stable allocation when Y has two vacancies. Shortage equilibrium and payoff checks are one-shot benchmarks. Bullwhip ratio is undefined when demand variance is zero or there is insufficient data.

## Fixes made

1. Faculty can close incomplete rounds after explicit confirmation. Missing decisions use labeled defaults: honest order, pass, or a highest-role-payoff matching vote. These appear as `imputed` in raw data and in a dashboard warning; aggregate outcomes include the defaults. Do not count them as observed student behaviour.
2. Waiting room participant count updates automatically.
3. Reject non-integer choice inputs (including null), invalid game identifiers and duplicate submissions.
4. Ignore stale polling responses after leaving a session; clipboard fallback improved.
5. Narrow-screen layout handles long result strings and tables; reduced motion preference supported.

## Scope and remaining checks

The local HTTP backend uses in-memory state. Direct Chromium navigation was blocked by this environment. The alternative UI harness loads the actual HTML, CSS and JS into Chromium and bridges fetch requests to the real local HTTP server. It substitutes browser storage with a per-page test shim and shortens the polling interval for speed; it is not a public-network end-to-end test. The production polling interval remains 2.2 seconds.

No Netlify/Supabase deployment has been performed. Cloud credentials, service access, persistence, network latency and real-device classroom testing are still needed. CSV exports include raw data; PDF is browser print/save-as-PDF. Bots and imputed decisions are labeled; aggregate market results include them. No institutional login or automatic data retention deletion is implemented. Use synthetic data until faculty has approved collection of student names and roll numbers.

## UI harness outcome

Passed all three game flows in Chromium with independent browser contexts: 3 shortage students (2 rounds including missing-response closure and resume from saved session), 5 power students (3 rounds including proposal and acceptance), and 5 matching students (3 rounds). Checked host roster/live submission counts, student role and result screens, CSV downloads, PDF rendering, and 390px mobile results layout. No uncaught browser JavaScript errors were detected. Run `python browser_test.py` with Playwright and Chromium installed to reproduce this harness (adjust executable path on other operating systems).

## V3 update
Added high-contrast text and student rules acknowledgement before the lobby plus assigned-role acknowledgement before first play. JavaScript syntax and original backend tests rerun; revised browser harness requires execution.

**V4 supersedes this V3 test record. See AUDIT_V4.md for the latest complete checks.**
