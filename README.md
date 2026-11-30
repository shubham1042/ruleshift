# RULESHIFT — classroom assignment

Three games; one Professor page and one Student page. No paid AI API or permanent student accounts. A unique six-character room code links participants. The faculty has a separate secret session token, kept on the device that creates the room. The student enters name and roll number. Duplicate roll numbers in one room are rejected. Data refreshes approximately every 2.2 seconds. Students do not receive the private roster or other students' unrevealed choices. The professor can see raw data live and results when the round is revealed. All points are virtual.

## Run locally (Mac/Windows/Linux)

Install Node.js 20 or later from https://nodejs.org/. Open a terminal in this folder:

```sh
node server.cjs
```

Open http://localhost:8080 in a browser. To test with multiple participants on one computer, use separate browser profiles or private windows. On a trusted local network, other devices can connect to the host computer's LAN IP and port 8080 if the firewall permits. The local test server uses in-memory data: restarting it clears rooms. Do not expose this test server to the public internet.

Run the automated mathematical and state tests:

```sh
node test.cjs
node extended_test.cjs
```

## Public deployment: Netlify + Supabase

1. Create a Supabase project. In its SQL Editor run `schema.sql`. It creates a protected table accessible via the server-side service role only. Make sure the project's Data API is enabled for the public schema.
2. Create a Git repository with this folder's contents (the root should contain `netlify.toml`, `public/`, `lib/`, `netlify/`). Push it to your GitHub account.
3. In Netlify choose Add new project → Import an existing project, and choose the repository. Netlify uses `netlify.toml` for the public directory, functions folder and API redirect. No build command is needed. If required, choose Node 20 or later.
4. Add `SUPABASE_URL` (the project URL) and `SUPABASE_SERVICE_ROLE_KEY` (the legacy service_role JWT key from Supabase API keys) as environment variables in Netlify, scoped to Functions if scope options are present. **Never put the service-role key in the frontend, GitHub, or a public message.** Redeploy after setting variables.
5. Open the resulting `.netlify.app` URL and run a small professor/student test before class. Verify joining, submissions, results, and exports in multiple browsers. A static-only drag-and-drop upload is not sufficient: the backend functions and database are essential.
6. Cloud storage uses optimistic concurrency with retry. Netlify/Supabase usage limits and latency vary by plan; monitor them and test actual class-sized bursts before the assignment demo. This package has not been deployed or cloud-tested.

Official instructions: https://docs.netlify.com/build/functions/get-started/ ; https://docs.netlify.com/build/functions/environment-variables/ ; https://supabase.com/docs/guides/api ; https://supabase.com/docs/guides/api/api-keys .

## Teaching instructions

* Professor: select a game, generate room code, share it, wait for names/roll numbers, start. Reveal when all students submit, or confirm closing with labeled defaults for missing decisions. For each game, the professor can step through the predefined rounds and export raw decisions as CSV or print the analyzed page to PDF. Detailed analysis from earlier rounds is included as historical data. No manual mathematics is required.
* Student: choose the same game, type room code/name/roll number, wait for start, make decisions. Use the saved session on the same device to reconnect; if the browser storage is lost the token cannot be recovered in this version. Students cannot join an already-started session.
* No manual grouping. The Shortage Spiral uses one market. Power Market and Matching Paradox use five-role markets; incomplete teams are filled with clearly flagged deterministic computer participants. Use a multiple of five for human-only experiments. Bot-involved boards must be separated when interpreting human behaviour. Raw data flags bots, while aggregate market totals include them.

### Shortage Spiral
Six rounds per policy, same demand sequence: 10, 12, 8, 11, 9, 10 per retailer. First round stock is 6 units times number of students; later production is the prior total order capped at 16 times participants. Stock does not carry over. Order-based allocation vs verified-demand allocation; honest vs doubled orders. Each actual sale earns 2 coins, inflation costs 2 coins. One-shot equilibrium analysis enumerates all possible counts of inflating retailers. The bullwhip ratio uses variance within the current policy block and is undefined if demand is constant or there are fewer than 2 rounds. A dynamic equilibrium is not claimed. Animation is illustrative, with numeric state presented separately.

### Power Market
Boards of five; weights 45,25,20,5,5; quota 51,60,75 percent across three rounds. Propose a coalition and distribute exactly 100 coins. All included human players must lock acceptance of the same offer; excluded participants may pass or choose other offers. Computer members automatically accept any valid offer including them. The first valid agreement wins; with quota above 50% two disjoint winning coalitions cannot coexist. The server enumerates all 32 coalition values and critical swings, normalized Banzhaf and Shapley–Shubik indices, veto and dummy players. Observed negotiated payouts are not theoretical predictions of voting power.

### Matching Paradox
Five roles A,B,C (applicants), X,Y (project managers). Participants vote on feasible allocations with role-specific virtual payoffs; plurality selects an actual allocation, with ties settled in displayed order. The faculty sees how actual voting compares to the independent-applicant Gale–Shapley benchmark and whether each feasible allocation has blocking deviations. A wants X, B wants Y, C prefers X to Y; X prioritizes A over C and Y prioritizes C over B. Rounds: individual applications, complementary team A+B (only joint placement X+Y is acceptable), extra Y vacancy. Exhaustive checks establish no stable allocation in the team round, and a stable allocation in the capacity round. This is an allocation voting experiment, not a strategic preference-reporting mechanism.

## Known limitations and data handling

- Automated mathematical and local HTTP tests passed, including 100 simulated participants in all 12 shortage rounds, 30 in all 3 power rounds, and 21 in all 3 matching rounds. Direct browser navigation was blocked by the test environment. See TEST_RESULTS.md for the exact scope of the additional UI testing. No public URL has been created. Actual cloud throughput remains untested.
- A professor can close a round with missing decisions after explicit confirmation. Defaults are honest order, pass, or highest-payoff matching vote, respectively. Imputed decisions are flagged in raw data and included in aggregate game outcomes; they are not observed human decisions. A student may also reconnect using the saved session on the original device. No automatic timer is implemented.
- Preset rounds rather than a complex experiment builder. The professor can progress or end the session; arbitrary custom parameters are not implemented.
- Public hosting does not mean public student data. Names and roll numbers are personal information. Use with faculty authorization, keep the host token private, inform students about data collection, and delete the database's rooms when no longer needed. Access to create a new room is open; private room views require the corresponding secret token. The prototype does not implement institutional login or server-side automatic deletion.
- PDF is the browser's print/save-as-PDF feature, not a separate server-generated PDF file. CSV export includes raw decisions/payoffs; analyzed values are displayed on the professor's page. The dashboard has explanatory text rather than external AI-generated claims.

## V4 audit

See `AUDIT_V4.md` for the latest corrections and exact successful test scope. Run `node regression_test.cjs` for additional regression checks. The V4 browser suite passed all three games and stale-session recovery using the local HTTP bridge. V4 does not change gameplay or the hosting setup.
