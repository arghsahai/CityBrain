# CityBrain V6 · Private university TEST showcase

**Runtime revision** `78ec815c401a9f6ba0ca8c12b4aa61269151bd5b`. The four workspaces recover after an event subscription is refused. If updates stop, Crew hides the unconfirmed offer and its route until dispatch reconnects. Incomplete events cannot reset the session or advance the clock in the cases verified below. Later evidence-only commits leave this runtime unchanged. Rebuild from the runtime revision for the identical source manifest and ZIP checksum. No live services, clinical decisions or physical control. Personal evaluation, native Apple Silicon execution and an owner-accessible Cloud preview remain open.

## Package and scope

`CityBrain-V6-TEST-78ec815.zip` is a private runtime source package. It contains the four interfaces, Python application, retained road network, local launch instructions and dependency versions. The tests, comparisons and research documentation are separate. The [112-file manifest](v6-release-20261231/manifest.json) and [SHA-256](v6-release-20261231/CityBrain-V6-TEST-78ec815.zip.sha256) identify the exact source. The ZIP is 465,716 bytes. To check it on macOS, run `shasum -a 256 CityBrain-V6-TEST-78ec815.zip` and compare with the checksum file.

From the repository at the release revision, build and verify using new paths outside the checkout.

```bash
python tools/build_v6_test_bundle.py --output /tmp/CityBrain-V6-TEST-78ec815.zip
python tools/check_v6_bundle.py --bundle /tmp/CityBrain-V6-TEST-78ec815.zip --output /tmp/new-extraction
```

[Fresh extraction and execution](v6-release-20261231/package.json) passed in a new Linux directory containing spaces. A fresh installation ran the default ×1 journey through [hospital navigation](v6-release-20261231/extracted-hospital-leg.png) and [handover](v6-release-20261231/extracted-handover.png) with no page errors and clean shutdown. Browser auto-opening was disabled for this automated check. The ZIP passed CRC verification. Each file's SHA-256 matched the corresponding Git blob at the runtime revision.

[Package verification](v6-release-20261231/verification.json) ties the final archive to its runtime. Only `dashboard/v6/app.js` and `dashboard/v6/style.css` changed in the 112-file package since 5ff7c00. Routing, simulation and signal logic are unchanged.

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
| Browser snapshot race | dcc04e7 | [Damaged replies](v6-review-20261221/response.json) |
| Measured traffic, pilot priority, verified diversion | 5d8a74a | [Contract and visual evidence](V6_SIGNAL_REVIEW.md) |
| Matched simulation runner | d020eca | [Reproduction and results](V6_EVALUATION.md) |
| Queued dispatch and recovery | 17e4a30 | [Monitor exception](v6-recovery-20261219/closed.png), [recovery](v6-recovery-20261219/recovered.png) |
| Twenty measured records | a79c7cb | [Table](v6-eval-20261219/comparison.csv), [chart](v6-eval-20261219/comparison.svg) |
| Private release rehearsal | dd4dbcf | [Launch guide](V6_LOCAL_TEST.md) |
| Healthy event streams and 19 December runtime | 16bad65 | [Earlier extracted priority journey](v6-release-20261219/package-priority.json) |
| Two conflicting approaches | 22e1c0e | [Two arrivals and verified restoration](v6-review-20261221/conflict.json) |
| Dispatch revalidation and late closure handling | e406fda | [Offer withdrawn](v6-review-20261221/offer-lost.png) · [Verified diversion](v6-review-20261221/diverted.png) |
| Post-restoration exit measurements | 22e3f72 | [Three matched pairs](v6-queue-20261220/paired.csv) |
| Queue eligibility comparison | 2d38f42 | [11 matched pairs](v6-eligibility-20261221/paired.csv) · [Runtime replication](v6-review-20261221/replication.json) |
| Lost route, failure, crew privacy, map controls | 2df58f3 | [Focused regressions](v6-review-20261221/focused.txt) · [Hospital rejection](v6-review-20261221/lost-hospital-route.png) |
| Ordinary signal movements and left-turn contention | 4abb232 and a6d8bff | [Four paths](v6-movements-20261222/ordinary.json) · [Yield and blockage](v6-movements-20261222/README.md) |
| Terminal stop and lost restoration reply | 435a666 and ad0cdb6 | [Failure checks](V6_SIGNAL_REVIEW.md) |
| Stable offer controls | 1f3747d | [Focus before and after](v6-failure-20261222/focus.txt) |
| Arrival preparation and handover | ccc5cf7 | [Both orders](v6-failure-20261222/order-after.json) · [Automatic four-role journey](v6-failure-20261222/transport.json) |
| Bounded state read after acceptance | 7406b0f | [Arrival enabled](v6-recovery-20261223/intact.png) · [Acknowledgment still required](v6-recovery-20261223/before-ack.png) |
| Retry unavailable workspace | ebb0ebf | [Four roles](v6-recovery-20261223/start-after.json) |
| Idle camera and completed position label | 4457e05 | [Before](v6-recovery-20261223/idle-before.png) · [After](v6-recovery-20261223/idle-after.png) · [Handover](v6-recovery-20261223/arrival-after.png) |
| Ordinary phase change | 4eda184 | [Second junction remains observe-only](v6-clearance-20261223/README.md) |
| Queued demand before insertion | 2d414f3 | [Ten paired runs](v6-entry-20261223/paired.csv) · [Interpretation](V6_EVALUATION.md) |
| Partial internal occupancy | 792b94b | [Two transitions reproduced and fixed](V6_SIGNAL_REVIEW.md) |
| Signal slots and pedestrian scope | cb9128f | [Single-approach removal](v6-clearance-20261225/slots.json) |
| Integrated demand checks | 26ec3d5 | [Six replays](V6_EVALUATION.md) |
| Stopped vehicle during all-red | 8ebca08 | [Verified stop at deadline](v6-clearance-20261225/hold.txt) |
| Live offers through selector focus and touch cancellation | 0fa71ff | [Crew outcomes](v6-recovery-20261226/offer-after.json) |
| Exact citizen report recovery | c6bba89 | [Submission outcomes](v6-recovery-20261226/report-after.json) |
| Interrupted signal commands and partial restoration | e047e8f | [Eight cases](v6-recovery-20261226/interrupted.txt) |
| Compact map and touch alignment | 4dc391b | [Original measurements](v6-mobile-20261227/original.json) · [Nine sizes](v6-release-20261227/compact.json) |
| Local device-bounds check | db563c0 | [Consent and recovery](v6-release-20261227/location.json) |
| Hospital and Monitor in landscape | 045b685 | [Four-role handover](v6-mobile-20261227/transport.json) |
| Clear previous facility during switch | 9e350e7 | [Before](v6-hospital-20261229/scope-before.png) · [Waiting for data](v6-hospital-20261229/scope-after.png) |
| Preserve draft and check inventory revision | f6c9652 | [Reconnected editor](v6-hospital-20261229/reconnected-after.png) · [Concurrent change](v6-hospital-20261229/peer-update-after.png) |
| Explain intake availability | c7d80b2 | [Before](v6-hospital-20261229/expired-before.png) · [Renewal guidance](v6-hospital-20261229/expired-after.png) |
| Switch to a crew with a provisional hold | fd265fc | [Before](v6-crew-20261230/switch-before.png) · [Waiting for crew data](v6-crew-20261230/switch-after.png) · [Active hold](v6-crew-20261230/restored.png) |
| Live revisions during assessment | 187c3b3 | [Revision warning](v6-crew-20261230/conflict-after.png) · [Navigation before](v6-crew-20261230/navigation-original.png) · [Navigation after](v6-crew-20261230/navigation-after.png) |
| Lost retained proposal | 21f4193 | [Draft lost](v6-crew-20261230/drop-before.png) · [Draft recovered](v6-crew-20261230/drop-after.png) |
| Review after cancelling a hold | 5ff7c00 | [False conflict](v6-crew-20261230/cancel-before.png) · [Fresh review](v6-crew-20261230/cancel-after.png) |
| Refused subscriptions | adeb28e | [Four disconnected tabs](v6-stream-20261231/subscription-before.json) · [Four live tabs](v6-stream-20261231/subscription-after.json) |
| Stalled dispatch | 2f837d5 | [Stale offer](v6-stream-20261231/silence-before.png) · [Paused](v6-stream-20261231/silence-final.png) · [Reassigned](v6-stream-20261231/reassigned.png) |
| Incomplete events | 78ec815 | [False restart](v6-stream-20261231/identity-before.png) · [Pin retained](v6-stream-20261231/identity-after.png) · [Clock resumed](v6-stream-20261231/version-resumed.png) |

### What this demonstrates

A deterministic coordinator joins the four workspaces. Measured poses come from the owned simulator, with staged locations and arrived endpoints distinguished from moving positions. The application uses a retained 781-edge pilot and a passenger-access proxy. Only one reviewed intersection can be changed. The other retains normal control. The original 20-run matrix observed no reroutes. Both new matched closure pairs verified a diversion. A separate injected closure check verified legal diversion and TraCI read-back. Heavy demand increased background delay. Across the new five queued pairs the filter saved background time in three cases and delayed those ambulances by 2–3 seconds. The candidate eligibility filter remains research-only. All numbers are for this synthetic fixture and clock.

An explicit private localhost mode trusts the person using the machine. The scoped views are presentation safeguards and cannot authenticate another local caller. Stopping the server discards the session. Terminal simulator loss freezes actions. A fresh restart cannot restore a previous mission or certify signal restoration. No field safety, clinical capacity, public operation, native Mac or full historical research certification is implied.

## Browser and integrity verification

### 31 December · Cloud/Linux

All [26 Chromium runs](v6-release-20261231/browser-exits.txt) across 25 scripts passed at 78ec815, including the [15-step journey](v6-release-20261231/journey.json), [compact views](v6-release-20261231/compact.json), [damaged writes](v6-release-20261231/response.json), [crew confirmation and matching](v6-release-20261231/m2.json), and [both handover action orders](v6-release-20261231/arrival.json). The [deliberate acknowledgment gate](v6-release-20261231/expected-gate.json) correctly blocked arrival after a lost acceptance response. See [mobile](v6-release-20261231/05-crew-navigation-mobile.png) and [desktop](v6-release-20261231/06-crew-navigation-desktop.png) guidance, [dark facility ranking](v6-release-20261231/facilities-1440-dark.png) and [hospital request](v6-release-20261231/incoming-1440.png).

[Full pytest](v6-release-20261231/pytest.txt) returned **822 passed and one failed**. [Historical integrity](v6-release-20261231/integrity.json) remains at 2,172 expected, 24 present and 2,148 missing, with zero unexpected files, size differences or hash mismatches. All [ten legacy scripts](v6-release-20261231/legacy.txt) passed. CI remains unverified.

[Initial refusal](v6-release-20261231/subscription.json), [silent socket](v6-release-20261231/silence.json) and [incomplete messages](v6-release-20261231/frame.json) all recovered without sending commands. During [36 seconds of normal traffic](v6-release-20261231/stream.json), none of the four workspaces displayed a disconnection. Reproduce from the repository with the restored environment and new output directories.

```bash
PYTHONPATH=. python tools/check_v6_subscription_browser.py --output NEW_SUBSCRIPTION_DIRECTORY
PYTHONPATH=. python tools/check_v6_silence_browser.py --output NEW_SILENCE_DIRECTORY
PYTHONPATH=. python tools/check_v6_frame_browser.py --output NEW_FRAME_DIRECTORY
```

[The four-role run](v6-release-20261231/transport.json) under concurrent load detected the incident at 106.5 s and hospital at 176 s from SUMO arrival IDs. Both routes were verified. The crew and [hospital](v6-release-20261231/incoming-390.png) completed handover with one occupied bed. M3-QA-001 did not recur. Its cause remains open. [Map measurements](v6-release-20261231/ledger.json) found vehicle offsets under 0.5 CSS pixels from both route and road in the sampled [Citizen](v6-release-20261231/citizen-alignment.png), [Crew](v6-release-20261231/crew-alignment.png) and [Monitor](v6-release-20261231/control-alignment.png) views. After [route loss](v6-release-20261231/lost-hospital-route.png), the server rejected acceptance and offered a replacement.

[The closure check](v6-release-20261231/exception.txt) verified [diversion](v6-release-20261231/diverted.png). [The priority run](v6-release-20261231/corridor.json) recorded grant at 107 s, passage at 110.5 s and [restoration](v6-release-20261231/restored.png) at 124 s. A separate [interrupted run](v6-release-20261231/interrupt.json) [stopped](v6-release-20261231/stopped-control.png) at 107.5 s with zero passages and zero restorations.

### 30 December · Cloud/Linux

[Full pytest](v6-release-20261230/pytest.txt) returned **822 passed and one failed**. It started before the final JavaScript cancellation change. No application Python changed. [Historical integrity](v6-release-20261230/integrity.json) recorded 2,172 expected, 24 present and 2,148 missing, with no extra files or size or hash differences. [All ten legacy checks](v6-release-20261230/legacy.txt) passed. CI remains unverified.

[The clean package](v6-release-20261230/package.json) completed a default-speed journey through [incident tracking](v6-release-20261230/extracted-citizen-tracking.png), [crew navigation](v6-release-20261230/extracted-crew-navigation.png), [advisory ranking](v6-release-20261230/extracted-m2-matching.png), the second leg and handover. The final revision passed [57 focused tests](v6-release-20261230/focused.txt) covering assessment, transport, coordinator and server behavior.

[All 23 runs](v6-release-20261230/browser-exits.txt) across 22 browser scripts passed in the initial matrix. It started before the cancellation fix. We repeated its [first nine checks](v6-release-20261230/early-replay.txt) on the final revision. Eight passed and one [timed out](v6-release-20261230/transport-timeout.txt). The crew arrival button remained disabled during this concurrent run. M3-QA-001 remains open. The [first run](v6-release-20261230/transport-first.json) passed and we could not reproduce the timeout in either the [instrumented run](v6-release-20261230/transport-diagnostic.json) or the [unchanged browser script run on its own](v6-release-20261230/transport.json). Diagnostics showed a successful response, state read and [enabled arrival](v6-release-20261230/arrival-diagnostic.png). The isolated browser run measured five second-leg positions, both arrivals and one occupied bed at completion. Neither repeat establishes the cause of the timeout. The [updated check](v6-crew-20261230/qa-transport.json) passed and now captures arrival-timeout.json on failure. A separate [deliberately gated acceptance](v6-crew-20261230/expected-gate.json) verified the capture path. The original timeout predates that instrumentation.

[The crew switch test](v6-release-20261230/switch.json) covered two cancellations, released capacity and fresh review. [The concurrent assessment test](v6-release-20261230/draft.json) covered a live revision during typing, a dropped proposal, a second identical peer proposal, retained text, an explicit request and verified hospital navigation. Reproduce from the repository with the restored venv, Chromium and SUMO.

```bash
PYTHONPATH=. python tools/check_v6_switch_browser.py --output NEW_SWITCH_DIRECTORY
PYTHONPATH=. python tools/check_v6_draft_browser.py --output NEW_DRAFT_DIRECTORY
PYTHONPATH=. python tools/check_v6_transport_browser.py --output NEW_TRANSPORT_DIRECTORY
```

[Four event streams](v6-release-20261230/stream.json) stayed connected during 36 seconds. [Nine viewport checks](v6-release-20261230/compact.json) showed zero tap displacement. [Map alignment and route loss](v6-release-20261230/ledger.json) verified offsets below 0.5 CSS pixels, a rejected stale acceptance and reassignment. See [Citizen](v6-release-20261230/citizen-alignment.png), [Crew](v6-release-20261230/crew-alignment.png), [Hospital](v6-release-20261230/incoming-390.png) and [Monitor](v6-release-20261230/monitor.png).

[The reviewed signal](v6-release-20261230/corridor.json) granted at 107 s, recorded passage at 110.5 s and restored at 124 s. The [interrupt check](v6-release-20261230/interrupt.json) stopped at 107.5 s with zero passages or restorations. Times are simulated. Signal coverage, controller timing and queue policy remain unchanged.

### 29 December · Cloud/Linux

[Full pytest](v6-release-20261229/pytest.txt) returned **822 passed and one failed**. [Historical integrity](v6-release-20261229/integrity.json) found 2,148 missing of 2,172 expected files, with 24 present and no extra files, hash differences or size differences. [Ten legacy scripts](v6-release-20261229/legacy.txt) passed. CI remains unverified.

All [21 browser runs](v6-release-20261229/browser-exits.txt) across 20 scripts passed, including [closure and verified diversion](v6-release-20261229/exception.txt), [recovery after a restart](v6-release-20261229/restart.json), [lost or damaged responses](v6-release-20261229/response.json) and the [shared journey](v6-release-20261229/journey.json). [Nine emulated sizes](v6-release-20261229/compact.json) showed zero pin displacement.

[Switching facilities](v6-release-20261229/facility.json) with a delayed read removed the previous marker, summary and actions immediately. Returning to the original request allowed one acceptance. [Inventory](v6-release-20261229/inventory.json) retained the unsaved free counts and flags during a disconnect. An identical report in a second tab invalidated the open revision. [Eight intake states](v6-release-20261229/intake.json) distinguished normal and renewed readiness from stale, unavailable, stopped and disconnected states.

[Four role streams](v6-release-20261229/stream.json) showed zero disconnection notices during 36 seconds. [Transport](v6-release-20261229/transport.json) completed through a lost acceptance response, both verified SUMO arrivals and one occupied bed. [Both preparation orders](v6-release-20261229/arrival.json) reached handover. [Route loss at acceptance](v6-release-20261229/ledger.json) returned HTTP 409, released the invalid hold and selected F-3. The sampled markers in [Citizen](v6-release-20261229/citizen-alignment.png), [Crew](v6-release-20261229/crew-alignment.png) and [Monitor](v6-release-20261229/control-alignment.png) were within 0.5 CSS pixels of the road and route. See [Hospital on mobile](v6-release-20261229/incoming-390.png), [short landscape](v6-release-20261229/hospital-568.png) and [desktop](v6-release-20261229/incoming-1440.png).

The [owned priority run](v6-release-20261229/corridor.json) granted at 107 s, recorded passage at 110.5 s and [restored](v6-release-20261229/restored.png) at 124 s. The [interruption](v6-release-20261229/interrupt.json) stopped at 107.5 s with zero passages and zero restorations. Timing values are simulation seconds. No expansion of the one-junction pilot or change to queue policy.

### 27 December · Cloud/Linux

[Full pytest](v6-release-20261227/pytest.txt) returned **822 passed, one failed**. The [historical baseline](v6-release-20261227/integrity.json) remains 2,172 expected, 24 present and 2,148 missing with zero additional discrepancies. All [ten legacy scripts](v6-release-20261227/legacy.txt) passed. CI was not verified.

A forced minimum map height had shifted the pin by up to 150 CSS pixels and let the page scroll under the controls. The new [touch regression](../tools/check_v6_compact_browser.py) compares each tap against the rendered marker, checks button centers and verifies road and route alignment against owned SUMO positions. All nine sampled sizes showed zero pin displacement. Vehicle offsets from the sampled road and route were below 0.5 CSS pixels. This is Chromium emulation. Native device behavior remains unverified.

| Screen | Earlier release | Verified release |
|---|---|---|
| Citizen pin, 568 × 320 | [Displaced](v6-mobile-20261227/pin-568-original.png) | [Aligned](v6-mobile-20261227/pin-568-checked.png) |
| Device outside pilot | [Blank map](v6-mobile-20261227/outside-before.png) | [Location choices](v6-mobile-20261227/outside-after.png) |
| Crew, 844 × 390 | [Clipped route](v6-mobile-20261227/crew-844-original.png) | [Visible vehicle and route](v6-mobile-20261227/crew-844-checked.png) |
| Hospital, 568 × 320 | [Header scrolled away](v6-mobile-20261227/hospital-568-original.png) | [Decision controls](v6-mobile-20261227/hospital-568.png) |
| Monitor on hospital leg | | [568 × 320](v6-mobile-20261227/control-568.png) · [844 × 390](v6-mobile-20261227/control-844.png) |

The [location check](../tools/check_v6_location_browser.py) uses synthetic Chromium geolocation. The UI checks device bounds before offering confirmation. A separate HTTP request in the [journey regression](../tools/check_v6_browser.py) verifies server rejection outside coverage. No genuine location or provider is required.

[All 17 Chromium scripts](v6-release-20261227/browser-exits.txt) passed across 18 invocations. Reproduce with `PYTHONPATH=. python tools/check_v6_compact_browser.py --output NEW_DIRECTORY`, replacing compact with each other listed suffix. Journey is `check_v6_browser.py` and interrupt is `check_v6_corridor_browser.py --interrupt`. The [clean extraction](v6-release-20261227/package.json) was checked separately with the release ZIP.

* [Citizen and crew](v6-release-20261227/journey.json) · [Tap positions](v6-release-20261227/compact.json) · [Location consent](v6-release-20261227/location.json) · [Report recovery](v6-release-20261227/report.json) · [Offers](v6-release-20261227/offer.json) · [Camera](v6-release-20261227/idle.json)
* [Startup](v6-release-20261227/start.json) · [Replacement](v6-release-20261227/restart.json) · [Stalled read](v6-release-20261227/damaged.json) · [Damaged reply](v6-release-20261227/response.json) · [Four streams](v6-release-20261227/stream.json) with no disconnect notice in 36 seconds
* [Assessment](v6-release-20261227/m2.json) · [Arrival order](v6-release-20261227/arrival.json) · [Reservation release](v6-release-20261227/ledger.json) · [Transport](v6-release-20261227/transport.json) · [Closures and diversion](v6-release-20261227/exception.txt)
* [Stepped priority](v6-release-20261227/corridor.json) at 107 s with actual passage at 110.5 s and restoration at 124 s. A [separate interrupted run](v6-release-20261227/interrupt.json) stopped at 107.5 s with no passage or restoration. One reviewed junction only. Queue evaluation and wider safety gates remain unchanged.

### 26 December · Cloud/Linux

[Full pytest](v6-release-20261226/pytest.txt) on the c6bba89 application files returned **814 passed, one failed**. The sole failure was historical integrity. The [independent check](v6-release-20261226/integrity.json) counted 2,172 expected, 24 present and 2,148 missing, with zero extra files, hash differences or size differences. [Eight additional signal tests](v6-recovery-20261226/interrupted.txt) added after collection passed separately. All [ten legacy scripts](v6-release-20261226/legacy.txt) exited successfully. No CI result was verified.

All 15 repository Chromium scripts passed, including both modes of the corridor script. [Exit codes](v6-release-20261226/browser-exits.txt) use the script suffix after `check_v6_` and before `_browser.py`. Journey refers to `check_v6_browser.py`. Interrupt adds `--interrupt` to the corridor check. Use `PYTHONPATH=. python tools/check_v6_report_browser.py --output NEW_DIRECTORY` as the invocation pattern for each script.

* [Crew](v6-release-20261226/offer.json) · Compare [stale actions](v6-recovery-20261226/switch-before.png), [cleared actions](v6-recovery-20261226/switch-after.png) and [actual reassignment](v6-recovery-20261226/reassigned-after.png).
* [Citizen](v6-release-20261226/report.json) · Compare [false confirmation](v6-recovery-20261226/dropped-before.png), [unconfirmed pin](v6-recovery-20261226/dropped-after.png) and [recovered duplicate](v6-recovery-20261226/alias-after.png).
* [Journey](v6-release-20261226/journey.json) · [Startup](v6-release-20261226/start.json) · [Restart](v6-release-20261226/restart.json) · [Idle camera](v6-release-20261226/idle.json) · [Damaged responses](v6-release-20261226/response.json) · Stalled reads with [intact](v6-release-20261226/intact.json) and [damaged](v6-release-20261226/damaged.json) replies.
* [Crew review](v6-release-20261226/m2.json) · [Hospital leg](v6-release-20261226/transport.json) · [Arrival order](v6-release-20261226/arrival.json) · [Map alignment and reservation release](v6-release-20261226/ledger.json) · [Closure and diversion](v6-release-20261226/exception.txt). [All four tabs](v6-release-20261226/stream.json) remained connected throughout a 36 s observation.
* [Normal priority](v6-release-20261226/corridor.json) · In the stepped hospital scenario the grant began at 107 s, passage was measured at 110.5 s, restoration at 124 s and handover at 142.5 s. [Read-back interruption](v6-release-20261226/interrupt.json) stopped a separate worker at 107.5 s with zero recorded passages and restorations. These two runs test behavior, without measuring comparative benefit.

[Citizen tracking](v6-release-20261226/extracted-citizen-tracking.png) · [Crew navigation](v6-release-20261226/extracted-crew-navigation.png) · [Assessment](v6-release-20261226/assessment-mobile.png) · [Facility review](v6-release-20261226/facilities-1440-dark.png) · [Incoming request](v6-release-20261226/incoming-390.png) · [Monitor](v6-release-20261226/control-alignment.png) · [Diversion](v6-release-20261226/diverted.png) · [Restoration](v6-release-20261226/restored.png) · [Stopped crew](v6-release-20261226/stopped-crew.png)

### 25 December · Cloud/Linux

The [full run](v6-release-20261225/pytest.txt) on the application files in 792b94b returned **803 passed, one failed**. The only failure was `tests/test_chennai.py::test_historical_integrity`. The [separate integrity check](v6-release-20261225/integrity.json) recorded 2,172 expected, 24 present and 2,148 missing with no other discrepancies. The [ten legacy scripts](v6-release-20261225/legacy.txt) exited zero. Tests added after collection ran [separately](v6-release-20261225/later-tests.txt). No CI status is inferred.

Chromium ran both four-role corridor modes on the repository runtime. The freshly extracted package separately ran the default journey at ×1. No frontend files changed. The broader 13-script matrix below is dated 23 December.

[Citizen](v6-release-20261225/extracted-citizen-tracking.png) · [Crew](v6-release-20261225/extracted-crew-navigation.png) · [Hospital matching](v6-release-20261225/extracted-m2-matching.png) · [Second leg](v6-release-20261225/extracted-hospital-leg.png) · [Handover](v6-release-20261225/extracted-handover.png) · [Monitor](v6-clearance-20261225/control.png) · [Restored](v6-clearance-20261225/restored.png) · [Stopped](v6-clearance-20261225/stopped-control.png)

### 23 December · Cloud/Linux

The [runtime ZIP](v6-release-20261223/verification.json) passed the independent extracted install test. In repository Chromium checks, [all five original workflows](v6-release-20261223/original.json) passed. [Four role streams](v6-release-20261223/streams.json) showed no disconnects over 36 seconds. [Rollback on lost signal read-back](v6-release-20261223/interrupt.json) preserved the accepted reservation and left restoration unverified. The [closure test](v6-release-20261223/exception.txt) recovered dispatch, withdrew a lost route and checked diversion through TraCI. [Route and vehicle alignment](v6-release-20261223/ledger.json) passed, including a lost route at hospital acceptance.

[Citizen](v6-release-20261223/extracted-citizen-tracking.png) · [Crew](v6-release-20261223/extracted-crew-navigation.png) · [Matching](v6-release-20261223/extracted-m2-matching.png) · [Hospital route](v6-release-20261223/extracted-hospital-leg.png) · [Handover](v6-release-20261223/extracted-handover.png) · [Monitor](v6-release-20261223/control.png) · [Restoration](v6-release-20261223/restored.png) · [Interrupted priority](v6-release-20261223/stopped-control.png)

All 13 V6 Chromium check scripts passed on the final application files, including both corridor modes. Run each with `PYTHONPATH=. python tools/check_v6_NAME_browser.py --output NEW_DIRECTORY`, using a different directory each time. Use `tools/check_v6_browser.py` for the original five workflows and add `--interrupt` for the second corridor mode.

| Check | Observed result |
|---|---|
| start, restart | [Four retry paths](v6-release-20261223/start.json) and [explicit session replacement](v6-release-20261223/restart.json) |
| refresh | [Intact](v6-release-20261223/intact.json) and [damaged](v6-release-20261223/damaged.json) responses with the next state read stalled. Records capture the moment before confirmation. The script then asserts a single confirmation and entry to assessment. |
| idle, arrival | [Eight marker checks](v6-recovery-20261223/idle-after.json) and [two handover action orders](v6-recovery-20261223/arrival-after.json) |
| response | [Eight interrupted or malformed replies](v6-release-20261223/response.json) required acknowledgment |
| m2, transport | [Draft isolation and redaction](v6-release-20261223/m2.json), [five second-leg positions and occupied bed after handover](v6-release-20261223/transport.json) |
| stream, ledger, exception, corridor and original | Linked above. Results use separate disposable simulator sessions. |

The [initial full run](v6-release-20261223/pytest-before.txt) started before the last map change. The [expanded run](v6-release-20261223/pytest.txt) included the final runtime and all tests through 2d414f3 and finished with **801 passed and one failure** in 539.04 s. Both failed only `tests/test_chennai.py::test_historical_integrity`. The separate [integrity check](v6-release-20261223/integrity.json) found the same 2,148 missing of 2,172 expected, 24 present, no extras and no hash or size differences. The [ten legacy scripts](v6-release-20261223/legacy.txt) exited zero. These were direct Cloud checks. CI status is unknown.

### Previous release · 22 December

The 22 December [expanded regression](v6-release-20261222/pytest.txt) returned **1 failed, 793 passed in 1468.20s (0:24:28)**. The only failure was [historical integrity](v6-failure-20261222/integrity.json) with 2,172 expected, 24 present and 2,148 missing. No new discrepancies. This suite began before the final browser binding change. Python runtime and collected tests were unchanged through the release. [Ten legacy checks](v6-failure-20261222/legacy.txt) ran earlier on the same Python files.

[Browser results by revision](v6-failure-20261222/README.md) include initial failures, reruns, screenshots and remaining uncertainty. The earlier runtime passed the map, stream, restart, assessment and closure checks. The focus fix passed eight damaged-response cases. The final runtime passed both arrival orders, the delayed acknowledgment through handover, normal and interrupted corridor checks and the separate fresh extracted package test. These were Cloud runs. No CI status is inferred.

### Earlier browser matrix and integrity results · 21 December

All nine scripts below passed against 2df58f3 in Cloud Chromium on 21 December. These are Cloud checks. No CI result is asserted. Each uses an owned disposable simulator and loopback server. Run the indicated script with `PYTHONPATH=. python tools/SCRIPT.py --output /tmp/NEW_DIRECTORY` and choose a unique directory per test.

| Script | Outcome |
|---|---|
| check_v6_browser | [Five original workflows passed](v6-review-20261221/original.json) including motion, map controls, reconnect, timeout, decline and terminal failure |
| check_v6_stream_browser | [All four healthy tabs stayed connected](v6-review-20261221/stream.json) past the original 30 s timeout |
| check_v6_restart_browser | [Fresh-session fence passed](v6-review-20261221/restart.json) with no replay |
| check_v6_response_browser | [Eight damaged replies passed](v6-review-20261221/response.json) with acknowledgment required |
| check_v6_m2_browser | [Advisory branch passed](v6-review-20261221/m2.json) with concurrent drafts, multiple patients and no reservation |
| check_v6_transport_browser | [Transport branch passed](v6-review-20261221/transport.json) with five distinct hospital-leg positions and a damaged acceptance response |
| check_v6_corridor_browser | [Four-role stepped corridor passed](v6-review-20261221/corridor.json) with observed passage and restoration |
| check_v6_exception_browser | [Recovered dispatch](v6-review-20261221/exception.txt), withdrawn offer and a late closure diversion verified in TraCI |
| check_v6_ledger_browser | [Rejected acceptance and alignment](v6-review-20261221/ledger.json) on three tracking maps, alternative request and map controls at four widths |

The 390 px mobile [initial warning](v6-review-20261221/notice-overlap.png) covered the recenter control. The [corrected warning](v6-review-20261221/lost-hospital-route.png) leaves the map controls accessible. The same stopped clock at 5 s shows a measured pose on [Citizen](v6-review-20261221/citizen-alignment.png), [Crew](v6-review-20261221/crew-alignment.png) and [Monitor](v6-review-20261221/control-alignment.png). At this pose the marker was within half a CSS pixel of both rendered lines. The offset is a rendering check only.

The [full pytest run](v6-review-20261221/pytest.txt) finished with **783 passed and one failure** in 355.56 s at 2df58f3. The focused records cover three regressions reproduced before the fix, one previously passing expiry race, 47 passing transport, assessment and server checks and six passing evaluation tests. The sole failing full-suite test was `tests/test_chennai.py::test_historical_integrity`.

[Ten legacy scripts](v6-review-20261221/legacy.txt) exited zero. [Historical integrity](v6-review-20261221/integrity.json) remains a failure with 2,172 expected, 24 present, 2,148 missing, no extras or hash/size mismatches. The earlier 604 archive path matches and 1,544 absent partition is previous evidence. No historical regeneration, extraction to disk, validator or manifest change.

[Citizen reporting](v6-review-20261221/01-citizen-map-mobile.png) · [Citizen tracking](v6-review-20261221/04-citizen-tracking-mobile.png) · [Assessment](v6-review-20261221/assessment-mobile.png) · [Crew review](v6-review-20261221/review-mobile.png) · [Hospital request](v6-review-20261221/incoming-390.png) · [Navigation](v6-review-20261221/crew.png) · [Priority](v6-review-20261221/control.png) · [Restoration](v6-review-20261221/restored.png) · [Handover](v6-review-20261221/handover.png)

[21 December screenshots and check records](v6-review-20261221/) · [Earlier 390, 430, 800 and 1440 px facility and intake views](v6-release-20261219/). The [architecture](V6_ARCHITECTURE.md) explains the shared state, simulator and boundaries. The [current checkpoint](V6_PROGRESS.md) records follow-up work.
