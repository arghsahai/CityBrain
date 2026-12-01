# V5 extended development session 2 — 1 December 2026

Fetched base `fcd0378c1fd5116e39878f4dda839f55c19f7b35` was clean and matched origin. CityBrain-V5-Cloud restored the current published configuration. All work stayed on the V5 feature branch and the existing Draft PR #14. The daily automation was neither modified nor duplicated.

## Implemented increments

1. **Dedicated connected workspaces — f02ca9a005c736671f74d1ceb5b2b7c9ec9c01ba.** `/citizen`, `/crew`, `/hospital` and `/control` reuse the real API/store/maps and share authoritative mission data. Citizen has prominent TEST reporting and receipt status; crew has guidance-first layout and a shared position editor; hospital shows only its scoped facility identity/report expiry plus its requests; control retains queues, fleet, rankings, routes, traffic and audit. Privileged panels require the actual authenticated role; the route does not select authority. Root retains the compatibility demonstration. DOM relocation is idempotent to preserve edited coordinates during polling.
2. **Structured human TEST assessment — bafb194a54cf1299e65a81390e23ef4490b93cf9.** Added urgency, transport-required, ICU/trauma/oxygen/isolation requirements, bounded logistical flags, server timestamp/source and assessment ID. Existing count/ICU/trauma/qualification input defaults remain valid. Staff explicitly report additional capabilities. The existing HospitalAgent decision pipeline's live suitability adapter applies capabilities/capacity during ranking, confirmation and routing; no original teammate agent was changed. Urgency is a human report, not automated triage/diagnosis. No-transport completion is separately qualified/confirmed and releases the ambulance without inventing hospital arrival.
3. **Mission-specific hospital acceptance — 5d2ae27777c9512e9328a6b894d79fd54e2c0b4a.** Added REQUESTED/ACCEPTED/DECLINED/EXPIRED/CANCELLED records bound to mission, facility and assessment. Staff have an automatically updated inbox with qualified accept/decline, history and estimated ETA provenance. Crew sees decisions automatically, then explicitly confirms the accepted destination. New missions require acceptance before confirming/starting/arriving at the hospital; general availability is insufficient. Requests expire after 300 s, accepted offers no later than 900 s or the staff report expiry. SQLite transactions reserve TEST capacity across competing connections. Duplicate active requests are idempotent; cancellation/reselection is explicit, preserves the incident arrival and permits routing from the current transport position. Expired/unsuitable accepted destinations become UNAVAILABLE and are never silently replaced. Legacy confirmed records remain readable under their old contract, with no invented acceptance record or clinical admission claim.
4. **Isolated SUMO safety contract/probe — f0abfbd4c240770bd191373cf4709e1452e677a4.** Added a separate synthetic three-junction network source, reviewed movement/foe/phase timing validator and real TraCI normal-program read-back. All 36 controlled movements and six phase indices at each junction were observed. Proposed single-movement grants are recorded, never actuated. See V5_SIGNAL_PRIORITY_CONTRACT.md for review evidence and the required next controller increment. This advances engineering rather than waiting indefinitely on Chennai contracts; it is not an active green corridor or a matched priority comparison.
5. **Recorded citizen timeline and shared-state recovery — commit containing this checkpoint.** A new minimal receipt-capability timeline exposes only recorded state/time transitions. No-transport completion no longer implies unvisited hospital stages. Older histories are marked partial instead of reconstructed. General state refreshes, mission refreshes and hospital inbox refreshes reject older responses. Facility forms hydrate current reported values while preserving unsaved edits, clear on logout, and show completed transports as closed rather than incoming ETA. GPS tests verify replacement sessions, cross-connection service recovery, monotonic ordering and explicit stop while preserving consent and source labels.

## Validation and limits

Baseline full pytest: **515 passed / 1 historical failure** (57.00 s). Workspace-focused checks: 24 passed. Assessment/route/HERE checks: 44 passed. Transport/assessment/GPS/HTTP/second-leg checks: 43 passed; capacity/mission repeats passed. Initial full acceptance run found an expiry-history ordering issue; inbox ordering now follows timestamps after expiry updates, and assertions identify the actual request. Repeat full acceptance suite: 536 passed / 1 historical failure (70.84 s). Contract tests: 8 passed (2.61 s); combined suite before timeline: 544 passed / 1 historical failure (65.35 s). Final results are in v5-session2-evidence.json and V5_PROGRESS.md; counts above describe actual intermediate revisions.

Four-route browser checks exercise separate operator, crew, hospital and citizen sessions with actual shared records, URGENT/oxygen assessment, facility UI acceptance, automatic crew/citizen updates, both journey legs, emulated GPS/stop and revocation clearing. 800/390 px layouts and screenshots are checked. A controlled delayed-response check verifies that an older state fetch cannot replace a later one. Mission browser checks same-hospital diversion/reapproval/completion. HERE REPLAY and live Cesium/SVG checks remain offline. Browser device fixes are explicitly emulated, not field GPS evidence; speech output/hardware navigation are not certified.

Ten legacy compatibility scripts passed. A fresh, separate Chennai simulation/audit reached SUCCESS at 704 s (dispatch 51 s, travel 653 s, zero route changes). Original networks/research results were not regenerated or modified. The independent signal-contract CLI ran 45 simulation seconds, observed every normal phase at J1/J2/J3 and issued zero signal interventions. There is no active controller/restoration test/performance comparison yet.

The historical baseline remains 2172 expected / 24 retained / 2148 missing, zero extra/hash/size changes. The frozen manifest and validator remain unchanged and failing; no extraction/regeneration/suppression. No main modification, PR merge, force push, credential exposure, genuine provider request, credit purchase or public insecure-server exposure.

## Demonstrate

From `/workspace/CityBrain` with the restored venv:

```sh
export PATH="/workspace/CityBrain/venv/bin:$PATH"
venv/bin/python /workspace/citybrain-cloud/browser_test.py tools/check_crew_browser.py --output /tmp/UNUSED-v5-four-role-demo
venv/bin/python /workspace/citybrain-cloud/browser_test.py tools/check_mission_browser.py --output /tmp/UNUSED-v5-acceptance-demo
venv/bin/python -m citybrain.signal_priority --output /tmp/UNUSED-v5-signal-contract
```

Choose fresh output directories. The browser scripts start/stop disposable loopback services and ephemeral credentials, produce screenshots/result.json and make no genuine provider requests. The contract command builds a new network in its output directory and writes `contract-probe.json`; it does not intervene.

For manual role workflows use the private operator/facility credential setup in V4_LIVE_DATA_SETUP.md and crew enrollment in V5_MILESTONE_2.md, then:

```sh
venv/bin/python -m citybrain.live --mode live --database /tmp/UNUSED-v5-session2.sqlite --port 8784
```

Open `/citizen`, `/control`, `/crew` and `/hospital` on that loopback service in separate role sessions. Configure the facility credential for the intended existing hospital. Verify/assign, request/approve/start the incident leg, enter manual TEST positions or explicitly consent to device sharing, confirm arrival, submit assessment, rank/select a facility and send a TEST transport request. Authorized hospital staff update fresh suitable capabilities/capacity and accept the individual request. Crew sees acceptance, explicitly confirms the hospital, requests the hospital route and starts after operator approval. Traffic/position changes reassess the same destination. Explicit arrival completes the mission. Revocation and lost signal must not become successful arrival.

## Remaining / next checkpoint

The full showcase is **not complete**. Next priority is the simulation-only bounded controller on the validated isolated fixture: safe approach/movement mapping, elapsed minimum-green handling, yellow/all-red, bounded single-movement priority, route cancellation, passage/timeout/failure handling and verified restoration. Then add matched normal/priority demand metrics and real SIMULATED telemetry in control center; never imply the saved normal probe is an active controller. Keep it disconnected from real signals and original Chennai execution.

Also expand browser permission-denial/reload/lost-signal/network-recovery and cross-tab operator conflict coverage, role UX/accessibility/hardware checks and acceptance retention/migration scenarios. Existing 781-edge pilot routing is unchanged; larger Chennai graph import/turn/access/connectivity/performance validation remains pending and cannot be inferred from city map display. Genuine traffic access, partner fleet/institutional/clinical/entrance/field ETA validation remain externally gated. Isolated signal contract/controller development itself is now an authorized engineering task, not an external blocker.
