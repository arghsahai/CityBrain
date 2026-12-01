# V5 extended session — 1 December 2026

Three independent implementation increments extend the existing mission lifecycle; the whole V5 showcase is still in progress. The daily automation was not modified or duplicated.

## Delivered

1. **Hospital candidates** (`e79eab4c436864e9181e90eb28e8de61521d8773`): scoped ASSESSED-mission API/UI ranks fresh, staff-reported accepting, sufficiently resourced and reachable facilities using traffic-aware estimates. Qualified destination confirmation is still explicit. Neither candidate ranking nor selection claims clinical admission or mission-specific hospital acceptance.
2. **Journey guidance** (`44bc8c294b0ff961675c4acb626a9db3f1eaa9af`): destination/leg, remaining route distance, estimated time, position provenance, state-appropriate controls, directed-edge off-route detection and scoped reassessment. Approximate maneuvers come from road geometry, not a validated navigation service. Optional speech requires a user click and supported browser; never interact while driving. New route review is explicit.
3. **TEST browser-device sharing** (commit containing this checkpoint): crew consent/session tied to current mission, one-hour expiry, scoped updates and explicit stop. Accuracy must be positive and at most 50 m, source time at most 30 s old / 5 s future, sequence and source time strictly increasing, speed at most 60 m/s. Finite coordinate/region/directed snapping validation is reused. Device fixes are DEVICE_GPS_TEST, including source timestamp/accuracy; manual updates remove device metadata and remain MANUAL_TEST. These bounds are prototype gates, not calibrated ambulance sensor guarantees. Stale device fixes block start/arrival and show lost-signal state. Credential revocation/expiry and mission release prevent updates. Completion/cancellation invalidate associated consent records.

The backend serializes scope/consent/update checks in the same SQLite write transaction. The browser throttles to one update per five seconds, has start/stop/revoke controls and requires a secure context/permission. Directed edge ambiguity is not silently resolved: use the directed-edge field, or a fix may be rejected. Local loopback HTTP is a browser-trusted development context where supported. A remote insecure/public HTTP server is not enabled. The measured device is whichever browser runs the application; Cloud browser geolocation is not automatically the user's physical phone/Mac location. Browser automation uses explicitly emulated fixes and is not field GPS evidence.

An intermittent old mission-browser timeout occurred while approval/refresh requests overlapped. Mission writes now disable conflicting controls until completion; older refresh responses are discarded. The browser assertion now waits for and checks the mission-action HTTP result before checking state. No server safety assertion was removed.

## Validation

- Fetched base 9d41263, clean V5 branch; published Cloud configuration confirmed running/connected and current.
- Baseline: 510 passed / 1 known historical failure (55.76 s).
- Hospital slice: 31 mission/crew/HERE/second-leg checks; then 18 mission/crew/HTTP checks passed; ranked selection browser passed.
- Guidance slice: 20 focused checks; full suite 513 passed / 1 historical failure (52.90 s).
- Device slice: 22 focused checks passed (including consent, scope, ordering, accuracy, speed, expiry, stale navigation gating and manual-source separation). Full suite 515 passed / 1 historical failure (58.23 s). Subsequent source-label changes were checked by the focused suite; later changes only serialize client writes and clarify UI review text, covered by browser checks.
- Ten compatibility scripts passed. Fresh isolated Chennai simulation/audit: SUCCESS at 704 s, dispatch 51 s, travel 653 s, zero route changes, verified P0 and changing signal telemetry. No signal actuation was introduced.
- Crew/device and mission browser walks pass both legs, explicit arrivals, hospital selection, same-hospital diversion, scope/revocation clearing and 800/390 px layouts. Crew walk adds consent/emulated device fix/stop and maneuver/distance/reassess assertions. HERE REPLAY and live Cesium/SVG browser regressions pass with no genuine provider requests. The 390 px crew screenshot was visually inspected; no horizontal overflow.
- Historical baseline remains 2172 expected / 24 present / 2148 missing, zero extras/hash/size mismatches. Frozen manifest payload SHA-256 still `1bf2510c2b84d2f0373f2add1745d606905daa97239f990fbd87dba6ebe8459e`. No extraction, regeneration or suppression. No main change, PR merge, paid request or credit purchase.

Sanitized results are in v5-extended-session-evidence.json. Task-local raw outputs: `/tmp/v5-ext-*`; role credentials were ephemeral and not recorded in evidence. Full suite is deliberately **not green** because authentic historical data remains unavailable.

## Demonstrate

From `/workspace/CityBrain`:

```sh
export PATH="/workspace/CityBrain/venv/bin:$PATH"
venv/bin/python /workspace/citybrain-cloud/browser_test.py tools/check_crew_browser.py --output /tmp/UNUSED-v5-device-demo
venv/bin/python /workspace/citybrain-cloud/browser_test.py tools/check_mission_browser.py --output /tmp/UNUSED-v5-mission-demo
```

Use fresh output directory names. These start/stop disposable servers automatically, use offline inputs and write result.json/screenshots. For manual operation follow V5_MILESTONE_2.md's operator enrollment workflow and reuse a disposable database, then:

```sh
venv/bin/python -m citybrain.live --mode live --database /tmp/UNUSED-v5-demo.sqlite --port 8784
```

Configure the local operator token through the documented private environment workflow; no token value belongs in source, URLs or reports. Sign in as operator to verify/assign and approve exact routes; sign in separately as scoped crew for journey guidance. After assessment choose **Find suitable TEST hospitals**, select a candidate and confirm with qualification. For optional device sharing explicitly consent, start, confirm directed edge if needed, and stop/revoke. A device outside the pilot or with unsuitable accuracy is rejected. HERE remains disabled.

## Remaining

Four roles still share the original long page; dedicated role workspaces and richer guidance UX remain. Current assessment supports count/ICU/trauma only; urgency, transport needs/capability matching and mission-specific hospital acceptance are not yet implemented. Geometry maneuvers are approximate, no field navigation/voice correctness/device hardware matrix is claimed. Broader cross-tab optimistic-conflict recovery, restart/retention GPS scenarios and long-running device permission/timeout coverage remain. No green-corridor or wider OSM import was started; they follow earlier priorities and need safe isolated contracts/coverage validation. The pilot/research references are preserved. Resume at V5_PROGRESS.md's extended-session checkpoint.
