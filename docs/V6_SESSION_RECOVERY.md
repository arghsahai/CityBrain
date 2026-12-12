# M1 disposable-session recovery review

**M1-RECOVERY-001: fixed and regression-verified. M2 remains NOT AUTHORIZED.** This increment starts at `1355b3e9ee55eb39ac066d7e6d5ec04f1996a798`; its source is the containing fix commit. It improves the existing M1 journey, without implementing injury extraction, hospital coordination or signal priority.

## Reproduced failure and correction

The Cloud's previous launcher/SUMO processes and port8786 listener were absent. The current PID1 start was later than the retained server startup log, which contains no traceback or shutdown record. This is consistent with a restarted runtime; the exact termination cause and the reported preview480 are not established. Existing temporary files were preserved. A new disposable session was started using the existing launcher.

An independent actual-SUMO reproduction found a product defect: an existing tab with a high event version ignored lower-version snapshots after replacement of the server/database. It continued to display “Disconnected · actions paused” despite a healthy replacement. A test-only old event-history fixture raised the version; no vehicle positions or arrivals were fabricated. The new browser regression failed before the fix because the recovery action never appeared.

Each disposable session now has a stable identity. Version ordering applies within that identity. When an established tab detects a replacement, it clears the previous report, pin, route and mission view, fences old asynchronous work, closes its stream and requires **Open fresh TEST session**. No action is replayed and the previous mission is not restored. Mutations must carry the current session identity; missing/stale identities receive409 before mutation. This identity is a context fence, not authentication. Loopback, Host/Origin and JSON guards remain required.

The regression commits a report on the old server and holds its success response, replaces the actual server/SUMO on the same port, verifies the recovery screen and rejects a stale-session POST, then releases the old success. It cannot repopulate the screen or create a new mission. Only an explicit reload followed by a new user report creates a mission on the fresh server.

## Inspected rendered evidence

Actual390×844 Chromium screenshots, inspected individually. The recovery explanation and touch action fit without clipping; the old incident marker/report is absent. The fresh screen returns to location selection with TEST/emergency guidance visible. These are implementation screenshots, not mockups or proof of personal Mac/Cloud-preview acceptance.

| Before: healthy replacement ignored | After: explicit recovery | After explicit reopening |
| --- | --- | --- |
| ![Old tab remains disconnected](v6-session-recovery/before.png) | ![Replacement session recovery](v6-session-recovery/recovery.png) | ![Fresh location selection](v6-session-recovery/fresh-session.png) |

## Actual verification

- Focused V6 pytest: **18 passed**,5.95s.
- Full pytest: **717 passed,1 failed**,167.13s. The failure is `tests/test_chennai.py::test_historical_integrity`. Independent read-only audit confirms2172expected/24present/2148missing, zeroextra/hash/size differences. The previous604archive-path matches/1544notfound partition remains a documented baseline, not a newly restored archive. No validator/manifest changes, skip/xfail or evidence regeneration/extraction.
- New actual-SUMO replacement regression: PASS; stale writes rejected, old committed response ignored, explicit recovery required, no replay, no page errors/external requests. [Result](v6-session-recovery/restart-result.json).
- Existing five V6 browser scenarios: **5/5 passed**; actual route read-back, measured movement/arrival, shared state, gestures, lost-response acknowledgment, timeout/fallback, privacy and terminal failure. Zero page errors/external requests. [Results](v6-session-recovery/browser-results.json).
- Ten original legacy compatibility scripts: **10/10 exit0**. [Results](v6-session-recovery/legacy.json).
- Rebuilt source ZIP: extracted into a path containing spaces, fresh dependencies, default×1 actual SUMO citizen/crew journey, confirmed arrival and clean shutdown: PASS on **Linux**. Its honest precommit manifest records starting1355b3e plus uncommitted changes; final download is built from the clean containing commit and compared against these tested runtime hashes. Native Mac/default-browser behavior remains untested. [Result](v6-session-recovery/bundle-result.json).

Commands: `python -m pytest -q`; `python -m pytest -q tests/v6`; `PYTHONPATH=. python tools/check_v6_restart_browser.py --output NEW_DIR`; `PYTHONPATH=. python tools/check_v6_browser.py --output NEW_DIR`; `python tools/build_v6_test_bundle.py --output /outside/repo/NEW.zip`; `python tools/check_v6_bundle.py --bundle ZIP --output NEW_DIR`. Use the restored venv per AGENTS.md. [Historical summary](v6-session-recovery/integrity.json) and [pytest summary](v6-session-recovery/pytest-summary.txt).

## Access and next checkpoint

The updated launcher is left running on loopback only, with four internal HTTP200 routes, advancing actual SSE clock and403 Host/Origin guards. [Service probe](v6-session-recovery/cloud-service.json). This is disposable Cloud runtime state, not persistent hosting or a user-accessible private URL.

One newly offered shared-browser startup was attempted this run and failed with `the gaas-browser node_repl sandbox cannot be disabled`. No tab or personal preview opened. No supported HTTP portal/forwarding tool is advertised. No unsupported tunnel, public server, weakened guard or exact480 diagnosis is claimed. Cloud saved configuration and both automations are unchanged.

For personal testing, download the clean source ZIP from the completion report and follow [Mac setup and journey](V6_LOCAL_TEST.md): native Python3.12, Apple Silicon/macOS14+, extract, run `bash Start-CityBrain-V6.command`, keep Terminal open, Citizen→report, Crew→accept/navigate→actual arrival→confirm. Local routes are `/citizen`, `/crew`, `/control` and `/hospital` on127.0.0.1:8786; Control is read-only and Hospital remains a future-gate page. No credentials are needed in this explicit local TEST mode. Ctrl-C removes only owned disposable state.

**Stop after this verified M1 fix.** Obtain actual personal test feedback and explicit approval/revision of [M2 plan](V6_M2_PLAN.md). Do not infer approval from scheduled execution or passing tests. Routing remains the retained781-edge pilot; no new providers, wider coverage, clinical behavior or simulated/physical priority was added.
