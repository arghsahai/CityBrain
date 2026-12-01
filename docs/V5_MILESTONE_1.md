# V5 milestone 1 — unified TEST emergency mission

Parent: feature/citybrain-v42-here-traffic at 422c31ada8010fd50deb7e9b5f6cf4c7b32ce532 (Draft PR #13). Dedicated branch: feature/citybrain-v5-showcase. No PR is merged and main is untouched.

## Implemented

Persistent SQLite mission and TEST fleet records share the existing Store, incident, hospital and traffic state. Explicit state guards implement REPORTED → VERIFIED → ASSIGNED → EN_ROUTE_TO_INCIDENT → AT_INCIDENT → ASSESSED → HOSPITAL_CONFIRMED → EN_ROUTE_TO_HOSPITAL → COMPLETED, with cancellation before terminal state. History and explicit arrival confirmations persist. No ETA implies arrival.

The local operator registers multiple TEST-* ambulances with MANUAL_TEST road-matched positions. Ranking excludes unavailable/assigned/unreachable resources and reports traffic-aware estimated ETA and its provenance. Assignment rechecks availability inside BEGIN IMMEDIATE, serializing competing SQLite writers. Completion/cancellation releases the resource. The assigned ambulance is eligible only within its owning mission's engine; it remains unavailable to fleet selection.

Crew assessment accepts only patient_count, icu, trauma and a qualified-person attestation. It rejects identifiers and unstructured diagnosis fields. Hospital confirmation requires a qualified attestation, fresh accepting status, sufficient reported beds and required services. Both route initiation and reassessment preserve the selected hospital and its suitability checks. Unavailable/expired hospitals produce UNAVAILABLE; they are never silently swapped.

The second-leg regression was reproduced on the parent: after moving away from the incident, position reassessment returned UNAVAILABLE. A new regression fails on that parent and passes here. Initiation still checks explicit arrival and proximity; a server-owned transport context then permits reassessment from later positions toward the same hospital. The context persists with the mission. A tiny fraction tolerance avoids falsely treating a projected road endpoint as behind itself due to numerical roundoff.

The existing dashboard includes citizen receipt lookup and a mobile-responsive control-center/driver TEST mission panel. Both use the same server records. Citizen receipts are unguessable capabilities exposing only status, TEST flag and update time. Mission/fleet controls require the existing local operator credential. The driver view currently shares that local operator role; production driver identity and assignment-scoped credentials are future work. Qualified attestations are prototype declarations, not institutional credential verification.

## Run locally

From repository root, configure a temporary local operator token without printing it:

```sh
export CITYBRAIN_OPERATOR_TOKEN="$(venv/bin/python -c 'import secrets;print(secrets.token_urlsafe(32))')"
V5_ROOT="$(mktemp -d /tmp/citybrain-v5.XXXXXX)"
venv/bin/python -m citybrain.live --mode live --database "$V5_ROOT/state.sqlite" --port 8784
```

Open http://127.0.0.1:8784/?fallback=1. Sign in using the token through your local secret-handling workflow; do not place it in URLs or source. HERE requests remain disabled. The database must be reused to demonstrate restart persistence. Ctrl-C stops the server; restarting with the same database retains missions/fleet/confirmations. Session credentials stay in process/tab memory.

Citizen: submit a confirmed TEST incident and retain its mission receipt. Operator: Refresh missions → Verify mission. Register TEST ambulances using the coordinate fields and a directed position edge; set the separate incident edge if ambiguous. Rank and explicitly assign a reachable available ambulance. Recommend → approve exact route → start TEST leg. Manually update coordinates/edge to the road-level destination, check explicit arrival, then Confirm arrival. Enter structured crew assessment and qualified attestation. A separately scoped hospital credential uses the existing hospital portal to enter test accepting/beds/service data. Confirm that hospital ID, recommend/approve/start the second leg. Position updates and traffic changes reassess it without returning to incident proximity. At the final road-level destination, explicitly confirm arrival to complete. None of these actions dispatches or tracks a real ambulance.

## Reproducible offline browser demonstration

Optional dependencies: playwright and installed Chrome. Some environments need PLAYWRIGHT_NODEJS_PATH pointing to an installed Node executable if Playwright's bundled node is absent.

```sh
V5_QA="$(mktemp -d /tmp/citybrain-v5-browser.XXXXXX)"
PLAYWRIGHT_NODEJS_PATH="$(command -v node)" venv/bin/python tools/check_mission_browser.py --output "$V5_QA/check"
```

The script starts/stops its own disposable loopback server and ephemeral role credentials, blocks external browser requests, and executes citizen report/status → verification → two TEST ambulances/ranking → assignment → first route/approval/start → manual arrival → assessment → facility-scoped test status → hospital confirmation → second route/approval/start → position progression away from incident → synthetic closure/diversion to the same hospital → explicit completion. It checks 800/390 px layouts and records screenshots/result.json. No provider requests occur.

## Actual validation (1 December 2026)

- Untouched parent checkout: **499 passed in 39.20 s**. Initial sandbox-only socket failures were environment failures; a clean isolated clone with retained evidence and socket permissions passed.
- Parent second-leg regression: **1 failed**, demonstrating the reported defect. Fixed regression passes.
- Full V5 suite: **506 passed in 39.36 s** on final implementation `9c313bd15ed8f8ec7148929c2d0f834d417b6726`. Earlier milestone runs passed 506 in 41.60/42.63 s; no test-count matching edits.
- All ten root-level legacy scripts passed.
- Historical validator: **2172 expected/actual**, zero missing, extra, hash or size differences. No official trials regenerated.
- Browser walkthrough completed with a hospital-leg traffic diversion, same hospital retained, explicit completion, zero page errors and zero provider requests. Mobile screenshots inspected; no horizontal overflow at 800/390 px.
- Python/JavaScript syntax and diff checks passed.

Tests cover persistent recovery via a second database connection; terminal/invalid transitions; duplicate assignment; reachable ranking; arrival and structured-assessment requirements; public/privileged authorization; hospital expiry; both legs; post-incident second-leg movement; cancellation and completion. Existing full regressions cover original traffic and SUMO behavior. No original Core/agent/planner/executor/network/research file changed.

## Files changed

- citybrain/live/missions.py — persistent model, fleet, transitions, routing and confirmations.
- citybrain/live/service.py — initiation versus ongoing hospital-leg context and patient-count suitability.
- citybrain/live/graph.py — same-road endpoint reprojection tolerance.
- citybrain/live/server.py — shared mission/fleet APIs, citizen receipt projection, JS asset.
- dashboard/live/index.html, app.js, missions.js, styles.css — shared citizen/control/driver UI and mobile/privacy behavior.
- tests/test_missions.py, tests/test_live_second_leg.py, tests/test_live_http.py — mission, defect and authorization regressions.
- tools/check_mission_browser.py — offline full-lifecycle browser demo.
- docs/V5_MILESTONE_1.md and docs/v5-milestone1-evidence.json — actual validation and operating limits.

## Limits and next milestone

Update: scoped crew credentials and authenticated TEST fleet participation are now implemented in [milestone 2](V5_MILESTONE_2.md). The original milestone 1 validation describes its workstation; [fresh Cloud verification](V5_CLOUD_VERIFICATION.md) records the restored checkout's missing historical evidence.

All incidents and resources are TEST. Positions are MANUAL_TEST, never GPS. Hospital endpoints are roads, not validated entrances. Estimated times are not clinical or real-world validation. Existing record retention is 24 hours on activity; this is bounded local demonstration persistence, not long-term clinical storage. One local operator role currently serves driver/crew controls; add scoped crew identities and authenticated fleet participation next. No automated diagnosis, genuine HERE request, real dispatch or physical signal control is introduced. Further work: richer driver guidance, task-scoped identity, concurrent-operator UX, broader browser/hardware checks, clinical/facility partnerships and authorized external integration.

Draft PR: https://github.com/arghsahai/CityBrain/pull/14 (parent V4.2; never merged by this task). Final arrival confirmations also revalidate current route/hospital suitability before writing completion.
