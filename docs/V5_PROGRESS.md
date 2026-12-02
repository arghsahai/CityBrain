# CityBrain V5 development checkpoint

Updated: 1 December 2026 (Asia/Kolkata). Read [V5_ROADMAP.md](V5_ROADMAP.md) and [../AGENTS.md](../AGENTS.md) before resuming. This is the durable handoff between daily Cloud runs; update it during work and include it in each verified milestone commit.

## Current state

- Project status: **IN_PROGRESS**; M1/M2 implemented; dedicated four-role workspaces, structured assessment, per-mission acceptance and isolated SUMO contract/probe implemented. Full showcase remains IN_PROGRESS; active priority controller and wider routing remain unfinished.
- Repository/branch: `arghsahai/CityBrain`, `feature/citybrain-v5-showcase`.
- Original scoped-crew baseline: **0f6b0fa3b9d11e6808ba33437af1df5d4f772575** (superseded by the extended-session increments below), independently confirmed on origin after push. Fetch before relying on this checkpoint; documentation commits can follow it.
- Existing PR: [Draft #14](https://github.com/arghsahai/CityBrain/pull/14), head V5 feature branch, base `feature/citybrain-v42-here-traffic`. Externally merged/closed on 1 December at 16:00:47Z, confirmed by the 2 December run. It cannot be maintained as draft; do not reopen/create a replacement automatically. Continue the authorized feature branch and report this publication limitation.
- Cloud: CityBrain-V5-Cloud, published saved configuration; use `/workspace/CityBrain` and restored venv. No local execution/worktree. Snapshot may start at older commit 9923ca5; fetch and safely fast-forward to current feature head.
- Daily automation: existing **CityBrain V5 Autonomous Development**, 06:30 Asia/Kolkata, reports in the existing Codex chat. Continue multiple unblocked milestones per run within execution/usage limits; no credit purchases.

## Completed and actual evidence

| Milestone | Commit / evidence | Verified behavior |
| --- | --- | --- |
| M1 | 4dfe71b, 9c313bd, 9923ca5; V5_MILESTONE_1.md, v5-milestone1-evidence.json | Shared persistent TEST missions/fleet, reachable ranking and assignment, explicit arrivals/assessment, pinned suitable hospital, second-leg position/reassessment fix, lifecycle browser with diversion/completion. Original workstation historical validation differs from Cloud baseline below. |
| M2 | 0f6b0fa; V5_MILESTONE_2.md, v5-milestone2-evidence.json | Scoped hashed 12-hour TEST crew credentials, enrollment/revocation, authenticated fleet availability and current assignment, transaction-time authorization, separate operator approval, scoped browser workflow, role/logout/revocation clearing. |
| Planning/automation upgrade | This documentation change; inspect Git history for its published SHA | Root execution contract, full available feature roadmap, prioritized acceptance and durable checkpoint. Documentation-only; no new runtime feature claimed. |

Most recent implementation validation (1 December at 0f6b0fa source): **510 passed, 1 failed** in full pytest; sole failure `tests/test_chennai.py::test_historical_integrity`. Focused crew/mission/HTTP: **17 passed**. Ten legacy scripts passed. Four offline browser workflows (crew, mission, live and HERE) passed, including both legs, same-hospital diversion, Cesium/SVG alignment, 800/390 px checks and secret clearing; no genuine provider requests. Python/JavaScript syntax and diff checks passed. See V5_CLOUD_VERIFICATION.md for commands, versions and evidence limits. These are historical outcomes, not a promised future test count.

## Historical integrity baseline — do not repair by regeneration

2172 expected, 24 present, **2148 missing**, zero extra/hash/size mismatches. Every missing path is Git-ignored and absent from reachable history; 604 logical missing files are preserved in compact S08 archives, 1544 were not found. No configured external evidence storage found. Frozen manifest/archive unchanged. See v5-cloud-historical-audit.json, V5_CLOUD_VERIFICATION.md. Run/report the failing validation; do not skip, weaken or relabel it. Any new data difference is a separate regression. Authentic restoration remains separately gated.

## Next exact checkpoint

Fetch latest feature head and inspect this session's evidence in V5_SESSION_2.md and v5-session2-evidence.json. Next engineering priority is the bounded simulation-only priority controller on the new validated three-junction fixture. Read V5_SIGNAL_PRIORITY_CONTRACT.md: minimum-green/clearance, single-movement grants, route cancellation, actual passage detection, bounded timeouts/failure handling and verified program restoration must be tested before interventions are enabled. Then add matched normal/priority demand metrics and actual SIMULATED control-center telemetry. This is authorized internal engineering work, not an indefinite external Chennai-contract blocker. Do not modify original networks or physical signals.

Also complete broader browser permission-denial/reload/network-loss/mobile hardware checks, cross-tab operator conflicts, accessibility and acceptance retention/migration cases. Existing 781-edge pilot remains the routing reference; wider Chennai import/turn/access/connectivity/performance validation is pending.

## Active work / interrupted changes

Session 2 delivered independent workspace, assessment, acceptance and isolated contract increments, followed by a recorded citizen timeline/shared-state recovery increment. No intentional unverified edits remain after delivery. The next run must fetch and inspect current changes, preserve interruption edits and avoid repeating these features. Exact delivery SHA is this checkpoint's Git commit; earlier independently verified SHAs are recorded below.

Session boundary: remaining context/execution budget is reserved for final verification, remote publication and durable handoff before starting the larger active controller/refinement work. No assertion is made about the user's remaining account allowance. The daily automation is unchanged.

## External blockers and independent alternatives

- Provider licensing/credentials/paid request authorization: blocked; continue offline normalization, fixtures, provenance and UI.
- Partner GPS/institutional identity/clinical availability/entrance/field ETA: blocked; continue TEST scopes, manual positions, report freshness and suitability.
- Citywide graph and access validation: blocked; keep bounded pilot and honest display-only city view.
- SUMO priority: isolated normal contract/probe verified; bounded active controller, passage/restoration and matched comparison are the next internal engineering task. Physical signal control remains prohibited; original Chennai intervention remains unvalidated.
- Historical originals: unavailable; preserve retained bytes and manifest, report failure and continue development.

Do not spend a run retrying unchanged external blockers. No automatic purchases, extra credits, provider transactions or safety-gate bypasses.

## Per-run checkpoint/report template

- Date/time, fetched base SHA, current branch and local-state handling.
- Prioritized acceptance target and status: IN_PROGRESS / VERIFIED / BLOCKED.
- Completed features and affected files; independent milestone commit and verified remote SHA.
- Actual test commands/results, browser evidence and review performed; known baseline failure versus introduced regressions.
- External blockers and alternatives completed; partial edits with exact resume action.
- Next unblocked checkpoint; reason for stopping (execution/usage limit, no safe productive work, or verified completion).
- PR #14 status and scope/validation update; no merge. Historical preservation, provider request count and credential-safety confirmation.

Keep this file concise enough to resume from; retain older detailed per-milestone outcomes in linked evidence/documents rather than losing provenance or treating stale counts as current checks.

## Extended session increment 1 — hospital candidates

Implemented scoped `mission-hospitals` ranking from ASSESSED missions using the existing fresh staff-report, capacity/capability, road-reachability and traffic-aware route-cost checks. Candidates include estimated distance/ETA/provenance; selecting one does not confirm it. Qualified confirmation and existing hospital revalidation remain required. UI offers a ranked facility selector instead of requiring opaque ID discovery. Cross-mission crew access is denied.

Validation: baseline 510 passed / 1 known historical failure; 31 focused mission/crew/HERE/second-leg checks passed, followed by 18 mission/crew/HTTP checks and the full separate-role crew browser workflow (including ranked selection and both legs). No genuine provider requests. Next: guided driver navigation, distance/ETA, approximate geometry-derived maneuvers, reassessment status and state-appropriate actions. Broader assessment/mission-specific hospital acceptance and TEST device GPS remain unfinished.

## Extended session increment 2 — guided TEST navigation

Implemented a journey card showing destination/leg, manual position source/time, remaining route distance and estimated ETA, route status and reassessment reason. Geometry-derived maneuvers are explicitly approximate and unvalidated; optional speech is user-triggered only. State-appropriate controls keep operator approval separate. Manual position updates record whether the directed edge left the previous route before reassessment; confirmed hospital continuity is preserved. A scoped explicit reassess endpoint refreshes from current state. This is not field navigation or GPS.

Focused guidance/mission/crew/HTTP: 20 passed. Updated separate-role crew browser passed both legs, maneuver/distance display, scoped reassessment, hospital ranking, completion, revoked-state clearing and 800/390 px layouts with no external/provider requests. Full suite results follow in the next checkpoint. Next active slice: explicit consent-based TEST device GPS; institutional fleet tracking remains gated.

Increment 2 full suite: **513 passed, 1 failed** in 52.90 s; only the unchanged historical-integrity baseline. Syntax/diff checks passed. Increment 1 remote verified as e79eab4c436864e9181e90eb28e8de61521d8773.

## Extended session increment 3 — authorized TEST browser device sharing

Implemented scoped explicit consent/start/stop, one-hour session expiry, finite coordinates and directed road matching, accuracy ≤50 m, source freshness/order, monotonic sequence and ≤60 m/s plausibility checks. Device accuracy/time provenance is distinct from manual pins; stale signal is displayed and blocks start/arrival. Reassessment uses current device position. Browser fixes in automated tests are explicitly emulated, not field validation. Terminal missions invalidate sharing; revocation/expiry blocks writes. Same-tab write locking and refresh ordering address an intermittent approval/Start browser race.

Full pytest: **515 passed / 1 baseline historical failure** (58.23 s); final focused GPS/guidance/mission/crew/HTTP: **22 passed**. Ten legacy scripts passed. Chennai simulation audit SUCCESS at 704 s, travel 653 s, zero changes; all signal telemetry remains advisory. Final offline crew/mission/HERE/live browser results are retained in the extended-session evidence; no genuine provider transactions. Historical 24 retained files and manifest still match, 2148 remain missing. No main change, auto-merge, paid request, credit purchase or scheduled-task change. Exact delivery SHA is obtainable from this checkpoint's Git commit; previous remote increment 44bc8c294b0ff961675c4acb626a9db3f1eaa9af was independently fetched and verified.

## Session 2 active checkpoint

Fetched clean fcd0378; published Cloud configuration matches current. IN_PROGRESS: dedicated /citizen, /crew, /hospital and /control workspaces sharing existing DOM/APIs, followed by structured assessment/capability matching and transactional per-mission hospital acceptance. Baseline suite running in /tmp/v5-s2-baseline.log. Keep root shared demonstration compatible; add separate-role browser assertions. No automation changes.

## Session 2 increment 1 — dedicated role workspaces

Added /citizen, /crew, /hospital and /control routes sharing authoritative existing APIs and components. Dedicated views gate privileged panels by actual authenticated role; root retains the shared demonstration. Citizen reporting has a prominent action and five-second private status timeline. Crew has guidance-first layout and shared position editor; hospital shows its scoped identity/status expiry; control retains queues, fleet, approvals, traffic and audit. Poll-driven DOM placement is idempotent to preserve edited position values.

Validation: baseline 515 passed / 1 historical failure; 24 focused HTTP/crew/mission checks passed; complete four-route browser workflow passed both legs, consented emulated GPS/stop, automatic citizen verification timeline, facility identity/expiry and 800/390 px layouts. No page errors, external requests or provider transactions. Next increment: structured assessment/capability matching; draft isolated assessment.py/tests are not part of this verified UI commit and will be validated before publication.

## Session 2 increment 2 — structured TEST assessment

Added validated crew-reported urgency (UNKNOWN/ROUTINE/URGENT/CRITICAL), explicit transport-required flag, required ICU/TRAUMA/OXYGEN/ISOLATION capabilities, bounded logistical flags, server assessment timestamp/source and assessment version ID. Legacy count/ICU/trauma/qualification input retains defaults. Staff can report oxygen/isolation separately from ICU/trauma. The live HospitalAgent suitability adapter filters capacity/capabilities consistently for ranking, confirmation and second-leg routing; no diagnosis or inferred clinical data. No-transport completion requires explicit qualified confirmation and releases the resource without inventing hospital arrival.

Validation: 44 assessment/mission/crew/HERE/second-leg checks passed; four-role browser workflow passed with URGENT + oxygen assessment and matching staff capability, both legs, status polling and 800/390 px layouts. Increment 1 independently verified at f02ca9a005c736671f74d1ceb5b2b7c9ec9c01ba. Next: transactional, expiring mission/facility transport requests and actual facility accept/decline UI; current general accepting status is not per-mission acceptance.

Session 2 increment 3 IN_PROGRESS: new transport.py persists REQUESTED/ACCEPTED/DECLINED/EXPIRED/CANCELLED records scoped to mission/facility/assessment. Facility decisions serialize capacity reservations, expiry and suitability checks; new missions require acceptance before confirmation/navigation. Legacy confirmed records remain readable without inventing acceptance. Added facility inbox, per-request accept/decline and polling; qualified cancellation/reselection permits explicit destination changes from the current position. Acceptance/restart/capacity concurrency and four-session browser tests are running. Do not publish until these and the full regression suite pass apart from the known historical failure.

## Session 2 increment 3 — mission-specific facility acceptance

Implemented persisted TEST REQUESTED/ACCEPTED/DECLINED/EXPIRED/CANCELLED workflow, tied to mission/facility/assessment, with actor/timestamp history. Facility-scoped inbox/accept/decline uses bounded polling. New missions require qualified per-mission acceptance before destination confirmation and hospital navigation; general staff availability alone is insufficient. Requests expire after five minutes; accepted offers expire no later than fresh staff capacity reports. Decisions serialize remaining-capacity reservations across SQLite connections; ranking respects reserved beds. Duplicate pending/accepted requests are idempotent, destination changes require cancellation and qualified reselection, and cancellation/completion releases reservations. Legacy confirmed records remain readable without falsely inventing acceptance. Accepted capacity/capabilities/expiry are revalidated before navigation and arrival; unavailable destinations remain pinned until explicit human reselection from the current position.

Validation: 43 focused transport/assessment/mission/crew/GPS/HTTP/second-leg tests passed; full suite 536 passed / 1 known historical failure (70.84 s). A nondeterministic expiry-history ordering test exposed inbox sorting before expiration updates; inbox now orders the updated timestamps and the test identifies the actual request. Repeated capacity/mission/crew checks passed. Four-role browser completed explicit facility UI acceptance and automatic crew update, both legs and mobile checks. Mission browser passed same-hospital diversion; ten legacy scripts passed; HERE/live regressions passed. Next independent increment: isolated simulation-only signal safety contract and read-back probe; no intervention/controller claim yet.

## Session 2 increment 4 — isolated SUMO safety contract/read-back

Created a separate synthetic three-signal-junction fixture and read-only contract/probe. It validates twelve controlled movements per junction, reviewed symmetric foe mapping, protected-green conflicts, 10 s minimum green, 3 s yellow, 1 s all-red, static program identity and exact TraCI lane/program/state read-back. Proposed single-movement grants are recorded but never actuated. Eight regressions passed; separate actual TraCI probe observed all six normal phases at J1/J2/J3 over 45 s, with zero interventions. Full combined suite: **544 passed / 1 historical failure** (65.35 s). See V5_SIGNAL_PRIORITY_CONTRACT.md for reviewed scope and required next controller tests. This is engineering progress rather than an external Chennai-contract blocker; no green-corridor controller, restoration or matched priority comparison is claimed. Increment 3 independently verified as 5d2ae27777c9512e9328a6b894d79fd54e2c0b4a; increment 2 as bafb194a54cf1299e65a81390e23ef4490b93cf9.

## Session 2 increment 5 — recorded public timeline and state recovery

Added receipt-capability transition projection containing only recorded state/time pairs; legacy/truncated history is explicitly partial. No-transport completion does not fabricate hospital stages. Older general state responses cannot overwrite newer state, complementing mission/inbox ordering guards. Hospital forms hydrate current scoped reports without clobbering unsaved edits and clear private fields/inbox on logout; completed acceptance cards distinguish closed transport from incoming ETA or clinical admission. GPS regression covers replacement sessions, a fresh service/database connection, ordering preservation and explicit stop. The final four-role browser test includes delayed response ordering and hospital edit/logout checks.

Validation: final full pytest **547 passed / 1 historical failure** (66.26 s); focused timeline/GPS/mission/transport/HTTP/crew **35 passed** (16.98 s). Contract suite **8 passed**; separate actual probe observed every normal phase and issued zero interventions. Ten legacy scripts and fresh Chennai simulation/audit passed (SUCCESS 704 s, travel 653 s, zero changes). Final browser results and preserved historical fingerprints are in the session evidence. No genuine provider request, main edit, PR merge, credential publication, credit purchase or automation modification. Signal contract increment independently verified at f0abfbd4c240770bd191373cf4709e1452e677a4. Active corridor controller/restoration/priority comparison and larger Chennai routing are not complete.

## 2 December daily run — active checkpoint

Cloud restored the current published configuration; feature branch clean and independently fetched at 52492500cd304d0d7826103f585a2eaf34261eb0. External change: GitHub reports PR #14 merged/closed on 1 December 2026 at 16:00:47Z, no longer draft. This run did not merge it; do not reopen/retarget/create a duplicate automatically. Continue only on the authorized feature branch and report PR maintenance as blocked. IN_PROGRESS: bounded isolated SUMO controller core with clearance/restoration tests, then actual matched demonstration/telemetry as verification permits. No provider or physical controller access.

## 2 December increment 1 — bounded controller core

Implemented injected-I/O simulation-only state machine with NORMAL, PRIORITY_REQUESTED, CLEARANCE, SIMULATED_PRIORITY_ACTIVE, RESTORING, RESTORED and FAILED_SAFE. It honors observed minimum green, yellow/all-red, exactly one controlled movement and a 10-second grant bound; passage/cancellation/missing vehicle are latched, then cleared safely. A request cannot repeatedly reserve the same junction. Restoration checks program/phase/color/remaining duration; mismatches, non-monotonic/large steps or read failures stop further writes and never claim verified restoration. Eight new controller regressions and the existing eight isolated contract checks pass. Baseline full suite 547 passed / 1 historical failure (65.60 s). Actual adapter/demand runner/matched comparisons remain IN_PROGRESS; no active simulation grant is claimed by this core-only commit. PR14 was externally merged; no PR mutation or replacement is authorized.

2 December increment 2 IN_PROGRESS: added an owned-process SUMO runner, exact runtime mapping/program checks, route-aware SignalAgent advisory mapping, actual outgoing-lane passage, bounded normal/priority matched demand, trip/junction/background metrics, injected failure and vehicle-disappearance cases. Tests exposed SUMO's valid nextSwitch==now boundary; it is accepted without relaxing minimum green or clearance. Twenty-two isolated core/contract/actual-TraCI tests pass. Seed-17 matched result: normal 70 s travel / 20 s near-junction stopped; priority 51 s / 2 s stopped, two interventions and both restored. Background mean time loss increased from about 10.01 to 18.18 s. One synthetic pair is not general Chennai/field performance evidence. Full regression run in progress before publishing; live data mode still has no controller connection or signal endpoint.

## 2 December increment 2 — actual isolated SUMO controller/demo

Implemented an owned-process runner that builds/validates the separate three-junction network, checks runtime controlled links/programs, maps existing SignalAgent advisories to observed ambulance lane/route/next-TLS movements, observes actual outgoing-lane passage and runs a bounded normal/priority matched demand pair. No external TraCI host or physical controller endpoint exists. CLI interventions require both --matched-demo and --enable-simulated-priority; default remains the original read-only probe. Output inside the repository/historical paths is refused. Event telemetry records actual color/program/phase read-back and restoration verification.

Actual SUMO tests cover route change during clearance, injected read-back failure (abort owned simulation; no restoration claim), and disappearance (not passage/success). Twenty-two isolated tests pass. Full suite: **561 passed / 1 historical failure** (75.52 s). Seed 17, identical demand/network: normal 70 s travel / 20 s junction-stopped; priority 51 s / 2 s, two interventions, both read-back restored; all 90 background vehicles arrived in both arms. Background mean time loss rose 10.0101 → 18.1766 s. This one synthetic pair does not establish field/Chennai benefit or zero stops. Real SUMO phase-boundary equality was fixed with its own regression; constraints were not loosened. Next: read-only declared-local simulation replay panel in control center, keeping live mode disconnected from all actuation. PR14 remains externally merged; no replacement or PR edit performed.
