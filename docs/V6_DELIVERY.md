# CityBrain V6 · Private university TEST showcase

**Runtime revision** `16bad6592212d9255b12daa19499583353d20414`. Later commits add a conflict check and documentation without changing runtime files. Rebuild from the runtime revision for the identical source manifest and ZIP checksum. No live services, clinical decisions or physical control. Personal evaluation, native Apple Silicon execution and an owner-accessible Cloud preview remain open.

## Package and scope

`CityBrain-V6-TEST-16bad65.zip` is a private runtime source package. It contains the four interfaces, Python application, retained road network, local launch instructions and dependency versions. The tests, comparisons and research documentation are separate. The [112-file manifest](v6-release-20261219/manifest.json) and [SHA-256](v6-release-20261219/CityBrain-V6-TEST-16bad65.zip.sha256) identify the exact source. The ZIP is 459,851 bytes. To check it on macOS, run `shasum -a 256 CityBrain-V6-TEST-16bad65.zip` and compare with the checksum file.

From the repository at the release revision, build and verify using new paths outside the checkout.

```bash
python tools/build_v6_test_bundle.py --output /tmp/CityBrain-V6-TEST-16bad65.zip
python tools/check_v6_bundle.py --bundle /tmp/CityBrain-V6-TEST-16bad65.zip --output /tmp/new-extraction
```

[Fresh extraction and execution](v6-release-20261219/package.json) passed in a new Linux directory containing spaces. A fresh installation ran the default ×1 journey through [hospital navigation](v6-release-20261219/extracted-hospital-leg.png) and [handover](v6-release-20261219/extracted-handover.png) with no page errors and clean shutdown. Browser auto-opening was disabled for this automated check. The ZIP passed CRC verification. Each file's SHA-256 matched the corresponding Git blob at the runtime revision.

The separate priority probe imported the application from the extracted environment and stepped its actual SUMO worker. With twenty seconds of background warmup and immediate scripted responses, the simulator observed priority at 107 s, passage at 110.5 s, restoration at 124 s and handover at 142.5 s. The default browser journey ran at standard speed without priority.

## Run a demonstration

See [Mac setup and four-workspace walkthrough](V6_LOCAL_TEST.md). Extract the complete TEST package and run from its folder with native Python 3.12 installed.

```bash
bash Start-CityBrain-V6.command --traffic normal --priority
```

Open the printed loopback URLs in separate tabs. The optional flags select the pilot corridor and explicitly enable a bounded simulated priority attempt. Omit both flags to use the standard example. Every session is disposable. Ctrl-C ends the session.

1. [Citizen](http://127.0.0.1:8786/citizen) · Try the suggested TEST location, confirm the pin and send one report. Dispatch chooses an available crew.
2. [Crew](http://127.0.0.1:8786/crew) · Accept the offer and watch actual movement. Confirm incident arrival once detected. Use one anonymous example with **bleeding**. Review the proposed resources, acknowledge the review and choose **Confirm & request hospital**. The secondary option only previews the ranking.
3. [Hospital](http://127.0.0.1:8786/hospital) · Select the requested facility. Check its held resources, accept, then confirm preparation. A decline or expired hold can trigger an alternative request. The staff report replaces free counts only.
4. [Monitor](http://127.0.0.1:8786/control) · Observe demand, active response, exceptions and any signal decisions. Actual priority depends on the approach, timing and queue conditions. A route can proceed normally with no grant.
5. **Crew** · Wait for the second SUMO arrival, then confirm hospital arrival. **Hospital** · Confirm TEST handover. Check the occupied bed and released ambulance. **Citizen** · Check completion.

## Implementation and evidence

| Increment | Verified publication | Evidence |
|---|---|---|
| Standing TEST authorization | 9b663f1 | [December 18 instruction](V6_USER_AUTHORIZATION_20261218.md) |
| Transactional capacity and second SUMO leg | b06dc92 | [Architecture](V6_ARCHITECTURE.md) |
| Facility and crew screens | 2cce6fc | [M3 checks and renders](V6_M3_ACCEPTANCE.md) |
| Browser snapshot race | dcc04e7 | [Damaged replies](v6-release-20261219/response.json) |
| Measured traffic, pilot priority, verified diversion | 5d8a74a | [Contract and visual evidence](V6_SIGNAL_REVIEW.md) |
| Matched simulation runner | d020eca | [Reproduction and results](V6_EVALUATION.md) |
| Queued dispatch and recovery | 17e4a30 | [Monitor exception](v6-recovery-20261219/closed.png), [recovery](v6-recovery-20261219/recovered.png) |
| Twenty measured records | a79c7cb | [Table](v6-eval-20261219/comparison.csv), [chart](v6-eval-20261219/comparison.svg) |
| Private release rehearsal | dd4dbcf | [Launch guide](V6_LOCAL_TEST.md) |
| Healthy event streams and release runtime | 16bad65 | [Extracted priority journey](v6-release-20261219/package-priority.json) |
| Two conflicting approaches | 22e1c0e | [Two arrivals and verified restoration](v6-release-20261219/conflict.json) |

### What this demonstrates

A deterministic coordinator joins the four workspaces. Measured poses come from the owned simulator, with staged locations and arrived endpoints distinguished from moving positions. The application uses a retained 781-edge pilot and a passenger-access proxy. Only one reviewed intersection can be changed. The other retains normal control. The matched matrix observed no reroutes. A separate injected closure check verified legal diversion and TraCI read-back. Heavy demand increased background delay. Two queued runs restored normal signals without verified priority passage. All numbers are for this synthetic fixture and clock.

An explicit private localhost mode trusts the person using the machine. The scoped views are presentation safeguards and cannot authenticate another local caller. Stopping the server discards the session. Terminal simulator loss freezes actions. A fresh restart cannot restore a previous mission or certify signal restoration. No field safety, clinical capacity, public operation, native Mac or full historical research certification is implied.

## Browser and integrity verification

All of these were executed against the release runtime in Cloud Chromium. Each uses an owned disposable simulator and loopback server. Run the indicated script with `PYTHONPATH=. python tools/SCRIPT.py --output /tmp/NEW_DIRECTORY` and choose a unique directory per test.

| Script | Outcome |
|---|---|
| check_v6_browser | [Five original workflows passed](v6-release-20261219/original.json) including motion, map controls, reconnect, timeout, decline and terminal failure |
| check_v6_stream_browser | [All four healthy tabs stayed connected](v6-stream-20261219/after.json) past the original 30 s timeout |
| check_v6_restart_browser | [Fresh-session fence passed](v6-release-20261219/restart.json) with no replay |
| check_v6_response_browser | [Eight damaged replies passed](v6-release-20261219/response.json) with acknowledgment required |
| check_v6_m2_browser | [Advisory branch passed](v6-release-20261219/m2.json) with concurrent drafts, multiple patients and no reservation |
| check_v6_transport_browser | [Transport branch passed](v6-release-20261219/transport.json) with five distinct hospital-leg positions and a damaged acceptance response |
| check_v6_corridor_browser | [Four-role stepped corridor passed](v6-release-20261219/corridor.json) with observed passage and restoration |
| check_v6_exception_browser | [Recovered dispatch](v6-recovery-20261219/recovered.png) after a controlled routing closure was removed |

The [full pytest run](v6-release-20261219/pytest.txt) finished with **769 passed and one failure** in 315.83 s. The sole failing test was `tests/test_chennai.py::test_historical_integrity`.

[Ten legacy scripts](v6-release-20261219/legacy.txt) exited zero. [Historical integrity](v6-release-20261219/integrity.json) remains a failure with 2,172 expected, 24 present, 2,148 missing, no extras or hash/size mismatches. The earlier 604 archive path matches and 1,544 absent partition is previous evidence. No historical regeneration, extraction to disk, validator or manifest change.

[Citizen reporting](v6-release-20261219/01-citizen-map-mobile.png) · [Citizen tracking](v6-release-20261219/04-citizen-tracking-mobile.png) · [Assessment](v6-release-20261219/assessment-mobile.png) · [Crew review](v6-release-20261219/review-mobile.png) · [Hospital request](v6-release-20261219/incoming-390.png) · [Navigation](v6-release-20261219/crew.png) · [Priority](v6-release-20261219/control.png) · [Restoration](v6-release-20261219/restored.png) · [Handover](v6-release-20261219/handover.png)

[All release screenshots and check records](v6-release-20261219/) include the 390, 430, 800 and 1440 px facility and intake views. The [architecture](V6_ARCHITECTURE.md) explains the shared state, simulator and boundaries. The [current checkpoint](V6_PROGRESS.md) records follow-up work.
