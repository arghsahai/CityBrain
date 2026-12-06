# CityBrain V5 faculty demonstration

University **TEST** showcase only. No real dispatch, clinical admission, field navigation, genuine HERE requests or physical signal control. This is a practical running-app script, plus an explicitly saved backup. Current release QA: [V5_RELEASE_QA_20261206.md](V5_RELEASE_QA_20261206.md).

## Prepare once

Follow the native-Python Mac instructions in [V5_TEST_LAUNCHER.md](V5_TEST_LAUNCHER.md): unused clone, authorized feature branch, `.venv`, `pip install -r requirements-live.txt`. Cloud/Linux clean-install execution is verified; actual Mac/Safari execution is still untested. Default781-road pilot needs no import or simulation binaries. Keep the normal launch terminal running. Refresh facility status if the rehearsal exceeds its 15-minute freshness window.

From that checkout/activated venv, one existing launcher provides the live four-role TEST app **and the packaged actual saved SUMO replay**:

```sh
python -m citybrain.live.test_launcher --check
python -m citybrain.live.test_launcher --signal-demo-recording docs/v5-release-qa-20261206/sumo-matched-recording.json
```

The saved recording requires no SUMO/TraCI installation or runtime provider connection. It is copied byte-for-byte from an actual owned synthetic matched recording; [hash/source/metrics](v5-release-qa-20261206/sumo-recording-provenance.json). Its adapter deliberately reports DECLARED_LOCAL_SIMULATION_REPLAY/provenance_verified=false; never call it live authenticated telemetry. Generating a **new** owned recording instead requires SUMO 1.27.1+netconvert+TraCI and the paired flags documented in V5_TEST_WORKSPACES.md; never regenerate original historical trials.

Open Control first at `http://127.0.0.1:8784/control`, then `/citizen`, `/crew`, `/hospital` in separate tabs; `/start` is the public role guide. Open the printed private 0600 access JSON in a private editor, copy the matching token into each staff workspace and close/minimize the file before projecting. Citizen needs none. Keep the citizen receipt privately; never project/paste tokens or receipt keys. Workspace links grant no authority. These URLs work only on the computer running the launcher, not remotely from Cloud or another phone.

## Ten-to-fifteen-minute running-app script

| Step / role | Presenter action | Expected observable result |
| --- | --- | --- |
|1 Citizen | Select the supplied demonstration location on a routable road; confirm and submit a TEST road collision | One recorded report/private receipt; no emergency service contacted |
|2 Control | Select the report and Verify | Shared mission VERIFIED; no ambulance assigned yet |
|3 Control | Rank available resources | Readable reachable TEST-1/TEST-2 cards with actual estimated time/distance/source; select only focuses actual position |
|4 Control | Explicitly assign TEST-1 (its crew is seeded) | Mission ASSIGNED; selected resource reserved transactionally |
|5 Crew | Refresh/receive assignment and request incident route | Current mission and route recommendation; review required, arrival locked |
|6 Control then Crew | Review/approve exact route; explicitly Start | EN_ROUTE_TO_INCIDENT, active route and approximate navigation HUD; ETA is an estimate |
|7 Control | Current journey → Controlled offline disruption → close an upcoming route road | Actual geometry changes to a legal alternative or truthful UNAVAILABLE; no invented observation |
|8 Control | Review/approve replacement; reopen/review if desired | New exact approval required; old ID cannot authorize changed geometry |
|9 Crew | While parked, use Manual TEST position along actual approved geometry, then its exact incident endpoint; explicitly confirm arrival | Approved forward progress retained; AT_INCIDENT only after explicit/proximity/revalidation checks |
|10 Crew | Enter qualified non-identifying assessment:2 patients, transport required, OXYGEN | ASSESSED; no patient identity or automated diagnosis |
|11 Crew | Rank fresh suitable facilities, select the seeded reachable hospital, send transport request | Individual REQUESTED record; general availability alone is not acceptance |
|12 Hospital | Review request/needs/capacity, attest TEST qualification and Accept | Accepted individual transport and2 reserved TEST beds; not clinical admission |
|13 Crew | Refresh acceptance, confirm that hospital | HOSPITAL_CONFIRMED; destination is fixed until explicit qualified reselection |
|14 Crew / Control | Request hospital leg from current position; approve exact route; Start | EN_ROUTE_TO_HOSPITAL; remaining distance/estimated ETA/provenance |
|15 Control / Crew | Repeat closure/reopening and exact review on second leg | Connected changed route or explicit unavailable state; confirmed hospital preserved |
|16 Crew | Progress manually to the actual approved final endpoint and explicitly confirm arrival | COMPLETED; do not infer arrival from ETA or disappearing marker |
|17 All roles | Inspect completion/history/reservations and private citizen lookup | Ambulance released, reserved capacity released, citizen gets only recorded status/times |

For exact field locations/manual endpoint recovery, use [the complete existing walkthrough](V5_TEST_WORKSPACES.md). Use the actual final coordinates/directed edge in approved route evidence when deterministic manual entry is needed; never invent GPS motion. If ambiguity appears, inspect the actual highlighted candidate and choose it for an **explicit retry**. Crew recovery now correctly says Choose the intended TEST road; mission heading stays Current TEST mission. Use controls only while parked/non-driving.

An arbitrary closure may remove the only legal route. Reopen it and review; choose another actual upcoming internal road if demonstrating an alternative. Do not force success or silently replace a hospital. No new mission or route is submitted just by selecting a road/resource.

## Separate two-minute green-corridor recording

Control → Simulation. Clearly announce **saved synthetic three-junction SUMO samples, not the Chennai map or live signals**. Compare normal/priority, scrub/play/pause and inspect actual ambulance positions, clearance, grants, passage and restoration read-back. This matched seed 17 record shows70 s→51 s ambulance travel and background mean time loss10.01 s→19.38 s (90/90 background vehicles complete in both arms). Explain the trade-off and one-fixture limitation; there is no universal/zero-stop guarantee. Cancellation and failed read-back diagnostics are separately covered in repository evidence, not a valid matched performance claim.

## Recovery and shutdown

- Keep four separate tabs; changing workspace reloads that tab and staff must sign in again. Citizen receipt recovery requires the privately retained copy.
- Invalid credentials: use the matching **current** private file, not tokens from a previous launcher. Never project its contents.
- Expired facility/request: staff report freshness and individual acceptance must be refreshed/re-requested explicitly; no automatic admission.
- Unknown write outcome: reconnect, refresh authoritative state and acknowledge it before a new explicit action. Never repeat blindly or assume success/failure.
- Location outside coverage: correctly rejected; use the supplied manual Chennai TEST pin. Do not drive physically to demonstrate it.
- Stop with Ctrl-C. Verify the launch terminal reports cleanup; disposable data/credentials are removed. A new run uses fresh credentials. Never delete research directories to reset a demo.

## Backup when connectivity or installation fails

Open [faculty-backup.html](v5-release-qa-20261206/faculty-backup.html) locally. It embeds only sanitized **actual application screenshots**, has no external resources/scripts, credentials, APIs or submissions, and is explicitly labelled a saved presentation. This demonstrates implemented views when the running app is unavailable; it does **not** prove a live shared-state workflow, native install or real signal control. File opening on macOS remains untested; the HTML was rendered with all network requests blocked in Cloud Chromium. The Markdown guides and PNGs also remain available in the clone for a local viewer. Use the packaged JSON with the launcher for actual interactive saved replay whenever Python setup works.
