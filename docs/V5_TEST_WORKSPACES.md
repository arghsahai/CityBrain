# CityBrain V5 TEST walkthrough

Updated 6 December 2026. Use the published CityBrain-V5-Cloud checkout and restored venv. All actions are TEST/manual: no real dispatch, clinical admission, validated entrance, field ETA or physical signals. Genuine providers stay disabled. [Current acceptance](V5_ACCEPTANCE.md), [actual report](V5_DAILY_20261206.md), [screenshots](V5_VISUAL_REPORT_20261206.md).

## Start once and sign in privately

```sh
cd /workspace/CityBrain
export PATH="/workspace/CityBrain/venv/bin:$PATH"
venv/bin/python -m citybrain.live.test_launcher --check
venv/bin/python -m citybrain.live.test_launcher
```

The existing launcher creates a disposable database, two available MANUAL_TEST ambulances, a reachable TEST facility with 4 reported beds/ICU/trauma/OXYGEN/ISOLATION, one scoped crew and separate temporary operator/facility credentials. No environment-token setup is needed. The pilot 781 roads remains default; choose an opt-in reviewed4672-road bundle using [routing-profile instructions](V5_ROUTING_PROFILES.md). Ctrl-C stops and deletes only this disposable session. Do not use a different graph with an old database.

Open Control first at `http://127.0.0.1:8784/control`, then `/citizen`, `/crew`, `/hospital` in separate tabs. `/start` has the role guide and full walkthrough. These are loopback URLs, not reachable Cloud previews for your Mac. [Private-access/macOS limitations](V5_TEST_LAUNCHER.md) still apply; no unsupported tunnel or public deployment is configured. No persistent server is left running by automated checks.

Open the printed PRIVATE-TEST-access.json path in a private editor, never cat/paste it into logs/chat/URLs/screenshots. Use operator.token only in Control, crew.token in Crew (TEST-1), hospital.token only in Hospital (the exact seeded facility name is in that private file). Citizen reporting needs no credential. The Sign in form becomes compact after success; Switch TEST account reveals it again. Sign out is always outside that disclosure. No role link grants permission. Decline browser password saving. Credentials are cleared on reload/logout and scoped crew expires in 12 hours; restart the launcher for fresh credentials. No actual credential value is in this guide.

## Complete shared-state demonstration

1. Control: sign in and inspect the seeded available resources. Hospital: sign in, inspect fresh capacity/capabilities. Refresh the facility report if it expires; only explicit staff reports count.
2. Citizen: choose a pin on a retained routable road; the private access file's demonstration.incident_coordinates/incident_edge give the repeatable seeded incident. Confirm location, choose TEST incident type and submit. Optional Use my location asks consent once, does not report automatically, and may be outside coverage. Edits clear confirmation. Keep the received private receipt privately.
3. Control: select the report, verify, request resource recommendations, select TEST-1 and explicitly assign. Selection only focuses its actual map position; assignment transactionally rechecks availability. TEST-2 is a comparison resource and has no seeded crew session.
4. Crew: refresh/receive TEST-1 assignment and request the incident route. If directed matching is ambiguous, inspect actual highlighted candidates, choose one for explicit retry, then retry manually. Control reviews and approves the exact current recommendation; crew explicitly starts navigation.
5. Inspect approximate next maneuver, estimated time/distance, destination, active route, position/provenance and traffic state. Fit route frames it; Recenter uses actual current TEST position, never invented GPS. Polling keeps the camera stable. Device sharing is optional explicit consent; stop is always available. These directions are geometry-derived TEST guidance, not field validated.
6. While parked, choose Manual TEST position, select a point along the approved route on the map or use its actual directed road/coordinates in the expandable recovery editor, then Update TEST mission position. Use the seeded incident point for first arrival. If direction is ambiguous, use the explicit candidate recovery. Forward progress retains exact approval; deviation may require review. At the road-level destination, check explicit arrival confirmation and confirm arrival; ETA never proves it. Persistent mission history/route evidence retains exact approved endpoint geometry for advanced recovery.
7. Crew: enter non-identifying qualified TEST assessment (for the default exercise,2 patients, transport required, OXYGEN). Save, rank fresh suitable hospitals, select the seeded reachable facility and request an individual transport.
8. Hospital: inspect that request's requirements and estimated-ETA provenance, attest TEST qualification and explicitly accept. General accepting status is not individual acceptance. Verify reserved capacity and incoming→accepted/history. Acceptance is never clinical admission.
9. Crew: refresh accepted request, confirm destination, request the hospital leg from current position. Control reviews/approves exact route; crew starts. Use the same controlled disruption and explicit reapproval below. Progress manually along the approved route to its actual final endpoint, explicitly confirm hospital arrival and complete. Verify fleet available, reservation released and citizen completion timeline.
10. Check status/Enter only reads the private receipt; Forget clears this tab, and role changes/leaving also clear it. Restore only with your privately retained copy. A lost submission response stays unknown; do not invent its receipt or assume success/failure. Reconnect, refresh authoritative state and explicitly acknowledge uncertain outcomes before any new write. No automatic replay. Newer unsent citizen/facility edits are labelled and are not silently submitted by an older success.
11. Ctrl-C in the launch terminal deletes the disposable TEST session. Restart for a fresh scenario. Never delete original research or bypass a graph/store mismatch by editing metadata.

## Controlled offline traffic disruption

Control → selected mission → route review → Controlled offline disruption. Choose an actual upcoming road, apply Closed (CLOSURE), refresh and inspect a genuinely changed connected alternative or explicit unavailability. Crew cannot confirm arrival on a pending changed route. Control approves the exact replacement before continuing; confirmed hospital stays fixed. Choose the active TEST closure and Reopened (REOPEN), reassess and review again. Repeat on both legs. Not every road has an alternative. All observations remain SYNTHETIC_TEST and genuine HERE stays disabled.

## Separate saved SUMO exercise

```sh
# Use a genuinely unused output outside the repository.
venv/bin/python -m citybrain.signal_priority --matched-demo --enable-simulated-priority --output /tmp/UNUSED-v5-priority-demo
venv/bin/python -m citybrain.live.test_launcher --signal-demo-recording /tmp/UNUSED-v5-priority-demo/comparison.json
```

Control → Simulation plays actual saved synthetic three-junction SUMO recordings; choose normal/priority, scrub/play/pause and inspect signals/reasons/read-back/restoration. It is separate from Chennai geography and cannot control SUMO/physical signals from the browser. The matched example is70→51s ambulance travel, with background mean loss10.01→19.38s; no universal benefit/zero-stop claim. Cancellation/failure recordings are diagnostic, not valid comparisons. Original research is never regenerated.

## Automated evidence and advanced setup

Cloud adapter: `venv/bin/python /workspace/citybrain-cloud/browser_test.py tools/check_showcase_browser.py --output /tmp/UNUSED-v5-showcase`. Add `--quick` only to skip repetitive captures; add the profile/bundle flags for expanded. Each checker owns/closes its fresh local service, blocks external browser requests and excludes credentials from evidence. The full pytest suite still includes the disclosed frozen historical failure. See V5_DAILY_20261206.md for the actual command matrix, not assumed test counts. Advanced manually provisioned persistent sessions remain documented in V4_LIVE_DATA_SETUP.md; they are unnecessary for this launcher walkthrough.


For a new faculty/user session, follow V5_FACULTY_DEMO.md for a concise17-step expected-results script, minimal Mac setup link, portable saved SUMO command, recovery and an explicitly saved offline screenshot backup. Physical-device install/GPS/access remains pending under V5_DEVICE_ACCEPTANCE.md. Current independent verification: V5_RELEASE_QA_20261206.md.
