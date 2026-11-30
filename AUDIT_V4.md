# RULESHIFT V4 — audit and regression results

Reviewed V3 source and applied focused functional changes. No new games or commercial features.

## Corrections
- Unavailable saved sessions provide Home and Forget saved session controls; invalid room/token stops automatic reconnect attempts.
- Client requests time out after 15 seconds. Outdated form/action responses are ignored after navigation. This is not a guarantee that a timed-out server mutation did not commit: refresh the state before retrying.
- Power Market unchanged offer lists no longer redraw on every polling cycle.
- Bot-controlled roles are identified in the live faculty roster and student gameplay; bot acceptance is labeled in raw Power Market results.
- Faculty actions with a supplied stale round number are rejected. Current browser sends that number on every action.
- Print styles allow tables/cards to span pages and repeat table headers.

## Tests executed successfully in this environment
- `node --check public/app.js`, `node --check lib/game.cjs`
- `node test.cjs`: 30 shortage, 20 power, 21 matching participants, mathematical and state assertions.
- `node extended_test.cjs`: concurrent local HTTP requests with 100 shortage participants through 12 rounds; 30 power through 3; 21 matching through 3. Authorization, duplicate/invalid and stale student submissions, defaults, results, round limits.
- `node regression_test.cjs`: bot disclosure for incomplete 3-human boards, stale faculty commands, privacy, default decisions, late joins and independent enumeration of all 120 voting orderings at each of the three quotas.
- `python browser_test.py`: Chromium, separate browser contexts (3 shortage students, 5 power students, 5 matching students), rules and role briefings, live roster, gameplay, all three power and matching rounds and two shortage rounds, results, raw CSV export, PDF rendering, mobile results width and invalid saved session recovery. Browser test uses a fetch bridge to the actual local HTTP backend because direct navigation is restricted. Poll interval reduced to 350 ms in test only; production is 2.2 seconds. PDF generated and checked for nonempty output, not exhaustively visually inspected on every page. No page errors reported.

## Remaining limitations
- Not deployed; Netlify functions, Supabase live CAS contention and quota/latency are not verified. Local simulated concurrent requests are not actual classroom-device tests.
- Student can resume on original browser; losing its saved token requires professor to start a new session or use defaults, not recovery by roll number. No late joins once started. No automatic timer or custom experiment builder.
- Incomplete groups use deterministic bots; missing decisions can be filled with explicit defaults. Both are marked in raw data; aggregate outcomes include them, not a human-only measure. Use multiple of five for human-only Power/Matching sessions.
- Matching is voting on feasible allocations, not a strategic preference-reporting mechanism. Shortage animation is illustrative, one-shot equilibrium benchmark only. No claim of a dynamic equilibrium or globally original experiments.
- No institutional identity verification, no automatic data retention cleanup or public abuse rate limiting. Use with faculty permission and remove class records when no longer needed. Keep tokens and backend keys private.
