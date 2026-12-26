# M4 · Pilot signal review before intervention

Scope restricted to a simulator spawned by V6 with its disposable route file. No endpoint parameter or external controller. Network SHA-256 56df2c21ece2915a6c7c98c498b5f387336f73e498d7d19c30f9f280a6212433. The original assets and older three-junction experiment remain unchanged.

* 7732945699 has four mapped connections but six signal indices with gaps at 2 and 3. Observe only. Do not infer a complete movement conflict contract.
* cluster_1945600982_308878067 has 14 indexed vehicle requests, each with a 14-bit foes mask. Rightmost bit is movement 0. Links 0–2 approach on 30424374#18, 3–6 on 24160185#18, 7–9 on -30424374#20, 10–13 on 1432762714#2. Turns share approach lanes. Never infer a turn from lane alone. Compare TraCI next link to actual route, validate each controlled lane pair and via against retained XML. No crossing links or pedestrian demand in this bounded scenario. Refuse unexpected persons or mapping changes.
* The original static program uses 35/5/6/5/34/5 seconds, mixed protected/permissive phases and no explicit all-red. It does not meet the separate fixture controller's contract. Preserve its ordinary operation. Reuse the owned TraCI adapter and bounded clearance concepts only. Require ten observed seconds of green before interrupting. Never interrupt yellow or shorten the six-second phase. Convert current green indications to yellow for five seconds, all red for at least two, verify empty internal lanes and receiving space. Grant exactly one mapped movement for ten seconds. No permission for any foe. Clear with five seconds yellow and two all red before verified return to the ordinary program. Enforce a full ordinary cycle between interventions. No promise of zero stops.
* Use actual approach distance, speed and queues to request early. A changed route, lost vehicle, blocked exit or cancellation suppresses pending grants. Confirm passage only from the selected outgoing lane. Cap a grant even when passage fails. On missing read-back or violated contract stop the simulator loop with restoration unverified. Do not advance past a terminal failure.

## Verification and limitations

Run `python -m pytest -q tests/v6 tests/test_priority_controller.py` and `PYTHONPATH=. python tools/check_v6_corridor_browser.py --output /tmp/new-corridor`. The browser harness steps an actual owned simulator at 0.5 s per tick, with a 20 s warmup and zero simulated operator delay. It pauses stepping for screenshots. This is a reproducible TEST journey, not real-time field evidence. Inspect [read-back](v6-m4-20261218/result.json), [Control](v6-m4-20261218/control.png), [Crew](v6-m4-20261218/crew.png) and [restoration](v6-m4-20261218/restored.png).

Traffic observations cover three demand paths. Flow periods are 20, 6, 2.5 or 1.5 seconds for the two cross flows and triple that interval on the ambulance approach. A measured cost uses mean speed bounded to 1–4 times free-flow duration plus 2 s per halted vehicle. For congestion alone, reassess future edges at most every ten seconds. Require savings above 15% plus 10 s and a 45 s hold after switching. Verify the applied route immediately in TraCI. The verified diversion regression uses an injected TEST closure on the original pilot journey. Some corridors have no legal alternative. A terminal blocked-route or simulator failure halts steps and leaves restoration unverified.

Only the pinned intersection can receive a single-movement intervention. Estimate approach from actual distance divided by speed floored at 5 m/s plus 2 s per queued vehicle. Consider requests within 350 m and 16 estimated seconds. Defer already protected movements. The exit gate uses 65% lane occupancy or a stopped vehicle within 15 m. Queue coefficients are illustrative. Confirmed passage and restoration are separate events. Competing requests wait under ordinary control. Grant counts need not equal passage counts or restoration counts. Rejoin the original cycle using the interrupted phase timing and elapsed clock, allowing a minimum duration on return. No claim of exact citywide synchronization. No pedestrian demand or field safety validation.

## Two simultaneous conflicting approaches

`PYTHONPATH=. python tools/check_v6_conflict.py --output /tmp/new-conflict.json` stages synthetic resources on two different incoming roads. The retained matrix marks links 0 and 4 as foes. TraCI reported both approaches at once. Over [224 samples](v6-release-20261219/conflict.json) the two signals were never green together and SUMO reported no colliding vehicles. One protected grant began at 28 s, passage was measured at 34.5 s and the normal program returned at 45 s. The vehicles reached their separate destinations at 76 and 132 s. This additional run tests contention on one specific movement pair. It does not establish collision freedom for arbitrary scenarios.

## M4-CLOSURE-002 · 20 December 2026

A hard TEST closure is a route exclusion even during a congestion cooldown. The coordinator revalidates the offered endpoint on acceptance. Before inserting a vehicle, the worker checks for new closures. During movement it compares the active TraCI route and index with the committed route before the next step. A verified external-edge pose allows a legal diversion and immediate route read-back. Earlier traversed edges do not trigger a change. A closure requiring a diversion without a verified safe start, during an owned intervention, or with no legal alternative stops the disposable simulation. Restoration remains unverified in that case. This conservative stop can interrupt other missions. No physical signals or live closure feeds are connected.

Run `python -m pytest -q tests/v6/test_v6_corridor.py tests/v6/test_v6_transport.py` and `PYTHONPATH=. python tools/check_v6_exception_browser.py --output NEW_DIRECTORY`. The browser harness injects TEST costs and manually steps the owned simulator. It exercises withdrawal, monitor recheck, new acceptance and the measured diversion after the first pose. The costs do not represent observations of public road closures.

## M4-QUEUE-001 · 21 December 2026

The [matched eligibility study](V6_EVALUATION.md) compared the same controller with a pre-clearance filter on two links of the reviewed intersection. Five queued pairs yielded no additional protected passage. We retained all runtime timings and eligibility rules. A read-back on the outgoing lane during return yellow remains a measured passage in the raw log. It does not qualify as successful protected passage in this study. Restoration is a separate signal read-back. The [simultaneous approach check](v6-review-20261221/conflict.json) observed zero collisions and zero conflicting greens over 224 samples. M4-COVERAGE-001 stays open. This single-junction fixture cannot validate a wider corridor.

## M4-COVERAGE-001 · Isolation of the ordinary junction

On 21 December the retained XML and owned TraCI both showed six signal slots at 7732945699 with controlled groups at 0, 1, 4 and 5. Slots 2 and 3 are empty even though the ordinary program includes green indications for them. The junction has four request rows. The left turn at slot 1 traverses two internal lanes. A signal index alone cannot identify the corresponding request row. The ordinary program cycles through GgrrGG, yyrrGy, rrGGGr and rryyGr for 40, 5, 40 and 5 seconds. Slot 4 stays green throughout. This is not the clearance contract used downstream.

Run `python -m pytest -q tests/v6/test_v6_corridor.py -k sparse` in the restored environment. In the normal-demand hospital journey the second leg began at 44.5 s. At 0.5 s intervals through arrival at 142.5 s, the ordinary program ID, phase, indications and next switch matched the original 90 s cycle. TraCI reported the incoming lane at 56.5 s, the internal lane at 91 s and the outgoing lane at 93 s. Downstream the reviewed controller granted at 107 s, recorded passage at 110.5 s and restored at 124 s.

This verifies isolation for one route and demand profile. Keep 7732945699 under ordinary control. Any expansion requires a separate verified mapping from each controlled link through every internal lane to its conflict and yield relations, pedestrian scope, clearance and recovery tests, and coordination of failure across controllers.

## M4-COVERAGE-001 · Movement audit, 22 December

[Owned SUMO 1.27.1 observations](v6-movements-20261222/ordinary.json) cover each mapped connection under program 0. Reproduce with `PYTHONPATH=. python tools/audit_v6_movements.py --output NEW_FILE.json` and `python -m pytest -q tests/v6/test_v6_movements.py`. The tool starts its own disposable simulation, sends one passenger-class TEST probe at a time and never writes a signal. Probe speed is capped at 3 m/s to resolve the 2.74 m first segment of the left turn at half-second intervals. Times are simulator clock readings, unsuitable for estimating priority benefits.

| Signal slot | Request row | Internal lane suffixes in order | Request foes (slots) | Yields to (slots) | Additional internal conflict (slot) | Entry → exit (s) |
|---|---|---|---|---|---|---|
| 0 | 0 | 0_0 | none | none | 1 | 20.5 → 24.5 |
| 1 | 1 | 1_0 → 4_0 | 4, 5 | 4, 5 | 0 | 91 → 95 |
| 4 | 2 | 2_0 | 1 | none | 5 | 153 → 156 |
| 5 | 3 | 3_0 | 1 | none | 4 | 214.5 → 218.5 |

The audit compares SUMO's incoming connection order with the final internal lane in the junction's ordered list. It verifies via lanes, route and approach link, measured lane transitions and actual arrival. Two right-of-way entries for slot 1 refer to the same opposing approach lane. Keeping both entries preserves the two distinct movements. Internal conflict read-back also pairs movements sharing the same approach. These observations do not prove concurrent clearance, pedestrian safety or recovery across controllers. Slots 2 and 3 have no controlled link. Keep this signal under ordinary control.

## M4-FAIL-003 · Interrupted priority, 22 December

The initial regression reached hospital navigation and priority at 107 s. Injecting loss of read-back for the next step correctly stopped the worker. However the last committed mission still had a live priority badge and maneuver, Citizen claimed ongoing care and the receiving facility displayed zero patients because its summary was withheld. The authoritative failure transaction now withdraws pending requests and live guidance. The map hides the active route. Prior measured positions and successful read-backs remain historical observations. The crew cannot confirm arrival and the accepted reservation stays frozen.

| Workspace | Before | After |
|---|---|---|
| Citizen | [Continuing care](v6-failure-20261222/before-citizen.png) | [Journey paused](v6-failure-20261222/after-citizen.png) |
| Crew | [Highlighted route](v6-failure-20261222/before-crew.png) | [Navigation paused](v6-failure-20261222/after-crew.png) |
| Hospital | [Incorrect zero count](v6-failure-20261222/before-hospital.png) | [Frozen reservation](v6-failure-20261222/after-hospital.png) |
| Monitor | [Stale priority badge](v6-failure-20261222/before-control.png) | [Restoration unverified](v6-failure-20261222/after-control.png) |

Run each check in a new directory from the repository root using the Cloud venv.

```bash
python -m pytest -q tests/v6/test_v6_corridor.py -k withdraws
PYTHONPATH=. python tools/check_v6_corridor_browser.py --interrupt --output NEW_FAILURE_DIRECTORY
PYTHONPATH=. python tools/check_v6_corridor_browser.py --output NEW_NORMAL_DIRECTORY
```

The [interrupted run](v6-failure-20261222/interrupt.json) stopped SUMO at 107.5 s. The last verified application snapshot remained at 107 s because the failed tick rolled back. A further tick did not advance the simulator. There was no observed passage or verified restoration. This test uses a simulated connection fault, without commanding any other signal. The [uninterrupted run](v6-failure-20261222/normal.json) observed passage at 110.5 s, restoration at 124 s and handover at 142.5 s.

## M4-FAIL-004 · Recovery read-back, 22 December

Run `python -m pytest -q tests/v6/test_v6_corridor.py -k unconfirmed_restore`. The test lets the original adapter issue the restoration commands to owned SUMO and injects read-back loss before the worker can verify program, phase, indications and next switch. On the ordinary priority journey the last committed state included a measured passage. In the second case an injected blocked-exit observation during clearance caused cancellation with no grant or passage. Both runs preserved prior history, froze accepted inventory, stopped after a single restore attempt and withheld restoration and live indications. Retrying the tick produced no further movement. This tests the failure response only. It cannot certify what happened to the signal after loss of observation.

## M4-COVERAGE-002 · Ordinary traffic and exit blockage

[Four new traces and the reproduction procedure](v6-movements-20261222/README.md) distinguish waiting inside the left turn from waiting outside a blocked junction. This distinction matters for clearance. A vehicle can still be occupying an internal lane even when no new vehicles are entering. Signal 7732945699 remains observe-only.

## M4-COVERAGE-003 · Clearance across an ordinary phase change

[Four boundary cases](v6-clearance-20261223/README.md) show a vehicle still on an internal lane after slot 1 went red and a separate vehicle waiting outside a blocked exit until the next green. The second junction remains observe-only. Any wider contract must account for vehicles already inside, including their full extent, the continuously green opposing slot, unmapped indications, pedestrian scope and safe recovery across controllers.

## M4-CLEAR-001 · Partial occupancy at the controlled junction, 25 December

The previous clearance predicate counted vehicles assigned to internal lanes. In SUMO 1.27.1 a vehicle can already have its front on the outgoing lane while its rear still contributes occupancy on the internal lane. In a deterministic two-vehicle test both [transition checks failed](v6-clearance-20261225/reproduction.txt) on ea23d84. Neither run reported a collision. The defect was a premature decision to release the all-red state.

| Transition | [Count only](v6-clearance-20261225/before.json) | [Count and occupancy](v6-clearance-20261225/after.json) |
|---|---|---|
| Grant | 17 s, cross traffic front 1.8 m past exit, 23.1% internal occupancy | 19 s, front 5.8 m past exit, zero occupancy |
| Restoration | 38 s, ambulance front 0.14 m past exit, 24.0% internal occupancy | 41.5 s, front 5.39 m past exit, zero occupancy |

Both vehicles are 5 m long. The regression inserts a crossing probe on slot 4 at 2.5 s and an ambulance on conflicting slot 0 at 8.5 s, with maximum speeds of 2 and 1.5 m/s respectively. The original all-red minimum, timeout, yellow intervals and ten-second grant remain unchanged. The exit read-back at 38 s in return red counts as observed passage outside the grant. It does not prove that the intersection is empty or that the intervention was successful. The controller now requires zero vehicles and zero occupancy on **every** internal lane before granting or restoring.

Run `PYTHONPATH=. python tools/check_v6_clearance.py --output NEW_FILE.json` and `python -m pytest -q tests/v6/test_v6_partial_clearance.py`. This challenge uses an owned disposable simulator, one reviewed controller and no other traffic. It provides longitudinal occupancy evidence only. The [normal four-role run](v6-clearance-20261225/normal.json) observed [priority](v6-clearance-20261225/control.png), passage and [restoration](v6-clearance-20261225/restored.png). The [injected loss](v6-clearance-20261225/interrupt.json) showed [unverified restoration](v6-clearance-20261225/stopped-control.png). Earlier published queue comparisons retain their original controller revision.

## M4-COVERAGE-004 · Empty slots and pedestrian scope, 25 December

At 7732945699 the retained graph has residential edge 828342699 leaving the junction. Its reverse approach -828342699 is absent. The [offline comparison](v6-clearance-20261225/slots.json) uses the pinned © OpenStreetMap contributors extract (ODbL), the retained type map and SUMO netconvert 1.27.1. In a disposable network with both directions present, the simulated signal assigns slot 2 to the turn from -828342699 to -30424374#15 and slot 3 to the turn from -828342699 to 30424374#16. Removing only this approach reproduces the pilot's four external lane pairs, internal via IDs and six-position phase strings. Internal lane IDs change on removal. The ordinary program still shows green in the two empty slots during its third phase. Neither slot authorizes any movement in the pilot.

This establishes a sufficient explanation for the mapping gap in this import. It cannot establish on-street one-way restrictions, physical signals or pedestrian safety. The audit never loads the disposable networks into the controller. Keep the retained second junction observe-only. A future design must handle the continuously green slot 4, verified clearances and coordinated failure across controllers.

The retained model has no explicit crossing or walking-area edges, yet its lane connections allow the pedestrian class on all four mapped slots and all 14 slots of the controlled junction. V6 demand is vehicle-only. Two [owned regressions](../tests/v6/test_v6_corridor.py) introduce an unexpected waiting person on 30424374#15 during the controlled junction's pre-grant and return all-red intervals respectively. In both cases the next observed step stopped the simulation with an unchanged event history and no restoration claim. The actual signal stayed red and a subsequent tick could not advance. This guard excludes pedestrian demand. It does not model crossing times.

[Three passing checks](v6-clearance-20261225/scope.txt). Reproduce offline with new output paths.

```bash
PYTHONPATH=. python tools/audit_v6_signal_slots.py --output NEW_SLOTS.json
python -m pytest -q tests/v6/test_v6_signal_slots.py tests/v6/test_v6_corridor.py -k 'person_on_ordinary or omitted_residential'
```

## M4-CLEAR-002 · Occupancy through the clearance deadline

On the normal-demand hospital journey, a synthetic crossing vehicle on link 11 enters at 99 s and stops 2 m into its receiving lane at about 109 s. Its length is 5 m. All internal vehicle counts reach zero while the crossing lane retains about 11.2% occupancy. The controlled intersection stays all red from 105 s until the simulation stops at 117 s. The verified application clock freezes at 116.5 s because the failed step rolls back. There is no grant, passage or restoration. The existing accepted hospital inventory stays frozen. Another tick changes neither clock nor snapshot.

[Regression result](v6-clearance-20261225/hold.txt). Run `python -m pytest -q tests/v6/test_v6_corridor.py -k partial_exit`. The test uses a real simulated stop on a different receiving edge from the ambulance's intended exit. It exercises the clearance deadline independently of the intended exit blockage check.

## M4-FAIL-005 · Interrupted individual writes, 26 December

The earlier restoration test lost a read after all writes. This test lets owned SUMO apply **one more command** and raises a connection error before that call returns to the worker. Each of eight independent normal-demand hospital journeys loses a different reply. The test observer reads the frozen simulation separately. The application cannot use those diagnostic reads for recovery.

| Applied command with lost reply | Stopped SUMO time (s) | What could be verified before the command |
|---|---:|---|
| Clearance yellow | 100 | Ordinary operation |
| All-red | 105 | Clearance yellow |
| Priority green | 107 | All-red, no verified grant |
| Return yellow | 117 | Grant and measured passage |
| Return all-red | 122 | Return yellow |
| Select ordinary program | 124 | Return all-red |
| Set ordinary phase | 124 | Return all-red |
| Set remaining duration | 124 | Return all-red |

At 124 s all three interrupted restoration sequences showed program 0, phase 0 and identical indications. Yet the next switch was **125 s**, **159 s** or **134 s** respectively. Advancing after the first interruption could leave only one second before the next switch. Even the last sequence lacks a verified reply. None counts as restored.

[Eight instrumented cases](v6-recovery-20261226/interrupted.txt) verify that only the reviewed signal received writes, the failing write was the last one, and three further worker calls changed neither junction nor the simulation clock. The app retained its last committed time, half a second behind the fault, preserved accepted capacity, withdrew live indications and reported FAILED_SAFE. The ordinary junction stayed on its unmodified cycle with its next switch at 130 s.

Reproduce with `python -m pytest -q -s tests/v6/test_v6_corridor.py -k lost_write_reply` using the pinned SUMO 1.27.1. Each output tuple gives program, phase, indications and next switch time for the controlled and ordinary junctions in that order.

### Boundary for a future joint recovery review

Any proposal for a second writer must address a partially applied command at either junction. Require one owner for stepping, complete same-step observations before intervention and per-command verification before another write. An unknown outcome at either junction must stop all remaining writes and simulation steps, including attempted compensating writes. Keep committed passage history separate from interrupted observations. Require a fresh disposable run after terminal failure. Verify both command orders and loss before and after every write, including cancellation and partial restoration. This is a proposed review criterion. These tests exercise one writer only. Pedestrian clearance and independent review remain open.
